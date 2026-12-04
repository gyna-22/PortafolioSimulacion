"""Resumen y comparación de estadísticas."""

from dataclasses import dataclass
from math import isfinite, sqrt
from numbers import Integral
from typing import Final

import numpy as np

from simulador.core.contracts import ExperimentalStats, Samples, TheoreticalStats

DDOF: Final = 1


@dataclass(frozen=True)
class ErrorSummary:
    """Errores absolutos, errores relativos como fracciones y puntuación z."""

    mean_abs: float
    mean_rel: float | None
    variance_abs: float | None
    variance_rel: float | None
    std_abs: float | None
    std_rel: float | None
    z: float | None


def summarize(samples: Samples, ddof: int = DDOF) -> ExperimentalStats:
    """Resume una muestra unidimensional, con varianza ausente si n=1."""
    if samples.ndim != 1 or samples.size == 0:
        raise ValueError("Se requiere una muestra unidimensional y no vacía.")
    if samples.dtype.kind not in "iuf" or not np.all(np.isfinite(samples)):
        raise ValueError("La muestra debe contener valores reales finitos.")
    if isinstance(ddof, bool) or not isinstance(ddof, Integral) or ddof < 0:
        raise ValueError("ddof debe ser un entero no negativo.")
    n = samples.size
    if n > 1 and ddof >= n:
        raise ValueError("ddof debe ser menor que el tamaño de la muestra.")

    with np.errstate(over="ignore", invalid="ignore"):
        mean = float(np.mean(samples, dtype=np.float64))
        variance = float(np.var(samples, ddof=ddof, dtype=np.float64)) if n > 1 else None
    if not isfinite(mean) or (variance is not None and not isfinite(variance)):
        raise ValueError("Las estadísticas de la muestra deben ser finitas.")
    std = sqrt(variance) if variance is not None else None
    return ExperimentalStats(n, mean, variance, std, ddof)


def compare(experimental: ExperimentalStats, theoretical: TheoreticalStats) -> ErrorSummary:
    """Compara los momentos y calcula z con la desviación estándar teórica."""
    mean_delta = experimental.mean - theoretical.mean
    variance_abs = (
        abs(experimental.variance - theoretical.variance)
        if experimental.variance is not None
        else None
    )
    std_abs = abs(experimental.std - theoretical.std) if experimental.std is not None else None
    return ErrorSummary(
        mean_abs=abs(mean_delta),
        mean_rel=_relative(abs(mean_delta), theoretical.mean),
        variance_abs=variance_abs,
        variance_rel=_relative(variance_abs, theoretical.variance),
        std_abs=std_abs,
        std_rel=_relative(std_abs, theoretical.std),
        z=mean_delta / (theoretical.std / sqrt(experimental.n)) if theoretical.std else None,
    )


def _relative(error: float | None, reference: float) -> float | None:
    """Devuelve la fracción de error cuando su denominador está definido."""
    return error / abs(reference) if error is not None and reference else None
