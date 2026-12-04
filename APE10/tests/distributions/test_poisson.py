"""Pruebas específicas de la distribución y su envolvente."""

from dataclasses import replace
from math import lgamma, log1p

import numpy as np
import pytest

from simulador.distributions.poisson import DISTRIBUTION
from simulador.sampling.acceptance_rejection import run


def test_poisson_pmf_moments_and_discrete_support():
    params = {"lam": 4.0}
    result = DISTRIBUTION.theoretical_stats(params)
    assert (result.mean, result.variance, result.std) == (4.0, 4.0, 2.0)
    p = DISTRIBUTION.pdf(np.arange(80), params)
    assert p[0] == pytest.approx(np.exp(-4))
    assert p.sum() == pytest.approx(1)
    np.testing.assert_array_equal(DISTRIBUTION.pdf(np.array([-1.0, 0.5]), params), [0, 0])


@pytest.mark.parametrize("lam", [1e-6, 0.5, 4.0, 4.5, 1_000.0])
def test_poisson_geometric_envelope_is_maximized_at_the_planned_integer(lam):
    params = {"lam": lam}
    mode = int(lam) + 1
    envelope = DISTRIBUTION.acceptance_envelope(params)
    expected = -lam + (mode + 1) * log1p(lam) - lgamma(mode + 1)
    assert np.log(envelope.M) == pytest.approx(expected, abs=1e-9)
    x = np.arange(mode + 5)
    ratios = DISTRIBUTION.logpdf(x, params) - envelope.proposal_logpdf(x)
    assert ratios[mode] == pytest.approx(np.max(ratios), abs=1e-11)


@pytest.mark.parametrize("lam", [1e-6, 996.42499997425, 1_000.0])
def test_geometric_bound_covers_the_mode_in_the_actual_log_masses(lam):
    params = {"lam": lam}
    envelope = DISTRIBUTION.acceptance_envelope(params)
    mode = int(lam) + 1
    forced_mode = replace(envelope, propose=lambda rng, size: np.full(size, mode, dtype=int))
    result = run(
        forced_mode,
        lambda x: DISTRIBUTION.logpdf(x, params),
        100,
        np.random.default_rng(42),
    )
    np.testing.assert_array_equal(result.samples, np.full(100, mode, dtype=int))
