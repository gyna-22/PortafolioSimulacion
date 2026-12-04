"""Gráfico de convergencia estadística."""

import numpy as np
import pandas as pd
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.ticker import PercentFormatter

from simulador.plots.style import EXPERIMENTAL_MEAN_STYLE, THEORETICAL_MEAN_STYLE, styled_figure


def plot_convergence(df: pd.DataFrame) -> Figure:
    """Presenta curvas log-log con ejes separados para ambos tipos de error."""
    sizes = df["Tamaño de muestra"].to_numpy()
    with styled_figure(figsize=(10, 4.5)) as figure:
        mean_axis, variance_axis = figure.subplots(1, 2)
        _trace(
            mean_axis,
            sizes,
            df["Error absoluto de la media"],
            "Error observado",
            **EXPERIMENTAL_MEAN_STYLE,
        )
        _trace(
            mean_axis,
            sizes,
            df["Referencia de la media"],
            "Referencia 1/√n",
            **THEORETICAL_MEAN_STYLE,
        )
        _trace(
            variance_axis,
            sizes,
            df["Error relativo de la varianza"],
            "Error observado",
            **EXPERIMENTAL_MEAN_STYLE,
        )
        mean_axis.set(title="Media", ylabel="Error absoluto")
        variance_axis.set(title="Varianza", ylabel="Error relativo")
        for axis in (mean_axis, variance_axis):
            axis.set(xscale="log", yscale="log", xlabel="Tamaño de muestra")
            axis.set_xlim(sizes[0] * 0.9, sizes[-1] * 1.1)
            if axis.lines:
                axis.legend()
            else:
                axis.text(0.5, 0.5, "Sin errores positivos", transform=axis.transAxes, ha="center")
        variance_axis.yaxis.set_major_formatter(PercentFormatter(xmax=1))
    return figure


def _trace(axis: Axes, sizes: np.ndarray, series: pd.Series, label: str, **style) -> None:
    """Omite los errores nulos o ausentes en la escala logarítmica."""
    values = series.to_numpy(dtype=float, na_value=np.nan)
    positive = np.isfinite(values) & (values > 0)
    if np.any(positive):
        axis.plot(sizes, np.where(positive, values, np.nan), marker="o", label=label, **style)
