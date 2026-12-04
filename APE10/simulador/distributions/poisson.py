"""Distribución Poisson y su propuesta de aceptación-rechazo."""

from math import exp, floor, inf, sqrt
from typing import Literal

from numpy.random import Generator
from scipy import stats

from simulador.core.contracts import (
    Application,
    DensityValues,
    Distribution,
    DistributionInfo,
    Envelope,
    Parameters,
    ParamSpec,
    Samples,
    TheoreticalStats,
)
from simulador.core.params import MIN_POSITIVE_PARAM, validate_params


class PoissonDistribution:
    """Implementa el contrato de probabilidad para la distribución Poisson."""

    id = "poisson"
    name_es = "Poisson"
    kind: Literal["continuous", "discrete"] = "discrete"
    param_specs: tuple[ParamSpec, ...] = (
        ParamSpec(
            key="lam",
            label_es="Intensidad λ",
            kind="float",
            default=4.0,
            min=MIN_POSITIVE_PARAM,
            max=1_000.0,
            min_exclusive=False,
            max_exclusive=False,
            step=0.1,
            help_es="Conteo esperado por intervalo.",
        ),
    )
    info = DistributionInfo(
        description_es="Cuenta eventos independientes a tasa constante en un intervalo.",
        pdf_latex=r"P(X=k)=e^{-\lambda}\lambda^k/k!",
        mean_latex=r"\lambda",
        var_latex=r"\lambda",
        support_es="Enteros no negativos",
        param_meaning_es={spec.key: spec.help_es for spec in param_specs},
        scipy_mapping="scipy.stats.poisson(mu=lam)",
        defaults_justification_es="Con cuatro llegadas promedio se aprecia la asimetría.",
        applications=(
            Application(
                "Carga de un servicio",
                "Estima el número de llegadas en intervalos de duración fija.",
            ),
        ),
    )

    def defaults(self) -> Parameters:
        """Devuelve una copia de los valores predeterminados."""
        return {spec.key: spec.default for spec in self.param_specs}

    def validate(self, params: Parameters) -> None:
        """Comprueba que los parámetros sean válidos para la simulación."""
        validate_params(self.param_specs, params)

    def sample(self, params: Parameters, n: int, rng: Generator) -> Samples:
        """Genera una muestra directa de tamaño n."""
        return rng.poisson(params["lam"], size=n)

    def theoretical_stats(self, params: Parameters) -> TheoreticalStats:
        """Calcula los momentos teóricos con los parámetros de la corrida."""
        mean, variance = self._scipy(params).stats(moments="mv")
        return TheoreticalStats(float(mean), float(variance), sqrt(variance))

    def pdf(self, x: Samples, params: Parameters) -> DensityValues:
        """Evalúa la masa de probabilidad."""
        return self._scipy(params).pmf(x)

    def logpdf(self, x: Samples, params: Parameters) -> DensityValues:
        """Evalúa el logaritmo de la masa de probabilidad."""
        return self._scipy(params).logpmf(x)

    def support(self, params: Parameters) -> tuple[float, float]:
        """Devuelve los extremos del soporte."""
        return 0.0, inf

    def acceptance_envelope(self, params: Parameters) -> Envelope:
        """Devuelve la propuesta de aceptación-rechazo."""
        lam = params["lam"]
        probability = 1 / (lam + 1)
        mode = floor(lam) + 1
        proposal = stats.geom(probability, loc=-1)
        # Emplea las mismas log-masas que el motor en el máximo y sus vecinos.
        candidates = [mode - 1, mode, mode + 1]
        log_ratios = self._scipy(params).logpmf(candidates) - proposal.logpmf(candidates)
        return Envelope(
            "Geométrica en enteros no negativos",
            lambda rng, size: rng.geometric(probability, size=size) - 1,
            proposal.pmf,
            proposal.logpmf,
            max(1.0, exp(float(log_ratios.max()))),
            "El cociente de masas alcanza su máximo en ⌊λ⌋ + 1.",
        )

    @staticmethod
    def _scipy(params: Parameters):
        """Construye la distribución de referencia con los parámetros recibidos."""
        return stats.poisson(mu=params["lam"])


DISTRIBUTION: Distribution = PoissonDistribution()
