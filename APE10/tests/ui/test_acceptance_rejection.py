"""Verifica los conteos, las tasas y la conservación de la corrida de aceptación."""

from PySide6.QtWidgets import QLabel, QTableView

from simulador.ui.components import PlotCanvas


def test_acceptance_displays_its_rates_and_keeps_last_success(window, wait_for):
    window.navigation.setCurrentRow(4)
    page = window.stack.currentWidget()
    page.inputs.picker.setCurrentIndex(page.inputs.picker.findData("triangular"))
    page.inputs.size.setValue(100)
    page.action.button.click()
    wait_for(lambda: page.result is not None)
    result = page.result
    texts = [widget.text() for widget in page.findChildren(QLabel)]
    assert result.samples is result.ar.samples and result.ar.n_accepted == 100
    assert "100" in texts and texts.count("50.00 %") == 2
    assert page.findChild(PlotCanvas) is not None

    page.inputs.picker.setCurrentIndex(page.inputs.picker.findData("beta"))
    page.inputs.parameter_fields["alpha"].setText("0.5")
    page.action.button.click()
    wait_for(lambda: not window.runner.busy)
    assert "envolvente" in page.action.status.text()
    assert page.result is result


def test_acceptance_can_compare_all_nine_distributions(window, wait_for):
    window.navigation.setCurrentRow(4)
    page = window.stack.currentWidget()
    page.tabs.setCurrentIndex(1)
    page.summary_inputs.size.setValue(100)
    page.summary_action.button.click()
    wait_for(lambda: len(page.summary_results) == 9)
    assert all(result.samples is result.ar.samples for result in page.summary_results)
    table = page.findChild(QTableView).model()
    assert table.rowCount() == 9
    assert table.frame["Aceptadas"].tolist() == [100] * 9
