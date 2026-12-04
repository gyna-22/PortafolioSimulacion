"""Pruebas específicas de la distribución y su envolvente."""

import numpy as np
import pytest

from simulador.core.contracts import ParamValidationError
from simulador.distributions.uniform import DISTRIBUTION


def test_shifted_uniform_matches_closed_form():
    params = {"a": -4.0, "b": 2.0}
    theoretical = DISTRIBUTION.theoretical_stats(params)
    assert (theoretical.mean, theoretical.variance) == (-1.0, 3.0)
    np.testing.assert_allclose(
        DISTRIBUTION.pdf(np.array([-5, -4, 0, 2, 3]), params), [0, 1 / 6, 1 / 6, 1 / 6, 0]
    )
    assert DISTRIBUTION.acceptance_envelope(params).M == 1


@pytest.mark.parametrize("b", [0.0, -1.0, 5e-7])
def test_uniform_rejects_reversed_and_narrow_intervals(b):
    with pytest.raises(ParamValidationError, match="intervalo"):
        DISTRIBUTION.validate({"a": 0.0, "b": b})
