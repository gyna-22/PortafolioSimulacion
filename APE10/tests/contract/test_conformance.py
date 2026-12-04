"""Verifica cada distribución disponible con el mismo conjunto de pruebas."""

import numpy as np
import pytest
from scipy import stats

from simulador.core.contracts import ParamValidationError
from simulador.core.registry import get_all
from simulador.core.seeds import ACCEPTANCE_REJECTION_STREAM, DEFAULT_SEED, make_rng
from simulador.sampling.acceptance_rejection import run
from simulador.stats.engine import summarize

# Referencias independientes con los parámetros predeterminados de PLAN §5.3.
REFERENCES = {
    "uniform": stats.uniform(loc=0, scale=10),
    "beta": stats.beta(2, 5),
    "erlang": stats.erlang(3, scale=2),
    "triangular": stats.triang(c=0.3, loc=0, scale=10),
    "exponential": stats.expon(scale=2),
    "gamma": stats.gamma(2.5, scale=2),
    "poisson": stats.poisson(4),
    "johnson": stats.johnsonsu(-1, 1.5, loc=0, scale=1),
    "normal": stats.norm(loc=50, scale=10),
}


@pytest.fixture(
    params=[
        pytest.param(None, id="fake-normal"),
        *(pytest.param(dist, id=dist_id) for dist_id, dist in get_all().items()),
    ]
)
def distribution(request, fake_distribution):
    if request.param is None:
        return fake_distribution
    return request.param


@pytest.fixture
def reference(distribution):
    return REFERENCES[distribution.id]


@pytest.fixture
def evaluation_points(distribution, reference):
    if distribution.kind == "discrete":
        return np.arange(-1, int(reference.isf(1e-8)) + 2)

    lower, upper = reference.support()
    if not np.isfinite(lower):
        lower = reference.ppf(1e-8)
    if not np.isfinite(upper):
        upper = reference.isf(1e-8)
    return np.linspace(lower, upper, 2_001)


def test_defaults_match_parameters_and_validate(distribution):
    params = distribution.defaults()

    assert params == {spec.key: spec.default for spec in distribution.param_specs}
    assert distribution.validate(params) is None


def test_invalid_parameters_raise_descriptive_errors(distribution):
    params = distribution.defaults()

    for spec in distribution.param_specs:
        invalid = [True, np.nan, np.inf, -np.inf]
        if spec.kind == "int":
            invalid.append(spec.default + 0.5)
        if spec.min is not None:
            invalid.append(spec.min if spec.min_exclusive else spec.min - 1)
        if spec.max is not None:
            invalid.append(spec.max if spec.max_exclusive else spec.max + 1)

        for value in invalid:
            with pytest.raises(ParamValidationError) as captured:
                distribution.validate({**params, spec.key: value})
            assert str(captured.value)


@pytest.mark.parametrize("n", [1, 100, 10_000])
def test_samples_have_requested_size_and_respect_support(distribution, reference, n):
    params = distribution.defaults()
    samples = distribution.sample(params, n, np.random.default_rng(42))
    lower, upper = distribution.support(params)

    assert distribution.kind == ("discrete" if distribution.id == "poisson" else "continuous")
    np.testing.assert_allclose((lower, upper), reference.support(), rtol=1e-12, atol=1e-12)
    assert samples.shape == (n,)
    assert np.all(np.isfinite(samples))
    assert np.all((lower <= samples) & (samples <= upper))
    expected_dtype = np.integer if distribution.kind == "discrete" else np.floating
    assert np.issubdtype(samples.dtype, expected_dtype)


def test_sampling_is_reproducible_and_uses_the_provided_generator(distribution):
    params = distribution.defaults()
    first = distribution.sample(params, 100, np.random.default_rng(42))
    repeated = distribution.sample(params, 100, np.random.default_rng(42))
    different = distribution.sample(params, 100, np.random.default_rng(43))

    np.testing.assert_array_equal(first, repeated)
    assert not np.array_equal(first, different)


