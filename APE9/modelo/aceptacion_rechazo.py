import numpy as np

class ModeloAceptacionRechazo:
    """
    Modelo matemático para el método de Aceptación-Rechazo de Von Neumann.
    Implementa la distribución principal f(x) = 2x y la complementaria f(x) = 3x^2 en [0, 1].
    """

    def __init__(self, tipo_distribucion="principal"):
        self.tipo_distribucion = tipo_distribucion
        if tipo_distribucion == "principal":
            # f(x) = 2x, g(x) = 1 en [0, 1], M = 2
            self.M = 2.0
            self.eficiencia_teorica = (1.0 / self.M) * 100.0  # 50.0%
        elif tipo_distribucion == "complementaria":
            # f(x) = 3x^2, g(x) = 1 en [0, 1], M = 3
            self.M = 3.0
            self.eficiencia_teorica = (1.0 / self.M) * 100.0  # 33.33%
        else:
            raise ValueError("Tipo de distribución no soportado. Use 'principal' o 'complementaria'.")

    def f(self, x):
        """Función de densidad de probabilidad objetivo f(x)."""
        if self.tipo_distribucion == "principal":
            return 2.0 * x
        else:
            return 3.0 * (x ** 2)

    def g(self, x):
        """Función de densidad de probabilidad propuesta g(x) = Uniforme(0, 1)."""
        return 1.0

    def simular(self, n_candidatos, semilla=None):
        """
        Ejecuta el algoritmo de aceptación-rechazo para N candidatos.
        Retorna un diccionario con los resultados de la simulación.
        """
        if semilla is not None:
            np.random.seed(semilla)

        aceptados_x = []
        aceptados_u = []
        rechazados_x = []
        rechazados_u = []

        for _ in range(n_candidatos):
            # 5.1 Generar X aleatorio entre 0 y 1 (desde g(x) = 1)
            x = np.random.uniform(0.0, 1.0)
            # 5.2 Generar U aleatorio entre 0 y 1
            u = np.random.uniform(0.0, 1.0)

            # 5.3 y 5.4 Calcular f(X) y g(X)
            fx = self.f(x)
            gx = self.g(x)

            # 5.5 Calcular R = f(X) / (M * g(X))
            r = fx / (self.M * gx)

            # 5.6 Criterio de aceptación: U <= R
            if u <= r:
                aceptados_x.append(x)
                aceptados_u.append(u)
            else:
                rechazados_x.append(x)
                rechazados_u.append(u)

        na = len(aceptados_x)
        nr = len(rechazados_x)
        eficiencia_exp = (na / n_candidatos) * 100.0

        return {
            "N": n_candidatos,
            "aceptados": na,
            "rechazados": nr,
            "eficiencia_experimental": eficiencia_exp,
            "eficiencia_teorica": self.eficiencia_teorica,
            "M": self.M,
            "tipo": self.tipo_distribucion,
            "datos_aceptados_x": np.array(aceptados_x),
            "datos_aceptados_u": np.array(aceptados_u),
            "datos_rechazados_x": np.array(rechazados_x),
            "datos_rechazados_u": np.array(rechazados_u)
        }
