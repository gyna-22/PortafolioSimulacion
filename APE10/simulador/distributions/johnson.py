"""Distribución Johnson SU y su propuesta de aceptación-rechazo."""

from math import cosh, exp, inf, log, pi, sqrt
from typing import Literal

import numpy as np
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


class JohnsonSUDistribution:
    """Implementa el contrato de probabilidad para la distribución Johnson SU."""

    id = "johnson"
    name_es = "Johnson SU"
    kind: Literal["continuous", "discrete"] = "continuous"
    param_specs: tuple[ParamSpec, ...] = (
        ParamSpec(
            key="gamma",
            label_es="Forma γ",
            kind="float",
            default=-1.0,
            min=-10.0,
            max=10.0,
            min_exclusive=False,
            max_exclusive=False,
            step=0.1,
            help_es="Controla la asimetría.",
        ),
        ParamSpec(
            key="delta",
            label_es="Forma δ",
            kind="float",
            default=1.5,
            min=0.3,
            max=10.0,
            min_exclusive=False,
            max_exclusive=False,
            step=0.1,
            help_es="Controla el peso de las colas.",
        ),
        ParamSpec(
            key="xi",
            label_es="Ubicación ξ",
            kind="float",
            default=0.0,
            min=-1e6,
            max=1e6,
            min_exclusive=False,
            max_exclusive=False,
            step=1.0,
            help_es="Desplaza el centro de la distribución.",
        ),
        ParamSpec(
            key="lam",
            label_es="Escala λ",
            kind="float",
            default=1.0,
            min=MIN_POSITIVE_PARAM,
            max=100.0,
            min_exclusive=False,
            max_exclusive=False,
            step=0.1,
            help_es="Ajusta la escala de la transformación.",
        ),
    )
    info = DistributionInfo(
        description_es="Transforma una normal para ajustar asimetría y colas en el soporte real.",
        pdf_latex=(
            r"f(x)=\frac{\delta\,\phi(\gamma+\delta\operatorname{asinh}z)}{\lambda\sqrt{1+z^2}}"
            r",\quad z=(x-\xi)/\lambda"
        ),
        mean_latex=r"\xi-\lambda e^{1/(2\delta^2)}\sinh(\gamma/\delta)",
        var_latex=r"\frac{\lambda^2}{2}(e^{1/\delta^2}-1)(e^{1/\delta^2}\cosh(2\gamma/\delta)+1)",
        support_es="ℝ",
        param_meaning_es={spec.key: spec.help_es for spec in param_specs},
        scipy_mapping="scipy.stats.johnsonsu(a=gamma, b=delta, loc=xi, scale=lam)",
        defaults_justification_es="Las formas dan asimetría positiva y una envolvente válida.",
        applications=(
            Application(
                "Variación de latencia",
                "Representa desviaciones de latencia con colas más pesadas que las de una normal.",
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
        z = rng.standard_normal(n)
        return params["xi"] + params["lam"] * np.sinh((z - params["gamma"]) / params["delta"])

    def theoretical_stats(self, params: Parameters) -> TheoreticalStats:
        """Calcula los momentos teóricos con los parámetros de la corrida."""
        mean, variance = self._scipy(params).stats(moments="mv")
        return TheoreticalStats(float(mean), float(variance), sqrt(variance))

    def pdf(self, x: Samples, params: Parameters) -> DensityValues:
        """Evalúa la densidad de probabilidad."""
        return np.exp(self.logpdf(x, params))

    def logpdf(self, x: Samples, params: Parameters) -> DensityValues:
        """Evalúa el logaritmo de la densidad de probabilidad."""
        z = (x - params["xi"]) / params["lam"]
        delta = params["delta"]
        normal = params["gamma"] + delta * np.arcsinh(z)
        return (
            log(delta)
            - log(params["lam"])
            - 0.5 * log(2 * pi)
            - np.log(np.hypot(1, z))
            - 0.5 * normal**2
        )

    def support(self, params: Parameters) -> tuple[float, float]:
        """Devuelve los extremos del soporte."""
        return -inf, inf

    def acceptance_envelope(self, params: Parameters) -> Envelope | None:
        """Devuelve la propuesta de aceptación-rechazo cuando es aplicable."""
        gamma, delta = params["gamma"], params["delta"]
        bound = delta * sqrt(pi / 2) * exp(1 / (2 * delta**2)) * cosh(gamma / delta)
        if bound > 100:
            return None

        loc, scale = params["xi"], params["lam"]

        def proposal_logpdf(x: Samples) -> DensityValues:
            return -log(pi) - log(scale) - 2 * np.log(np.hypot(1, (x - loc) / scale))

        return Envelope(
            "Cauchy con la ubicación y escala objetivo",
            lambda rng, size: loc + scale * rng.standard_cauchy(size),
            lambda x: np.exp(proposal_logpdf(x)),
            proposal_logpdf,
            bound,
            "La suma de los máximos de dos parábolas proporciona la cota cerrada.",
        )

    @staticmethod
    def _scipy(params: Parameters):
        """Construye la distribución de referencia con los parámetros recibidos."""
        return stats.johnsonsu(
            params["gamma"], params["delta"], loc=params["xi"], scale=params["lam"]
        )


DISTRIBUTION: Distribution = JohnsonSUDistribution()
