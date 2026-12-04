"""Prueba el autodescubrimiento con módulos importados desde un directorio temporal."""

import sys
from types import ModuleType

import pytest

from simulador.core import registry
from simulador.core.contracts import CANONICAL_IDS


@pytest.fixture
def temporary_package(tmp_path, monkeypatch):
    package = ModuleType("test_registry_distributions")
    package.__path__ = [str(tmp_path)]
    monkeypatch.setitem(sys.modules, package.__name__, package)
    monkeypatch.setattr(registry, "distributions", package, raising=False)

    yield tmp_path

    for path in tmp_path.glob("*.py"):
        sys.modules.pop(f"{package.__name__}.{path.stem}", None)


def write_distribution(directory, module_name, dist_id):
    (directory / f"{module_name}.py").write_text(
        f"from fakes import FakeDistribution\nDISTRIBUTION = FakeDistribution({dist_id!r})\n",
        encoding="utf-8",
    )


def test_partial_registry_omits_placeholders_and_uses_canonical_order(temporary_package):
    write_distribution(temporary_package, "a_normal", "normal")
    write_distribution(temporary_package, "z_beta", "beta")
    (temporary_package / "provisional.py").write_text('"""Módulo provisional."""', encoding="utf-8")

    loaded = registry.get_all()

    assert tuple(loaded) == ("beta", "normal")
    assert registry.get("normal") is loaded["normal"]


def test_partial_registry_can_be_empty_and_lookup_raises_for_missing_id(temporary_package):
    assert registry.get_all() == {}
    with pytest.raises(KeyError, match="uniform"):
        registry.get("uniform")


def test_partial_registry_discovers_new_modules_on_a_later_call(temporary_package):
    assert registry.get_all() == {}
    write_distribution(temporary_package, "new_module", "uniform")

    assert tuple(registry.get_all()) == ("uniform",)


def test_complete_registry_lists_all_missing_ids_in_canonical_order(temporary_package):
    write_distribution(temporary_package, "middle", "gamma")

    missing = ", ".join(dist_id for dist_id in CANONICAL_IDS if dist_id != "gamma")
    with pytest.raises(ValueError, match=missing):
        registry.get_all(require_complete=True)


def test_complete_registry_accepts_all_canonical_ids(temporary_package):
    for index, dist_id in enumerate(reversed(CANONICAL_IDS)):
        write_distribution(temporary_package, f"dist_{index}", dist_id)

    assert tuple(registry.get_all(require_complete=True)) == CANONICAL_IDS


def test_registry_rejects_duplicate_ids(temporary_package):
    write_distribution(temporary_package, "first", "normal")
    write_distribution(temporary_package, "second", "normal")

    with pytest.raises(ValueError, match="duplicado.*normal"):
        registry.get_all()


def test_registry_rejects_unknown_ids(temporary_package):
    write_distribution(temporary_package, "other", "desconocida")

    with pytest.raises(ValueError, match="desconocido.*desconocida"):
        registry.get_all()


@pytest.mark.parametrize(
    "module_code",
    [
        "DISTRIBUTION = None",
        "DISTRIBUTION = object()",
        "from fakes import FakeDistribution\nDISTRIBUTION = FakeDistribution()\n"
        "DISTRIBUTION.logpdf = 0",
        "from fakes import FakeDistribution\nDISTRIBUTION = FakeDistribution()\n"
        "DISTRIBUTION.kind = 'otro'",
        "from fakes import FakeDistribution\nDISTRIBUTION = FakeDistribution()\n"
        "DISTRIBUTION.id = []",
        "from fakes import FakeDistribution\nclass Uninstantiated(FakeDistribution):\n"
        "    id = 'normal'\nDISTRIBUTION = Uninstantiated",
    ],
    ids=["none", "missing-members", "not-callable", "bad-kind", "bad-id-type", "class-export"],
)
def test_explicit_invalid_exports_are_not_treated_as_placeholders(temporary_package, module_code):
    (temporary_package / "invalid.py").write_text(module_code, encoding="utf-8")

    with pytest.raises(TypeError, match=r"invalid.*DISTRIBUTION"):
        registry.get_all()


@pytest.mark.parametrize("require_complete", [False, True])
def test_registry_propagates_import_errors(temporary_package, require_complete):
    (temporary_package / "broken.py").write_text(
        "from fakes import FakeDistribution\n"
        "DISTRIBUTION = FakeDistribution()\n"
        "import dependency_missing_for_registry_test\n",
        encoding="utf-8",
    )

    with pytest.raises(ModuleNotFoundError) as captured:
        registry.get_all(require_complete=require_complete)

    assert captured.value.name == "dependency_missing_for_registry_test"
