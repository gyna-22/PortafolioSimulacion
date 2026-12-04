"""Comprueba el punto de entrada y la navegación de la aplicación de escritorio."""

from PySide6.QtCore import Qt

from app import main
from simulador.ui.window import MainWindow

PAGES = (
    "Simulación individual",
    "Comparación general",
    "Análisis de convergencia",
    "Aplicaciones prácticas",
    "Aceptación-rechazo",
)


def test_package_imports():
    from simulador.core.registry import get_all

    assert len(get_all(require_complete=True)) == 9


def test_desktop_navigation(window):
    assert isinstance(window, MainWindow)
    assert window.isVisible()
    assert window.navigation.currentRow() == 0
    assert window.stack.count() == len(PAGES)

    window.navigation.setFocus()
    from PySide6.QtTest import QTest

    for index, title in enumerate(PAGES):
        assert window.navigation.currentItem().text() == title
        assert window.stack.currentIndex() == index
        assert window.stack.currentWidget().isVisible()
        if index + 1 < len(PAGES):
            QTest.keyClick(window.navigation, Qt.Key.Key_Down)


def test_entry_point_is_callable():
    assert callable(main)
