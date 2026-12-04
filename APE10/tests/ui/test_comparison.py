"""Verifica las dos tablas, los nueve gráficos y el CSV de comparación."""

from pathlib import Path

import pandas as pd
from PySide6.QtWidgets import QFileDialog, QPushButton, QTabWidget

from simulador.core.contracts import CANONICAL_IDS
from simulador.ui.components import PlotCanvas


def test_comparison_retains_nine_results_charts_and_exports(
    window, wait_for, monkeypatch, tmp_path
):
    window.navigation.setCurrentRow(1)
    page = window.stack.currentWidget()
    page.inputs.size.setValue(100)
    page.inputs.method.setCurrentIndex(page.inputs.method.findData("acceptance_rejection"))
    page.action.button.click()
    wait_for(lambda: len(page.results) == 9)

    results = page.results
    tabs = page.findChild(QTabWidget)
    tables = [tabs.widget(index) for index in (0, 1)]
    assert [view.model().rowCount() for view in tables] == [9, 9]
    assert tables[0].model().columnCount() == 5
    assert tuple(result.dist_id for result in results) == CANONICAL_IDS
    assert all(result.method == "acceptance_rejection" for result in results)
    assert len(page.findChildren(PlotCanvas)) == 9

    def save_as(dialog):
        filename = Path(dialog.selectedFiles()[0]).name
        dialog.selectFile(str(tmp_path / filename))
        return True

    monkeypatch.setattr(QFileDialog, "exec", save_as)
    tabs.setCurrentIndex(2)
    for button in page.findChildren(QPushButton):
        if button.text().startswith("Guardar"):
            button.click()
    assert pd.read_csv(tmp_path / "comparacion.csv")["Aceptadas"].tolist() == [100] * 9
    assert {path.stem for path in tmp_path.glob("*.png")} == set(CANONICAL_IDS)
    assert all(path.read_bytes().startswith(b"\x89PNG") for path in tmp_path.glob("*.png"))

    window.navigation.setCurrentRow(2)
    window.navigation.setCurrentRow(1)
    assert page.results is results
