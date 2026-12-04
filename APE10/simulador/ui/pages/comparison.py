"""Comparación y exportación de las nueve distribuciones."""

from collections.abc import Callable
from functools import partial

import pandas as pd
from PySide6.QtWidgets import QGridLayout, QTabWidget, QVBoxLayout, QWidget

from simulador.core.contracts import SamplingMethod, SimulationResult
from simulador.core.registry import get_all
from simulador.plots.grid import plot_grid
from simulador.services.comparison import extended_table, guide_table, run_all
from simulador.services.export import results_to_csv
from simulador.services.simulation import METHOD_LABELS
from simulador.ui.components import (
    PlotCanvas,
    PlotData,
    RunAction,
    RunInputs,
    export_row,
    label,
    page_layout,
    panel,
    replace_panel,
    scroll_area,
    table_view,
)
from simulador.ui.tasks import JobRunner

ComparisonData = tuple[
    list[SimulationResult], tuple[PlotData, ...], pd.DataFrame, pd.DataFrame, bytes
]


def _compare(n: int, seed: int, method: SamplingMethod) -> ComparisonData:
    results = run_all(n, seed, method=method)
    figures = plot_grid(results, get_all(require_complete=True))
    return (
        results,
        tuple(map(PlotData.create, figures)),
        guide_table(results),
        extended_table(results),
        results_to_csv(results),
    )


class ComparisonPage(QWidget):
    """Presenta las dos tablas y los nueve gráficos de una misma corrida."""

    def __init__(self, runner: JobRunner) -> None:
        super().__init__()
        layout = page_layout(
            self,
            "Comparación general",
            "Compara las nueve distribuciones con sus parámetros iniciales.",
        )
        form, form_layout = panel()
        self.inputs = RunInputs()
        self.inputs.form.setRowWrapPolicy(self.inputs.form.RowWrapPolicy.DontWrapRows)
        self.action = RunAction("Ejecutar las nueve", runner, self._prepare, self._display)
        controls = QGridLayout()
        controls.addWidget(self.inputs, 0, 0)
        controls.addWidget(self.action, 0, 1)
        controls.setColumnStretch(0, 3)
        controls.setColumnStretch(1, 2)
        form_layout.addLayout(controls)
        layout.addWidget(form)
        self.output_layout = QVBoxLayout()
        self.output_layout.addWidget(
            label("Ejecuta la comparación para ver tablas y gráficos.", "muted")
        )
        layout.addLayout(self.output_layout, 1)
        self.results: list[SimulationResult] = []

    def _prepare(self) -> Callable[[], ComparisonData]:
        return partial(
            _compare,
            self.inputs.size.value(),
            self.inputs.seed_value(),
            self.inputs.sampling_method(),
        )

    def _display(self, data: ComparisonData) -> None:
        self.results, plots, guide, extended, csv = data
        run = self.results[0]
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(label("Última comparación", "section"))
        layout.addWidget(
            label(
                f"{METHOD_LABELS[run.method]} · {run.n:,} muestras por distribución "
                f"· semilla {run.seed}",
                "muted",
            )
        )
        tabs = QTabWidget()
        tabs.addTab(table_view(guide, "Tabla de la guía"), "Tabla de la guía")
        tabs.addTab(table_view(extended, "Tabla ampliada"), "Tabla ampliada")
        charts = QWidget()
        grid = QGridLayout(charts)
        grid.setContentsMargins(8, 8, 8, 8)
        grid.setSpacing(12)
        for index, (result, plot) in enumerate(zip(self.results, plots, strict=True)):
            card, card_layout = panel()
            card_layout.addWidget(PlotCanvas(plot.figure, height=262))
            card_layout.addWidget(
                export_row(
                    [("Guardar PNG", f"{result.dist_id}.png", "Imagen PNG (*.png)", plot.png)]
                )
            )
            grid.addWidget(card, index // 2, index % 2)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)
        tabs.addTab(scroll_area(charts), "Gráficos")
        layout.addWidget(tabs, 1)
        layout.addWidget(
            export_row([("Guardar comparación CSV", "comparacion.csv", "Archivo CSV (*.csv)", csv)])
        )
        replace_panel(self.output_layout, content)
