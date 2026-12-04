"""Pruebas específicas de la distribución y su envolvente."""

import numpy as np
import pytest

from simulador.core.contracts import ParamValidationError
from simulador.distributions.triangular import DISTRIBUTION
from simulador.sampling.acceptance_rejection import run


@pytest.mark.parametrize("mode", [0.0, 3.0, 10.0])
def test_triangular_supports_endpoint_modes_and_fifty_percent_envelope(mode):
    params = {"a": 0.0, "c": mode, "b": 10.0}
    DISTRIBUTION.validate(params)
    theoretical = DISTRIBUTION.theoretical_stats(params)
    assert theoretical.mean == pytest.approx((mode + 10) / 3)
    assert theoretical.variance == pytest.approx((100 + mode**2 + (10 - mode) ** 2) / 36)
    assert DISTRIBUTION.pdf(np.array([mode]), params)[0] == pytest.approx(0.2)
    envelope = DISTRIBUTION.acceptance_envelope(params)
    result = run(
        envelope, lambda x: DISTRIBUTION.logpdf(x, params), 10_000, np.random.default_rng(42)
    )
    assert result.rate_theoretical == 0.5
    assert result.rate_experimental == pytest.approx(0.5, abs=2 / np.sqrt(result.n_proposed))


@pytest.mark.parametrize(
    "params",
    [
        {"a": 0.0, "c": -1.0, "b": 10.0},
        {"a": 0.0, "c": 11.0, "b": 10.0},
        {"a": 0.0, "c": 0.0, "b": 5e-7},
    ],
)
def test_triangular_rejects_invalid_modes_or_width(params):
    with pytest.raises(ParamValidationError, match="moda|intervalo"):
        DISTRIBUTION.validate(params)
