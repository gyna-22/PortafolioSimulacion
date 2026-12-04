"""Formularios, tablas y gráficos compartidos por las páginas de Qt."""

from collections.abc import Callable, Iterable
from dataclasses import dataclass
from numbers import Real
from pathlib import Path
from typing import Any

import pandas as pd
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from PySide6.QtCore import QAbstractTableModel, QModelIndex, Qt
from PySide6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSpinBox,
    QTableView,
    QVBoxLayout,
    QWidget,
)

from simulador.core.contracts import Distribution, Parameters, ParamValidationError, SamplingMethod
from simulador.core.params import validate_seed
from simulador.core.registry import get_all
from simulador.core.seeds import DEFAULT_SEED
from simulador.plots.style import plot_style
from simulador.services.export import figure_to_png_bytes
from simulador.services.simulation import METHOD_LABELS
from simulador.ui.tasks import JobRunner


def label(text: str = "", role: str = "") -> QLabel:
    """Crea un texto seleccionable y ajustado al ancho disponible."""
    widget = QLabel(text)
    widget.setTextFormat(Qt.TextFormat.PlainText)
    widget.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
    widget.setWordWrap(True)
    if role:
        widget.setProperty("role", role)
    return widget


def page_layout(page: QWidget, title: str, description: str) -> QVBoxLayout:
    """Presenta el encabezado y el contenido de una página."""
    layout = QVBoxLayout(page)
    layout.setContentsMargins(28, 22, 28, 22)
    layout.setSpacing(14)
    layout.addWidget(label(title, "title"))
    layout.addWidget(label(description, "muted"))
    return layout


def panel() -> tuple[QFrame, QVBoxLayout]:
    """Crea un panel visual con el espaciado común."""
    frame = QFrame()
    frame.setProperty("panel", True)
    layout = QVBoxLayout(frame)
    layout.setContentsMargins(16, 14, 16, 14)
    layout.setSpacing(10)
    return frame, layout


def scroll_area(widget: QWidget) -> QScrollArea:
    """Permite recorrer el contenido largo con la rueda o el teclado."""
    scroll = QScrollArea()
    scroll.setFrameShape(QFrame.Shape.NoFrame)
    scroll.setWidgetResizable(True)
    scroll.setWidget(widget)
    widget.setAutoFillBackground(False)
    scroll.viewport().setAutoFillBackground(False)
    return scroll


def split_page(layout: QVBoxLayout, controls: QWidget, output: QWidget) -> None:
    """Sitúa el formulario y su resultado en columnas desplazables."""
    columns = QHBoxLayout()
    columns.setSpacing(16)
    left = scroll_area(controls)
    left.setMinimumWidth(266)
    left.setMaximumWidth(306)
    left.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    columns.addWidget(left)
    columns.addWidget(scroll_area(output), 1)
    layout.addLayout(columns, 1)


def spin_box(minimum: int, maximum: int, value: int, step: int = 1) -> QSpinBox:
    """Construye un control entero con los límites del formulario."""
    widget = QSpinBox()
    widget.setRange(minimum, maximum)
    widget.setSingleStep(step)
    widget.setValue(value)
    return widget


class DistributionPicker(QComboBox):
    """Lista las distribuciones registradas en orden canónico."""

    def __init__(self) -> None:
        super().__init__()
        self.distributions = get_all(require_complete=True)
        self.setAccessibleName("Distribución")
        for dist in self.distributions.values():
            self.addItem(dist.name_es, dist.id)

    def distribution(self) -> Distribution:
        """Devuelve el modelo seleccionado."""
        return self.distributions[self.currentData()]


