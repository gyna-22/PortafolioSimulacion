"""Pruebas de selección de método, procedencia y reproducibilidad."""

import numpy as np
import pytest

from simulador.core.contracts import ParamValidationError
from simulador.core.registry import get
from simulador.core.seeds import ACCEPTANCE_REJECTION_STREAM, make_rng
from simulador.services import simulation
from simulador.stats.engine import summarize


def test_direct_result_reproduces_the_direct_stream_and_snapshots_parameters():
    dist = get("normal")
    params = dist.defaults()
    result = simulation.run_simulation(dist, params, 100, 42)

    expected = dist.sample(params, 100, make_rng(42, dist.id))
    np.testing.assert_array_equal(result.samples, expected)
    assert result.experimental == summarize(expected)
    assert result.method == "direct"
    assert result.ar is None
    params["mu"] = 60
    assert result.params["mu"] == 50


def test_acceptance_result_uses_the_same_array_and_the_acceptance_stream(monkeypatch):
    dist = get("poisson")
    seen = []
    actual_run = simulation.run

    def capture(envelope, target, n, rng):
        seen.append(rng.bit_generator.state)
        return actual_run(envelope, target, n, rng)

    monkeypatch.setattr(simulation, "run", capture)
    result = simulation.run_simulation(
        dist, dist.defaults(), 100, 42, method="acceptance_rejection"
    )
    repeated = simulation.run_simulation(dist, dist.defaults(), 100, 42, method=result.method)

    expected_rng = make_rng(42, dist.id, ACCEPTANCE_REJECTION_STREAM)
    assert seen == [expected_rng.bit_generator.state] * 2
    assert result.samples is result.ar.samples
    assert result.experimental == summarize(result.ar.samples)
    np.testing.assert_array_equal(result.samples, repeated.samples)


@pytest.mark.parametrize(
    ("n", "seed", "method"), [(99, 42, "direct"), (100, -1, "direct"), (100, 42, "otro")]
)
def test_simulation_rejects_invalid_request(n, seed, method):
    dist = get("normal")
    with pytest.raises(ParamValidationError):
        simulation.run_simulation(dist, dist.defaults(), n, seed, method=method)


def test_unsupported_envelope_does_not_fall_back_to_direct():
    dist = get("beta")
    params = {"alpha": 0.5, "beta": 2.0}
    with pytest.raises(ParamValidationError, match="Beta.*envolvente.*mayores que 1"):
        simulation.run_simulation(dist, params, 100, 42, method="acceptance_rejection")
