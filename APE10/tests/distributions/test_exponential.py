"""Pruebas específicas de la distribución y su envolvente."""

import numpy as np
import pytest

from simulador.distributions.exponential import DISTRIBUTION
from simulador.sampling.acceptance_rejection import run


def test_exponential_rate_and_didactic_envelope():
    params = {"lam": 2.0}
    theoretical = DISTRIBUTION.theoretical_stats(params)
    assert (theoretical.mean, theoretical.variance, theoretical.std) == (0.5, 0.25, 0.5)
    envelope = DISTRIBUTION.acceptance_envelope(params)
    assert envelope.M == 2
    x = np.array([0.0, 0.5, 1_000.0])
    np.testing.assert_allclose(DISTRIBUTION.logpdf(x, params), np.log(2.0) - 2.0 * x)
    result = run(
        envelope,
        lambda values: DISTRIBUTION.logpdf(values, params),
        10_000,
        np.random.default_rng(42),
    )
    assert result.rate_theoretical == 0.5
    assert result.rate_experimental == pytest.approx(0.5, abs=2 / np.sqrt(result.n_proposed))
