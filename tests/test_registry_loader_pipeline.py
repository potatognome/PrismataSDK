import pytest

from core.cmf import CMFLoader, PSOBuilder
from core.registry import ObjectRegistry, RegistryEntry, RegistryLoader
from pathlib import Path


def test_registry_pipeline_builds_pso_runtime_objects():
    registry = ObjectRegistry()
    registry.register(RegistryEntry(name="pane.main", kind="pane", source="pane.d/pane.main.yaml"))
    registry.register(RegistryEntry(name="menu.actions", kind="menu", source="menu.d/menu.actions.yaml"))

    payload = {
        "id": "pane.main",
        "udi": "udi://cmf/pane/main",
        "kind": "pane",
        "version": "1.0",
        "content": {"title": "Main"},
    }

    loaded = RegistryLoader.load_registry({
        "pane.main": {"kind": "pane", "source": "pane.d/pane.main.yaml"},
        "menu.actions": {"kind": "menu", "source": "menu.d/menu.actions.yaml"},
    })

    envelope = CMFLoader.load(payload)
    runtime = PSOBuilder.build(envelope)

    entry = loaded.resolve("pane.main")
    assert entry.kind == "pane"
    assert runtime["id"] == "pane.main"
    assert runtime["content"]["title"] == "Main"

    pso_runtime = RegistryLoader.build_pso("pane.main", payload, loaded)
    assert pso_runtime["__pso__"] is True
    assert pso_runtime["content"]["title"] == "Main"


def test_registry_discovers_payloads_by_udi_and_rejects_kind_mismatch():
    root = Path(__file__).resolve().parents[1] / "examples" / "registry"

    registry = RegistryLoader.discover(root)

    pane = registry.resolve_payload("prismata.example.pane.lh_test", expected_kind="pane")
    assert pane["id"] == "prismata.example.pane.lh_test"
    try:
        registry.resolve_payload("prismata.example.pane.lh_test", expected_kind="menu")
        assert False, "Expected kind mismatch"
    except KeyError as exc:
        assert "has kind 'pane', expected 'menu'" in str(exc)


def test_registry_resolve_rejects_alias_collisions_even_with_direct_udi_match():
    registry = ObjectRegistry()
    registry.register(
        RegistryEntry(
            name="pane.primary",
            kind="pane",
            source="pane.d/pane.primary.yaml",
            udi="shared",
        )
    )
    registry.register(
        RegistryEntry(
            name="shared",
            kind="menu",
            source="menu.d/menu.shared.yaml",
        )
    )

    with pytest.raises(KeyError, match="Ambiguous object registry entry: shared"):
        registry.resolve("shared")
