"""Distribución Uniforme y su propuesta de aceptación-rechazo."""

from math import sqrt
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
    ParamValidationError,
    Samples,
    TheoreticalStats,
)
from simulador.core.params import MIN_INTERVAL_WIDTH, validate_params


class UniformDistribution:
    """Implementa el contrato de probabilidad para la distribución Uniforme."""

    id = "uniform"
    name_es = "Uniforme"
    kind: Literal["continuous", "discrete"] = "continuous"
    param_specs: tuple[ParamSpec, ...] = (
        ParamSpec(
            key="a",
            label_es="Mínimo",
            kind="float",
            default=0.0,
            min=-1e6,
            max=1e6,
            min_exclusive=False,
            max_exclusive=False,
            step=1.0,
            help_es="Extremo inferior del intervalo.",
        ),
        ParamSpec(
            key="b",
            label_es="Máximo",
            kind="float",
            default=10.0,
            min=-1e6,
            max=1e6,
            min_exclusive=False,
            max_exclusive=False,
            step=1.0,
            help_es="Extremo superior del intervalo.",
        ),
    )
    info = DistributionInfo(
        description_es="Asigna la misma densidad a los valores del intervalo.",
        pdf_latex=r"f(x)=1/(b-a)",
        mean_latex=r"(a+b)/2",
        var_latex=r"(b-a)^2/12",
        support_es="[a, b]",
        param_meaning_es={spec.key: spec.help_es for spec in param_specs},
        scipy_mapping="scipy.stats.uniform(loc=a, scale=b-a)",
        defaults_justification_es="Un intervalo entero permite verificar los momentos a mano.",
        applications=(
            Application(
                "Jitter de reintentos",
                "Escalona los reintentos en un intervalo cuando se busca repartir la carga.",
            ),
        ),
    )

    def defaults(self) -> Parameters:
        """Devuelve una copia de los valores predeterminados."""
        return {spec.key: spec.default for spec in self.param_specs}

    def validate(self, params: Parameters) -> None:
        """Comprueba que los parámetros sean válidos para la simulación."""
        validate_params(self.param_specs, params)
        if float(params["b"]) - float(params["a"]) < MIN_INTERVAL_WIDTH:
            raise ParamValidationError("La anchura del intervalo debe ser al menos 10⁻⁶.")

    def sample(self, params: Parameters, n: int, rng: Generator) -> Samples:
        """Genera una muestra directa de tamaño n."""
        return rng.uniform(params["a"], params["b"], size=n)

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
        return float(params["a"]), float(params["b"])

    def acceptance_envelope(self, params: Parameters) -> Envelope:
        """Devuelve la propuesta de aceptación-rechazo."""
        proposal = self._scipy(params)
        return Envelope(
            "Uniforme en el intervalo",
            lambda rng, size: rng.uniform(params["a"], params["b"], size=size),
            proposal.pdf,
            proposal.logpdf,
            1.0,
            "La propuesta coincide con la densidad objetivo.",
        )

    @staticmethod
    def _scipy(params: Parameters):
        """Construye la distribución de referencia con los parámetros recibidos."""
        a, b = float(params["a"]), float(params["b"])
        return stats.uniform(loc=a, scale=b - a)


DISTRIBUTION: Distribution = UniformDistribution()
