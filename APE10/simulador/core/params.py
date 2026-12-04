"""Validación de los parámetros de simulación."""

from collections.abc import Mapping
from numbers import Integral, Real
from sys import float_info

from simulador.core.contracts import Parameters, ParamSpec, ParamValidationError

MIN_INTERVAL_WIDTH = 1e-6
MIN_POSITIVE_PARAM = 1e-6


def validate_params(param_specs: tuple[ParamSpec, ...], params: Parameters) -> None:
    """Valida las claves, los tipos y los límites de los parámetros declarados."""
    if not isinstance(params, Mapping):
        raise ParamValidationError("Los parámetros deben indicarse mediante pares clave y valor.")

    expected = {spec.key for spec in param_specs}
    missing = expected - params.keys()
    if missing:
        raise ParamValidationError(f"Faltan parámetros: {', '.join(sorted(missing))}.")
    unexpected = params.keys() - expected
    if unexpected:
        names = ", ".join(sorted(map(str, unexpected)))
        raise ParamValidationError(f"Parámetros desconocidos: {names}.")

    for spec in param_specs:
        value = params[spec.key]
        numeric_type = Integral if spec.kind == "int" else Real
        if isinstance(value, bool) or not isinstance(value, numeric_type):
            kind = "entero" if spec.kind == "int" else "real"
            raise ParamValidationError(f"El parámetro {spec.label_es} debe ser {kind}.")
        if not -float_info.max <= value <= float_info.max:
            raise ParamValidationError(f"El parámetro {spec.label_es} debe ser finito.")
        _validate_bounds(spec, value)


def _validate_bounds(spec: ParamSpec, value: float) -> None:
    """Aplica los límites inclusivos o exclusivos de un parámetro."""
    if spec.min is not None and (value < spec.min or spec.min_exclusive and value == spec.min):
        relation = "mayor que" if spec.min_exclusive else "mayor o igual que"
        raise ParamValidationError(f"El parámetro {spec.label_es} debe ser {relation} {spec.min}.")
    if spec.max is not None and (value > spec.max or spec.max_exclusive and value == spec.max):
        relation = "menor que" if spec.max_exclusive else "menor o igual que"
        raise ParamValidationError(f"El parámetro {spec.label_es} debe ser {relation} {spec.max}.")


def validate_n(n: int) -> None:
    """Exige el intervalo de tamaños configurable en la aplicación."""
    if isinstance(n, bool) or not isinstance(n, Integral) or not 100 <= n <= 1_000_000:
        raise ParamValidationError(
            "La cantidad de muestras debe ser entera y estar entre 100 y 1 000 000."
        )


def validate_seed(seed: int) -> None:
    """Acepta una semilla entera no negativa sin limitar su precisión."""
    if isinstance(seed, bool) or not isinstance(seed, Integral) or seed < 0:
        raise ParamValidationError("La semilla debe ser un entero no negativo.")
