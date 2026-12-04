"""Pruebas específicas de la distribución y su envolvente."""

import numpy as np
import pytest

from simulador.distributions.gamma import DISTRIBUTION


def test_gamma_moments_and_envelope_match_closed_form():
    params = {"k": 2.5, "theta": 2.0}
    theoretical = DISTRIBUTION.theoretical_stats(params)
    assert (theoretical.mean, theoretical.variance) == (5.0, 10.0)
    envelope = DISTRIBUTION.acceptance_envelope(params)
    expected_m = 2.5**2.5 * np.exp(-1.5) / (0.75 * np.sqrt(np.pi))
    assert envelope.M == pytest.approx(expected_m, rel=1e-12)


def test_gamma_below_unit_shape_can_only_use_direct_sampling():
    params = {"k": 0.5, "theta": 2.0}
    DISTRIBUTION.validate(params)
    assert DISTRIBUTION.acceptance_envelope(params) is None
    assert DISTRIBUTION.pdf(np.array([0.0]), params)[0] == np.inf
    assert DISTRIBUTION.acceptance_envelope({"k": 1.0, "theta": 2.0}).M == 1
