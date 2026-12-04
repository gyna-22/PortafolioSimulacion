"""Simulación individual y exportación de su última corrida."""

from collections.abc import Callable
from functools import partial

from PySide6.QtWidgets import QVBoxLayout, QWidget

from simulador.core.contracts import Distribution, Parameters, SamplingMethod, SimulationResult
from simulador.core.registry import get
from simulador.plots.distribution_plot import plot_distribution
from simulador.services.export import results_to_csv
from simulador.services.interpretation import interpret
from simulador.services.simulation import METHOD_LABELS, run_simulation
from simulador.ui.components import (
    PlotCanvas,
    PlotData,
    RunAction,
    RunInputs,
    export_row,
    label,
    markdown_text,
    metric_cards,
    page_layout,
    panel,
    parameter_summary,
    replace_panel,
    split_page,
)
from simulador.ui.tasks import JobRunner


def _simulate(
    dist: Distribution, params: Parameters, n: int, seed: int, method: SamplingMethod
) -> tuple[SimulationResult, PlotData, bytes]:
    result = run_simulation(dist, params, n, seed, method=method)
    return result, PlotData.create(plot_distribution(result, dist)), results_to_csv([result])


class IndividualPage(QWidget):
    """Configura una distribución y conserva el último resultado válido."""

    def __init__(self, runner: JobRunner) -> None:
        super().__init__()
        layout = page_layout(
            self, "Simulación individual", "Compara una muestra con el modelo teórico."
        )
        self.inputs = RunInputs(distribution=True)
        form, form_layout = panel()
        form_layout.addWidget(label("Configuración", "section"))
        form_layout.addWidget(self.inputs)
        self.action = RunAction("Simular", runner, self._prepare, self._display)
        form_layout.addWidget(self.action)
        controls = QWidget()
        controls_layout = QVBoxLayout(controls)
        controls_layout.setContentsMargins(0, 0, 0, 0)
        controls_layout.addWidget(form)
        controls_layout.addStretch()
        output = QWidget()
        self.output_layout = QVBoxLayout(output)
        self.output_layout.setContentsMargins(0, 0, 0, 0)
        self.output_layout.addWidget(label("Configura la distribución y pulsa Simular.", "muted"))
        split_page(layout, controls, output)
        self.result: SimulationResult | None = None

    def _prepare(self) -> Callable[[], tuple[SimulationResult, PlotData, bytes]]:
        return partial(
            _simulate,
            self.inputs.picker.distribution(),
            self.inputs.parameters(),
            self.inputs.size.value(),
            self.inputs.seed_value(),
            self.inputs.sampling_method(),
        )

    def _display(self, data: tuple[SimulationResult, PlotData, bytes]) -> None:
        self.result, plot, csv = data
        result = self.result
        dist = get(result.dist_id)
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(label("Última corrida", "section"))
        layout.addWidget(
            label(
                f"{dist.name_es} · {METHOD_LABELS[result.method]} · "
                f"{result.n:,} muestras · semilla {result.seed}",
                "muted",
            )
        )
        layout.addWidget(label(parameter_summary(dist, result.params), "muted"))
        metrics = metric_cards(
            (
                (
                    "Media",
                    f"{result.experimental.mean:.6g}",
                    f"Teórica {result.theoretical.mean:.6g}",
                ),
                (
                    "Varianza",
                    f"{result.experimental.variance:.6g}",
                    f"Teórica {result.theoretical.variance:.6g}",
                ),
                (
                    "Desviación estándar",
                    f"{result.experimental.std:.6g}",
                    f"Teórica {result.theoretical.std:.6g}",
                ),
            )
        )
        layout.addWidget(metrics)
        layout.addWidget(PlotCanvas(plot.figure))
        if result.ar is not None:
            layout.addWidget(
                label(
                    f"Tasa experimental {result.ar.rate_experimental:.2%} · "
                    f"Tasa teórica (1/M) {result.ar.rate_theoretical:.2%}",
                    "muted",
                )
            )
        layout.addWidget(markdown_text(interpret(result, dist)))
        layout.addWidget(
            export_row(
                (
                    ("Guardar PNG", f"{dist.id}.png", "Imagen PNG (*.png)", plot.png),
                    ("Guardar CSV", f"{dist.id}.csv", "Archivo CSV (*.csv)", csv),
                )
            )
        )
        replace_panel(self.output_layout, content)
