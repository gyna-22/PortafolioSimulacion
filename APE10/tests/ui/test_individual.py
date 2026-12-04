"""Prueba selección, procedencia, guardado y persistencia de la página individual."""

from pathlib import Path
from threading import Event

import pandas as pd
import pytest
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QFileDialog, QLabel, QPushButton

from simulador.ui.components import PlotCanvas
from simulador.ui.pages import individual


def test_individual_preserves_the_run_and_exports_its_samples(
    window, wait_for, monkeypatch, tmp_path
):
    page = window.stack.currentWidget()
    calls = []
    original = individual.run_simulation

    def track(*args, **kwargs):
        result = original(*args, **kwargs)
        calls.append(result)
        return result

    monkeypatch.setattr(individual, "run_simulation", track)
    assert page.inputs.picker.count() == 9
    page.inputs.picker.setCurrentIndex(page.inputs.picker.findData("normal"))
    page.inputs.parameter_fields["mu"].setText("60,0")
    page.inputs.method.setCurrentIndex(page.inputs.method.findData("acceptance_rejection"))
    page.inputs.size.setValue(100)
    page.inputs.seed.setText(str(2**70))
    QTest.mouseClick(page.action.button, Qt.MouseButton.LeftButton)
    wait_for(lambda: page.result is not None)

    result = page.result
    assert calls == [result]
    assert result.samples is result.ar.samples
    assert result.params["mu"] == 60.0 and result.seed == 2**70
    canvas = page.findChild(PlotCanvas)
    assert canvas.figure.axes[0].get_title() == "Normal"

    def save_as(dialog):
        filename = Path(dialog.selectedFiles()[0]).name
        dialog.selectFile(str(tmp_path / filename))
        return True

    monkeypatch.setattr(QFileDialog, "exec", save_as)
    for button in page.findChildren(QPushButton):
        if button.text().startswith("Guardar"):
            button.click()
    assert (tmp_path / "normal.png").read_bytes().startswith(b"\x89PNG")
    record = pd.read_csv(tmp_path / "normal.csv").iloc[0]
    assert record["Método"] == "Aceptación-rechazo"
    assert str(record["Semilla"]) == str(2**70)
    assert record["Media experimental"] == pytest.approx(result.experimental.mean)

    window.navigation.setCurrentRow(3)
    window.navigation.setCurrentRow(0)
    page.inputs.picker.setCurrentIndex(page.inputs.picker.findData("beta"))
    assert {"alpha", "beta"} == page.inputs.parameter_fields.keys()
    page.inputs.picker.setCurrentIndex(page.inputs.picker.findData("normal"))
    assert page.inputs.parameter_fields["mu"].text() == "60,0"
    assert calls == [result] and page.result is result
    assert any("Normal" in widget.text() for widget in page.findChildren(QLabel))


def test_invalid_seed_and_parameters_keep_the_last_success(window, wait_for):
    page = window.stack.currentWidget()
    page.inputs.size.setValue(100)
    page.action.button.click()
    wait_for(lambda: page.result is not None)
    result = page.result
    assert result.method == "direct"

    page.inputs.seed.setText("inválida")
    page.action.button.click()
    assert "semilla" in page.action.status.text()
    assert page.result is result

    page.inputs.seed.setText("42")
    page.inputs.parameter_fields["b"].setText("-1")
    page.action.button.click()
    wait_for(lambda: not window.runner.busy)
    assert page.action.status.text()
    assert page.result is result


def test_pending_sample_keeps_navigation_available(window, wait_for, monkeypatch):
    page = window.stack.currentWidget()
    original = individual.run_simulation
    release = Event()

    def delayed(*args, **kwargs):
        assert release.wait(5)
        return original(*args, **kwargs)

    monkeypatch.setattr(individual, "run_simulation", delayed)
    page.inputs.size.setValue(100)
    page.action.button.click()
    try:
        assert window.runner.busy and not page.action.button.isEnabled()
        window.navigation.setCurrentRow(1)
        comparison = window.stack.currentWidget()
        comparison.action.button.click()
        assert "curso" in comparison.action.status.text()
        assert window.stack.currentIndex() == 1
    finally:
        release.set()

    wait_for(lambda: page.result is not None)
    window.navigation.setCurrentRow(0)
    assert page.result.n == 100 and page.action.button.isEnabled()
