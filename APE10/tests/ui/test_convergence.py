"""Prueba ambos flujos de interacción del análisis de convergencia."""

from PySide6.QtWidgets import QTableView

from simulador.ui.components import PlotCanvas


def test_convergence_selects_a_method_and_preserves_the_analysis(window, wait_for):
    window.navigation.setCurrentRow(2)
    page = window.stack.currentWidget()
    page.inputs.picker.setCurrentIndex(page.inputs.picker.findData("normal"))
    page.inputs.method.setCurrentIndex(page.inputs.method.findData("acceptance_rejection"))
    page.sizes.setText("100, 300, 500")
    page.reps.setValue(2)
    page.action.button.click()
    wait_for(lambda: page.table is not None)
    table = page.table
    assert table["Tamaño de muestra"].tolist() == [100, 300, 500]
    assert table["Método"].tolist() == ["Aceptación-rechazo"] * 3
    canvas = page.findChild(PlotCanvas)
    assert canvas.figure.axes[0].get_xscale() == "log"
    assert page.findChild(QTableView).model().rowCount() == 3

    window.navigation.setCurrentRow(0)
    window.navigation.setCurrentRow(2)
    assert page.table is table


def test_convergence_reports_invalid_sizes_in_spanish(window, wait_for):
    window.navigation.setCurrentRow(2)
    page = window.stack.currentWidget()
    page.sizes.setText("200, 100")
    page.action.button.click()
    wait_for(lambda: not window.runner.busy)
    assert "tamaños" in page.action.status.text()
    assert page.table is None
