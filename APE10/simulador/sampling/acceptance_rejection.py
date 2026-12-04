"""Muestreo mediante aceptación-rechazo."""

from math import ceil, log
from numbers import Integral, Real
from typing import Final

import numpy as np
from numpy.random import Generator

from simulador.core.contracts import ARResult, DensityFunction, Envelope, Samples

MAX_BATCH_SIZE: Final = 65_536
_MAX_PROPOSALS_WITHOUT_ACCEPTANCE: Final = 65_536
_LOG_BOUND_TOLERANCE: Final = 1e-12


def run(envelope: Envelope, target_logpdf: DensityFunction, n: int, rng: Generator) -> ARResult:
    """Muestrea hasta la n-ésima aceptación y conserva los conteos de la corrida."""
    if isinstance(n, bool) or not isinstance(n, Integral) or n < 1:
        raise ValueError("La cantidad de muestras debe ser un entero positivo.")
    m = envelope.M
    if isinstance(m, bool) or not isinstance(m, Real) or not 1 <= m <= 100:
        raise ValueError("La cota M debe ser finita y estar entre 1 y 100.")

    n = int(n)
    log_m = log(m)
    n_accepted = 0
    n_proposed = 0
    without_acceptance = 0
    samples: Samples | None = None
    while n_accepted < n:
        remaining = n - n_accepted
        batch_size = min(MAX_BATCH_SIZE, ceil(1.2 * remaining * m) + 100)
        proposals = envelope.propose(rng, batch_size)
        if (
            proposals.shape != (batch_size,)
            or proposals.dtype.kind not in "iuf"
            or not np.all(np.isfinite(proposals))
        ):
            raise ValueError("La propuesta debe devolver un lote unidimensional real y finito.")
        if samples is None:
            samples = np.empty(n, dtype=proposals.dtype)
        elif samples.dtype != proposals.dtype:
            raise ValueError("La propuesta debe conservar el tipo de muestra entre lotes.")

        indices = _accepted_indices(proposals, envelope, target_logpdf, log_m, rng)
        without_acceptance = 0 if indices.size else without_acceptance + batch_size
        if without_acceptance >= _MAX_PROPOSALS_WITHOUT_ACCEPTANCE:
            raise ValueError("Demasiadas propuestas sin aceptar. Revisa la envolvente.")
        selected = indices[:remaining]
        samples[n_accepted : n_accepted + selected.size] = proposals[selected]
        n_accepted += selected.size
        n_proposed += int(selected[-1]) + 1 if n_accepted == n else batch_size

    assert samples is not None
    return ARResult(
        n_target=n,
        n_proposed=n_proposed,
        n_accepted=n_accepted,
        n_rejected=n_proposed - n_accepted,
        rate_experimental=n_accepted / n_proposed,
        rate_theoretical=1 / m,
        M=float(m),
        envelope_name=envelope.name_es,
        samples=samples,
    )


def _accepted_indices(
    proposals: Samples,
    envelope: Envelope,
    target_logpdf: DensityFunction,
    log_m: float,
    rng: Generator,
) -> np.ndarray:
    """Comprueba la envolvente y decide la aceptación en escala logarítmica."""
    log_proposal = envelope.proposal_logpdf(proposals)
    if log_proposal.shape != proposals.shape or not np.all(np.isfinite(log_proposal)):
        raise ValueError("Las muestras generadas son incompatibles con la propuesta.")

    log_target = target_logpdf(proposals)
    if log_target.shape != proposals.shape or not np.all(
        np.isfinite(log_target) | np.isneginf(log_target)
    ):
        raise ValueError("La log-densidad o log-masa objetivo contiene valores indefinidos.")

    log_ratio = log_target - log_proposal - log_m
    if np.any(log_ratio > _LOG_BOUND_TOLERANCE):
        raise ValueError("La cota M es insuficiente para una propuesta evaluada.")

    with np.errstate(divide="ignore"):
        log_uniform = np.log(rng.random(proposals.size))
    return np.flatnonzero(log_uniform < log_ratio)
