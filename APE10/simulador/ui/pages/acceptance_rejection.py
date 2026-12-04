"""Demostración de aceptación-rechazo y comparación de tasas."""

from collections.abc import Callable
from functools import partial

import pandas as pd
from PySide6.QtWidgets import QTabWidget, QVBoxLayout, QWidget

from simulador.core.contracts import Distribution, Parameters, SimulationResult
from simulador.core.registry import get
from simulador.plots.distribution_plot import plot_distribution
from simulador.services.comparison import (
    ACCEPTANCE_COLUMNS,
    acceptance_metrics,
    extended_table,
    run_all,
)
from simulador.services.export import results_to_csv
from simulador.services.simulation import run_simulation
from simulador.ui.components import (
    PlotCanvas,
    PlotData,
    RunAction,
    RunInputs,
    export_row,
    label,
    metric_cards,
    page_layout,
    panel,
    parameter_summary,
    replace_panel,
    split_page,
    table_view,
)
from simulador.ui.tasks import JobRunner

IndividualData = tuple[SimulationResult, PlotData, bytes]
SummaryData = tuple[list[SimulationResult], pd.DataFrame]


def _sample(dist: Distribution, params: Parameters, n: int, seed: int) -> IndividualData:
    result = run_simulation(dist, params, n, seed, method="acceptance_rejection")
    return result, PlotData.create(plot_distribution(result, dist)), results_to_csv([result])


def _summarize(n: int, seed: int) -> SummaryData:
    results = run_all(n, seed, method="acceptance_rejection")
    return results, extended_table(results)[["Distribución", *ACCEPTANCE_COLUMNS]]


class AcceptancePage(QWidget):
    """Explica el algoritmo, sus conteos, tasas y referencia académica."""

    def __init__(self, runner: JobRunner) -> None:
        super().__init__()
        layout = page_layout(
            self,
            "Aceptación-rechazo",
            "Se acepta una propuesta de g con probabilidad f(x)/(M·g(x)). "
            "La tasa de la envolvente es 1/M y la referencia académica es el 50 %.",
        )
        self.tabs = QTabWidget()
        self.tabs.addTab(self._individual_tab(runner), "Por distribución")
        self.tabs.addTab(self._summary_tab(runner), "Resumen de las nueve")
        layout.addWidget(self.tabs, 1)
        self.result: SimulationResult | None = None
        self.summary_results: list[SimulationResult] = []

    def _individual_tab(self, runner: JobRunner) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        self.inputs = RunInputs(distribution=True, method=False)
        form, form_layout = panel()
        form_layout.addWidget(label("Configuración", "section"))
        form_layout.addWidget(self.inputs)
        self.action = RunAction(
            "Muestrear por aceptación-rechazo", runner, self._prepare, self._display
        )
        form_layout.addWidget(self.action)
        controls = QWidget()
        controls_layout = QVBoxLayout(controls)
        controls_layout.setContentsMargins(0, 0, 0, 0)
        controls_layout.addWidget(form)
        controls_layout.addStretch()
        output = QWidget()
        self.output_layout = QVBoxLayout(output)
        self.output_layout.setContentsMargins(0, 0, 0, 0)
        self.output_layout.addWidget(label("Elige una distribución y genera la muestra.", "muted"))
        split_page(layout, controls, output)
        return tab

    def _summary_tab(self, runner: JobRunner) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        form, form_layout = panel()
        self.summary_inputs = RunInputs(method=False)
        self.summary_inputs.form.setRowWrapPolicy(
            self.summary_inputs.form.RowWrapPolicy.DontWrapRows
        )
        self.summary_action = RunAction(
            "Comparar tasas de las nueve", runner, self._prepare_summary, self._display_summary
        )
        form_layout.addWidget(self.summary_inputs)
        form_layout.addWidget(self.summary_action)
        layout.addWidget(form)
        self.summary_layout = QVBoxLayout()
        self.summary_layout.addWidget(
            label("Ejecuta la comparación con los parámetros predeterminados.", "muted")
        )
        layout.addLayout(self.summary_layout, 1)
        return tab

    def _prepare(self) -> Callable[[], IndividualData]:
        return partial(
            _sample,
            self.inputs.picker.distribution(),
            self.inputs.parameters(),
            self.inputs.size.value(),
            self.inputs.seed_value(),
        )

    def _prepare_summary(self) -> Callable[[], SummaryData]:
        return partial(
            _summarize, self.summary_inputs.size.value(), self.summary_inputs.seed_value()
        )

    def _display(self, data: IndividualData) -> None:
        self.result, plot, csv = data
        result = self.result
        dist = get(result.dist_id)
        metrics = acceptance_metrics(result)
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(label("Última corrida", "section"))
        layout.addWidget(label(f"{dist.name_es} · semilla {result.seed}", "muted"))
        layout.addWidget(label(parameter_summary(dist, result.params), "muted"))
        counts = metric_cards(
            (name, f"{metrics[name]:,}", "") for name in ("Propuestas", "Aceptadas", "Rechazadas")
        )
        rates = metric_cards(
            (
                ("Tasa experimental", f"{metrics['Tasa experimental (%)']:.2f} %", ""),
                ("Tasa teórica (1/M)", f"{metrics['Tasa teórica (1/M) (%)']:.2f} %", ""),
                ("Referencia académica", f"{metrics['Referencia académica (%)']:.2f} %", ""),
            )
        )
        layout.addWidget(counts)
        layout.addWidget(rates)
        layout.addWidget(
            label(f"Envolvente {metrics['Envolvente']} · M = {metrics['M']:.6g}", "muted")
        )
        layout.addWidget(
            label(
                f"Diferencia de {metrics['Diferencia frente a 1/M (pp)']:+.2f} pp frente a 1/M "
                f"y de {metrics['Diferencia frente al 50 % (pp)']:+.2f} pp frente al 50 %. "
                "La tasa observada fluctúa con la muestra."
            )
        )
        layout.addWidget(label("Muestras aceptadas", "section"))
        layout.addWidget(PlotCanvas(plot.figure))
        layout.addWidget(
            export_row(
                (
                    ("Guardar PNG", f"{dist.id}-ar.png", "Imagen PNG (*.png)", plot.png),
                    ("Guardar CSV", f"{dist.id}-ar.csv", "Archivo CSV (*.csv)", csv),
                )
            )
        )
        replace_panel(self.output_layout, content)

    def _display_summary(self, data: SummaryData) -> None:
        self.summary_results, table = data
        first = self.summary_results[0]
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(
            label(f"{first.n:,} muestras por distribución · semilla {first.seed}", "muted")
        )
        layout.addWidget(table_view(table, "Tasas de las nueve distribuciones"), 1)
        replace_panel(self.summary_layout, content)
