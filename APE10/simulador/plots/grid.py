"""Gráficos de comparación entre distribuciones."""

from collections.abc import Mapping, Sequence

from matplotlib.figure import Figure

from simulador.core.contracts import Distribution, SimulationResult
from simulador.plots.distribution_plot import plot_distribution


def plot_grid(
    results: Sequence[SimulationResult], distributions: Mapping[str, Distribution]
) -> list[Figure]:
    """Devuelve una figura por resultado, en el orden de entrada."""
    return [plot_distribution(result, distributions[result.dist_id]) for result in results]
