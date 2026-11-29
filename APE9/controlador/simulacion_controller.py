from modelo.aceptacion_rechazo import ModeloAceptacionRechazo
from vista.consola_y_graficos import VistaSimulacion

class ControladorSimulacion:
    """
    Controlador que coordina el flujo entre el Modelo matemático
    y la Vista de presentación/gráficos para la Práctica APE 009.
    """

    def __init__(self):
        self.vista = VistaSimulacion(carpeta_salida="resultados")
        self.tamanos_muestra = [1000, 5000, 10000]

    def ejecutar_practica_completa(self):
        self.vista.mostrar_encabezado("PRÁCTICA Nro. 09 - MÉTODO DE ACEPTACIÓN-RECHAZO DE VON NEUMANN")

        # 1. Distribución Principal: f(x) = 2x, g(x) = 1, M = 2 (Eficiencia teórica = 50%)
        modelo_principal = ModeloAceptacionRechazo(tipo_distribucion="principal")
        resultados_principal = []
        for idx, n in enumerate(self.tamanos_muestra):
            res = modelo_principal.simular(n_candidatos=n, semilla=42 + idx)
            resultados_principal.append(res)

        self.vista.mostrar_tabla_resultados(
            resultados_principal,
            "Distribución Principal: f(x) = 2x | M = 2 | ET = 50%"
        )
        self.vista.graficar_resultados(
            resultados_principal,
            modelo_principal,
            prefijo_archivo="distribucion_principal_2x"
        )

        # 2. Actividad Complementaria: f(x) = 3x^2, g(x) = 1, M = 3 (Eficiencia teórica = 33.33%)
        modelo_complementario = ModeloAceptacionRechazo(tipo_distribucion="complementaria")
        resultados_complementarios = []
        for idx, n in enumerate(self.tamanos_muestra):
            res = modelo_complementario.simular(n_candidatos=n, semilla=100 + idx)
            resultados_complementarios.append(res)

        self.vista.mostrar_tabla_resultados(
            resultados_complementarios,
            "Actividad Complementaria: f(x) = 3x^2 | M = 3 | ET = 33.33%"
        )
        self.vista.graficar_resultados(
            resultados_complementarios,
            modelo_complementario,
            prefijo_archivo="distribucion_complementaria_3x2"
        )

        # 3. Mostrar respuestas a preguntas de control
        self.vista.mostrar_preguntas_control()
