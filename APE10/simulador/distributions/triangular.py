"""Distribución Triangular y su propuesta de aceptación-rechazo."""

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


class TriangularDistribution:
    """Implementa el contrato de probabilidad para la distribución Triangular."""

    id = "triangular"
    name_es = "Triangular"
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
            key="c",
            label_es="Moda",
            kind="float",
            default=3.0,
            min=-1e6,
            max=1e6,
            min_exclusive=False,
            max_exclusive=False,
            step=1.0,
            help_es="Valor de mayor densidad, incluidos los extremos.",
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
        description_es="Modela un valor acotado mediante el mínimo, la moda y el máximo.",
        pdf_latex=(
            r"f(x)=\begin{cases}\frac{2(x-a)}{(b-a)(c-a)} & a\le x<c\text{ o }x=c=b\\"
            r"\frac{2(b-x)}{(b-a)(b-c)} & c\le x\le b,\ c<b\\"
            r"0 & x\notin[a,b]\end{cases}"
        ),
        mean_latex=r"(a+b+c)/3",
        var_latex=r"((a-b)^2+(a-c)^2+(b-c)^2)/36",
        support_es="[a, b], con c en [a, b]",
        param_meaning_es={spec.key: spec.help_es for spec in param_specs},
        scipy_mapping="scipy.stats.triang(c=(c-a)/(b-a), loc=a, scale=b-a)",
        defaults_justification_es="La moda desplazada da una estimación asimétrica de tres puntos.",
        applications=(
            Application(
                "Duración de una tarea",
                "Estima el tiempo de un trabajo con un mínimo, un máximo y el valor más probable.",
            ),
        ),
    )

    def defaults(self) -> Parameters:
        """Devuelve una copia de los valores predeterminados."""
        return {spec.key: spec.default for spec in self.param_specs}

    def validate(self, params: Parameters) -> None:
        """Comprueba que los parámetros sean válidos para la simulación."""
        validate_params(self.param_specs, params)
        a, c, b = map(float, (params["a"], params["c"], params["b"]))
        if b - a < MIN_INTERVAL_WIDTH:
            raise ParamValidationError("La anchura del intervalo debe ser al menos 10⁻⁶.")
        if not a <= c <= b:
            raise ParamValidationError("La moda debe quedar entre el mínimo y el máximo.")

    def sample(self, params: Parameters, n: int, rng: Generator) -> Samples:
        """Genera una muestra directa de tamaño n."""
        return rng.triangular(params["a"], params["c"], params["b"], size=n)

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
        a, b = float(params["a"]), float(params["b"])
        proposal = stats.uniform(loc=a, scale=b - a)
        return Envelope(
            "Uniforme en el intervalo",
            lambda rng, size: rng.uniform(a, b, size=size),
            proposal.pdf,
            proposal.logpdf,
            2.0,
            "La altura máxima de la triangular es dos veces la densidad uniforme.",
        )

    @staticmethod
    def _scipy(params: Parameters):
        """Construye la distribución de referencia con los parámetros recibidos."""
        a, c, b = map(float, (params["a"], params["c"], params["b"]))
        return stats.triang(c=(c - a) / (b - a), loc=a, scale=b - a)


DISTRIBUTION: Distribution = TriangularDistribution()
