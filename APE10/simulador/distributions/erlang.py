"""Distribución Erlang y su propuesta de aceptación-rechazo."""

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


class ErlangDistribution:
    """Implementa el contrato de probabilidad para la distribución Erlang."""

    id = "erlang"
    name_es = "Erlang"
    kind: Literal["continuous", "discrete"] = "continuous"
    param_specs: tuple[ParamSpec, ...] = (
        ParamSpec(
            key="k",
            label_es="Número de etapas",
            kind="int",
            default=3,
            min=1,
            max=50,
            min_exclusive=False,
            max_exclusive=False,
            step=1,
            help_es="Cantidad entera de etapas independientes.",
        ),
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
            help_es="Frecuencia media por etapa.",
        ),
    )
    info = DistributionInfo(
        description_es="Modela la suma de tiempos exponenciales independientes.",
        pdf_latex=r"f(x)=\frac{\lambda^k x^{k-1}e^{-\lambda x}}{(k-1)!}",
        mean_latex=r"k/\lambda",
        var_latex=r"k/\lambda^2",
        support_es="[0, ∞)",
        param_meaning_es={spec.key: spec.help_es for spec in param_specs},
        scipy_mapping="scipy.stats.erlang(a=k, scale=1/lam)",
        defaults_justification_es="Tres etapas a tasa 0,5 ilustran una secuencia de esperas.",
        applications=(
            Application(
                "Petición en varias etapas",
                "Modela el tiempo total de una secuencia de verificaciones con igual tasa.",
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
        return rng.gamma(shape=params["k"], scale=1 / params["lam"], size=n)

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
        k = params["k"]
        scale = k / params["lam"]
        proposal = stats.expon(scale=scale)
        return Envelope(
            "Exponencial con la media de Erlang",
            lambda rng, size: rng.exponential(scale, size=size),
            proposal.pdf,
            proposal.logpdf,
            exp(k * log(k) + 1 - k - lgamma(k)),
            "La cota se alcanza en la media de Erlang para más de una etapa.",
        )

    @staticmethod
    def _scipy(params: Parameters):
        """Construye la distribución de referencia con los parámetros recibidos."""
        return stats.erlang(a=params["k"], scale=1 / params["lam"])


DISTRIBUTION: Distribution = ErlangDistribution()
