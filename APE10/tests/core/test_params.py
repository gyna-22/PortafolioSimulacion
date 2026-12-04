"""Pruebas de validación de parámetros y de entradas de simulación."""

import numpy as np
import pytest

from simulador.core.contracts import ParamSpec, ParamValidationError
from simulador.core.params import validate_n, validate_params, validate_seed

SPECS = (
    ParamSpec("k", "Forma", "int", 3, 1, 50, False, False, 1, ""),
    ParamSpec("rate", "Tasa", "float", 1.0, 0.0, 10.0, True, True, 0.1, ""),
)


def test_parameter_values_at_inclusive_bounds_and_numpy_scalars():
    validate_params(SPECS, {"k": np.int64(1), "rate": np.float64(1.5)})
    validate_params(SPECS, {"k": 50, "rate": 1})


@pytest.mark.parametrize(
    "params",
    [
        {},
        {"k": 1, "rate": 1.0, "otro": 4},
        {"k": 1.0, "rate": 1.0},
        {"k": True, "rate": 1.0},
        {"k": 0, "rate": 1.0},
        {"k": 51, "rate": 1.0},
        {"k": 1, "rate": 0.0},
        {"k": 1, "rate": 10.0},
        {"k": 1, "rate": np.nan},
        {"k": 1, "rate": np.inf},
        {"k": 1, "rate": 10**400},
        {"k": 1, "rate": "1"},
        {"k": 1, "rate": np.bool_(True)},
    ],
)
def test_invalid_parameters_raise_the_shared_exception(params):
    with pytest.raises(ParamValidationError, match="parámetro|Parámetro"):
        validate_params(SPECS, params)


@pytest.mark.parametrize("n", [100, np.int64(1_000_000)])
def test_valid_sample_size(n):
    validate_n(n)


@pytest.mark.parametrize("n", [99, 1_000_001, True, 100.0, None])
def test_invalid_sample_size(n):
    with pytest.raises(ParamValidationError, match="muestras"):
        validate_n(n)


@pytest.mark.parametrize("seed", [0, np.uint64(42), 2**100])
def test_valid_seed(seed):
    validate_seed(seed)


@pytest.mark.parametrize("seed", [-1, False, 42.0, "42", np.nan])
def test_invalid_seed(seed):
    with pytest.raises(ParamValidationError, match="semilla"):
        validate_seed(seed)
