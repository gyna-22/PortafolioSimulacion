"""Distribución Normal y su propuesta de aceptación-rechazo."""

from math import e, inf, pi, sqrt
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


class NormalDistribution:
    """Implementa el contrato de probabilidad para la distribución Normal."""

    id = "normal"
    name_es = "Normal"
    kind: Literal["continuous", "discrete"] = "continuous"
    param_specs: tuple[ParamSpec, ...] = (
        ParamSpec(
            key="mu",
            label_es="Media μ",
            kind="float",
            default=50.0,
            min=-1e6,
            max=1e6,
            min_exclusive=False,
            max_exclusive=False,
            step=1.0,
            help_es="Centro de la distribución.",
        ),
        ParamSpec(
            key="sigma",
            label_es="Desviación σ",
            kind="float",
            default=10.0,
            min=MIN_POSITIVE_PARAM,
            max=100.0,
            min_exclusive=False,
            max_exclusive=False,
            step=0.1,
            help_es="Dispersión alrededor de la media.",
        ),
    )
    info = DistributionInfo(
        description_es="Modela valores simétricos alrededor de una media.",
        pdf_latex=r"f(x)=\frac{1}{\sigma\sqrt{2\pi}}e^{-(x-\mu)^2/(2\sigma^2)}",
        mean_latex=r"\mu",
        var_latex=r"\sigma^2",
        support_es="ℝ",
        param_meaning_es={spec.key: spec.help_es for spec in param_specs},
        scipy_mapping="scipy.stats.norm(loc=mu, scale=sigma)",
        defaults_justification_es="La media de 50 ms y la desviación de 10 ms modelan la latencia.",
        applications=(
            Application(
                "Latencia en milisegundos",
                "Aproxima variaciones simétricas alrededor del tiempo de respuesta habitual.",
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
        return rng.normal(params["mu"], params["sigma"], size=n)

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
        return -inf, inf

    def acceptance_envelope(self, params: Parameters) -> Envelope:
        """Devuelve la propuesta de aceptación-rechazo."""
        mu, sigma = params["mu"], params["sigma"]
        proposal = stats.laplace(loc=mu, scale=sigma)
        return Envelope(
            "Laplace con la misma ubicación y escala",
            lambda rng, size: rng.laplace(mu, sigma, size=size),
            proposal.pdf,
            proposal.logpdf,
            sqrt(2 * e / pi),
            "El cociente normal sobre Laplace se maximiza a una desviación de la media.",
        )

    @staticmethod
    def _scipy(params: Parameters):
        """Construye la distribución de referencia con los parámetros recibidos."""
        return stats.norm(loc=params["mu"], scale=params["sigma"])


DISTRIBUTION: Distribution = NormalDistribution()
