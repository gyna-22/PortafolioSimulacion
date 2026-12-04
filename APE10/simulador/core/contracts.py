"""Contratos compartidos de las distribuciones y sus resultados."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Final, Literal, Protocol, TypeAlias, runtime_checkable

import numpy as np
from numpy.random import Generator
from numpy.typing import NDArray

CANONICAL_IDS: Final = (
    "uniform",
    "beta",
    "erlang",
    "triangular",
    "exponential",
    "gamma",
    "poisson",
    "johnson",
    "normal",
)

SamplingMethod: TypeAlias = Literal["direct", "acceptance_rejection"]
ParameterValue: TypeAlias = int | float
Parameters: TypeAlias = dict[str, ParameterValue]
Samples: TypeAlias = NDArray[np.integer[Any] | np.floating[Any]]
DensityValues: TypeAlias = NDArray[np.floating[Any]]
DensityFunction: TypeAlias = Callable[[Samples], DensityValues]


class ParamValidationError(ValueError):
    """Indica parámetros inválidos con un mensaje en español."""


@dataclass(frozen=True)
class ParamSpec:
    """Describe un parámetro configurable, sus límites y su control numérico."""

    key: str
    label_es: str
    kind: Literal["float", "int"]
    default: ParameterValue
    min: ParameterValue | None
    max: ParameterValue | None
    min_exclusive: bool
    max_exclusive: bool
    step: ParameterValue
    help_es: str


@dataclass(frozen=True)
class Application:
    """Describe un ejemplo de uso de la distribución en Computación."""

    title_es: str
    description_es: str


@dataclass(frozen=True)
class DistributionInfo:
    """Reúne la descripción, las fórmulas, los parámetros y sus aplicaciones."""

    description_es: str
    pdf_latex: str
    mean_latex: str
    var_latex: str
    support_es: str
    param_meaning_es: dict[str, str]
    scipy_mapping: str
    defaults_justification_es: str
    applications: tuple[Application, ...]


@dataclass(frozen=True)
class TheoreticalStats:
    """Contiene la media, la varianza y la desviación estándar poblacionales."""

    mean: float
    variance: float
    std: float


@dataclass(frozen=True)
class ExperimentalStats:
    """Resume una muestra y conserva el ajuste usado al estimar la varianza.

    Con una observación, la varianza y la desviación estándar quedan ausentes.
    """

    n: int
    mean: float
    variance: float | None
    std: float | None
    ddof: int


@dataclass(frozen=True)
class Envelope:
    """Describe una propuesta de aceptación-rechazo y la cota M de f/g.

    El muestreador recibe el generador y el tamaño de lote. Los evaluadores
    devuelven densidad o masa, con el valor correspondiente por cada candidato.
    """

    name_es: str
    propose: Callable[[Generator, int], Samples]
    proposal_pdf: DensityFunction
    proposal_logpdf: DensityFunction
    M: float
    description_es: str


@dataclass(frozen=True)
class ARResult:
    """Conserva la muestra aceptada y los conteos hasta la última aceptación.

    Las tasas almacenadas son la proporción de propuestas aceptadas y 1/M.
    """

    n_target: int
    n_proposed: int
    n_accepted: int
    n_rejected: int
    rate_experimental: float
    rate_theoretical: float
    M: float
    envelope_name: str
    samples: Samples

    def __post_init__(self) -> None:
        """Comprueba que los conteos y la muestra corresponden al resultado."""
        if (
            self.n_target < 1
            or self.n_accepted != self.n_target
            or self.n_rejected < 0
            or self.n_proposed != self.n_accepted + self.n_rejected
        ):
            raise ValueError("Los conteos de aceptación-rechazo son incoherentes.")
        if self.samples.shape != (self.n_accepted,):
            raise ValueError("El arreglo de muestras debe contener todas las aceptaciones.")


@dataclass(frozen=True)
class SimulationResult:
    """Reúne una corrida, su procedencia y el resumen de sus muestras.

    Los consumidores tratan el arreglo de muestras y los parámetros como datos
    de solo lectura. En aceptación-rechazo se comparte el arreglo de ARResult.
    """

    dist_id: str
    params: Parameters
    n: int
    seed: int
    method: SamplingMethod
    samples: Samples
    theoretical: TheoreticalStats
    experimental: ExperimentalStats
    ar: ARResult | None

    def __post_init__(self) -> None:
        """Comprueba que la muestra y sus metadatos pertenecen a la corrida."""
        if self.n < 1 or self.samples.shape != (self.n,) or self.experimental.n != self.n:
            raise ValueError("El arreglo de muestras y su resumen deben corresponder a n.")

        if self.method == "direct":
            if self.ar is not None:
                raise ValueError("La generación directa no admite datos de aceptación-rechazo.")
        elif self.method == "acceptance_rejection":
            if self.ar is None or self.samples is not self.ar.samples:
                raise ValueError(
                    "La corrida de aceptación-rechazo debe conservar el mismo arreglo aceptado."
                )
        else:
            raise ValueError("El método de generación no está reconocido.")


@runtime_checkable
class Distribution(Protocol):
    """Interfaz estructural para distribuciones continuas y discretas."""

    id: str
    name_es: str
    kind: Literal["continuous", "discrete"]
    param_specs: tuple[ParamSpec, ...]
    info: DistributionInfo

    def defaults(self) -> Parameters:
        """Devuelve los parámetros predeterminados."""
        ...

    def validate(self, params: Parameters) -> None:
        """Lanza ParamValidationError si los parámetros no son válidos."""
        ...

    def sample(self, params: Parameters, n: int, rng: Generator) -> Samples:
        """Genera directamente un arreglo unidimensional con n valores."""
        ...

    def theoretical_stats(self, params: Parameters) -> TheoreticalStats:
        """Devuelve los momentos y la dispersión poblacionales."""
        ...

    def pdf(self, x: Samples, params: Parameters) -> DensityValues:
        """Evalúa la densidad continua o la masa discreta en cada punto."""
        ...

    def logpdf(self, x: Samples, params: Parameters) -> DensityValues:
        """Evalúa el logaritmo de la densidad o masa, con −∞ cuando vale cero."""
        ...

    def support(self, params: Parameters) -> tuple[float, float]:
        """Devuelve los extremos del soporte, con infinitos si es no acotado."""
        ...

    def acceptance_envelope(self, params: Parameters) -> Envelope | None:
        """Devuelve la propuesta válida o None cuando no está disponible."""
        ...
