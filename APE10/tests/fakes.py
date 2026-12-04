"""Dobles compartidos para trabajar con los contratos sin distribuciones reales."""

from math import e, inf, pi, sqrt
from typing import Literal

from numpy.random import Generator
from scipy import stats

from simulador.core.contracts import (
    Application,
    DensityValues,
    DistributionInfo,
    Envelope,
    Parameters,
    ParamSpec,
    ParamValidationError,
    Samples,
    TheoreticalStats,
)


class FakeDistribution:
    """Doble normal con propuesta de Laplace para probar consumidores del contrato."""

    name_es = "Normal de prueba"
    kind: Literal["continuous", "discrete"] = "continuous"
    param_specs: tuple[ParamSpec, ...] = (
        ParamSpec(
            key="mu",
            label_es="Media",
            kind="float",
            default=50.0,
            min=-1e6,
            max=1e6,
            min_exclusive=False,
            max_exclusive=False,
            step=1.0,
            help_es="Centro de la distribución de prueba.",
        ),
        ParamSpec(
            key="sigma",
            label_es="Desviación estándar",
            kind="float",
            default=10.0,
            min=1e-6,
            max=100.0,
            min_exclusive=False,
            max_exclusive=False,
            step=0.1,
            help_es="Dispersión de la distribución de prueba.",
        ),
    )
    info = DistributionInfo(
        description_es="Doble de una normal para pruebas de conformidad.",
        pdf_latex=r"f(x)=\frac{1}{\sigma\sqrt{2\pi}}e^{-(x-\mu)^2/(2\sigma^2)}",
        mean_latex=r"E[X]=\mu",
        var_latex=r"\mathrm{Var}(X)=\sigma^2",
        support_es="Números reales",
        param_meaning_es={"mu": "Media", "sigma": "Desviación estándar"},
        scipy_mapping="scipy.stats.norm(loc=mu, scale=sigma)",
        defaults_justification_es="Reproduce los parámetros de referencia de PLAN §5.3.",
        applications=(Application("Latencia", "Genera valores para una prueba de latencia."),),
    )

    def __init__(self, dist_id: str = "normal") -> None:
        """Permite ejercer el registro con distintos identificadores en las pruebas."""
        self.id = dist_id

    def defaults(self) -> Parameters:
        """Devuelve un diccionario nuevo con los parámetros de referencia."""
        return {spec.key: spec.default for spec in self.param_specs}

    def validate(self, params: Parameters) -> None:
        """Valida las dos entradas del doble con mensajes en español."""
        if params.keys() != self.defaults().keys():
            raise ParamValidationError("Los parámetros de prueba deben ser mu y sigma.")

        for spec in self.param_specs:
            value = params[spec.key]
            assert spec.min is not None and spec.max is not None
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not spec.min <= value <= spec.max
            ):
                raise ParamValidationError(f"El parámetro {spec.key} está fuera del rango válido.")

    def sample(self, params: Parameters, n: int, rng: Generator) -> Samples:
        """Genera una muestra de la normal de prueba con el generador recibido."""
        return rng.normal(params["mu"], params["sigma"], size=n)

    def theoretical_stats(self, params: Parameters) -> TheoreticalStats:
        """Devuelve los momentos de la normal mediante sus fórmulas cerradas."""
        sigma = float(params["sigma"])
        return TheoreticalStats(mean=float(params["mu"]), variance=sigma**2, std=sigma)

    def pdf(self, x: Samples, params: Parameters) -> DensityValues:
        """Evalúa la densidad normal de SciPy."""
        return stats.norm.pdf(x, loc=params["mu"], scale=params["sigma"])

    def logpdf(self, x: Samples, params: Parameters) -> DensityValues:
        """Evalúa la log-densidad normal de SciPy."""
        return stats.norm.logpdf(x, loc=params["mu"], scale=params["sigma"])

    def support(self, params: Parameters) -> tuple[float, float]:
        """Devuelve el soporte real sin cotas."""
        return -inf, inf

    def acceptance_envelope(self, params: Parameters) -> Envelope:
        """Ofrece la propuesta de Laplace con una cota analítica válida."""
        mu, sigma = params["mu"], params["sigma"]
        proposal = stats.laplace(loc=mu, scale=sigma)
        return Envelope(
            name_es="Laplace de prueba",
            propose=lambda rng, size: rng.laplace(mu, sigma, size=size),
            proposal_pdf=proposal.pdf,
            proposal_logpdf=proposal.logpdf,
            M=sqrt(2 * e / pi),
            description_es="Propuesta de Laplace con la misma ubicación y escala.",
        )
