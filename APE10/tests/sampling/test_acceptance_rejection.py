"""Pruebas del muestreo en escala logarítmica y de los conteos por lote."""

from dataclasses import replace

import numpy as np
import pytest

from simulador.core.contracts import Envelope
from simulador.sampling.acceptance_rejection import run


def test_laplace_proposal_reproduces_normal_moments_and_rate(fake_distribution):
    params = fake_distribution.defaults()
    envelope = fake_distribution.acceptance_envelope(params)

    def target(x):
        return fake_distribution.logpdf(x, params)

    result = run(envelope, target, 10_000, np.random.default_rng(42))
    repeated = run(envelope, target, 10_000, np.random.default_rng(42))

    assert result.n_target == result.n_accepted == 10_000
    assert result.n_rejected == result.n_proposed - result.n_accepted
    assert result.rate_experimental == result.n_accepted / result.n_proposed
    probability = 1 / envelope.M
    error_limit = 4 * np.sqrt(probability * (1 - probability) / result.n_proposed)
    assert result.rate_theoretical == probability
    assert result.rate_experimental == pytest.approx(probability, abs=error_limit)
    assert np.mean(result.samples) == pytest.approx(50, abs=0.4)
    assert np.var(result.samples, ddof=1) == pytest.approx(100, abs=6)
    np.testing.assert_array_equal(result.samples, repeated.samples)
    assert result.n_proposed == repeated.n_proposed


@pytest.fixture
def integral_envelope():
    def propose(rng, size):
        return (np.arange(size) % 2).astype(np.int64)

    return Envelope(
        "Propuesta de prueba",
        propose,
        lambda x: np.full(x.shape, 0.5),
        lambda x: np.full(x.shape, -1_000.0),
        1.0,
        "Valores sintéticos para verificar las colas y la parada.",
    )


def test_counts_stop_at_last_acceptance_and_preserve_integer_dtype(integral_envelope):
    # La escala lineal redondearía ambas densidades a cero.
    result = run(
        integral_envelope,
        lambda x: np.where(x == 0, -np.inf, -1_000.0),
        3,
        np.random.default_rng(42),
    )

    assert (result.n_proposed, result.n_rejected) == (6, 3)
    assert result.samples.dtype == np.int64
    np.testing.assert_array_equal(result.samples, [1, 1, 1])


def test_large_run_caps_each_batch_and_discards_the_last_batch_excess(integral_envelope):
    sizes = []

    def propose(rng, size):
        sizes.append(size)
        return rng.uniform(size=size)

    def flat_logpdf(x):
        return np.zeros_like(x)

    envelope = replace(integral_envelope, propose=propose, proposal_logpdf=flat_logpdf)
    result = run(envelope, flat_logpdf, 100_000, np.random.default_rng(42))

    assert len(sizes) > 1
    assert max(sizes) == 65_536
    assert sum(sizes) > result.n_proposed == 100_000
    assert result.n_rejected == 0
    assert result.rate_experimental == result.rate_theoretical == 1.0


@pytest.mark.parametrize("m", [0.99, 101, np.nan, np.inf, True])
def test_invalid_envelope_constant_raises(integral_envelope, m):
    with pytest.raises(ValueError, match="M"):
        run(replace(integral_envelope, M=m), np.zeros_like, 1, np.random.default_rng(42))


@pytest.mark.parametrize("n", [0, -1, True, 2.5])
def test_invalid_sample_size_raises(integral_envelope, n):
    with pytest.raises(ValueError, match="muestras"):
        run(integral_envelope, np.zeros_like, n, np.random.default_rng(42))


@pytest.mark.parametrize("bad_log_density", [np.nan, np.inf, -999.0])
def test_invalid_target_or_broken_bound_raises(integral_envelope, bad_log_density):
    with pytest.raises(ValueError, match="objetivo|cota"):
        run(
            integral_envelope,
            lambda x: np.full(x.shape, bad_log_density),
            1,
            np.random.default_rng(42),
        )


def test_invalid_proposal_raises(integral_envelope):
    envelope = replace(integral_envelope, proposal_logpdf=lambda x: np.full(x.shape, -np.inf))
    with pytest.raises(ValueError, match="propuesta"):
        run(envelope, np.zeros_like, 1, np.random.default_rng(42))


def test_zero_target_cannot_leave_sampler_running_indefinitely(integral_envelope):
    proposals_seen = 0

    def zero_target(values):
        nonlocal proposals_seen
        proposals_seen += values.size
        assert proposals_seen <= 131_072, "El muestreador no se detuvo tras propuestas sin éxito."
        return np.full(values.shape, -np.inf)

    with pytest.raises(ValueError, match="sin aceptar"):
        run(integral_envelope, zero_target, 1, np.random.default_rng(42))
