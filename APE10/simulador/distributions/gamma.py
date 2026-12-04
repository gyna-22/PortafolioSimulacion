"""Distribución Gamma y su propuesta de aceptación-rechazo."""

from math import exp, inf, lgamma, log, sqrt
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


class GammaDistribution:
    """Implementa el contrato de probabilidad para la distribución Gamma."""

    id = "gamma"
    name_es = "Gamma"
    kind: Literal["continuous", "discrete"] = "continuous"
    param_specs: tuple[ParamSpec, ...] = (
        ParamSpec(
            key="k",
            label_es="Forma k",
            kind="float",
            default=2.5,
            min=MIN_POSITIVE_PARAM,
            max=100.0,
            min_exclusive=False,
            max_exclusive=False,
            step=0.1,
            help_es="Controla la forma de la distribución.",
        ),
        ParamSpec(
            key="theta",
            label_es="Escala θ",
            kind="float",
            default=2.0,
            min=MIN_POSITIVE_PARAM,
            max=100.0,
            min_exclusive=False,
            max_exclusive=False,
            step=0.1,
            help_es="Expresa la escala en unidades de tiempo.",
        ),
    )
    info = DistributionInfo(
        description_es="Modela duraciones continuas no negativas con forma y escala ajustables.",
        pdf_latex=r"f(x)=\frac{x^{k-1}e^{-x/\theta}}{\Gamma(k)\theta^k}",
        mean_latex=r"k\theta",
        var_latex=r"k\theta^2",
        support_es="[0, ∞)",
        param_meaning_es={spec.key: spec.help_es for spec in param_specs},
        scipy_mapping="scipy.stats.gamma(a=k, scale=theta)",
        defaults_justification_es="La forma no entera 2,5 distingue este caso del modelo Erlang.",
        applications=(
            Application(
                "Tiempo de procesamiento",
                "Modela duraciones asimétricas de operaciones de almacenamiento.",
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
        return rng.gamma(params["k"], params["theta"], size=n)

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

    def acceptance_envelope(self, params: Parameters) -> Envelope | None:
        """Devuelve la propuesta de aceptación-rechazo cuando es aplicable."""
        k = params["k"]
        if k < 1:
            return None

        scale = k * params["theta"]
        proposal = stats.expon(scale=scale)
        return Envelope(
            "Exponencial con la media de Gamma",
            lambda rng, size: rng.exponential(scale, size=size),
            proposal.pdf,
            proposal.logpdf,
            exp(k * log(k) + 1 - k - lgamma(k)),
            "La forma de al menos uno permite una cota finita para esta propuesta.",
        )

    @staticmethod
    def _scipy(params: Parameters):
        """Construye la distribución de referencia con los parámetros recibidos."""
        return stats.gamma(a=params["k"], scale=params["theta"])


DISTRIBUTION: Distribution = GammaDistribution()
