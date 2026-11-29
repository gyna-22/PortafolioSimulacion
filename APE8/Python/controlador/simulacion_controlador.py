"""Módulo Controlador (Python): Coordina el flujo entre el Modelo y la Vista."""

from modelo.simulacion_modelo import SimulacionModelo
from vista.simulacion_vista import SimulacionVista


class SimulacionControlador:
    """Orquesta las operaciones de la Práctica 08 siguiendo el patrón MVC."""

    def __init__(self, modelo: SimulacionModelo, vista: SimulacionVista):
        self.modelo = modelo
        self.vista = vista

    def ejecutar_paso_1_uniformes(self) -> None:
        datos = self.modelo.generar_uniformes()
        self.vista.mostrar_resultados_uniformes(datos)

    def ejecutar_paso_2_transformada(self, lam: float = 0.5) -> None:
        datos = self.modelo.aplicar_transformada_inversa(lam=lam)
        self.vista.mostrar_resultados_transformada(datos)

    def ejecutar_paso_3_comparar_distribucion(self, lam: float = 0.5) -> None:
        datos = self.modelo.obtener_datos_comparacion_distribucion(lam=lam)
        self.vista.mostrar_comparacion_distribucion(datos)

    def ejecutar_paso_4_estadisticas(self, lam: float = 0.5) -> None:
        stats = self.modelo.comparar_estadisticas(lam=lam)
        self.vista.mostrar_comparacion_estadisticas(stats)

    def ejecutar_paso_5_experimento_lambdas(self, tasas: list[float] | None = None) -> None:
        datos = self.modelo.experimentar_lambdas(tasas=tasas or [0.5, 1.0, 2.0])
        self.vista.mostrar_experimento_lambdas(datos)

    def ejecutar_practica_completa(self) -> None:
        """Ejecuta secuencialmente los 5 algoritmos de la guía práctica."""
        self.ejecutar_paso_1_uniformes()
        self.ejecutar_paso_2_transformada(lam=0.5)
        self.ejecutar_paso_3_comparar_distribucion(lam=0.5)
        self.ejecutar_paso_4_estadisticas(lam=0.5)
        self.ejecutar_paso_5_experimento_lambdas(tasas=[0.5, 1.0, 2.0])
        self.vista.mostrar_mensaje("Práctica completa ejecutada con éxito. Revisa la carpeta 'resultados/'.")
