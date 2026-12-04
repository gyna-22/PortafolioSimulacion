"""Catálogo de fórmulas, parámetros y aplicaciones en Computación."""

import re
from io import BytesIO

import pandas as pd
from matplotlib.font_manager import FontProperties
from matplotlib.mathtext import math_to_image
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QHBoxLayout, QHeaderView, QVBoxLayout, QWidget

from simulador.plots.style import plot_style
from simulador.ui.components import (
    DistributionPicker,
    label,
    page_layout,
    panel,
    replace_panel,
    scroll_area,
    table_view,
)


def _formula_card(title: str, formula: str) -> QWidget:
    card, layout = panel()
    layout.addWidget(label(title, "minor"))
    prefix, separator, cases = formula.partition(r"\begin{cases}")
    lines = [formula]
    if separator:
        conditions = cases.removesuffix(r"\end{cases}").split(r"\\")
        lines = [prefix, *(line.replace("&", r"\quad") for line in conditions)]
    for line in lines:
        with plot_style(), BytesIO() as buffer:
            math_to_image(
                "$" + re.sub(r"\\le\b", r"\\leq", line) + "$",
                buffer,
                prop=FontProperties(size=14),
                dpi=144,
                format="png",
            )
            pixmap = QPixmap()
            pixmap.loadFromData(buffer.getvalue(), "PNG")
            pixmap.setDevicePixelRatio(1.5)
        view = label()
        view.setAccessibleName(f"{title}. {line}")
        view.setPixmap(pixmap)
        layout.addWidget(view)
    return card


class ApplicationsPage(QWidget):
    """Presenta el catálogo desde la información de cada distribución."""

    def __init__(self) -> None:
        super().__init__()
        layout = page_layout(
            self,
            "Aplicaciones prácticas",
            "Consulta las fórmulas y cuándo conviene utilizar cada distribución.",
        )
        self.picker = DistributionPicker()
        selection = QHBoxLayout()
        distribution_label = label("Distribución", "minor")
        distribution_label.setBuddy(self.picker)
        selection.addWidget(distribution_label)
        selection.addWidget(self.picker)
        selection.addStretch()
        layout.addLayout(selection)
        output = QWidget()
        self.output_layout = QVBoxLayout(output)
        self.output_layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(scroll_area(output), 1)
        self.picker.currentIndexChanged.connect(self._display)
        self._display()

    def _display(self) -> None:
        dist = self.picker.distribution()
        info = dist.info
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(0, 0, 4, 0)
        layout.addWidget(label(dist.name_es, "section"))
        layout.addWidget(label(info.description_es))
        layout.addWidget(label(f"Soporte  {info.support_es}", "muted"))
        probability = (
            "Masa de probabilidad" if dist.kind == "discrete" else "Densidad de probabilidad"
        )
        layout.addWidget(_formula_card(probability, info.pdf_latex))
        moments = QHBoxLayout()
        moments.addWidget(_formula_card("Media", info.mean_latex), 1)
        moments.addWidget(_formula_card("Varianza", info.var_latex), 2)
        layout.addLayout(moments)
        layout.addWidget(label("Parámetros", "section"))
        rows = [
            (spec.label_es, info.param_meaning_es[spec.key], spec.default)
            for spec in dist.param_specs
        ]
        frame = pd.DataFrame(rows, columns=["Parámetro", "Significado", "Valor predeterminado"])
        view = table_view(frame, "Parámetros de la distribución")
        view.horizontalHeader().setStretchLastSection(False)
        view.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        view.setFixedHeight(43 + 33 * len(frame))
        layout.addWidget(view)
        layout.addWidget(label(info.defaults_justification_es, "muted"))
        layout.addWidget(label("Aplicaciones en Computación", "section"))
        for application in info.applications:
            card, body = panel()
            body.addWidget(label(application.title_es, "minor"))
            body.addWidget(label(application.description_es))
            layout.addWidget(card)
        layout.addStretch()
        replace_panel(self.output_layout, content)
