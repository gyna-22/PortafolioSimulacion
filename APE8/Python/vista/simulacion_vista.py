"""Módulo Vista (Python): Presentación de resultados en consola, tablas y gráficas."""

import csv
import os
import matplotlib.pyplot as plt
import numpy as np


class SimulacionVista:
    """Encargada de mostrar menús, resultados estadísticos y generar gráficas."""

    def __init__(self, directorio_salida: str = "resultados", mostrar_graficas: bool = True):
        self.directorio_salida = directorio_salida
        self.mostrar_graficas = mostrar_graficas
        os.makedirs(self.directorio_salida, exist_ok=True)

    def mostrar_mensaje(self, mensaje: str) -> None:
        print(f"\n[INFO] {mensaje}")

    def mostrar_error(self, mensaje: str) -> None:
        print(f"\n[ERROR] {mensaje}")

    def mostrar_resultados_uniformes(self, datos: dict) -> None:
        """Presenta estadísticas y gráfica de la distribución uniforme U(0,1)."""
        print("\n--- 1. GENERACIÓN DE VARIABLES UNIFORMES U(0, 1) ---")
        print(f"Cantidad de datos (N):   {datos['n']}")
        print(f"Media experimental:      {datos['media_experimental']:.6f} (Teórica: {datos['media_teorica']:.6f})")
        print(f"Varianza experimental:   {datos['varianza_experimental']:.6f} (Teórica: {datos['varianza_teorica']:.6f})")

        fig, ax = plt.subplots(figsize=(8, 5))
        ax.hist(
            datos["muestra"],
            bins=30,
            density=True,
            alpha=0.75,
            color="#2b6cb0",
            edgecolor="white",
            label="Histograma empírico U(0,1)",
        )
        ax.axhline(1.0, color="#c53030", linestyle="--", linewidth=2, label="Densidad teórica f(u) = 1")
        ax.set_title(f"Distribución Uniforme U(0, 1) (N = {datos['n']})")
        ax.set_xlabel("u")
        ax.set_ylabel("Densidad de probabilidad")
        ax.set_xlim(0, 1)
        ax.legend()
        ax.grid(alpha=0.3)

        ruta = os.path.join(self.directorio_salida, "01_histograma_uniforme.png")
        fig.tight_layout()
        fig.savefig(ruta, dpi=150)
        print(f"Gráfica guardada en: {ruta}")
        if self.mostrar_graficas:
            plt.show()
        plt.close(fig)

    def mostrar_resultados_transformada(self, datos: dict) -> None:
        """Muestra los primeros 10 valores generados y el total de la muestra exponencial."""
        print(f"\n--- 2. TRANSFORMADA INVERSA (EXPONENCIAL, λ = {datos['lambda']}) ---")
        print(f"Cantidad de datos generados: {datos['cantidad']}")
        print("Primeros 10 valores generados:")
        for idx, valor in enumerate(datos["primeros_10"], start=1):
            print(f"  X[{idx:2d}] = {valor:.6f}")

    def mostrar_comparacion_distribucion(self, datos: dict) -> None:
        """Grafica el histograma empírico exponencial junto a su curva teórica."""
        lam = datos["lambda"]
        print(f"\n--- 3. HISTOGRAMA EXPONENCIAL VS. DENSIDAD TEÓRICA (λ = {lam}) ---")

        fig, ax = plt.subplots(figsize=(8, 5))
        ax.hist(
            datos["muestra"],
            bins=50,
            density=True,
            alpha=0.7,
            color="#319795",
            edgecolor="white",
            label=f"Muestra empírica (N = {len(datos['muestra'])})",
        )
        ax.plot(
            datos["x_teorico"],
            datos["y_teorico"],
            color="#c53030",
            linewidth=2.2,
            label=f"Densidad teórica f(x) = {lam}·e^(-{lam}x)",
        )
        ax.set_title(f"Distribución Exponencial: Empírica vs. Teórica (λ = {lam})")
        ax.set_xlabel("x")
        ax.set_ylabel("Densidad de probabilidad f(x)")
        ax.set_xlim(0, float(datos["x_teorico"][-1]))
        ax.legend()
        ax.grid(alpha=0.3)

        ruta = os.path.join(self.directorio_salida, "02_exponencial_vs_teorica.png")
        fig.tight_layout()
        fig.savefig(ruta, dpi=150)
        print(f"Gráfica guardada en: {ruta}")
        if self.mostrar_graficas:
            plt.show()
        plt.close(fig)

    def mostrar_comparacion_estadisticas(self, stats: dict) -> None:
        """Muestra en consola la comparación entre estadísticas experimentales y teóricas."""
        print(f"\n--- 4. COMPARACIÓN DE MEDIDAS ESTADÍSTICAS (λ = {stats['lambda']}) ---")
        print(f"Media experimental:      {stats['media_experimental']:.6f}")
        print(f"Media teórica (1/λ):     {stats['media_teorica']:.6f}")
        print(f"Error porcentual media:  {stats['error_media_pct']:.2f}%")
        print("-" * 45)
        print(f"Varianza experimental:   {stats['varianza_experimental']:.6f}")
        print(f"Varianza teórica (1/λ²): {stats['varianza_teorica']:.6f}")
        print(f"Error porcentual var.:   {stats['error_varianza_pct']:.2f}%")

    def mostrar_experimento_lambdas(self, datos: dict) -> None:
        """Muestra la tabla comparativa y la gráfica para múltiples valores de λ."""
        print("\n--- 5. EXPERIMENTACIÓN CON DIFERENTES VALORES DE λ ---")
        tabla: list[dict] = datos["tabla"]
        encabezados = ["λ", "Media teórica", "Media experimental", "Varianza teórica", "Varianza experimental"]
        print(f"{encabezados[0]:<8}{encabezados[1]:>16}{encabezados[2]:>20}{encabezados[3]:>18}{encabezados[4]:>24}")
        print("-" * 86)
        for fila in tabla:
            print(
                f"{fila['λ']:<8.1f}{fila['Media teórica']:>16.4f}"
                f"{fila['Media experimental']:>20.4f}{fila['Varianza teórica']:>18.4f}"
                f"{fila['Varianza experimental']:>24.4f}"
            )

        ruta_csv = os.path.join(self.directorio_salida, "tabla_comparativa_lambdas.csv")
        with open(ruta_csv, "w", newline="", encoding="utf-8-sig") as archivo:
            escritor = csv.DictWriter(archivo, fieldnames=encabezados)
            escritor.writeheader()
            escritor.writerows(tabla)
        print(f"\nTabla guardada en: {ruta_csv}")

        colores = ["#2b6cb0", "#38a169", "#d69e2e"]
        fig, ax = plt.subplots(figsize=(9, 5.5))

        x_limite = 0.0
        for idx, lam in enumerate(datos["tasas"]):
            muestra = datos["muestras"][lam]
            color = colores[idx % len(colores)]
            x_limite = max(x_limite, float(np.percentile(muestra, 99)))
            ax.hist(
                muestra,
                bins=60,
                density=True,
                alpha=0.45,
                color=color,
                label=f"λ = {lam} (Media teo. = {1/lam:.2f})",
            )
            x_grid = np.linspace(0, float(np.percentile(muestra, 99)), 400)
            ax.plot(x_grid, lam * np.exp(-lam * x_grid), color=color, linewidth=2)

        ax.set_title("Comparación de Distribuciones Exponenciales para Distintos Valores de λ")
        ax.set_xlabel("x")
        ax.set_ylabel("Densidad de probabilidad f(x)")
        ax.set_xlim(0, min(x_limite, 12.0))
        ax.legend()
        ax.grid(alpha=0.3)

        ruta_img = os.path.join(self.directorio_salida, "03_comparacion_lambdas.png")
        fig.tight_layout()
        fig.savefig(ruta_img, dpi=150)
        print(f"Gráfica comparativa guardada en: {ruta_img}")
        if self.mostrar_graficas:
            plt.show()
        plt.close(fig)
