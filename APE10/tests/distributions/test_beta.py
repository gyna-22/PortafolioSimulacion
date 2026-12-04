"""Pruebas específicas de la distribución y su envolvente."""

import numpy as np
import pytest

from simulador.distributions.beta import DISTRIBUTION
from simulador.sampling.acceptance_rejection import run


@pytest.mark.parametrize("alpha,beta", [(0.25, 5.0), (4.0, 1.0), (1.0, 1.0)])
def test_beta_remains_available_without_the_planned_uniform_envelope(alpha, beta):
    params = {"alpha": alpha, "beta": beta}
    DISTRIBUTION.validate(params)
    assert DISTRIBUTION.acceptance_envelope(params) is None
    samples = DISTRIBUTION.sample(params, 100, np.random.default_rng(42))
    assert np.all((0 <= samples) & (samples <= 1))


def test_beta_moments_and_exact_bound_for_defaults():
    theoretical = DISTRIBUTION.theoretical_stats(DISTRIBUTION.defaults())
    assert theoretical.mean == pytest.approx(2 / 7)
    assert theoretical.variance == pytest.approx(10 / (49 * 8))
    envelope = DISTRIBUTION.acceptance_envelope(DISTRIBUTION.defaults())
    assert envelope.M == pytest.approx(30 * 0.2 * 0.8**4)


@pytest.mark.parametrize(
    "alpha,beta", [(5.0, np.nextafter(1.0, 2.0)), (np.nextafter(1.0, 2.0), 100.0)]
)
def test_beta_envelope_is_valid_when_the_mode_rounds_to_an_endpoint(alpha, beta):
    params = {"alpha": alpha, "beta": beta}
    envelope = DISTRIBUTION.acceptance_envelope(params)
    assert 1 <= envelope.M <= 100
    result = run(
        envelope, lambda x: DISTRIBUTION.logpdf(x, params), 1_000, np.random.default_rng(42)
    )
    assert result.n_accepted == 1_000
