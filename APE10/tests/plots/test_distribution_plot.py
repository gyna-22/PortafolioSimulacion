"""Pruebas estructurales de los gráficos de la Fase 1."""

from dataclasses import replace
from struct import unpack

import numpy as np
import pytest
from matplotlib._pylab_helpers import Gcf
from matplotlib.backends.backend_agg import FigureCanvasAgg

from simulador.core.contracts import SimulationResult
from simulador.distributions.beta import DISTRIBUTION as beta
from simulador.distributions.poisson import DISTRIBUTION as poisson
from simulador.plots.distribution_plot import fig_to_png_bytes, plot_distribution
from simulador.stats.engine import summarize


def test_continuous_plot_preserves_distribution_and_sample_statistics(
    synthetic_result, fake_distribution
):
    figure = plot_distribution(synthetic_result, fake_distribution)
    axes = figure.axes[0]

    assert isinstance(figure.canvas, FigureCanvasAgg)
    assert figure.canvas.manager is None
    assert axes.get_title() == fake_distribution.name_es
    assert axes.get_xlabel() == "Valor"
    assert axes.get_ylabel() == "Densidad"
    assert axes.get_legend() is not None
    assert any(grid.get_visible() for grid in axes.get_ygridlines())
    assert len(axes.patches) == 20
    assert sum(bar.get_height() * bar.get_width() for bar in axes.patches) == pytest.approx(1)
    lines = {line.get_label(): line for line in axes.lines}
    np.testing.assert_array_equal(lines["Media teórica"].get_xdata(), [50.0, 50.0])
    np.testing.assert_array_equal(lines["Media experimental"].get_xdata(), [51.0, 51.0])
    assert lines["Media teórica"].get_linestyle() == "--"
    assert lines["Media experimental"].get_linestyle() == "-"
    assert len(lines["Densidad teórica"].get_xdata()) > 100


def test_png_roundtrip_preserves_figure_and_dimensions(synthetic_result, fake_distribution):
    before = set(Gcf.figs)
    figure = plot_distribution(synthetic_result, fake_distribution)
    png = fig_to_png_bytes(figure)

    assert png.startswith(b"\x89PNG\r\n\x1a\n")
    assert unpack(">II", png[16:24]) == (1_200, 720)
    assert set(Gcf.figs) == before
    assert len(figure.axes) == 1


def test_discrete_plot_uses_unit_bins_and_a_pmf():
    result = _result(poisson, {"lam": 2.0}, np.array([1, 2, 2, 4]))
    axes = plot_distribution(result, poisson).axes[0]

    assert axes.get_ylabel() == "Probabilidad"
    assert [round(bar.get_x() + 0.5) for bar in axes.patches] == [1, 2, 3, 4]
    assert all(bar.get_width() == 1 for bar in axes.patches)
    assert [bar.get_height() for bar in axes.patches] == [0.25, 0.5, 0.0, 0.25]
    pmf = next(line for line in axes.lines if line.get_label() == "Masa teórica")
    assert pmf.get_linestyle() == "None"
    np.testing.assert_allclose(pmf.get_ydata(), poisson.pdf(pmf.get_xdata(), result.params))


def test_bounded_plot_avoids_singular_endpoints():
    params = {"alpha": 0.5, "beta": 0.5}
    axes = plot_distribution(_result(beta, params, np.array([0.0, 0.5, 1.0])), beta).axes[0]
    density = next(line for line in axes.lines if line.get_label() == "Densidad teórica")

    assert axes.get_xlim() == (0.0, 1.0)
    assert all(0 < density.get_xdata()) and all(density.get_xdata() < 1)
    assert np.all(np.isfinite(density.get_ydata()))


def test_visible_quantiles_do_not_remove_observations_from_histogram(fake_distribution):
    samples = np.r_[np.full(10_000, 50.0), 10_000.0]
    result = _result(fake_distribution, fake_distribution.defaults(), samples)
    figure = plot_distribution(result, fake_distribution)
    axes = figure.axes[0]

    assert axes.get_xlim()[1] < samples.max()
    assert axes.get_xlim()[1] > result.experimental.mean
    assert len(axes.patches) == 100
    assert sum(bar.get_height() * bar.get_width() for bar in axes.patches) == pytest.approx(1)
    assert any("recortada" in text.get_text() for text in figure.texts)


def test_constant_sample_has_nonzero_viewport_and_normalized_histogram(fake_distribution):
    params = fake_distribution.defaults()
    result = _result(fake_distribution, params, np.full(100, params["mu"]))
    axes = plot_distribution(result, fake_distribution).axes[0]

    lower, upper = axes.get_xlim()
    assert lower < params["mu"] < upper
    assert sum(bar.get_height() * bar.get_width() for bar in axes.patches) == pytest.approx(1)


def test_plot_rejects_a_result_for_a_different_distribution(synthetic_result, fake_distribution):
    with pytest.raises(ValueError, match="distribución"):
        plot_distribution(replace(synthetic_result, dist_id="poisson"), fake_distribution)


def _result(dist, params, samples):
    return SimulationResult(
        dist.id,
        params,
        samples.size,
        42,
        "direct",
        samples,
        dist.theoretical_stats(params),
        summarize(samples),
        None,
    )
