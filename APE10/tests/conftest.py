"""Fixtures compartidas para los consumidores de los contratos."""

import numpy as np
import pytest
from fakes import FakeDistribution

from simulador.core.contracts import ExperimentalStats, SimulationResult


@pytest.fixture
def fake_distribution() -> FakeDistribution:
    """Devuelve un doble independiente del registro de distribuciones."""
    return FakeDistribution()


@pytest.fixture
def synthetic_result(fake_distribution: FakeDistribution) -> SimulationResult:
    """Entrega un resultado con medias distintas para probar gráficos y servicios."""
    params = fake_distribution.defaults()
    return SimulationResult(
        dist_id=fake_distribution.id,
        params=params,
        n=3,
        seed=42,
        method="direct",
        samples=np.array([41.0, 51.0, 61.0]),
        theoretical=fake_distribution.theoretical_stats(params),
        experimental=ExperimentalStats(n=3, mean=51.0, variance=100.0, std=10.0, ddof=1),
        ar=None,
    )


@pytest.fixture(scope="session")
def qt_app():
    """Inicia Qt en el backend sin pantalla de la suite."""
    import os

    from PySide6.QtWidgets import QApplication

    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    app = QApplication.instance() or QApplication([])
    yield app


@pytest.fixture
def window(qt_app):
    """Abre una ventana real de Qt para cada prueba de interfaz."""
    from simulador.ui.window import MainWindow

    window = MainWindow()
    window.show()
    qt_app.processEvents()
    yield window
    assert window.runner.pool.waitForDone(20_000)
    qt_app.processEvents()
    window.close()
    window.deleteLater()
    qt_app.processEvents()


@pytest.fixture
def wait_for(qt_app):
    """Procesa los eventos de Qt hasta recibir el resultado asíncrono."""
    from time import monotonic, sleep

    def wait_for_condition(predicate, timeout=15):
        end = monotonic() + timeout
        while not predicate():
            if monotonic() >= end:
                pytest.fail("La aplicación no mostró el resultado esperado a tiempo.")
            qt_app.processEvents()
            sleep(0.01)

    return wait_for_condition
