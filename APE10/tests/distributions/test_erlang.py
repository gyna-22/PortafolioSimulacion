"""Pruebas específicas de la distribución y su envolvente."""

import numpy as np
import pytest

from simulador.core.contracts import ParamValidationError
from simulador.distributions.erlang import DISTRIBUTION


def test_erlang_moments_and_equivalence_to_sum_of_exponentials():
    params = {"k": 3, "lam": 0.5}
    observed = DISTRIBUTION.sample(params, 20_000, np.random.default_rng(42))
    sum_of_waits = np.random.default_rng(43).exponential(2, size=(20_000, 3)).sum(axis=1)
    expected = DISTRIBUTION.theoretical_stats(params)
    assert (expected.mean, expected.variance) == (6.0, 12.0)
    assert np.mean(observed) == pytest.approx(np.mean(sum_of_waits), abs=0.15)
    assert np.var(observed, ddof=1) == pytest.approx(np.var(sum_of_waits, ddof=1), abs=0.8)
    assert DISTRIBUTION.acceptance_envelope({"k": 1, "lam": 0.5}).M == 1


def test_erlang_rejects_fractional_shape():
    with pytest.raises(ParamValidationError, match="entero"):
        DISTRIBUTION.validate({"k": 2.5, "lam": 0.5})
