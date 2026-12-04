"""Verifica la trazabilidad de las muestras y las evidencias de la guía."""

from io import BytesIO

import numpy as np
import pandas as pd
import pytest
from matplotlib.image import imread

from simulador.core.contracts import CANONICAL_IDS
from simulador.core.registry import get_all
from simulador.plots.grid import plot_grid
from simulador.services.comparison import guide_table, run_all
from simulador.services.export import figure_to_png_bytes, results_to_csv
from simulador.services.simulation import run_simulation


@pytest.fixture(scope="module")
def official_results():
    return run_all(10_000, 42, method="acceptance_rejection")


@pytest.mark.parametrize("method", ["direct", "acceptance_rejection"])
def test_nine_distributions_reproduce_the_individual_results_in_reverse_order(
    method, official_results
):
    registry = get_all(require_complete=True)
    results = official_results if method == "acceptance_rejection" else run_all(10_000, 42)
    assert tuple(result.dist_id for result in results) == CANONICAL_IDS
    for result in reversed(results):
        dist = registry[result.dist_id]
        independent = run_simulation(dist, dist.defaults(), 10_000, 42, method=method)
        np.testing.assert_array_equal(result.samples, independent.samples)
        assert result.params == dist.defaults()
        assert result.seed == 42 and result.samples.shape == (10_000,)
        lower, upper = dist.support(result.params)
        assert np.all((lower <= result.samples) & (result.samples <= upper))
        assert result.experimental.mean == pytest.approx(result.samples.mean())
        assert result.experimental.variance == pytest.approx(result.samples.var(ddof=1))
        assert result.experimental.std == pytest.approx(result.samples.std(ddof=1))
        if result.ar is not None:
            assert result.samples is result.ar.samples
            assert result.ar.n_proposed == independent.ar.n_proposed
        else:
            assert method == "direct"


def test_official_tables_rates_and_figures_share_the_accepted_samples(official_results):
    registry = get_all(require_complete=True)
    guide = guide_table(official_results)
    exported = pd.read_csv(BytesIO(results_to_csv(official_results)))
    pd.testing.assert_frame_equal(guide, exported[list(guide.columns)], check_dtype=False)
    assert guide.shape == (9, 5)

    for index, (result, figure) in enumerate(
        zip(official_results, plot_grid(official_results, registry), strict=True)
    ):
        ar = result.ar
        data = exported.iloc[index]
        assert ar.n_accepted == data["Aceptadas"] == 10_000
        assert ar.n_proposed == data["Propuestas"] == data["Aceptadas"] + data["Rechazadas"]
        assert data["Tasa experimental (%)"] == pytest.approx(100 * ar.rate_experimental)
        assert data["Tasa teórica (1/M) (%)"] == pytest.approx(100 / ar.M)
        assert data["Referencia académica (%)"] == 50
        variance = ar.rate_theoretical * (1 - ar.rate_theoretical) / ar.n_proposed
        assert abs(ar.rate_experimental - ar.rate_theoretical) <= 4 * np.sqrt(variance)

        axes = figure.axes[0]
        dist = registry[result.dist_id]
        lines = {line.get_label(): line for line in axes.lines}
        assert axes.title.get_text() == dist.name_es
        assert axes.get_xlabel() and axes.get_ylabel() and axes.get_legend()
        assert any(grid.get_visible() for grid in axes.get_ygridlines())
        np.testing.assert_allclose(lines["Media teórica"].get_xdata(), result.theoretical.mean)
        np.testing.assert_allclose(
            lines["Media experimental"].get_xdata(), result.experimental.mean
        )
        if dist.kind == "discrete":
            assert "Masa teórica" in lines
            assert all(patch.get_width() == 1 for patch in axes.patches)
            centers = [int(round(patch.get_x() + 0.5)) for patch in axes.patches]
            expected = [np.count_nonzero(ar.samples == center) / result.n for center in centers]
        else:
            assert "Densidad teórica" in lines
            expected, edges = np.histogram(ar.samples, bins=len(axes.patches), density=True)
            np.testing.assert_allclose([patch.get_x() for patch in axes.patches], edges[:-1])
        np.testing.assert_allclose([patch.get_height() for patch in axes.patches], expected)
        assert imread(BytesIO(figure_to_png_bytes(figure)), format="png").shape[:2] == (720, 1200)