def test_theory_matches_scipy_at_documented_defaults(distribution, reference):
    theoretical = distribution.theoretical_stats(distribution.defaults())
    expected_mean, expected_variance = reference.stats(moments="mv")

    np.testing.assert_allclose(
        (theoretical.mean, theoretical.variance, theoretical.std),
        (expected_mean, expected_variance, np.sqrt(expected_variance)),
        rtol=1e-12,
        atol=1e-12,
    )


def test_density_and_log_density_match_scipy(distribution, reference, evaluation_points):
    params = distribution.defaults()
    reference_pdf = reference.pmf if distribution.kind == "discrete" else reference.pdf
    reference_logpdf = reference.logpmf if distribution.kind == "discrete" else reference.logpdf

    density = distribution.pdf(evaluation_points, params)
    log_density = distribution.logpdf(evaluation_points, params)

    assert density.shape == log_density.shape == evaluation_points.shape
    np.testing.assert_allclose(density, reference_pdf(evaluation_points), rtol=1e-12, atol=1e-12)
    np.testing.assert_allclose(
        log_density, reference_logpdf(evaluation_points), rtol=1e-12, atol=1e-12
    )


def test_default_envelope_dominates_the_target(distribution, evaluation_points):
    params = distribution.defaults()
    envelope = distribution.acceptance_envelope(params)

    assert envelope is not None
    assert 1 <= envelope.M <= 100

    proposals = envelope.propose(np.random.default_rng(42), 256)
    assert proposals.shape == (256,)
    assert np.all(np.isfinite(proposals))
    assert np.all(np.isfinite(envelope.proposal_logpdf(proposals)))
    if distribution.kind == "discrete":
        assert np.issubdtype(proposals.dtype, np.integer)

    points = np.concatenate((evaluation_points, proposals))
    proposal_density = envelope.proposal_pdf(points)
    log_proposal = envelope.proposal_logpdf(points)
    log_target = distribution.logpdf(points, params)

    assert proposal_density.shape == log_proposal.shape == points.shape
    np.testing.assert_allclose(np.exp(log_proposal), proposal_density, rtol=1e-12, atol=1e-12)
    defined = np.isfinite(log_target)
    assert np.any(defined)
    assert np.all(defined | np.isneginf(log_target))
    assert np.all(log_target[defined] <= np.log(envelope.M) + log_proposal[defined] + 1e-12)


def test_default_direct_sample_matches_expected_moments(distribution, reference):
    params = distribution.defaults()
    n = 10_000
    rng = make_rng(DEFAULT_SEED, distribution.id)
    observed = summarize(distribution.sample(params, n, rng))
    mean, variance, kurtosis = reference.stats(moments="mvk")

    assert abs(observed.mean - mean) <= 4 * np.sqrt(variance / n)
    assert abs(observed.variance - variance) <= 4 * variance * np.sqrt((kurtosis + 2) / n)


def test_default_acceptance_rejection_rate_and_support(distribution):
    params = distribution.defaults()
    envelope = distribution.acceptance_envelope(params)
    rng = make_rng(DEFAULT_SEED, distribution.id, ACCEPTANCE_REJECTION_STREAM)
    result = run(envelope, lambda x: distribution.logpdf(x, params), 10_000, rng)
    lower, upper = distribution.support(params)
    probability = 1 / envelope.M
    tolerance = 4 * np.sqrt(probability * (1 - probability) / result.n_proposed)

    assert result.n_accepted == result.samples.size == 10_000
    assert np.all((lower <= result.samples) & (result.samples <= upper))
    assert result.n_rejected == result.n_proposed - result.n_accepted
    assert result.rate_theoretical == probability
    assert abs(result.rate_experimental - probability) <= tolerance
    if distribution.kind == "discrete":
        assert np.issubdtype(result.samples.dtype, np.integer)


def test_synthetic_result_is_available_without_a_real_distribution(
    synthetic_result, fake_distribution
):
    assert synthetic_result.dist_id == fake_distribution.id
    assert synthetic_result.method == "direct"
    assert synthetic_result.ar is None
    assert synthetic_result.n == len(synthetic_result.samples) == synthetic_result.experimental.n
    assert synthetic_result.experimental.mean == np.mean(synthetic_result.samples)
    assert synthetic_result.experimental.variance == np.var(synthetic_result.samples, ddof=1)
