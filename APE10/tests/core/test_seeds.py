"""Verifica la derivación de semillas y el aislamiento de los flujos."""

import numpy as np
import pytest

from simulador.core.contracts import CANONICAL_IDS, ParamValidationError
from simulador.core.seeds import (
    ACCEPTANCE_REJECTION_STREAM,
    DEFAULT_SEED,
    DIRECT_STREAM,
    convergence_stream,
    make_rng,
)


def test_default_seed_and_stream_match_the_documented_numpy_recipe():
    dist_id = "poisson"
    sequence = np.random.SeedSequence(entropy=42, spawn_key=(CANONICAL_IDS.index(dist_id), 0))
    expected = np.random.Generator(np.random.PCG64(sequence))

    assert DEFAULT_SEED == 42
    assert DIRECT_STREAM == 0
    assert ACCEPTANCE_REJECTION_STREAM == 1
    actual = make_rng(DEFAULT_SEED, dist_id)
    assert isinstance(actual.bit_generator, np.random.PCG64)
    np.testing.assert_array_equal(actual.random(16), expected.random(16))


@pytest.mark.parametrize("seed", [0, 42, 2**100 + 123, np.uint64(2**63 + 123)])
def test_same_seed_replays_the_same_stream(seed):
    first = make_rng(seed, "johnson", ACCEPTANCE_REJECTION_STREAM)
    second = make_rng(int(seed), "johnson", ACCEPTANCE_REJECTION_STREAM)

    np.testing.assert_array_equal(first.random(16), second.random(16))


def test_different_seeds_and_streams_derive_distinct_sequences():
    streams = (
        DIRECT_STREAM,
        ACCEPTANCE_REJECTION_STREAM,
        convergence_stream(0, 0, "direct"),
        convergence_stream(0, 0, "acceptance_rejection"),
        convergence_stream(0, 1, "direct"),
        convergence_stream(1, 0, "direct"),
    )
    sequences = [
        tuple(make_rng(seed, dist_id, stream).bit_generator.random_raw(8))
        for seed in (42, 43)
        for dist_id in CANONICAL_IDS
        for stream in streams
    ]

    assert len(set(sequences)) == len(sequences)


def test_order_and_other_consumers_do_not_change_an_individual_sample(fake_distribution):
    def sample(dist_id):
        return fake_distribution.sample(
            fake_distribution.defaults(), 12, make_rng(DEFAULT_SEED, dist_id)
        )

    individual = sample(fake_distribution.id)
    forward = {dist_id: sample(dist_id) for dist_id in CANONICAL_IDS}
    make_rng(DEFAULT_SEED, fake_distribution.id, ACCEPTANCE_REJECTION_STREAM).random(100)
    reverse = {dist_id: sample(dist_id) for dist_id in reversed(CANONICAL_IDS)}

    np.testing.assert_array_equal(individual, forward[fake_distribution.id])
    for dist_id in CANONICAL_IDS:
        np.testing.assert_array_equal(forward[dist_id], reverse[dist_id])


def test_convergence_stream_uses_the_documented_key_without_overlapping_blocks():
    assert convergence_stream(0, 0, "direct") == 100
    assert convergence_stream(0, 0, "acceptance_rejection") == 101
    assert convergence_stream(2, 3, "direct") == 4_106
    assert convergence_stream(0, 999, "acceptance_rejection") == 2_099
    assert convergence_stream(1, 0, "direct") == 2_100


@pytest.mark.parametrize("seed", [-1, True, np.bool_(False), 4.0, np.nan, "42", None, [42]])
def test_invalid_seed_raises_param_validation_error(seed):
    with pytest.raises(ParamValidationError, match="semilla"):
        make_rng(seed, "normal")


@pytest.mark.parametrize("dist_id", ["", "Normal", "desconocida", 8, None, ["normal"]])
def test_invalid_distribution_id_raises_param_validation_error(dist_id):
    with pytest.raises(ParamValidationError, match="identificador"):
        make_rng(DEFAULT_SEED, dist_id)


@pytest.mark.parametrize("stream", [-1, True, 1.0, "1", None])
def test_invalid_stream_raises_param_validation_error(stream):
    with pytest.raises(ParamValidationError, match="flujo"):
        make_rng(DEFAULT_SEED, "normal", stream)


@pytest.mark.parametrize(
    ("size_index", "repetition", "method", "error"),
    [
        (-1, 0, "direct", "tamaño"),
        (0.0, 0, "direct", "tamaño"),
        (0, -1, "direct", "repetición"),
        (0, True, "direct", "repetición"),
        (0, 1000, "direct", "repetición"),
        (0, 0, "other", "método"),
        (0, 0, np.array(["direct", "acceptance_rejection"]), "método"),
    ],
)
def test_invalid_convergence_arguments_raise_param_validation_error(
    size_index, repetition, method, error
):
    with pytest.raises(ParamValidationError, match=error):
        convergence_stream(size_index, repetition, method)


def test_rng_does_not_advance_the_numpy_global_state():
    before = np.random.get_state()

    make_rng(DEFAULT_SEED, "normal").random(100)
    make_rng(53, "beta", convergence_stream(1, 5, "acceptance_rejection")).normal(size=100)

    after = np.random.get_state()
    assert before[0] == after[0]
    np.testing.assert_array_equal(before[1], after[1])
    assert before[2:] == after[2:]
