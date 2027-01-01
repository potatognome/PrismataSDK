import pytest

from ui.menus import MenuLoader
from ui.runtime import (
    ContextGraphBuilder,
    HelloUDICapability,
    HelloUDIRuntimeEngine,
    PaneOutputInjector,
)


def test_hello_udi_context_graph_is_ordered_and_bounded():
    context = ContextGraphBuilder.build(
        initiating_object="prismata.example.menu_item.test_lh",
        menu_item_udi="prismata.example.menu_item.test_lh",
        menu_udi="prismata.example.menu.test_menu",
        pane_udi="prismata.example.pane.lh_test",
        framework_udi="prismata.example.ui_framework.two_pane",
        capability_udi="prismata.example.capability.hello_udi",
    )

    assert context.related_objects == [
        "prismata.example.menu_item.test_lh",
        "prismata.example.menu.test_menu",
        "prismata.example.pane.lh_test",
        "prismata.example.ui_framework.two_pane",
        "prismata.example.capability.hello_udi",
    ]
    assert len(context.related_objects) <= 10


def test_hello_udi_capability_greets_each_related_object_once():
    context = ContextGraphBuilder.build(
        initiating_object="prismata.example.menu_item.test_lh",
        menu_item_udi="prismata.example.menu_item.test_lh",
        menu_udi="prismata.example.menu.test_menu",
        pane_udi="prismata.example.pane.lh_test",
        framework_udi="prismata.example.ui_framework.two_pane",
        capability_udi="prismata.example.capability.hello_udi",
    )

    output = HelloUDICapability.execute(context)

    assert "Hello to menu_item prismata.example.menu_item.test_lh" in output
    assert "Hello to menu prismata.example.menu.test_menu" in output
    assert "Hello to pane prismata.example.pane.lh_test" in output
    assert "Hello to ui_framework prismata.example.ui_framework.two_pane" in output
    assert output.count("from prismata.example.capability.hello_udi") == 5


def test_pane_output_injector_preserves_other_pane_states():
    pane_states = {
        "prismata.example.pane.lh_test": "",
        "prismata.example.pane.rh_test": "existing",
    }

    updated = PaneOutputInjector.inject(
        pane_states,
        "prismata.example.pane.lh_test",
        "left output",
    )

    assert updated["prismata.example.pane.lh_test"] == "left output"
    assert updated["prismata.example.pane.rh_test"] == "existing"
    assert pane_states["prismata.example.pane.lh_test"] == ""


def test_hello_udi_engine_routes_left_right_and_quit():
    engine = HelloUDIRuntimeEngine()

    left_running, left_output = engine.select("1")
    assert left_running is True
    assert "Hello to pane prismata.example.pane.lh_test" in str(left_output)
    assert engine.pane_states["prismata.example.pane.lh_test"]
    assert engine.pane_states["prismata.example.pane.rh_test"] == ""

    right_running, right_output = engine.select("2")
    assert right_running is True
    assert "Hello to pane prismata.example.pane.rh_test" in str(right_output)
    assert engine.pane_states["prismata.example.pane.lh_test"]
    assert engine.pane_states["prismata.example.pane.rh_test"]

    quit_running, quit_output = engine.select("0")
    assert quit_running is False
    assert quit_output is None


def test_hello_udi_engine_requires_quit_capability_resolution():
    engine = HelloUDIRuntimeEngine()
    quit_item = next(item for item in engine.menu.items if item.id == "0")
    quit_item.capability = "prismata.example.capability.missing"

    continue_running, message = engine.select("0")

    assert continue_running is True
    assert message is not None
    assert message.startswith("[capability-not-found]")


def test_hello_udi_engine_requires_quit_capability_handler():
    engine = HelloUDIRuntimeEngine()
    engine.capability_handlers.pop("prismata.example.capability.hello_udi_quit", None)

    continue_running, message = engine.select("0")

    assert continue_running is True
    assert message is not None
    assert message.startswith("[capability-handler-not-registered]")


def test_hello_udi_engine_keeps_menu_in_bound_pane():
    engine = HelloUDIRuntimeEngine()
    engine._terminal_layout = lambda: (36, 36, 14)

    initial_render = engine.render()
    assert "[Test Menu]" in initial_render

    engine.select("2")
    moved_render = engine.render()
    menu_lines = [line for line in moved_render.splitlines() if "1) Test LH Pane" in line]
    assert menu_lines
    left_column, right_column = menu_lines[0].split("  ", 1)
    assert "1) Test LH Pane" in left_column
    assert "1) Test LH Pane" not in right_column


def test_hello_udi_engine_scrolls_to_latest_output():
    engine = HelloUDIRuntimeEngine()
    engine._terminal_layout = lambda: (34, 34, 14)

    for _ in range(3):
        engine.select("1")

    rendered = engine.render()
    assert "Hello to" in rendered
    assert "capability.hello_udi" in rendered
    assert "1) Test LH Pane" in rendered


def test_hello_udi_engine_accepts_canonical_inject_into_pane_field():
    engine = HelloUDIRuntimeEngine()
    menu_item = next(item for item in engine.menu.items if item.id == "1")

    assert menu_item.inject_into_pane == "prismata.example.pane.lh_test"
    assert menu_item.resolved_target_pane == "prismata.example.pane.lh_test"


