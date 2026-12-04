"""Pruebas del resumen estadístico y de los errores experimentales."""

import numpy as np
import pytest

from simulador.core.contracts import ExperimentalStats, TheoreticalStats
from simulador.stats.engine import DDOF, compare, summarize


@pytest.mark.parametrize("ddof", [0, DDOF])
def test_summary_matches_numpy(ddof):
    samples = np.array([1, 2, 5, 7], dtype=np.int64)
    result = summarize(samples, ddof)
    assert result == ExperimentalStats(
        n=len(samples),
        mean=np.mean(samples),
        variance=np.var(samples, ddof=ddof),
        std=np.std(samples, ddof=ddof),
        ddof=ddof,
    )


def test_singleton_preserves_mean_and_marks_variability_as_missing():
    assert DDOF == 1
    assert summarize(np.array([4.0])) == ExperimentalStats(1, 4.0, None, None, DDOF)


@pytest.mark.parametrize("samples", [np.array([]), np.array([[1, 2]]), np.array([1, np.inf])])
def test_summary_rejects_invalid_samples(samples):
    with pytest.raises(ValueError, match="muestra"):
        summarize(samples)


@pytest.mark.parametrize("ddof", [-1, 3, 1.5, True])
def test_summary_rejects_invalid_ddof(ddof):
    with pytest.raises(ValueError, match="ddof"):
        summarize(np.array([1, 2, 3]), ddof)


def test_comparison_uses_absolute_relative_and_signed_standard_error():
    observed = ExperimentalStats(4, -1.0, 1.0, 1.0, DDOF)
    expected = TheoreticalStats(-2.0, 4.0, 2.0)
    errors = compare(observed, expected)

    assert (errors.mean_abs, errors.mean_rel) == (1.0, 0.5)
    assert (errors.variance_abs, errors.variance_rel) == (3.0, 0.75)
    assert (errors.std_abs, errors.std_rel) == (1.0, 0.5)
    assert errors.z == 1.0


def test_comparison_marks_unavailable_statistics_and_zero_denominators():
    errors = compare(summarize(np.array([2.0])), TheoreticalStats(0.0, 0.0, 0.0))

    assert errors.mean_abs == 2.0
    assert errors.mean_rel is None
    assert errors.variance_abs is None
    assert errors.variance_rel is None
    assert errors.std_abs is None
    assert errors.std_rel is None
    assert errors.z is None
