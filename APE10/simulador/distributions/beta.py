"""Distribución Beta y su propuesta de aceptación-rechazo."""

from math import exp, log1p, sqrt
from typing import Literal

from numpy.random import Generator
from scipy import stats
from scipy.special import betaln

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


class BetaDistribution:
    """Implementa el contrato de probabilidad para la distribución Beta."""

    id = "beta"
    name_es = "Beta"
    kind: Literal["continuous", "discrete"] = "continuous"
    param_specs: tuple[ParamSpec, ...] = (
        ParamSpec(
            key="alpha",
            label_es="Forma α",
            kind="float",
            default=2.0,
            min=MIN_POSITIVE_PARAM,
            max=100.0,
            min_exclusive=False,
            max_exclusive=False,
            step=0.1,
            help_es="Controla la forma cerca de cero.",
        ),
        ParamSpec(
            key="beta",
            label_es="Forma β",
            kind="float",
            default=5.0,
            min=MIN_POSITIVE_PARAM,
            max=100.0,
            min_exclusive=False,
            max_exclusive=False,
            step=0.1,
            help_es="Controla la forma cerca de uno.",
        ),
    )
    info = DistributionInfo(
        description_es="Modela proporciones continuas en el intervalo unitario.",
        pdf_latex=r"f(x)=\frac{x^{\alpha-1}(1-x)^{\beta-1}}{B(\alpha,\beta)}",
        mean_latex=r"\alpha/(\alpha+\beta)",
        var_latex=r"\alpha\beta/[(\alpha+\beta)^2(\alpha+\beta+1)]",
        support_es="[0, 1]",
        param_meaning_es={spec.key: spec.help_es for spec in param_specs},
        scipy_mapping="scipy.stats.beta(alpha, beta)",
        defaults_justification_es="Las formas 2 y 5 dan asimetría derecha y envolvente uniforme.",
        applications=(
            Application(
                "Aciertos de caché",
                "Representa la incertidumbre sobre la proporción de aciertos de caché.",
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
        return rng.beta(params["alpha"], params["beta"], size=n)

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
        return 0.0, 1.0

    def acceptance_envelope(self, params: Parameters) -> Envelope | None:
        """Devuelve la propuesta de aceptación-rechazo cuando es aplicable."""
        alpha, beta = params["alpha"], params["beta"]
        if alpha <= 1 or beta <= 1:
            return None

        # Evalúa la altura máxima sin redondear la moda interior a 0 o 1.
        a, b = alpha - 1, beta - 1
        log_peak = -a * log1p(b / a) - b * log1p(a / b) - betaln(alpha, beta)
        proposal = stats.uniform()
        return Envelope(
            "Uniforme unitaria",
            lambda rng, size: rng.uniform(size=size),
            proposal.pdf,
            proposal.logpdf,
            max(1.0, exp(log_peak)),
            "La densidad beta alcanza su máximo en la moda interior.",
        )

    @staticmethod
    def _scipy(params: Parameters):
        """Construye la distribución de referencia con los parámetros recibidos."""
        return stats.beta(params["alpha"], params["beta"])


DISTRIBUTION: Distribution = BetaDistribution()
