import os
import numpy as np
import matplotlib.pyplot as plt

class VistaSimulacion:
    """
    Vista encargada de mostrar las tablas comparativas en consola,
    generar los gráficos (histogramas, curvas teóricas y dispersión aceptados/rechazados)
    y presentar las respuestas a las preguntas de control.
    """

    def __init__(self, carpeta_salida="resultados"):
        self.carpeta_salida = carpeta_salida
        os.makedirs(self.carpeta_salida, exist_ok=True)

    def mostrar_encabezado(self, titulo):
        print("=" * 78)
        print(f"{titulo:^78}")
        print("=" * 78)

    def mostrar_tabla_resultados(self, lista_resultados, nombre_distribucion):
        print(f"\n--- RESULTADOS DE SIMULACIÓN ({nombre_distribucion}) ---")
        encabezado = f"{'N (Candidatos)':<16} | {'Aceptados':<12} | {'Rechazados':<12} | {'Efic. Exp (%)':<15} | {'Efic. Teo (%)':<15}"
        print("-" * len(encabezado))
        print(encabezado)
        print("-" * len(encabezado))

        for res in lista_resultados:
            print(
                f"{res['N']:<16} | "
                f"{res['aceptados']:<12} | "
                f"{res['rechazados']:<12} | "
                f"{res['eficiencia_experimental']:<14.2f}% | "
                f"{res['eficiencia_teorica']:<14.2f}%"
            )
        print("-" * len(encabezado))

    def graficar_resultados(self, lista_resultados, modelo, prefijo_archivo="principal"):
        """
        Genera una figura con dos filas por cada N:
        - Fila superior: Histograma de muestras aceptadas vs curva teórica f(x).
        - Fila inferior: Puntos aceptados (verde) vs rechazados (rojo) bajo M*g(x).
        """
        num_sims = len(lista_resultados)
        fig, axes = plt.subplots(2, num_sims, figsize=(5 * num_sims, 8))

        if num_sims == 1:
            axes = np.array([[axes[0]], [axes[1]]])

        x_vals = np.linspace(0, 1, 300)
        y_vals = modelo.f(x_vals)
        titulo_func = "f(x) = 2x" if modelo.tipo_distribucion == "principal" else "f(x) = 3x²"

        for idx, res in enumerate(lista_resultados):
            n = res["N"]
            ax_hist = axes[0, idx]
            ax_disp = axes[1, idx]

            # 1. Histograma + Curva teórica
            ax_hist.hist(
                res["datos_aceptados_x"],
                bins=25,
                density=True,
                alpha=0.65,
                color="#2b5c8f",
                edgecolor="black",
                label="Muestras aceptadas"
            )
            ax_hist.plot(x_vals, y_vals, "r-", linewidth=2.2, label=f"Teórica {titulo_func}")
            ax_hist.set_title(f"N = {n} | Efic: {res['eficiencia_experimental']:.2f}%")
            ax_hist.set_xlabel("x")
            ax_hist.set_ylabel("Densidad f(x)")
            ax_hist.legend(loc="upper left", fontsize=8)
            ax_hist.grid(True, linestyle="--", alpha=0.4)

            # 2. Dispersión de Aceptados vs Rechazados (escalando U por M*g(x) = M)
            ax_disp.scatter(
                res["datos_rechazados_x"],
                res["datos_rechazados_u"] * res["M"],
                color="#d9534f",
                alpha=0.35,
                s=8,
                label=f"Rechazados ({res['rechazados']})"
            )
            ax_disp.scatter(
                res["datos_aceptados_x"],
                res["datos_aceptados_u"] * res["M"],
                color="#2ca02c",
                alpha=0.45,
                s=8,
                label=f"Aceptados ({res['aceptados']})"
            )
            ax_disp.plot(x_vals, y_vals, "k-", linewidth=1.8, label=titulo_func)
            ax_disp.axhline(res["M"], color="navy", linestyle="--", linewidth=1.2, label=f"M·g(x) = {res['M']}")
            ax_disp.set_title(f"Aceptación vs Rechazo (N = {n})")
            ax_disp.set_xlabel("x")
            ax_disp.set_ylabel("M · U")
            ax_disp.set_ylim(0, res["M"] + 0.3)
            ax_disp.legend(loc="upper left", fontsize=8)
            ax_disp.grid(True, linestyle="--", alpha=0.4)

        plt.suptitle(f"Método de Aceptación-Rechazo de Von Neumann - {titulo_func}", fontsize=14, fontweight="bold")
        plt.tight_layout(rect=[0, 0.02, 1, 0.95])

        ruta_guardado = os.path.join(self.carpeta_salida, f"grafica_{prefijo_archivo}.png")
        plt.savefig(ruta_guardado, dpi=150)
        print(f"[VISTA] Gráfico guardado en: {ruta_guardado}")
        plt.show()
        plt.close(fig)

    def mostrar_preguntas_control(self):
        self.mostrar_encabezado("PREGUNTAS DE CONTROL - ANÁLISIS TEÓRICO")
        preguntas = [
            (
                "1. ¿Cuál es el fundamento matemático del método de aceptación-rechazo de Von Neumann?",
                "Se basa en envolver la función de densidad objetivo f(x) mediante una función propuesta g(x) "
                "escalada por una constante M tal que M·g(x) >= f(x) en todo el dominio. Al generar puntos "
                "uniformemente bajo la curva envolvente M·g(x) y aceptar solo aquellos que caen por debajo de f(x), "
                "la distribución marginal de los valores aceptados sigue exactamente la densidad f(x)."
            ),
            (
                "2. ¿Por qué es necesario utilizar una constante M para aplicar este método?",
                "Porque garantiza que la función envolvente M·g(x) cubra completamente a f(x) (es decir, f(x)/(M·g(x)) <= 1), "
                "asegurando que la razón de aceptación R sea una probabilidad válida en el intervalo [0, 1]."
            ),
            (
                "3. ¿Qué representa la variable aleatoria uniforme U en el algoritmo?",
                "Representa una coordenada vertical normalizada en [0, 1] que actúa como umbral aleatorio de decisión "
                "para determinar si el punto (X, U·M·g(X)) cae debajo de la curva objetivo f(X)."
            ),
            (
                "4. ¿Por qué algunos candidatos generados son rechazados?",
                "Porque corresponden a puntos ubicados en la región comprendida entre la curva objetivo f(x) y la "
                "envolvente superior M·g(x). Rechazarlos elimina el exceso de probabilidad de la distribución propuesta "
                "para moldear la muestra exactamente a la forma de f(x)."
            ),
            (
                "5. ¿Qué relación existe entre la constante M y la eficiencia del algoritmo?",
                "Existe una relación inversamente proporcional: la probabilidad teórica de aceptación es P(aceptar) = 1/M. "
                "A mayor valor de M, mayor es el área de rechazo y menor es la eficiencia del algoritmo."
            ),
            (
                "6. ¿Qué consecuencias tiene seleccionar una distribución propuesta muy diferente de la distribución objetivo?",
                "Obliga a elegir una constante M muy grande para poder cubrir los picos de f(x), lo que provoca una tasa "
                "de rechazo muy alta, desperdicio de cálculos pseudoaleatorios y bajo rendimiento computacional."
            ),
            (
                "7. ¿Qué sucede con la precisión de los resultados cuando se incrementa el número de muestras?",
                "Por la Ley de los Grandes Números, a medida que N aumenta (de 1000 a 10000), la eficiencia experimental "
                "converge hacia la eficiencia teórica (50% o 33.33%) y el histograma empírico se ajusta con mucha mayor "
                "fidelidad a la curva teórica f(x)."
            ),
            (
                "8. ¿En qué situaciones resulta conveniente utilizar aceptación-rechazo en lugar del método de la transformada inversa?",
                "Cuando la función de distribución acumulada F(x) no tiene una forma cerrada analítica o su inversa F^(-1)(u) "
                "es muy difícil o costosa de calcular computacionalmente (por ejemplo, en la distribución Normal o Beta)."
            )
        ]

        for pregunta, respuesta in preguntas:
            print(f"\n{pregunta}")
            print(f"   Respuesta: {respuesta}")
        print("=" * 78)
