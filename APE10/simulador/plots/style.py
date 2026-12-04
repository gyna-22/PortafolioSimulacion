"""Estilo y configuración de los gráficos."""

from collections.abc import Iterator
from contextlib import contextmanager
from threading import RLock
from types import MappingProxyType
from typing import Final

from matplotlib import cycler, rc_context
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure

HISTOGRAM_COLOR: Final = "#8FB8D6"
THEORETICAL_CURVE_COLOR: Final = "#1F5F8B"
THEORETICAL_MEAN_STYLE: Final = MappingProxyType(
    {"color": "#C0392B", "linestyle": "--", "linewidth": 1.8}
)
EXPERIMENTAL_MEAN_STYLE: Final = MappingProxyType(
    {"color": "#2E8B57", "linestyle": "-", "linewidth": 1.8}
)

_PLOT_LOCK = RLock()
_TEXT_COLOR = "#243447"
_GRID_COLOR = "#DCE3EA"
_RC_PARAMS = {
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "text.color": _TEXT_COLOR,
    "axes.titlesize": 14,
    "axes.titleweight": "bold",
    "axes.titlepad": 10,
    "axes.labelsize": 11,
    "axes.labelcolor": _TEXT_COLOR,
    "axes.edgecolor": "#687787",
    "axes.facecolor": "white",
    "axes.spines.right": False,
    "axes.spines.top": False,
    "axes.prop_cycle": cycler(color=[THEORETICAL_CURVE_COLOR, "#476781", "#677A8D"]),
    "axes.axisbelow": True,
    "axes.grid": True,
    "axes.grid.axis": "y",
    "grid.color": _GRID_COLOR,
    "grid.linestyle": ":",
    "grid.linewidth": 0.8,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "xtick.color": _TEXT_COLOR,
    "ytick.color": _TEXT_COLOR,
    "legend.fontsize": 10,
    "legend.facecolor": "white",
    "legend.edgecolor": _GRID_COLOR,
    "legend.framealpha": 1.0,
    "figure.facecolor": "white",
    "figure.dpi": 150,
    "figure.constrained_layout.use": True,
    "savefig.dpi": "figure",
    "savefig.facecolor": "white",
}


@contextmanager
def plot_style() -> Iterator[None]:
    """Aplica el estilo al construir o renderizar una figura y restaura los ajustes.

    El bloqueo serializa el dibujo y las exportaciones entre hilos.
    """
    with _PLOT_LOCK, rc_context(_RC_PARAMS):
        yield


@contextmanager
def styled_figure(*, figsize: tuple[float, float] = (8, 4.8)) -> Iterator[Figure]:
    """Entrega una figura con Agg para añadir ejes y artistas bajo el estilo común.

    La figura conserva su lienzo al salir del contexto y queda disponible para
    vincularse a un lienzo Qt o exportarse con `plot_style()`.
    """
    with plot_style():
        figure = Figure(figsize=figsize)
        FigureCanvasAgg(figure)
        yield figure