class RunInputs(QWidget):
    """Presenta método, tamaño, semilla y parámetros según la página."""

    def __init__(
        self, *, distribution: bool = False, method: bool = True, sample_size: bool = True
    ) -> None:
        super().__init__()
        self.form = QFormLayout(self)
        self.form.setContentsMargins(0, 0, 0, 0)
        self.form.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapAllRows)
        self.form.setVerticalSpacing(6)
        self.form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        self.picker = DistributionPicker()
        self.parameter_fields: dict[str, QLineEdit] = {}
        self._drafts: dict[str, dict[str, str]] = {}
        self._last_id = ""
        self.parameter_form = QFormLayout()
        self.parameter_form.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapAllRows)
        self.parameter_form.setFieldGrowthPolicy(
            QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow
        )
        self.parameter_form.setVerticalSpacing(6)
        if distribution:
            self.form.addRow("Distribución", self.picker)
            self.form.addRow(self.parameter_form)
            self.picker.currentIndexChanged.connect(self._replace_parameters)
            self._replace_parameters()
        else:
            self.picker.setParent(self)
            self.picker.hide()
        self.method = QComboBox(self)
        self.method.setAccessibleName("Método de generación")
        for key, title in METHOD_LABELS.items():
            self.method.addItem(title, key)
        self.method.setVisible(method)
        if method:
            self.form.addRow("Método de generación", self.method)
        self.size = spin_box(100, 1_000_000, 10_000, 100)
        self.size.setParent(self)
        self.size.setAccessibleName("Cantidad de muestras")
        self.size.setVisible(sample_size)
        if sample_size:
            self.form.addRow("Cantidad de muestras", self.size)
        self.seed = QLineEdit(str(DEFAULT_SEED))
        self.seed.setAccessibleName("Semilla")
        self.form.addRow("Semilla", self.seed)

    def _replace_parameters(self) -> None:
        if self._last_id:
            self._drafts[self._last_id] = {
                key: field.text() for key, field in self.parameter_fields.items()
            }
        while self.parameter_form.rowCount():
            self.parameter_form.removeRow(0)
        self.parameter_fields.clear()
        dist = self.picker.distribution()
        drafts = self._drafts.get(dist.id, {})
        self._last_id = dist.id
        for spec in dist.param_specs:
            field = QLineEdit(drafts.get(spec.key, str(spec.default)))
            field.setToolTip(spec.help_es)
            field.setAccessibleName(spec.label_es)
            self.parameter_form.addRow(spec.label_es, field)
            self.parameter_fields[spec.key] = field

    def parameters(self) -> Parameters:
        """Lee los valores sin redondear y deja las restricciones al dominio."""
        values: Parameters = {}
        for spec in self.picker.distribution().param_specs:
            raw = self.parameter_fields[spec.key].text().strip()
            try:
                values[spec.key] = int(raw) if spec.kind == "int" else float(raw.replace(",", "."))
            except ValueError as error:
                kind = "entero" if spec.kind == "int" else "número real"
                raise ParamValidationError(f"{spec.label_es} debe ser un {kind}.") from error
        return values

    def sampling_method(self) -> SamplingMethod:
        """Devuelve el identificador del método seleccionado."""
        return self.method.currentData()

    def seed_value(self) -> int:
        """Valida y conserva la precisión entera de la semilla."""
        try:
            seed = int(self.seed.text())
        except ValueError as error:
            raise ParamValidationError("La semilla debe ser un entero no negativo.") from error
        validate_seed(seed)
        return seed


def parameter_summary(dist: Distribution, params: Parameters) -> str:
    """Resume los parámetros usados con las etiquetas de la distribución."""
    return " · ".join(f"{spec.label_es}: {params[spec.key]:g}" for spec in dist.param_specs)


def metric_cards(
    values: Iterable[tuple[str, str, str]],
) -> QWidget:
    """Organiza métricas con una cifra principal y una línea de contexto."""
    row = QWidget()
    layout = QHBoxLayout(row)
    layout.setContentsMargins(0, 0, 0, 0)
    for title, value, detail in values:
        card, card_layout = panel()
        card_layout.addWidget(label(title, "minor"))
        card_layout.addWidget(label(value, "metric"))
        if detail:
            card_layout.addWidget(label(detail, "muted"))
        layout.addWidget(card, 1)
    return row


class RunAction(QWidget):
    """Valida las entradas y comunica el progreso de una acción de cálculo."""

    def __init__(
        self,
        title: str,
        runner: JobRunner,
        prepare: Callable[[], Callable[[], Any]],
        show_result: Callable[[Any], None],
    ) -> None:
        super().__init__()
        self.runner = runner
        self.prepare = prepare
        self.show_result = show_result
        self.button = QPushButton(title)
        self.button.setProperty("primary", True)
        self.button.clicked.connect(self._submit)
        self.status = label(role="status")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.button)
        layout.addWidget(self.status)

    def _submit(self) -> None:
        try:
            work = self.prepare()
        except ValueError as error:
            self.status.setText(str(error))
            return
        if self.runner.start(work, self._show):
            self.button.setEnabled(False)
            self.status.setText("Calculando…")
        else:
            self.status.setText("Espera a que termine el cálculo en curso.")

    def _show(self, result: Any, error: Exception | None) -> None:
        self.button.setEnabled(True)
        if error is not None:
            self.status.setText(str(error))
            return
        self.show_result(result)
        self.status.clear()


