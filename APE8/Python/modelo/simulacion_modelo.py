"""Módulo Modelo (Python): Lógica matemática y estadística de la simulación.
"""

import numpy as np


class SimulacionModelo:
    """Gestiona la generación de variables aleatorias y cálculos estadísticos."""

    def __init__(self, n: int = 10000, semilla: int = 42):
        if n <= 0:
            raise ValueError("El tamaño de muestra N debe ser mayor que cero.")
        self.n: int = n
        self.semilla: int = semilla
        self._estado: int = (semilla ^ 0x5DEECE66D) & ((1 << 48) - 1)
        self.u: np.ndarray | None = None
        self.x_exp: np.ndarray | None = None
        self.lambda_actual: float = 0.5

    def _reiniciar_generador(self) -> None:
        """Reinicia el estado interno del generador congruencial lineal de 48 bits."""
        self._estado = (self.semilla ^ 0x5DEECE66D) & ((1 << 48) - 1)

    def _siguiente_uniforme(self) -> float:
        """Genera un número pseudoaleatorio U en [0, 1) idéntico al modelo en Java."""
        self._estado = (self._estado * 0x5DEECE66D + 0xB) & ((1 << 48) - 1)
        upper = self._estado >> 22
        self._estado = (self._estado * 0x5DEECE66D + 0xB) & ((1 << 48) - 1)
        lower = self._estado >> 21
        valor = ((upper << 27) + lower) / float(1 << 53)
        # Evita 1.0 exacto para prevenir log(0) en la transformada inversa
        return min(valor, 1.0 - 1e-16)

    def generar_uniformes(self) -> dict:
        """Algoritmo 1: Genera N números aleatorios U(0, 1) y calcula media y varianza."""
        self._reiniciar_generador()
        datos_u = [self._siguiente_uniforme() for _ in range(self.n)]
        self.u = np.array(datos_u, dtype=np.float64)

        media = float(np.mean(self.u))
        varianza = float(np.var(self.u, ddof=1))
        return {
            "n": self.n,
            "muestra": self.u,
            "media_experimental": media,
            "varianza_experimental": varianza,
            "media_teorica": 0.5,
            "varianza_teorica": 1.0 / 12.0,
        }

    def aplicar_transformada_inversa(self, lam: float = 0.5) -> dict:
        """Algoritmo 2: Aplica X = -ln(1 - U) / lambda."""
        if lam <= 0:
            raise ValueError("El parámetro lambda debe ser mayor que cero.")
        if self.u is None:
            self.generar_uniformes()

        self.lambda_actual = lam
        self.x_exp = -np.log(1.0 - self.u) / lam
        return {
            "lambda": lam,
            "muestra": self.x_exp,
            "primeros_10": self.x_exp[:10],
            "cantidad": int(len(self.x_exp)),
        }

    def calcular_densidad_teorica(self, x_vals: np.ndarray, lam: float) -> np.ndarray:
        """Calcula la función de densidad exponencial f(x) = lambda * exp(-lambda * x)."""
        if lam <= 0:
            raise ValueError("El parámetro lambda debe ser mayor que cero.")
        return lam * np.exp(-lam * x_vals)

    def obtener_datos_comparacion_distribucion(self, lam: float = 0.5) -> dict:
        """Algoritmo 3: Prepara la muestra exponencial y su curva de densidad teórica."""
        if self.x_exp is None or self.lambda_actual != lam:
            self.aplicar_transformada_inversa(lam)

        x_max = float(np.percentile(self.x_exp, 99.5))
        x_teorico = np.linspace(0.0, x_max, 500)
        y_teorico = self.calcular_densidad_teorica(x_teorico, lam)

        return {
            "lambda": lam,
            "muestra": self.x_exp,
            "x_teorico": x_teorico,
            "y_teorico": y_teorico,
        }

    def comparar_estadisticas(self, muestra: np.ndarray | None = None, lam: float | None = None) -> dict:
        """Algoritmo 4: Compara media y varianza experimentales vs. teóricas."""
        if lam is None:
            lam = self.lambda_actual
        if lam <= 0:
            raise ValueError("El parámetro lambda debe ser mayor que cero.")
        if muestra is None:
            if self.x_exp is None or self.lambda_actual != lam:
                self.aplicar_transformada_inversa(lam)
            muestra = self.x_exp

        media_exp = float(np.mean(muestra))
        varianza_exp = float(np.var(muestra, ddof=1))
        media_teo = 1.0 / lam
        varianza_teo = 1.0 / (lam ** 2)

        error_media = abs(media_exp - media_teo) / media_teo * 100.0
        error_varianza = abs(varianza_exp - varianza_teo) / varianza_teo * 100.0

        return {
            "lambda": lam,
            "media_teorica": media_teo,
            "media_experimental": media_exp,
            "error_media_pct": error_media,
            "varianza_teorica": varianza_teo,
            "varianza_experimental": varianza_exp,
            "error_varianza_pct": error_varianza,
        }

    def experimentar_lambdas(self, tasas: list[float] | None = None) -> dict:
        """Algoritmo 5: Genera muestras exponenciales y tabla comparativa para varios lambdas."""
        if tasas is None:
            tasas = [0.5, 1.0, 2.0]
        if self.u is None:
            self.generar_uniformes()

        muestras = {}
        filas = []
        for lam in tasas:
            if lam <= 0:
                raise ValueError(f"Lambda inválido ({lam}): debe ser mayor que cero.")
            x_lam = -np.log(1.0 - self.u) / lam
            muestras[lam] = x_lam
            stats = self.comparar_estadisticas(muestra=x_lam, lam=lam)
            filas.append(
                {
                    "λ": lam,
                    "Media teórica": round(stats["media_teorica"], 4),
                    "Media experimental": round(stats["media_experimental"], 4),
                    "Varianza teórica": round(stats["varianza_teorica"], 4),
                    "Varianza experimental": round(stats["varianza_experimental"], 4),
                }
            )

        return {
            "tasas": tasas,
            "muestras": muestras,
            "tabla": filas,
        }
