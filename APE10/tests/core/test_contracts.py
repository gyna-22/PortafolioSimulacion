"""Verifica las interfaces y la coherencia de los resultados compartidos."""

from dataclasses import FrozenInstanceError, replace
from typing import get_args

import numpy as np
import pytest

from simulador.core.contracts import (
    CANONICAL_IDS,
    Application,
    ARResult,
    Distribution,
    DistributionInfo,
    Envelope,
    ExperimentalStats,
    ParamSpec,
    ParamValidationError,
    SamplingMethod,
    SimulationResult,
    TheoreticalStats,
)


class DistributionStub:
    """Doble local con una única masa para probar la interfaz estructural."""

    id = "prueba"
    name_es = "Masa de prueba"
    kind = "discrete"
    param_specs = (
        ParamSpec(
            key="value",
            label_es="Valor",
            kind="int",
            default=0,
            min=0,
            max=1,
            min_exclusive=False,
            max_exclusive=True,
            step=1,
            help_es="Valor de prueba.",
        ),
    )
    info = DistributionInfo(
        description_es="Concentra la masa en cero.",
        pdf_latex=r"P(X=0)=1",
        mean_latex=r"\mu=0",
        var_latex=r"\sigma^2=0",
        support_es="{0}",
        param_meaning_es={"value": "Valor de la masa."},
        scipy_mapping="Doble de prueba",
        defaults_justification_es="El cero permite comprobar el soporte.",
        applications=(Application("Prueba", "Comprueba la interfaz."),),
    )

    def defaults(self):
        return {"value": 0}

    def validate(self, params):
        if params != self.defaults():
            raise ParamValidationError("El valor de prueba debe ser cero.")

    def sample(self, params, n, rng):
        return np.zeros(n, dtype=int)

    def theoretical_stats(self, params):
        return TheoreticalStats(mean=0.0, variance=0.0, std=0.0)

    def pdf(self, x, params):
        return (x == 0).astype(float)

    def logpdf(self, x, params):
        return np.where(x == 0, 0.0, -np.inf)

    def support(self, params):
        return (0.0, 0.0)

    def acceptance_envelope(self, params):
        return Envelope(
            name_es="Propuesta de prueba",
            propose=lambda rng, size: self.sample(params, size, rng),
            proposal_pdf=lambda x: self.pdf(x, params),
            proposal_logpdf=lambda x: self.logpdf(x, params),
            M=1.0,
            description_es="La propuesta coincide con el objetivo.",
        )


@pytest.fixture
def accepted():
    return ARResult(
        n_target=2,
        n_proposed=5,
        n_accepted=2,
        n_rejected=3,
        rate_experimental=0.4,
        rate_theoretical=0.5,
        M=2.0,
        envelope_name="Propuesta de prueba",
        samples=np.array([0, 2], dtype=int),
    )


@pytest.fixture
def direct():
    return SimulationResult(
        dist_id="poisson",
        params={"lam": 1.0},
        n=2,
        seed=42,
        method="direct",
        samples=np.array([0, 2], dtype=int),
        theoretical=TheoreticalStats(mean=1.0, variance=1.0, std=1.0),
        experimental=ExperimentalStats(n=2, mean=1.0, variance=2.0, std=np.sqrt(2), ddof=1),
        ar=None,
    )


def test_canonical_ids_keep_guide_order():
    assert CANONICAL_IDS == (
        "uniform",
        "beta",
        "erlang",
        "triangular",
        "exponential",
        "gamma",
        "poisson",
        "johnson",
        "normal",
    )


def test_sampling_method_identifies_both_sources():
    assert get_args(SamplingMethod) == ("direct", "acceptance_rejection")


def test_protocol_accepts_a_structural_implementation():
    dist = DistributionStub()
    assert isinstance(dist, Distribution)

    params = dist.defaults()
    dist.validate(params)
    assert dist.param_specs[0].default == params["value"]
    assert not dist.param_specs[0].min_exclusive
    assert dist.param_specs[0].max_exclusive
    assert dist.info.applications[0].title_es == "Prueba"
    assert dist.support(params) == (0.0, 0.0)
    assert dist.theoretical_stats(params).variance == 0.0
    np.testing.assert_array_equal(dist.sample(params, 2, np.random.default_rng(42)), [0, 0])