def export_button(
    text: str, filename: str, file_filter: str, data: bytes, status: QLabel
) -> QPushButton:
    """Guarda los datos de una corrida mediante un diálogo nativo."""
    button = QPushButton(text)

    def save() -> None:
        dialog = QFileDialog(button, "Guardar archivo", "", file_filter)
        dialog.setAcceptMode(QFileDialog.AcceptMode.AcceptSave)
        dialog.setDefaultSuffix(Path(filename).suffix[1:])
        dialog.selectFile(filename)
        accepted = dialog.exec()
        locations = dialog.selectedFiles()
        dialog.deleteLater()
        if not accepted or not locations:
            return
        path = Path(locations[0])
        try:
            path.write_bytes(data)
            status.setText(f"Archivo guardado: {path.name}")
        except OSError as error:
            status.setText(f"No se pudo guardar el archivo: {error}")

    button.clicked.connect(save)
    return button


def export_row(actions: Iterable[tuple[str, str, str, bytes]]) -> QWidget:
    """Agrupa operaciones de guardado con su confirmación visible."""
    widget = QWidget()
    layout = QHBoxLayout(widget)
    layout.setContentsMargins(0, 0, 0, 0)
    status = label(role="muted")
    for text, filename, file_filter, data in actions:
        layout.addWidget(export_button(text, filename, file_filter, data, status))
    layout.addWidget(status, 1)
    return widget


def replace_panel(layout: QVBoxLayout, content: QWidget) -> None:
    """Sustituye el único contenido y libera los controles de la corrida anterior."""
    previous = layout.takeAt(0)
    if previous is not None:
        widget = previous.widget()
        widget.hide()
        widget.deleteLater()
    layout.addWidget(content)


@dataclass(frozen=True)
class PlotData:
    """Figura interactiva y su PNG exportable en la resolución original."""

    figure: Figure
    png: bytes

    @classmethod
    def create(cls, figure: Figure) -> "PlotData":
        """Serializa la misma figura antes de entregarla al lienzo de Qt."""
        return cls(figure, figure_to_png_bytes(figure))


class PlotCanvas(FigureCanvasQTAgg):
    """Inserta una figura Matplotlib en la jerarquía de controles de Qt."""

    def __init__(self, figure: Figure, height: int = 310) -> None:
        # El PNG ya se obtuvo con la resolución de exportación del proyecto.
        figure.set_dpi(96)
        super().__init__(figure)
        self.setMinimumSize(260, height)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setAccessibleName("Gráfico de la corrida")

    def draw(self) -> None:
        """Dibuja con el estilo compartido incluso si Qt cambia el tamaño."""
        with plot_style():
            super().draw()


class FrameModel(QAbstractTableModel):
    """Adapta una tabla de los servicios a la vista de solo lectura de Qt."""

    def __init__(self, frame: pd.DataFrame, parent: QWidget) -> None:
        super().__init__(parent)
        self.frame = frame

    def rowCount(self, parent: QModelIndex | None = None) -> int:
        return 0 if parent is not None and parent.isValid() else len(self.frame)

    def columnCount(self, parent: QModelIndex | None = None) -> int:
        return 0 if parent is not None and parent.isValid() else len(self.frame.columns)

    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):
        if role == Qt.ItemDataRole.DisplayRole and orientation == Qt.Orientation.Horizontal:
            return str(self.frame.columns[section])
        return None

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid():
            return None
        value = self.frame.iat[index.row(), index.column()]
        if role == Qt.ItemDataRole.TextAlignmentRole and isinstance(value, Real):
            return Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
        if role == Qt.ItemDataRole.ToolTipRole and not pd.isna(value):
            return str(value)
        if role == Qt.ItemDataRole.DisplayRole:
            if pd.isna(value):
                return "—"
            return f"{value:.6g}" if isinstance(value, float) else str(value)
        return None


def table_view(frame: pd.DataFrame, title: str) -> QTableView:
    """Muestra una tabla desplazable con encabezados y valores seleccionables."""
    view = QTableView()
    view.setAccessibleName(title)
    view.setModel(FrameModel(frame, view))
    view.setAlternatingRowColors(True)
    view.verticalHeader().hide()
    view.verticalHeader().setDefaultSectionSize(33)
    view.horizontalHeader().setMinimumSectionSize(108)
    view.horizontalHeader().setMaximumSectionSize(380)
    view.horizontalHeader().setStretchLastSection(True)
    view.resizeColumnsToContents()
    return view


def markdown_text(text: str) -> QLabel:
    """Muestra la interpretación con el formato de texto de Qt."""
    widget = label()
    widget.setTextFormat(Qt.TextFormat.MarkdownText)
    widget.setText(text.replace(r"$1/\sqrt{n}$", "1/√n"))
    return widget
