"""Pruebas específicas de la distribución y su envolvente."""

from math import cosh, exp, pi, sinh, sqrt

import numpy as np
import pytest

from simulador.distributions.johnson import DISTRIBUTION


def test_johnson_transformation_and_closed_form_moments():
    params = {"gamma": -0.8, "delta": 1.7, "xi": 2.0, "lam": 3.0}
    delta = params["delta"]
    rng = np.random.default_rng(42)
    expected = 2 + 3 * np.sinh((rng.standard_normal(100) + 0.8) / delta)
    np.testing.assert_allclose(
        DISTRIBUTION.sample(params, 100, np.random.default_rng(42)), expected, rtol=1e-12
    )
    w = exp(1 / delta**2)
    result = DISTRIBUTION.theoretical_stats(params)
    assert result.mean == pytest.approx(2 + 3 * sqrt(w) * sinh(0.8 / delta), rel=1e-12)
    assert result.variance == pytest.approx(4.5 * (w - 1) * (w * cosh(1.6 / delta) + 1), rel=1e-12)


@pytest.mark.parametrize("gamma", [-10.0, -1.0, 0.0, 4.0, 10.0])
@pytest.mark.parametrize("delta", [0.3, 0.75, 1.5, 3.0, 10.0])
def test_cauchy_bound_on_parameter_and_support_grid(gamma, delta):
    params = {"gamma": gamma, "delta": delta, "xi": -2.0, "lam": 3.0}
    m = delta * sqrt(pi / 2) * exp(1 / (2 * delta**2)) * cosh(gamma / delta)
    # La rejilla en asinh(z) cubre las colas y los extremos de la demostración.
    t = np.linspace(-50, 50, 5_001)
    z = np.sinh(t)
    x = params["xi"] + params["lam"] * z
    log_cauchy = -np.log(3 * pi) - 2 * np.log(np.hypot(1, z))
    log_ratio = DISTRIBUTION.logpdf(x, params) - log_cauchy
    assert np.max(log_ratio) <= np.log(m) + 1e-12
    envelope = DISTRIBUTION.acceptance_envelope(params)
    if m > 100:
        assert envelope is None
    else:
        assert envelope.M == pytest.approx(m, rel=1e-12)


def test_log_density_handles_tails_where_density_underflows():
    params = DISTRIBUTION.defaults()
    x = np.array([-1e150, 1e150])
    assert np.all(np.isfinite(DISTRIBUTION.logpdf(x, params)))
    assert np.all(DISTRIBUTION.pdf(x, params) == 0)
