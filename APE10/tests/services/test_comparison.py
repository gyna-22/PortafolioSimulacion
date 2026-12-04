"""Pruebas de integración para las dos tablas y los métodos de generación."""

import numpy as np
import pytest

from simulador.core.contracts import CANONICAL_IDS, ParamValidationError
from simulador.core.registry import get
from simulador.services import comparison
from simulador.stats.engine import summarize


@pytest.mark.parametrize("method", ["direct", "acceptance_rejection"])
def test_run_all_and_exact_guide_columns(method):
    results = comparison.run_all(100, 42, method=method)
    guide = comparison.guide_table(results)
    extended = comparison.extended_table(results)

    assert tuple(result.dist_id for result in results) == CANONICAL_IDS
    assert list(guide.columns) == [
        "Distribución",
        "Media teórica",
        "Media experimental",
        "Varianza teórica",
        "Varianza experimental",
    ]
    assert guide.equals(extended[list(guide.columns)])
    assert all(result.experimental == summarize(result.samples) for result in results)
    assert all(result.method == method for result in results)
    assert list(guide["Distribución"]) == [get(dist_id).name_es for dist_id in CANONICAL_IDS]
    assert extended["Semilla"].tolist() == ["42"] * 9
    if method == "direct":
        assert extended["Tasa experimental (%)"].isna().all()
    else:
        np.testing.assert_allclose(
            extended["Tasa teórica (1/M) (%)"],
            [100 * result.ar.rate_theoretical for result in results],
        )
        np.testing.assert_allclose(
            extended["Diferencia frente al 50 % (pp)"], extended["Tasa experimental (%)"] - 50
        )
        assert extended["Propuestas"].tolist() == [result.ar.n_proposed for result in results]


def test_official_configuration_uses_accepted_samples_and_default_parameters():
    results = comparison.run_all(10_000, 42, method="acceptance_rejection")
    assert all(result.n == 10_000 and result.seed == 42 for result in results)
    assert all(result.params == get(result.dist_id).defaults() for result in results)
    assert all(result.samples is result.ar.samples for result in results)


def test_comparison_checks_all_envelopes_before_any_simulation(monkeypatch):
    def unexpected_simulation(*args, **kwargs):
        pytest.fail("Se inició la simulación antes de verificar todas las envolventes.")

    monkeypatch.setattr(comparison, "run_simulation", unexpected_simulation)
    with pytest.raises(ParamValidationError, match="Beta.*envolvente"):
        comparison.run_all(100, 42, {"beta": {"alpha": 0.5}}, method="acceptance_rejection")


def test_comparison_overrides_merge_with_defaults_and_reject_unknown_ids():
    results = comparison.run_all(100, 0, {"normal": {"mu": 8}})
    assert results[-1].params == {"mu": 8, "sigma": 10}
    with pytest.raises(ParamValidationError, match="desconocida"):
        comparison.run_all(100, 0, {"desconocida": {}})
