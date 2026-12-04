"""Análisis reproducible de los errores al aumentar el tamaño muestral."""

from collections.abc import Callable
from functools import partial

import pandas as pd
from matplotlib.figure import Figure
from PySide6.QtWidgets import QLineEdit, QVBoxLayout, QWidget

from simulador.core.contracts import Distribution, Parameters, ParamValidationError, SamplingMethod
from simulador.core.registry import get
from simulador.plots.convergence_plot import plot_convergence
from simulador.services.convergence import (
    DEFAULT_REPS,
    DEFAULT_SIZES,
    MAX_REPS,
    interpret_convergence,
    run_convergence,
)
from simulador.ui.components import (
    PlotCanvas,
    RunAction,
    RunInputs,
    label,
    markdown_text,
    page_layout,
    panel,
    parameter_summary,
    replace_panel,
    spin_box,
    split_page,
    table_view,
)
from simulador.ui.tasks import JobRunner


def _parse_sizes(text: str) -> list[int]:
    try:
        return [int(size) for size in text.split(",")]
    except ValueError as error:
        raise ParamValidationError(
            "Escribe los tamaños como enteros separados por comas."
        ) from error


def _analyse(
    dist: Distribution,
    params: Parameters,
    sizes: list[int],
    reps: int,
    seed: int,
    method: SamplingMethod,
) -> tuple[pd.DataFrame, Figure]:
    table = run_convergence(dist, params, sizes, reps, seed, method=method)
    return table, plot_convergence(table)


class ConvergencePage(QWidget):
    """Permite comparar errores teóricos y experimentales en varios tamaños."""

    def __init__(self, runner: JobRunner) -> None:
        super().__init__()
        layout = page_layout(
            self,
            "Análisis de convergencia",
            "Observa cómo cambia el error experimental con el tamaño.",
        )
        form, form_layout = panel()
        form_layout.addWidget(label("Configuración", "section"))
        self.inputs = RunInputs(distribution=True, sample_size=False)
        self.sizes = QLineEdit(", ".join(map(str, DEFAULT_SIZES)))
        self.inputs.form.addRow("Tamaños separados por comas", self.sizes)
        self.reps = spin_box(1, MAX_REPS, DEFAULT_REPS)
        self.inputs.form.addRow("Repeticiones por tamaño", self.reps)
        form_layout.addWidget(self.inputs)
        self.action = RunAction("Analizar convergencia", runner, self._prepare, self._display)
        form_layout.addWidget(self.action)
        controls = QWidget()
        controls_layout = QVBoxLayout(controls)
        controls_layout.setContentsMargins(0, 0, 0, 0)
        controls_layout.addWidget(form)
        controls_layout.addStretch()
        output = QWidget()
        self.output_layout = QVBoxLayout(output)
        self.output_layout.setContentsMargins(0, 0, 0, 0)
        self.output_layout.addWidget(
            label("Ejecuta un análisis para comparar sus errores.", "muted")
        )
        split_page(layout, controls, output)
        self.table: pd.DataFrame | None = None

    def _prepare(self) -> Callable[[], tuple[pd.DataFrame, Figure]]:
        return partial(
            _analyse,
            self.inputs.picker.distribution(),
            self.inputs.parameters(),
            _parse_sizes(self.sizes.text()),
            self.reps.value(),
            self.inputs.seed_value(),
            self.inputs.sampling_method(),
        )

    def _display(self, data: tuple[pd.DataFrame, Figure]) -> None:
        self.table, plot = data
        table = self.table
        settings = table.attrs
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(label("Último análisis", "section"))
        layout.addWidget(
            label(
                f"{settings['distribution']} · {table['Método'].iat[0]} · "
                f"{settings['reps']} repeticiones por tamaño · semilla {settings['seed']}",
                "muted",
            )
        )
        layout.addWidget(
            label(parameter_summary(get(settings["dist_id"]), settings["params"]), "muted")
        )
        layout.addWidget(PlotCanvas(plot, height=320))
        layout.addWidget(markdown_text(interpret_convergence(table)))
        view = table_view(table, "Errores por tamaño de muestra")
        view.setMinimumHeight(210)
        layout.addWidget(view)
        replace_panel(self.output_layout, content)
