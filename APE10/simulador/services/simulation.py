"""Servicio de simulación individual."""

from numbers import Integral
from typing import Final

from numpy.random import Generator

from simulador.core.contracts import (
    ARResult,
    Distribution,
    Envelope,
    Parameters,
    ParamValidationError,
    Samples,
    SamplingMethod,
    SimulationResult,
)
from simulador.core.params import validate_n, validate_seed
from simulador.core.seeds import ACCEPTANCE_REJECTION_STREAM, DIRECT_STREAM, make_rng
from simulador.sampling.acceptance_rejection import run
from simulador.stats.engine import summarize

METHOD_LABELS: Final[dict[SamplingMethod, str]] = {
    "direct": "Generación directa",
    "acceptance_rejection": "Aceptación-rechazo",
}
_ENVELOPE_UNAVAILABLE: Final = {
    "beta": "La propuesta uniforme requiere α y β mayores que 1.",
    "gamma": "La propuesta exponencial requiere una forma k de al menos 1.",
    "johnson": "Con esta configuración la cota de Cauchy supera el límite M = 100.",
}


def prepare_sampling(
    dist: Distribution, params: Parameters, method: SamplingMethod
) -> Envelope | None:
    """Valida los parámetros y resuelve la envolvente del método solicitado."""
    if not isinstance(method, str) or method not in METHOD_LABELS:
        raise ParamValidationError("Selecciona un método de generación válido.")
    dist.validate(params)
    if method == "direct":
        return None

    envelope = dist.acceptance_envelope(params)
    if envelope is None:
        reason = _ENVELOPE_UNAVAILABLE.get(dist.id, "")
        raise ParamValidationError(
            f"{dist.name_es} no tiene una envolvente para estos parámetros. {reason}".strip()
        )
    return envelope


def draw_sample(
    dist: Distribution, params: Parameters, n: int, rng: Generator, envelope: Envelope | None
) -> tuple[Samples, ARResult | None]:
    """Genera una muestra con la preparación validada y el flujo recibido."""
    if envelope is None:
        return dist.sample(params, n, rng), None

    ar = run(envelope, lambda x: dist.logpdf(x, params), n, rng)
    return ar.samples, ar


def run_simulation(
    dist: Distribution,
    params: Parameters,
    n: int,
    seed: int,
    *,
    method: SamplingMethod = "direct",
) -> SimulationResult:
    """Genera y resume una única muestra conservando sus parámetros y procedencia."""
    validate_n(n)
    validate_seed(seed)
    envelope = prepare_sampling(dist, params, method)
    params = {
        key: int(value) if isinstance(value, Integral) else float(value)
        for key, value in params.items()
    }
    n, seed = int(n), int(seed)
    stream = DIRECT_STREAM if envelope is None else ACCEPTANCE_REJECTION_STREAM
    samples, ar = draw_sample(dist, params, n, make_rng(seed, dist.id, stream), envelope)

    return SimulationResult(
        dist_id=dist.id,
        params=params,
        n=n,
        seed=seed,
        method=method,
        samples=samples,
        theoretical=dist.theoretical_stats(params),
        experimental=summarize(samples),
        ar=ar,
    )
