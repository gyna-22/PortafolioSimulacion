"""Flujos reproducibles de números pseudoaleatorios."""

from numbers import Integral
from typing import Final

from numpy.random import PCG64, Generator, SeedSequence

from simulador.core.contracts import CANONICAL_IDS, ParamValidationError, SamplingMethod

DEFAULT_SEED: Final = 42
DIRECT_STREAM: Final = 0
ACCEPTANCE_REJECTION_STREAM: Final = 1

_CONVERGENCE_START: Final = 100
_CONVERGENCE_BLOCK_SIZE: Final = 2_000


def make_rng(seed: int, dist_id: str, stream: int = DIRECT_STREAM) -> Generator:
    """Deriva un generador PCG64 a partir de la semilla global y la clave del flujo."""
    entropy = _nonnegative_integer(seed, "semilla")
    stream_id = _nonnegative_integer(stream, "flujo")
    if not isinstance(dist_id, str) or dist_id not in CANONICAL_IDS:
        raise ParamValidationError(f"El identificador de distribución {dist_id!r} es desconocido.")

    sequence = SeedSequence(entropy=entropy, spawn_key=(CANONICAL_IDS.index(dist_id), stream_id))
    return Generator(PCG64(sequence))


def convergence_stream(size_index: int, repetition: int, method: SamplingMethod) -> int:
    """Devuelve la clave de una réplica de convergencia según PLAN §7.

    Los índices de tamaño y réplica empiezan en cero. Cada tamaño tiene un
    bloque propio con dos claves por réplica, una para cada método.
    """
    size_index = _nonnegative_integer(size_index, "índice de tamaño")
    repetition = _nonnegative_integer(repetition, "índice de repetición")
    if repetition >= _CONVERGENCE_BLOCK_SIZE // 2:
        raise ParamValidationError("El índice de repetición debe estar entre 0 y 999.")
    if not isinstance(method, str) or method not in ("direct", "acceptance_rejection"):
        raise ParamValidationError(f"El método de generación {method!r} es desconocido.")

    method_index = DIRECT_STREAM if method == "direct" else ACCEPTANCE_REJECTION_STREAM
    return _CONVERGENCE_START + _CONVERGENCE_BLOCK_SIZE * size_index + 2 * repetition + method_index


def _nonnegative_integer(value: object, label: str) -> int:
    """Normaliza un entero de Python o NumPy sin aceptar valores booleanos."""
    if isinstance(value, bool) or not isinstance(value, Integral) or value < 0:
        raise ParamValidationError(f"Se requiere un valor entero no negativo para {label}.")
    return int(value)
