"""Registro de distribuciones disponibles."""

from importlib import import_module
from pkgutil import iter_modules

from simulador import distributions
from simulador.core.contracts import CANONICAL_IDS, Distribution, DistributionInfo, ParamSpec


def get_all(*, require_complete: bool = False) -> dict[str, Distribution]:
    """Descubre las distribuciones presentes y las devuelve en el orden de la guía.

    El modo completo indica los identificadores faltantes. Los errores de
    importación se propagan con su traza original.
    """
    found: dict[str, Distribution] = {}
    for module_info in iter_modules(distributions.__path__, f"{distributions.__name__}."):
        module = import_module(module_info.name)
        exports = vars(module)
        if "DISTRIBUTION" not in exports:
            continue

        distribution = _validate_export(exports["DISTRIBUTION"], module_info.name)
        dist_id = distribution.id
        if dist_id not in CANONICAL_IDS:
            raise ValueError(f"{module_info.name}: identificador desconocido {dist_id!r}.")
        if dist_id in found:
            raise ValueError(f"{module_info.name}: identificador duplicado {dist_id!r}.")
        found[dist_id] = distribution

    if require_complete:
        missing = [dist_id for dist_id in CANONICAL_IDS if dist_id not in found]
        if missing:
            raise ValueError(f"Faltan distribuciones canónicas: {', '.join(missing)}.")

    return {dist_id: found[dist_id] for dist_id in CANONICAL_IDS if dist_id in found}


def get(dist_id: str) -> Distribution:
    """Devuelve la distribución solicitada o lanza KeyError si no está registrada."""
    return get_all()[dist_id]


def _validate_export(candidate: object, module_name: str) -> Distribution:
    """Comprueba la estructura, los metadatos y la disponibilidad de métodos."""
    error = f"{module_name}: DISTRIBUTION no cumple el contrato Distribution."
    if isinstance(candidate, type) or not isinstance(candidate, Distribution):
        raise TypeError(error)

    methods = (
        candidate.defaults,
        candidate.validate,
        candidate.sample,
        candidate.theoretical_stats,
        candidate.pdf,
        candidate.logpdf,
        candidate.support,
        candidate.acceptance_envelope,
    )
    if (
        not isinstance(candidate.id, str)
        or not isinstance(candidate.name_es, str)
        or candidate.kind not in ("continuous", "discrete")
        or not isinstance(candidate.param_specs, tuple)
        or not all(isinstance(spec, ParamSpec) for spec in candidate.param_specs)
        or not isinstance(candidate.info, DistributionInfo)
        or not all(callable(method) for method in methods)
    ):
        raise TypeError(error)

    return candidate
