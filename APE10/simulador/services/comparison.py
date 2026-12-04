"""Servicio de comparación de distribuciones."""

import json
from collections.abc import Mapping, Sequence
from typing import Final

import pandas as pd

from simulador.core.contracts import (
    Parameters,
    ParamValidationError,
    SamplingMethod,
    SimulationResult,
)
from simulador.core.params import validate_n, validate_seed
from simulador.core.registry import get_all
from simulador.services.simulation import METHOD_LABELS, prepare_sampling, run_simulation
from simulador.stats.engine import compare

GUIDE_COLUMNS: Final = (
    "Distribución",
    "Media teórica",
    "Media experimental",
    "Varianza teórica",
    "Varianza experimental",
)
ACCEPTANCE_COLUMNS: Final = (
    "Envolvente",
    "M",
    "Propuestas",
    "Aceptadas",
    "Rechazadas",
    "Tasa experimental (%)",
    "Tasa teórica (1/M) (%)",
    "Referencia académica (%)",
    "Diferencia frente a 1/M (pp)",
    "Diferencia frente al 50 % (pp)",
)
EXTENDED_COLUMNS: Final = (
    "Método",
    "Tamaño de muestra",
    "Semilla",
    "Parámetros",
    "Desviación estándar teórica",
    "Desviación estándar experimental",
    "Error absoluto de la media",
    "Error relativo de la media (%)",
    "Error absoluto de la varianza",
    "Error relativo de la varianza (%)",
    "Error absoluto de la desviación estándar",
    "Error relativo de la desviación estándar (%)",
    *ACCEPTANCE_COLUMNS,
)

ACADEMIC_REFERENCE_PERCENT: Final = 50.0


def run_all(
    n: int,
    seed: int,
    overrides: Mapping[str, Parameters] | None = None,
    *,
    method: SamplingMethod = "direct",
) -> list[SimulationResult]:
    """Ejecuta el registro completo en orden canónico con una configuración compartida."""
    validate_n(n)
    validate_seed(seed)
    distributions = get_all(require_complete=True)
    overrides = overrides if overrides is not None else {}
    unknown = overrides.keys() - distributions.keys()
    if unknown:
        names = ", ".join(sorted(map(str, unknown)))
        raise ParamValidationError(f"Distribuciones desconocidas en la comparación: {names}.")

    settings = []
    for dist_id, dist in distributions.items():
        params = {**dist.defaults(), **overrides.get(dist_id, {})}
        # Verifica todas las configuraciones antes de generar la primera muestra.
        prepare_sampling(dist, params, method)
        settings.append((dist, params))
    return [run_simulation(dist, params, n, seed, method=method) for dist, params in settings]


def guide_table(results: Sequence[SimulationResult]) -> pd.DataFrame:
    """Construye las cinco columnas de la guía sin modificar el orden recibido."""
    distributions = get_all()
    rows = [
        (
            distributions[result.dist_id].name_es,
            result.theoretical.mean,
            result.experimental.mean,
            result.theoretical.variance,
            result.experimental.variance,
        )
        for result in results
    ]
    return pd.DataFrame(rows, columns=GUIDE_COLUMNS)


def extended_table(results: Sequence[SimulationResult]) -> pd.DataFrame:
    """Añade procedencia, dispersión, errores y tasas de cada misma corrida."""
    rows = [_extended_row(result) for result in results]
    return pd.concat((guide_table(results), pd.DataFrame(rows, columns=EXTENDED_COLUMNS)), axis=1)


def acceptance_metrics(result: SimulationResult) -> dict[str, float | int | str | None]:
    """Devuelve las métricas de aceptación en las unidades de la tabla ampliada."""
    ar = result.ar
    if ar is None:
        return dict.fromkeys(ACCEPTANCE_COLUMNS)
    observed = 100 * ar.rate_experimental
    theoretical = 100 * ar.rate_theoretical
    return {
        "Envolvente": ar.envelope_name,
        "M": ar.M,
        "Propuestas": ar.n_proposed,
        "Aceptadas": ar.n_accepted,
        "Rechazadas": ar.n_rejected,
        "Tasa experimental (%)": observed,
        "Tasa teórica (1/M) (%)": theoretical,
        "Referencia académica (%)": ACADEMIC_REFERENCE_PERCENT,
        "Diferencia frente a 1/M (pp)": observed - theoretical,
        "Diferencia frente al 50 % (pp)": observed - ACADEMIC_REFERENCE_PERCENT,
    }


def _extended_row(result: SimulationResult) -> dict[str, float | int | str | None]:
    errors = compare(result.experimental, result.theoretical)
    return {
        "Método": METHOD_LABELS[result.method],
        "Tamaño de muestra": result.n,
        "Semilla": str(result.seed),
        "Parámetros": json.dumps(result.params, ensure_ascii=False),
        "Desviación estándar teórica": result.theoretical.std,
        "Desviación estándar experimental": result.experimental.std,
        "Error absoluto de la media": errors.mean_abs,
        "Error relativo de la media (%)": _percent(errors.mean_rel),
        "Error absoluto de la varianza": errors.variance_abs,
        "Error relativo de la varianza (%)": _percent(errors.variance_rel),
        "Error absoluto de la desviación estándar": errors.std_abs,
        "Error relativo de la desviación estándar (%)": _percent(errors.std_rel),
        **acceptance_metrics(result),
    }


def _percent(fraction: float | None) -> float | None:
    return 100 * fraction if fraction is not None else None
