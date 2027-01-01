import pytest

from ui.frameworks import UIFramework, UIFrameworkLoader, UIFrameworkRuntime, resolve_menu_target


def test_framework_resolves_menu_target_from_route_table():
    framework = UIFramework(
        id="framework.main",
        kind="ui-framework",
        panes=["pane.left", "pane.right"],
        menu_routes={"menu.home": "pane.left", "menu.settings": "framework.settings"},
        metadata={"layout": "split"},
    )

    runtime = UIFrameworkRuntime(framework=framework, panes=framework.panes, menu_routes=framework.menu_routes)

    assert runtime.resolve_menu_target("menu.home") == "pane.left"
    assert runtime.resolve_menu_target("menu.settings") == "framework.settings"


def test_framework_compose_includes_layout_and_routes():
    framework = UIFramework(
        id="framework.main",
        panes=["pane.left", "pane.right"],
        menu_routes={"menu.home": "pane.left"},
        metadata={"layout": "split"},
    )

    composed = UIFrameworkRuntime(framework=framework, panes=framework.panes, menu_routes=framework.menu_routes).compose()

    assert composed["layout"] == "split"
    assert composed["menu_routes"]["menu.home"] == "pane.left"


def test_top_level_resolver_matches_route_table():
    framework = UIFramework(
        id="framework.main",
        panes=["pane.left"],
        menu_routes={"menu.home": "pane.left"},
    )

    assert resolve_menu_target(framework, "menu.home") == "pane.left"


def test_framework_resolves_split_slot_route_to_pane():
    framework = UIFramework(
        id="framework.main",
        panes=["pane.left", "pane.right"],
        menu_routes={"menu.home": "slot:left"},
        metadata={
            "layout": "split",
            "pane_slots": {"left": "pane.left", "right": "pane.right"},
        },
    )

    runtime = UIFrameworkRuntime(framework=framework)

    assert runtime.resolve_menu_target("menu.home") == "pane.left"


def test_framework_resolves_grid_slot_route_to_pane():
    framework = UIFramework(
        id="framework.grid",
        panes=["pane.r0c0", "pane.r0c1", "pane.r1c0", "pane.r1c1"],
        menu_routes={"menu.details": "slot:r1c1"},
        metadata={
            "layout": "grid",
            "pane_slots": {
                "r0c0": "pane.r0c0",
                "r0c1": "pane.r0c1",
                "r1c0": "pane.r1c0",
                "r1c1": "pane.r1c1",
            },
        },
    )

    runtime = UIFrameworkRuntime(framework=framework)

    assert runtime.resolve_menu_target("menu.details") == "pane.r1c1"


def test_framework_returns_none_for_unknown_slot_or_invalid_target():
    framework = UIFramework(
        id="framework.multi",
        panes=["pane.primary", "pane.secondary"],
        menu_routes={"menu.unknown": "slot:missing", "menu.invalid": "slot:ghost"},
        metadata={
            "layout": "multi",
            "pane_slots": {"primary": "pane.primary", "ghost": "pane.not.in.framework"},
        },
    )

    runtime = UIFrameworkRuntime(framework=framework)

    assert runtime.resolve_menu_target("menu.unknown") is None
    assert runtime.resolve_menu_target("menu.invalid") is None


def test_framework_loader_derives_menu_routes_from_pane_bindings():
    payload = {
        "id": "framework.binding",
        "udi": "prismata.example.ui-framework.binding",
        "kind": "ui-framework",
        "version": "1.0.0",
        "content": {
            "panes": ["pane.left", "pane.right"],
            "menus": ["menu.left", "menu.right"],
            "pane_bindings": [
                {"pane": "pane.left", "menu": "menu.left"},
                {"pane": "pane.right", "menu": "menu.right"},
            ],
        },
    }

    framework = UIFrameworkLoader.load(payload)
    runtime = UIFrameworkRuntime(framework=framework)

    assert runtime.resolve_menu_target("menu.left") == "pane.left"
    assert runtime.resolve_menu_target("menu.right") == "pane.right"


def test_framework_loader_rejects_menu_routes_as_configuration():
    payload = {
        "id": "framework.legacy-route",
        "udi": "prismata.example.ui-framework.legacy-route",
        "kind": "ui-framework",
        "version": "1.0.0",
        "content": {
            "panes": ["pane.left"],
            "menus": ["menu.left"],
            "menu_routes": {"menu.left": "pane.left"},
        },
    }

    with pytest.raises(ValueError, match="derived from pane_bindings"):
        UIFrameworkLoader.load(payload)


def test_framework_loader_rejects_unknown_pane_binding_target():
    payload = {
        "id": "framework.bad-pane-binding",
        "udi": "prismata.example.ui-framework.bad-pane-binding",
        "kind": "ui-framework",
        "version": "1.0.0",
        "content": {
            "panes": ["pane.left"],
            "menus": ["menu.left"],
            "pane_bindings": [{"pane": "pane.ghost", "menu": "menu.left"}],
        },
    }

    with pytest.raises(ValueError, match="unknown pane"):
        UIFrameworkLoader.load(payload)


def test_framework_loader_rejects_unknown_menu_binding_target():
    payload = {
        "id": "framework.bad-menu-binding",
        "udi": "prismata.example.ui-framework.bad-menu-binding",
        "kind": "ui-framework",
        "version": "1.0.0",
        "content": {
            "panes": ["pane.left"],
            "menus": ["menu.left"],
            "pane_bindings": [{"pane": "pane.left", "menu": "menu.ghost"}],
        },
    }

    with pytest.raises(ValueError, match="unknown menu"):
        UIFrameworkLoader.load(payload)


def test_framework_loader_rejects_duplicate_menu_bindings():
    payload = {
        "id": "framework.duplicate-menu-binding",
        "udi": "prismata.example.ui-framework.duplicate-menu-binding",
        "kind": "ui-framework",
        "version": "1.0.0",
        "content": {
            "panes": ["pane.left", "pane.right"],
            "menus": ["menu.shared"],
            "pane_bindings": [
                {"pane": "pane.left", "menu": "menu.shared"},
                {"pane": "pane.right", "menu": "menu.shared"},
            ],
        },
    }

    with pytest.raises(ValueError, match="duplicate menu binding"):
        UIFrameworkLoader.load(payload)