def test_hello_udi_quit_menu_item_declares_capability():
    engine = HelloUDIRuntimeEngine()
    quit_item = next(item for item in engine.menu.items if item.id == "0")

    assert quit_item.action == "quit"
    assert quit_item.capability == "prismata.example.capability.hello_udi_quit"


def test_menu_loader_rejects_noncanonical_target_pane():
    payload = {
        "id": "menu.test",
        "udi": "prismata.example.menu.test",
        "kind": "menu",
        "version": "1.0.0",
        "content": {
            "items": [
                {
                    "id": "1",
                    "label": "Legacy",
                    "capability": "prismata.example.capability.test",
                    "target_pane": "prismata.example.pane.test",
                }
            ]
        },
    }

    with pytest.raises(ValueError, match="use inject_into_pane"):
        MenuLoader.load(payload)


def test_hello_udi_engine_reports_structured_diagnostic_for_invalid_target_pane():
    engine = HelloUDIRuntimeEngine()
    menu_item = next(item for item in engine.menu.items if item.id == "1")
    menu_item.inject_into_pane = "prismata.example.pane.unknown"

    continue_running, message = engine.select("1")

    assert continue_running is True
    assert message is not None
    assert message.startswith("[pane-not-in-framework]")
    assert "Target pane is not part of the composed framework" in message


def test_hello_udi_engine_rejects_disabled_menu_item_execution():
    engine = HelloUDIRuntimeEngine()
    menu_item = next(item for item in engine.menu.items if item.id == "1")
    menu_item.enabled = False

    continue_running, message = engine.select("1")

    assert continue_running is True
    assert message is not None
    assert message.startswith("[menu-item-disabled]")
    assert None not in engine.pane_states


def test_hello_udi_engine_rejects_unsupported_menu_action_before_execution():
    engine = HelloUDIRuntimeEngine()
    menu_item = next(item for item in engine.menu.items if item.id == "1")
    menu_item.action = "unexpected_action"
    menu_item.inject_into_pane = None

    continue_running, message = engine.select("1")

    assert continue_running is True
    assert message is not None
    assert message.startswith("[menu-item-unsupported-action]")
    assert None not in engine.pane_histories


def test_hello_udi_engine_requires_menu_binding_for_render():
    engine = HelloUDIRuntimeEngine()
    engine.framework_runtime.menu_routes = {}
    engine.framework.menu_routes = {}

    with pytest.raises(ValueError, match="Framework menu has no pane binding"):
        engine.render()


def test_hello_udi_engine_rejects_non_composed_menu_binding_for_render():
    engine = HelloUDIRuntimeEngine()
    engine.framework_runtime.menu_routes[engine.menu.id] = "prismata.example.pane.ghost"

    with pytest.raises(ValueError, match="Framework menu resolves to non-composed pane"):
        engine.render()


def test_hello_udi_engine_falls_back_to_single_line_border_with_diagnostic():
    engine = HelloUDIRuntimeEngine()
    pane = engine.panes["prismata.example.pane.lh_test"]
    pane.border_pattern = "prismata.example-registry.border-pattern.missing"

    rendered = engine.render()

    assert "┌" in rendered
    assert engine.last_diagnostic is not None
    assert engine.last_diagnostic.code == "border-reference-not-found"


def test_hello_udi_engine_maintains_one_active_input_target():
    engine = HelloUDIRuntimeEngine()

    success, message = engine.set_input_target("prismata.example.pane.rh_test", enabled=True)
    assert success is True
    assert message is None
    assert engine.active_pane == "prismata.example.pane.rh_test"
    assert engine.active_input_target == "prismata.example.pane.rh_test"

    success_disable, _ = engine.set_input_target("prismata.example.pane.rh_test", enabled=False)
    assert success_disable is True
    assert engine.active_input_target is None


def test_hello_udi_engine_reports_missing_input_target():
    engine = HelloUDIRuntimeEngine()

    success, message = engine.set_input_target("prismata.example.pane.missing", enabled=True)

    assert success is False
    assert message is not None
    assert message.startswith("[focus-target-not-found]")


def test_hello_udi_engine_tracks_pane_regions_on_render():
    engine = HelloUDIRuntimeEngine()
    engine._terminal_layout = lambda: (30, 30, 12)

    engine.render()

    assert engine.pane_regions["prismata.example.pane.lh_test"]["x"] == 0
    assert engine.pane_regions["prismata.example.pane.rh_test"]["x"] == 32
    assert engine.input_regions["prismata.example.pane.lh_test"]["x"] == 1
    assert engine.input_regions["prismata.example.pane.lh_test"]["y"] == 7


def test_hello_udi_engine_resolves_pane_local_input_region():
    engine = HelloUDIRuntimeEngine()
    engine._terminal_layout = lambda: (30, 30, 12)
    engine.render()
    engine.set_input_target("prismata.example.pane.rh_test")

    engine.render()

    region = engine.input_regions["prismata.example.pane.rh_test"]
    assert region["x"] > engine.pane_regions["prismata.example.pane.lh_test"]["width"]
    assert region["width"] == 28
