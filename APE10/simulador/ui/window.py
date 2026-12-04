"""Ventana principal y navegación de la aplicación de escritorio."""

from PySide6.QtCore import Qt
from PySide6.QtGui import QCloseEvent
from PySide6.QtWidgets import (
    QHBoxLayout,
    QListWidget,
    QMainWindow,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from simulador.ui.components import label
from simulador.ui.pages.acceptance_rejection import AcceptancePage
from simulador.ui.pages.applications import ApplicationsPage
from simulador.ui.pages.comparison import ComparisonPage
from simulador.ui.pages.convergence import ConvergencePage
from simulador.ui.pages.individual import IndividualPage
from simulador.ui.style import WINDOW_STYLE
from simulador.ui.tasks import JobRunner


class MainWindow(QMainWindow):
    """Mantiene vivos los formularios y resultados al cambiar de página."""

    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("mainWindow")
        self.setWindowTitle("Práctica 10 · Simulador de probabilidad")
        self.setMinimumSize(900, 600)
        self.resize(1280, 800)
        self.setStyleSheet(WINDOW_STYLE)
        self.runner = JobRunner(self)
        body = QWidget()
        body.setObjectName("workspace")
        layout = QHBoxLayout(body)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        sidebar = QWidget()
        sidebar.setObjectName("sidebar")
        side_layout = QVBoxLayout(sidebar)
        side_layout.setContentsMargins(14, 22, 14, 14)
        side_layout.setSpacing(14)
        side_layout.addWidget(label("Práctica 10", "brand"))
        self.navigation = QListWidget()
        self.navigation.setObjectName("navigation")
        self.navigation.setAccessibleName("Páginas de la aplicación")
        self.navigation.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        side_layout.addWidget(self.navigation, 1)
        layout.addWidget(sidebar)
        self.stack = QStackedWidget()
        pages = (
            ("Simulación individual", IndividualPage(self.runner)),
            ("Comparación general", ComparisonPage(self.runner)),
            ("Análisis de convergencia", ConvergencePage(self.runner)),
            ("Aplicaciones prácticas", ApplicationsPage()),
            ("Aceptación-rechazo", AcceptancePage(self.runner)),
        )
        for title, page in pages:
            self.navigation.addItem(title)
            self.stack.addWidget(page)
        self.navigation.ensurePolished()
        sidebar.setFixedWidth(max(242, self.navigation.sizeHintForColumn(0) + 38))
        layout.addWidget(self.stack, 1)
        self.setCentralWidget(body)
        self.navigation.currentRowChanged.connect(self.stack.setCurrentIndex)
        self.navigation.setCurrentRow(0)
        self.statusBar().hide()

    def closeEvent(self, event: QCloseEvent) -> None:
        """Permite que la corrida en curso termine antes de cerrar."""
        if self.runner.busy:
            event.ignore()
            self.statusBar().show()
            self.statusBar().showMessage("Espera a que termine el cálculo en curso.", 5000)
            return
        super().closeEvent(event)
