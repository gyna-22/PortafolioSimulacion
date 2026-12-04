"""Interpretación de los resultados."""

from simulador.core.contracts import Distribution, SimulationResult
from simulador.stats.engine import compare


def interpret(result: SimulationResult, dist: Distribution) -> str:
    """Interpreta la media respecto de su error estándar y contextualiza la muestra."""
    errors = compare(result.experimental, result.theoretical)
    mean, theoretical_mean = result.experimental.mean, result.theoretical.mean
    if errors.z is None:
        distance = "La desviación teórica es cero, por lo que el error estandarizado queda ausente."
    else:
        closeness = "cercana" if abs(errors.z) <= 2 else "alejada"
        distance = (
            f"La media observada es {closeness} a la teórica según una referencia de "
            f"dos errores estándar ($z={errors.z:.3g}$)."
        )
    kind = "masa en valores enteros" if dist.kind == "discrete" else "densidad continua"
    application = dist.info.applications[0].title_es if dist.info.applications else None
    context = f" Una aplicación es **{application}**." if application else ""
    return (
        f"La media experimental fue **{mean:.6g}** y la teórica es **{theoretical_mean:.6g}**. "
        f"El error absoluto fue **{errors.mean_abs:.4g}**. {distance}\n\n"
        f"El gráfico compara {kind} con los valores generados.{context} "
        "Al aumentar el tamaño de muestra suele disminuir la variabilidad de los estimadores."
    )
