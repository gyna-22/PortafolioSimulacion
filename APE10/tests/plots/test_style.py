"""Verifica la paleta, la configuración temporal y el renderizado de figuras."""

import subprocess
import sys
from io import BytesIO
from struct import unpack

import matplotlib as mpl
import pytest
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.colors import to_hex

from simulador.plots.style import (
    EXPERIMENTAL_MEAN_STYLE,
    HISTOGRAM_COLOR,
    THEORETICAL_CURVE_COLOR,
    THEORETICAL_MEAN_STYLE,
    plot_style,
    styled_figure,
)


def test_styled_figure_applies_palette_legible_text_and_distinct_lines():
    with styled_figure() as figure:
        axes = figure.subplots()
        axes.set(title="Verificación de estilo", xlabel="Valor", ylabel="Frecuencia")
        (reference,) = axes.plot([0, 1], [0, 1], label="Teoría")
        theoretical = axes.axvline(0.25, **THEORETICAL_MEAN_STYLE)
        experimental = axes.axvline(0.75, **EXPERIMENTAL_MEAN_STYLE)
        legend = axes.legend()

    assert HISTOGRAM_COLOR == "#8FB8D6"
    assert THEORETICAL_CURVE_COLOR == "#1F5F8B"
    assert reference.get_color() == THEORETICAL_CURVE_COLOR
    assert theoretical.get_color() == "#C0392B"
    assert experimental.get_color() == "#2E8B57"
    assert theoretical.get_linestyle() == "--"
    assert experimental.get_linestyle() == "-"
    assert axes.title.get_fontsize() > axes.xaxis.label.get_fontsize() >= 10
    assert legend.get_texts()[0].get_fontsize() >= 9
    assert any(line.get_visible() for line in axes.get_ygridlines())
    assert not axes.spines["top"].get_visible()
    assert to_hex(figure.get_facecolor()) == "#ffffff"


def test_figure_exports_a_legible_png_with_agg():
    with styled_figure(figsize=(6, 4)) as figure:
        axes = figure.subplots()
        axes.set_title("Resolución de prueba")
        axes.plot([0, 1], [1, 0])

    assert isinstance(figure.canvas, FigureCanvasAgg)
    buffer = BytesIO()
    with plot_style():
        figure.savefig(buffer, format="png")

    data = buffer.getvalue()
    assert data.startswith(b"\x89PNG\r\n\x1a\n")
    assert unpack(">II", data[16:24]) == (900, 600)


def test_plot_style_restores_rcparams_after_nested_contexts_and_an_exception():
    with mpl.rc_context({"axes.grid": False, "font.size": 19}):
        mpl.get_backend()
        previous = dict(mpl.rcParams)

        with pytest.raises(RuntimeError, match="fallo de dibujo"), plot_style():
            assert mpl.rcParams["axes.grid"]
            with styled_figure() as figure:
                figure.subplots()
            assert mpl.rcParams["axes.grid"]
            raise RuntimeError("fallo de dibujo")

        assert dict(mpl.rcParams) == previous


def test_agg_figure_does_not_switch_the_process_backend(monkeypatch):
    monkeypatch.setenv("MPLBACKEND", "svg")
    program = """
import matplotlib as mpl
assert mpl.get_backend().lower() == "svg"
from simulador.plots.style import styled_figure
from matplotlib.backends.backend_agg import FigureCanvasAgg

with styled_figure() as figure:
    assert isinstance(figure.canvas, FigureCanvasAgg)
assert mpl.get_backend().lower() == "svg"
"""
    subprocess.run([sys.executable, "-c", program], check=True, capture_output=True, text=True)


def test_qt_canvas_renders_the_styled_figure(qt_app):
    from simulador.ui.components import PlotCanvas

    with styled_figure() as figure:
        figure.subplots().plot([0, 1], [0, 1])
    canvas = PlotCanvas(figure)
    canvas.draw()

    assert canvas.figure is figure
    assert canvas.buffer_rgba().shape[2] == 4