def test_protocol_rejects_an_implementation_without_logpdf():
    class IncompleteDistribution(DistributionStub):
        logpdf = None

    assert not isinstance(IncompleteDistribution(), Distribution)


def test_invalid_parameter_can_be_handled_as_a_value_error():
    with pytest.raises(ValueError, match="El valor de prueba debe ser cero") as caught:
        DistributionStub().validate({"value": 1})

    assert isinstance(caught.value, ParamValidationError)


def test_envelope_preserves_mass_and_log_mass_in_the_tails():
    dist = DistributionStub()
    envelope = dist.acceptance_envelope(dist.defaults())
    candidates = np.array([0, 1])

    assert envelope.M == 1.0
    np.testing.assert_array_equal(envelope.propose(np.random.default_rng(42), 1), [0])
    np.testing.assert_array_equal(envelope.proposal_pdf(candidates), [1.0, 0.0])
    np.testing.assert_array_equal(envelope.proposal_logpdf(candidates), [0.0, -np.inf])


def test_all_contract_dataclasses_are_frozen(accepted, direct):
    dist = DistributionStub()
    objects = (
        (dist.param_specs[0], "key"),
        (dist.info.applications[0], "title_es"),
        (dist.info, "description_es"),
        (direct.theoretical, "mean"),
        (direct.experimental, "mean"),
        (dist.acceptance_envelope(dist.defaults()), "M"),
        (accepted, "n_target"),
        (direct, "method"),
    )

    for instance, field in objects:
        with pytest.raises(FrozenInstanceError):
            setattr(instance, field, None)


def test_direct_result_supports_one_observation_and_absent_variance():
    samples = np.array([3.25])
    experimental = ExperimentalStats(n=1, mean=3.25, variance=None, std=None, ddof=1)
    result = SimulationResult(
        dist_id="normal",
        params={"mu": 3.25, "sigma": 1.0},
        n=1,
        seed=0,
        method="direct",
        samples=samples,
        theoretical=TheoreticalStats(mean=3.25, variance=1.0, std=1.0),
        experimental=experimental,
        ar=None,
    )

    assert result.ar is None
    assert result.seed == 0
    assert result.samples is samples
    assert result.experimental.variance is None
    assert result.experimental.std is None


def test_acceptance_rejection_result_preserves_the_accepted_array_and_rates(accepted, direct):
    result = replace(direct, method="acceptance_rejection", samples=accepted.samples, ar=accepted)

    assert result.ar is accepted
    assert result.samples is accepted.samples
    assert result.ar.rate_experimental == result.ar.n_accepted / result.ar.n_proposed
    assert result.ar.rate_theoretical == 1 / result.ar.M


@pytest.mark.parametrize(
    "changes",
    [{"n_accepted": 1}, {"n_proposed": 4}, {"n_proposed": 1, "n_rejected": -1}],
)
def test_acceptance_rejection_rejects_inconsistent_counts(accepted, changes):
    with pytest.raises(ValueError, match="conteos"):
        replace(accepted, **changes)


def test_acceptance_rejection_rejects_an_array_of_the_wrong_length(accepted):
    with pytest.raises(ValueError, match="muestras"):
        replace(accepted, samples=np.array([0]))


def test_direct_result_rejects_acceptance_rejection_details(direct, accepted):
    with pytest.raises(ValueError, match="directa"):
        replace(direct, ar=accepted)


def test_acceptance_rejection_result_requires_details(direct):
    with pytest.raises(ValueError, match="aceptación-rechazo"):
        replace(direct, method="acceptance_rejection")


def test_acceptance_rejection_result_rejects_a_copy_of_the_accepted_array(direct, accepted):
    with pytest.raises(ValueError, match="mismo arreglo"):
        replace(direct, method="acceptance_rejection", ar=accepted, samples=accepted.samples.copy())


def test_simulation_rejects_unknown_method(direct):
    with pytest.raises(ValueError, match="método"):
        replace(direct, method="unknown")


def test_simulation_rejects_a_matrix_instead_of_a_sample(direct):
    with pytest.raises(ValueError, match="muestras"):
        replace(direct, samples=direct.samples.reshape(1, 2))


def test_simulation_rejects_a_summary_from_a_different_sample_size(direct):
    with pytest.raises(ValueError, match="muestras"):
        replace(direct, experimental=replace(direct.experimental, n=3))
