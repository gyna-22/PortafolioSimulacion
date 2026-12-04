"""Pruebas de la cuadrícula de figuras independientes."""

from dataclasses import replace

import pytest
from fakes import FakeDistribution

from simulador.core.contracts import CANONICAL_IDS
from simulador.plots.grid import plot_grid


def test_grid_returns_nine_separate_figures_in_result_order(synthetic_result):
    ids = tuple(reversed(CANONICAL_IDS))
    distributions = {dist_id: FakeDistribution(dist_id) for dist_id in CANONICAL_IDS}
    for dist_id, distribution in distributions.items():
        distribution.name_es = dist_id.upper()
    results = [replace(synthetic_result, dist_id=dist_id) for dist_id in ids]

    figures = plot_grid(results, distributions)

    assert len({id(figure) for figure in figures}) == 9
    assert [figure.axes[0].get_title() for figure in figures] == [
        dist_id.upper() for dist_id in ids
    ]
    assert all(figure.canvas.manager is None for figure in figures)


def test_grid_handles_empty_or_missing_distributions(synthetic_result):
    assert plot_grid([], {}) == []
    with pytest.raises(KeyError, match="normal"):
        plot_grid([synthetic_result], {})
