"""Servicio de análisis de convergencia."""

from collections.abc import Sequence
from itertools import pairwise
from math import pi, sqrt
from numbers import Integral
from typing import Final

import numpy as np
import pandas as pd

from simulador.core.contracts import Distribution, Parameters, ParamValidationError, SamplingMethod
from simulador.core.params import validate_n, validate_seed
from simulador.core.seeds import convergence_stream, make_rng
from simulador.services.simulation import METHOD_LABELS, draw_sample, prepare_sampling
from simulador.stats.engine import compare, summarize

DEFAULT_SIZES: Final = (100, 500, 1_000, 5_000, 10_000, 50_000, 100_000)
DEFAULT_REPS: Final = 20
MAX_REPS: Final = 999
SIZE: Final = "Tamaño de muestra"
MEAN_ERROR: Final = "Error absoluto de la media"
VARIANCE_ERROR: Final = "Error relativo de la varianza"
MEAN_REFERENCE: Final = "Referencia de la media"


def run_convergence(
    dist: Distribution,
    params: Parameters,
    sizes: Sequence[int],
    reps: int,
    seed: int,
    *,
    method: SamplingMethod = "direct",
) -> pd.DataFrame:
    """Mide los errores medios de réplicas independientes para cada tamaño."""
    validate_seed(seed)
    if isinstance(reps, bool) or not isinstance(reps, Integral) or not 1 <= reps <= MAX_REPS:
        raise ParamValidationError(f"Las repeticiones deben ser un entero entre 1 y {MAX_REPS}.")
    sizes = tuple(sizes)
    for size in sizes:
        validate_n(size)
    if len(sizes) < 2 or any(a >= b for a, b in pairwise(sizes)):
        raise ParamValidationError("Ingresa al menos dos tamaños distintos, en orden creciente.")

    envelope = prepare_sampling(dist, params, method)
    theoretical = dist.theoretical_stats(params)
    reference_scale = theoretical.std * sqrt(2 / pi)
    rows = []
    for size_index, n in enumerate(sizes):
        mean_errors = []
        variance_errors = []
        for repetition in range(reps):
            stream = convergence_stream(size_index, repetition, method)
            samples, _ = draw_sample(dist, params, n, make_rng(seed, dist.id, stream), envelope)
            errors = compare(summarize(samples), theoretical)
            mean_errors.append(errors.mean_abs)
            if errors.variance_rel is not None:
                variance_errors.append(errors.variance_rel)
        rows.append(
            {
                SIZE: n,
                MEAN_ERROR: float(np.mean(mean_errors)),
                VARIANCE_ERROR: float(np.mean(variance_errors)) if variance_errors else None,
                MEAN_REFERENCE: reference_scale / sqrt(n),
                "Método": METHOD_LABELS[method],
            }
        )
    table = pd.DataFrame(rows)
    table.attrs.update(
        dist_id=dist.id,
        distribution=dist.name_es,
        params=dict(params),
        seed=int(seed),
        reps=int(reps),
    )
    return table


def interpret_convergence(table: pd.DataFrame) -> str:
    """Describe los extremos observados y la lectura de la referencia asintótica."""
    first, last = table.iloc[0], table.iloc[-1]
    return (
        f"Con {first[SIZE]:,} muestras, el error absoluto medio al estimar la media fue "
        f"**{first[MEAN_ERROR]:.4g}**. Con {last[SIZE]:,} muestras fue **{last[MEAN_ERROR]:.4g}**. "
        r"La referencia decrece como $1/\sqrt{n}$ y orienta la lectura del error de la media. "
        "Los errores observados pueden fluctuar entre tamaños, incluso con réplicas independientes."
    )
