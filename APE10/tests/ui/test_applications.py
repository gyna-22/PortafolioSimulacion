"""Verifica el catálogo y el renderizado de todas las fórmulas."""

from PySide6.QtWidgets import QLabel, QTableView

from simulador.core.registry import get_all


def test_applications_display_parameter_tables_and_formulas(window, qt_app):
    window.navigation.setCurrentRow(3)
    page = window.stack.currentWidget()
    distributions = get_all(require_complete=True)
    assert page.picker.count() == 9

    for dist_id, dist in distributions.items():
        page.picker.setCurrentIndex(page.picker.findData(dist_id))
        qt_app.processEvents()
        assert page.picker.currentText() == dist.name_es
        content = page.output_layout.itemAt(0).widget()
        formula_images = [view.pixmap() for view in content.findChildren(QLabel)]
        assert sum(not pixmap.isNull() for pixmap in formula_images) >= 3
        assert content.findChild(QTableView).model().rowCount() == len(dist.param_specs)
        assert dist.info.applications[0].description_es in {
            widget.text() for widget in content.findChildren(QLabel)
        }
