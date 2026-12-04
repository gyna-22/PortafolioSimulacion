"""Pruebas de selección, límites y tendencia del análisis de convergencia."""

import numpy as np
import pandas as pd
import pytest

from simulador.core.contracts import ParamValidationError
from simulador.core.registry import get
from simulador.services import convergence


def test_direct_convergence_is_reproducible_with_the_expected_trend():
    dist = get("normal")
    sizes = [100, 500, 1_000, 5_000, 10_000]
    first = convergence.run_convergence(dist, dist.defaults(), sizes, 20, 42)
    second = convergence.run_convergence(dist, dist.defaults(), sizes, 20, 42)

    pd.testing.assert_frame_equal(first, second)
    np.testing.assert_allclose(
        first["Referencia de la media"], 10 * np.sqrt(2 / np.pi / np.asarray(sizes))
    )
    errors = first["Error absoluto de la media"]
    slope = np.polyfit(np.log(sizes), np.log(errors), 1)[0]
    assert -0.65 <= slope <= -0.35
    assert errors.iloc[-1] < errors.iloc[0]
    assert "100" in convergence.interpret_convergence(first)


def test_convergence_uses_acceptance_rejection_in_every_replica(monkeypatch):
    dist = get("normal")
    draws = []
    actual_draw = convergence.draw_sample

    def capture(distribution, params, n, rng, envelope):
        answer = actual_draw(distribution, params, n, rng, envelope)
        draws.append((n, answer))
        return answer

    monkeypatch.setattr(convergence, "draw_sample", capture)
    sizes = [100, 200]
    result = convergence.run_convergence(
        dist, dist.defaults(), sizes, 3, 42, method="acceptance_rejection"
    )

    assert [n for n, _ in draws] == [100] * 3 + [200] * 3
    assert all(samples is ar.samples for _, (samples, ar) in draws)
    assert result["Método"].tolist() == ["Aceptación-rechazo"] * 2
    expected = np.mean([abs(np.mean(samples) - 50) for _, (samples, _) in draws[:3]])
    assert result["Error absoluto de la media"].iat[0] == pytest.approx(expected)


@pytest.mark.parametrize(
    ("sizes", "reps"),
    [([100], 1), ([200, 100], 1), ([100, 100], 1), ([99, 100], 1), ([100, 200], 1000)],
)
def test_convergence_rejects_invalid_sizes_and_reps(sizes, reps):
    dist = get("normal")
    with pytest.raises(ParamValidationError):
        convergence.run_convergence(dist, dist.defaults(), sizes, reps, 42)


def test_convergence_rejects_a_missing_envelope():
    dist = get("beta")
    with pytest.raises(ParamValidationError, match="envolvente"):
        convergence.run_convergence(
            dist, {"alpha": 0.5, "beta": 2.0}, [100, 200], 1, 42, method="acceptance_rejection"
        )
