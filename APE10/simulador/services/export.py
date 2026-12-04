"""Exportación de datos y gráficos."""

from collections.abc import Sequence
from pathlib import Path

from matplotlib.figure import Figure

from simulador.core.contracts import SimulationResult
from simulador.core.registry import get_all
from simulador.plots.distribution_plot import fig_to_png_bytes, plot_distribution
from simulador.services.comparison import extended_table


def results_to_csv(results: Sequence[SimulationResult]) -> bytes:
    """Serializa las estadísticas y la procedencia de las corridas en UTF-8."""
    return extended_table(results).to_csv(index=False).encode("utf-8")


def figure_to_png_bytes(fig: Figure) -> bytes:
    """Codifica en PNG la figura de una corrida existente."""
    return fig_to_png_bytes(fig)


def save_all(results: Sequence[SimulationResult], out_dir: str | Path) -> None:
    """Guarda el CSV y un PNG por distribución en la carpeta indicada."""
    distributions = get_all()
    artifacts = {
        f"{result.dist_id}.png": figure_to_png_bytes(
            plot_distribution(result, distributions[result.dist_id])
        )
        for result in results
    }
    artifacts["resultados.csv"] = results_to_csv(results)
    destination = Path(out_dir)
    destination.mkdir(parents=True, exist_ok=True)
    for name, content in artifacts.items():
        (destination / name).write_bytes(content)
