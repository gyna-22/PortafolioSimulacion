"""Gráficos de una distribución."""

from io import BytesIO
from math import ceil, floor, isfinite, sqrt

import numpy as np
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator

from simulador.core.contracts import Distribution, SimulationResult
from simulador.plots.style import (
    EXPERIMENTAL_MEAN_STYLE,
    HISTOGRAM_COLOR,
    THEORETICAL_CURVE_COLOR,
    THEORETICAL_MEAN_STYLE,
    plot_style,
    styled_figure,
)


def plot_distribution(result: SimulationResult, dist: Distribution) -> Figure:
    """Grafica las muestras y las medias de la corrida junto con la PDF o PMF."""
    if result.dist_id != dist.id:
        raise ValueError("El resultado pertenece a otra distribución.")
    support = dist.support(result.params)
    lower, upper = _visible_range(result, support)
    sample_min = float(np.min(result.samples))
    sample_max = float(np.max(result.samples))

    with styled_figure() as figure:
        axes = figure.subplots()
        if dist.kind == "discrete":
            _plot_discrete(axes, result, dist, lower, upper)
        else:
            _plot_continuous(axes, result, dist, lower, upper, sample_min, sample_max)

        # La línea discontinua queda visible incluso cuando coinciden las dos medias.
        axes.axvline(
            result.experimental.mean, label="Media experimental", **EXPERIMENTAL_MEAN_STYLE
        )
        axes.axvline(result.theoretical.mean, label="Media teórica", **THEORETICAL_MEAN_STYLE)
        axes.set_title(dist.name_es)
        axes.set_xlabel("Valor")
        axes.legend()
        visible_min, visible_max = axes.get_xlim()
        if sample_min < visible_min or sample_max > visible_max:
            figure.supxlabel("Vista recortada. El histograma incluye todas las muestras.", size=9)

    return figure


def fig_to_png_bytes(fig: Figure) -> bytes:
    """Codifica una figura existente en PNG con el estilo de exportación."""
    with plot_style(), BytesIO() as buffer:
        fig.savefig(buffer, format="png")
        return buffer.getvalue()


def _visible_range(result: SimulationResult, support: tuple[float, float]) -> tuple[float, float]:
    """Usa el soporte acotado o una vista por cuantiles que incluya las medias."""
    support_min, support_max = support
    if isfinite(support_min) and isfinite(support_max):
        return support

    q_lower, q_upper = np.quantile(result.samples, [0.001, 0.999])
    lower = min(float(q_lower), result.theoretical.mean, result.experimental.mean)
    upper = max(float(q_upper), result.theoretical.mean, result.experimental.mean)
    if lower == upper:
        lower = min(lower, float(np.min(result.samples)))
        upper = max(upper, float(np.max(result.samples)))
    padding = (
        0.02 * (upper - lower)
        if lower < upper
        else max(result.theoretical.std, abs(lower) * 1e-12, 1e-9)
    )
    return max(support_min, lower - padding), min(support_max, upper + padding)


def _plot_continuous(
    axes: Axes,
    result: SimulationResult,
    dist: Distribution,
    lower: float,
    upper: float,
    sample_min: float,
    sample_max: float,
) -> None:
    """Dibuja el histograma normalizado completo y evalúa la PDF en el interior."""
    bins = min(100, max(20, ceil(sqrt(result.n))))
    min_span = np.finfo(float).eps * max(1.0, abs(sample_min), abs(sample_max)) * bins
    if sample_max - sample_min < min_span:
        padding = max(min_span, 0.05 * result.theoretical.std)
        sample_min -= padding
        sample_max += padding
    axes.hist(
        result.samples,
        bins=bins,
        range=(sample_min, sample_max),
        density=True,
        color=HISTOGRAM_COLOR,
        label="Muestra",
    )
    points = np.linspace(lower, upper, 502)[1:-1]
    axes.plot(
        points,
        dist.pdf(points, result.params),
        color=THEORETICAL_CURVE_COLOR,
        label="Densidad teórica",
    )
    axes.set(xlim=(lower, upper), ylabel="Densidad")


def _plot_discrete(
    axes: Axes, result: SimulationResult, dist: Distribution, lower: float, upper: float
) -> None:
    """Dibuja barras enteras de ancho uno y la PMF evaluada en puntos enteros."""
    observed = result.samples.astype(np.int64, copy=False)
    first = int(observed.min())
    counts = np.bincount(observed - first)
    positions = np.arange(first, first + counts.size)
    axes.bar(
        positions, counts / result.n, width=1, color=HISTOGRAM_COLOR, label="Frecuencia relativa"
    )

    start, end = floor(lower), ceil(upper)
    points = np.arange(start, end + 1)
    axes.plot(
        points,
        dist.pdf(points, result.params),
        color=THEORETICAL_CURVE_COLOR,
        linestyle="none",
        marker="o",
        markersize=4,
        label="Masa teórica",
    )
    axes.xaxis.set_major_locator(MaxNLocator(integer=True))
    axes.set(xlim=(start - 0.5, end + 0.5), ylabel="Probabilidad")
