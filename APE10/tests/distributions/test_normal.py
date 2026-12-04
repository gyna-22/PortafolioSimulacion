"""Pruebas específicas de la distribución y su envolvente."""

import numpy as np
import pytest

from simulador.distributions.normal import DISTRIBUTION


def test_normal_moments_and_laplace_bound_at_both_maximizers():
    params = {"mu": -3.0, "sigma": 2.0}
    theoretical = DISTRIBUTION.theoretical_stats(params)
    assert (theoretical.mean, theoretical.variance, theoretical.std) == (-3.0, 4.0, 2.0)
    envelope = DISTRIBUTION.acceptance_envelope(params)
    assert envelope.M == pytest.approx(np.sqrt(2 * np.e / np.pi), rel=1e-12)
    x = np.array([-5.0, -1.0])
    np.testing.assert_allclose(
        DISTRIBUTION.logpdf(x, params) - envelope.proposal_logpdf(x),
        np.log(envelope.M),
        rtol=1e-12,
    )
