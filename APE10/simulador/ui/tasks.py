"""Ejecución de servicios en segundo plano para la ventana principal."""

import logging
from collections.abc import Callable
from typing import Any

from PySide6.QtCore import QObject, Qt, QThreadPool, Signal, Slot

logger = logging.getLogger(__name__)


class JobRunner(QObject):
    """Ejecuta una corrida a la vez y entrega su resultado al hilo de Qt."""

    finished = Signal(object, object)

    def __init__(self, parent: QObject) -> None:
        super().__init__(parent)
        self.pool = QThreadPool(self)
        self.pool.setMaxThreadCount(1)
        self._callback: Callable[[Any, Exception | None], None] | None = None
        self.finished.connect(self._deliver, Qt.ConnectionType.QueuedConnection)

    @property
    def busy(self) -> bool:
        """Indica si hay una corrida en curso."""
        return self._callback is not None

    def start(
        self, work: Callable[[], Any], callback: Callable[[Any, Exception | None], None]
    ) -> bool:
        """Encola un trabajo cuando la ventana está disponible."""
        if self.busy:
            return False
        self._callback = callback
        self.pool.start(lambda: self._execute(work))
        return True

    def _execute(self, work: Callable[[], Any]) -> None:
        try:
            result = work()
        except ValueError as error:
            self.finished.emit(None, error)
        except Exception:
            logger.exception("Error durante el cálculo de la corrida")
            self.finished.emit(None, RuntimeError("No se pudo completar el cálculo."))
        else:
            self.finished.emit(result, None)

    @Slot(object, object)
    def _deliver(self, value: Any, error: Exception | None) -> None:
        callback, self._callback = self._callback, None
        if callback is not None:
            callback(value, error)
