"""Punto de entrada de la aplicación de escritorio."""

import sys

from PySide6.QtWidgets import QApplication

from simulador.ui.window import MainWindow


def main() -> int:
    """Abre la ventana principal y ejecuta el bucle de eventos de Qt."""
    app = QApplication(sys.argv)
    app.setApplicationName("Práctica 10")
    app.setStyle("Fusion")
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
