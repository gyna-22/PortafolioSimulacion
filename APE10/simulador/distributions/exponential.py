"""Distribución Exponencial y su propuesta de aceptación-rechazo."""

from math import inf, sqrt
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


class ExponentialDistribution:
    """Implementa el contrato de probabilidad para la distribución Exponencial."""

    id = "exponential"
    name_es = "Exponencial"
    kind: Literal["continuous", "discrete"] = "continuous"
    param_specs: tuple[ParamSpec, ...] = (
        ParamSpec(
            key="lam",
            label_es="Tasa λ",
            kind="float",
            default=0.5,
            min=MIN_POSITIVE_PARAM,
            max=100.0,
            min_exclusive=False,
            max_exclusive=False,
            step=0.1,
            help_es="Número esperado de eventos por unidad de tiempo.",
        ),
    )
    info = DistributionInfo(
        description_es="Describe la espera entre eventos a tasa constante.",
        pdf_latex=r"f(x)=\lambda e^{-\lambda x}",
        mean_latex=r"1/\lambda",
        var_latex=r"1/\lambda^2",
        support_es="[0, ∞)",
        param_meaning_es={spec.key: spec.help_es for spec in param_specs},
        scipy_mapping="scipy.stats.expon(scale=1/lam)",
        defaults_justification_es="La tasa 0,5 produce una espera media de dos unidades de tiempo.",
        applications=(
            Application(
                "Llegadas a un servidor",
                "Modela el intervalo entre solicitudes de un proceso de Poisson.",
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
        return rng.exponential(1 / params["lam"], size=n)

    def theoretical_stats(self, params: Parameters) -> TheoreticalStats:
        """Calcula los momentos teóricos con los parámetros de la corrida."""
        mean, variance = self._scipy(params).stats(moments="mv")
        return TheoreticalStats(float(mean), float(variance), sqrt(variance))

    def pdf(self, x: Samples, params: Parameters) -> DensityValues:
        """Evalúa la densidad de probabilidad."""
        return self._scipy(params).pdf(x)

    def logpdf(self, x: Samples, params: Parameters) -> DensityValues:
        """Evalúa el logaritmo de la densidad de probabilidad."""
        return self._scipy(params).logpdf(x)

    def support(self, params: Parameters) -> tuple[float, float]:
        """Devuelve los extremos del soporte."""
        return 0.0, inf

    def acceptance_envelope(self, params: Parameters) -> Envelope:
        """Devuelve la propuesta de aceptación-rechazo."""
        scale = 2 / params["lam"]
        proposal = stats.expon(scale=scale)
        return Envelope(
            "Exponencial a la mitad de la tasa",
            lambda rng, size: rng.exponential(scale, size=size),
            proposal.pdf,
            proposal.logpdf,
            2.0,
            "La propuesta didáctica tiene una tasa de aceptación del 50 %.",
        )

    @staticmethod
    def _scipy(params: Parameters):
        """Construye la distribución de referencia con los parámetros recibidos."""
        return stats.expon(scale=1 / params["lam"])


DISTRIBUTION: Distribution = ExponentialDistribution()
