from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import os
import re
import shutil
import sys
from typing import Callable, Any

from capabilities.registry import Capability, CapabilityRegistry, CapabilityResolver, CapabilityNotFoundError
from core.chroma import ChromaLoader, ChromaSpec
from core.manifests import Manifest, ManifestLoader
from core.registry import ObjectRegistry, RegistryLoader
from ui.frameworks import UIFramework, UIFrameworkLoader, UIFrameworkRuntime
from ui.menus import Menu, MenuLoader
from ui.panes import Pane, PaneLoader, PaneRuntime
from ui.terminal import detect_colour_mode


@dataclass(slots=True)
class RuntimeContext:
    initiating_object: str
    related_objects: list[str] = field(default_factory=list)
    execution_path: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class RuntimeDiagnostic:
    code: str
    message: str
    source_udi: str | None = None
    path: str | None = None

    def to_message(self) -> str:
        details = [f"[{self.code}] {self.message}"]
        if self.source_udi:
            details.append(f"source_udi={self.source_udi}")
        if self.path:
            details.append(f"path={self.path}")
        return " | ".join(details)


class ContextGraphBuilder:
    """Build a bounded, ordered Hello UDI runtime context."""

    @staticmethod
    def build(
        initiating_object: str,
        menu_item_udi: str,
        menu_udi: str,
        pane_udi: str,
        framework_udi: str,
        capability_udi: str,
        max_related_objects: int = 10,
    ) -> RuntimeContext:
        ordered = [menu_item_udi, menu_udi, pane_udi, framework_udi, capability_udi]
        limit = max(0, min(max_related_objects, 10))
        related = ordered[:limit]
        return RuntimeContext(
            initiating_object=initiating_object,
            related_objects=related,
            execution_path=list(related),
            metadata={
                "menu_item_udi": menu_item_udi,
                "menu_udi": menu_udi,
                "pane_udi": pane_udi,
                "framework_udi": framework_udi,
                "capability_udi": capability_udi,
            },
        )


class HelloUDICapability:
    """The reference capability for the Hello UDI runtime slice."""

    UDI = "prismata.example.capability.hello_udi"

    @staticmethod
    def execute(context: RuntimeContext) -> str:
        greetings: list[str] = []
        for udi in context.related_objects:
            segments = udi.split(".")
            kind = segments[-2] if len(segments) >= 2 else "object"
            greetings.append(f"Hello to {kind} {udi} from {HelloUDICapability.UDI}")
        return "\n".join(greetings)


class HelloUDIQuitCapability:
    """Control capability for schema-aligned quit behavior."""

    UDI = "prismata.example.capability.hello_udi_quit"

    @staticmethod
    def execute(context: RuntimeContext) -> str:
        return "quit"


class PaneOutputInjector:
    """Route functional capability output to a target pane."""

    @staticmethod
    def inject(pane_states: dict[str, str], target_pane_udi: str, output: str) -> dict[str, str]:
        updated = dict(pane_states)
        updated[target_pane_udi] = output
        return updated


class HelloUDIRuntimeEngine:
    """Load and run the structural Hello UDI demonstration."""

    MANIFEST_UDI = "prismata.example.manifest.hello_udi"

    def __init__(
        self,
        sdk_root: str | Path | None = None,
        manifest_udi: str = MANIFEST_UDI,
    ) -> None:
        self.sdk_root = Path(sdk_root or Path(__file__).resolve().parents[1])
        self.manifest_udi = manifest_udi
        self.manifest: Manifest
        self.framework: UIFramework
        self.framework_runtime: UIFrameworkRuntime
        self.panes: dict[str, Pane]
        self.menu: Menu
        self.capability_registry = CapabilityRegistry()
        self.capability_handlers: dict[str, Callable[[RuntimeContext], str]] = {}
        self.capability: Capability | None = None
        self.pane_states: dict[str, str] = {}
        self.pane_histories: dict[str, list[str]] = {}
        self.pane_regions: dict[str, dict[str, int]] = {}
        self.input_regions: dict[str, dict[str, int]] = {}
        self.object_registry = ObjectRegistry()
        self.border_payloads: dict[str, dict[str, Any]] = {}
        self._reported_render_diagnostics: set[str] = set()
        self.chroma: ChromaSpec | None = None
        self.active_pane: str = ""
        self.active_input_target: str | None = None
        self.terminal_colour_mode = detect_colour_mode(stream=sys.stdout, environ=os.environ)
        self.last_diagnostic: RuntimeDiagnostic | None = None
        self._load()

    def _emit_diagnostic(self, diagnostic: RuntimeDiagnostic) -> str:
        self.last_diagnostic = diagnostic
        return diagnostic.to_message()

    def _index_border_payloads(self, registry: ObjectRegistry) -> dict[str, dict[str, Any]]:
        borders: dict[str, dict[str, Any]] = {}
        for entry in registry.list_entries():
            if entry.kind != "border-pattern" or not entry.payload:
                continue
            borders[entry.name] = entry.payload
            if entry.udi:
                borders[entry.udi] = entry.payload
        return borders

    def _resolve_border_payload(self, pane_udi: str, pane: Pane) -> dict[str, Any]:
        border_ref = pane.border_pattern
        if not border_ref:
            border_ref = str((self.framework.metadata or {}).get("border_pattern") or "single-line")

        payload = self.border_payloads.get(border_ref)
        if payload is not None:
            return payload

        report_key = f"missing:{pane_udi}:{border_ref}"
        if report_key not in self._reported_render_diagnostics:
            self._reported_render_diagnostics.add(report_key)
            self._emit_diagnostic(
                RuntimeDiagnostic(
                    code="border-reference-not-found",
                    message=f"Border pattern reference not found: {border_ref}. Falling back to single-line.",
                    source_udi=pane_udi,
                )
            )

        fallback = self.border_payloads.get("single-line")
        if fallback is not None:
            return fallback
        return {"id": "single-line", "style": "single-line"}

    def _register_capability_handlers(self) -> None:
        self.capability_handlers = {
            HelloUDICapability.UDI: HelloUDICapability.execute,
            HelloUDIQuitCapability.UDI: HelloUDIQuitCapability.execute,
        }

    def _load_capabilities(self, manifest: Manifest) -> None:
        self.capability_registry = CapabilityRegistry()
        self.capability = None
        for capability_udi in manifest.capabilities:
            capability_payload = self.object_registry.resolve_payload(
                capability_udi,
                expected_kind="capability",
            )
            capability = Capability.load(capability_payload)
            self.capability_registry.register(capability)
            if self.capability is None:
                self.capability = capability

        CapabilityResolver.resolve_manifest(manifest, self.capability_registry)

    def _resolve_menu_udi(self, framework_payload: dict[str, Any], manifest: Manifest) -> str:
        content = framework_payload.get("content", {})
        if isinstance(content, dict):
            if isinstance(content.get("menu"), str):
                return str(content["menu"])
            menus = content.get("menus")
            if isinstance(menus, list):
                for menu_udi in menus:
                    if isinstance(menu_udi, str):
                        return menu_udi

        manifest_content = manifest.content if isinstance(manifest.content, dict) else {}
        menu_udi = manifest_content.get("menu")
        if isinstance(menu_udi, str):
            return menu_udi

        raise ValueError("Unable to resolve menu UDI from framework or manifest content")

    def _discover_manifest(self) -> Manifest:
        manifests_root = self.sdk_root / "examples" / "manifests"
        for manifest_path in sorted(manifests_root.rglob("manifest*.yaml")):
            manifest = ManifestLoader.load_from_file(manifest_path)
            if manifest.udi == self.manifest_udi:
                return manifest
        raise ValueError(f"Manifest UDI not found: {self.manifest_udi}")

    def _load(self) -> None:
        self.manifest = self._discover_manifest()
        self.object_registry = RegistryLoader.discover(self.sdk_root / "examples" / "registry")
        self.border_payloads = self._index_border_payloads(self.object_registry)
        manifest_content = self.manifest.content if isinstance(self.manifest.content, dict) else {}
        framework_ref = manifest_content.get("ui_framework") or manifest_content.get("framework")
        if not isinstance(framework_ref, str):
            raise ValueError("Manifest content must include 'ui_framework' (or compatibility key 'framework').")

        framework_payload = self.object_registry.resolve_payload(
            framework_ref,
            expected_kind="ui-framework",
        )
        self.framework = UIFrameworkLoader.load(framework_payload)
        self.framework_runtime = UIFrameworkRuntime(framework=self.framework, panes=self.framework.panes)

        self.panes = {}
        for pane_udi in self.framework.panes:
            pane_payload = self.object_registry.resolve_payload(
                pane_udi,
                expected_kind="pane",
            )
            pane = PaneLoader.load(pane_payload)
            if pane.udi:
                self.panes[pane.udi] = pane

        menu_udi = self._resolve_menu_udi(framework_payload, self.manifest)
        menu_payload = self.object_registry.resolve_payload(
            menu_udi,
            expected_kind="menu",
        )
        self.menu = MenuLoader.load(menu_payload)

        self._register_capability_handlers()
        self._load_capabilities(self.manifest)
        self.pane_states = {pane_udi: "" for pane_udi in self.panes}
        self.pane_histories = {pane_udi: [] for pane_udi in self.panes}
        framework_content = framework_payload.get("content", {})
        colour_scheme_ref = (
            framework_content.get("colour_scheme")
            if isinstance(framework_content, dict)
            else None
        )
        self.chroma = self._load_chroma(
            str(colour_scheme_ref) if isinstance(colour_scheme_ref, str) else None
        )
        self.active_pane = str(
            (framework_payload.get("content", {}) or {}).get("active_pane")
            or next(iter(self.framework.panes), "")
        )
        if self.active_pane not in self.panes and self.panes:
            self.active_pane = next(iter(self.panes))
        self.active_input_target = self.active_pane or None

    @staticmethod
    def _ansi_rgb_to_hex(value: str) -> str:
        if not value.startswith("ansi:rgb(") or not value.endswith(")"):
            return value
        parts = re.findall(r"\d+", value)
        if len(parts) != 3:
            return value
        red, green, blue = (max(0, min(255, int(part))) for part in parts)
        return "#{:02x}{:02x}{:02x}".format(red, green, blue)

    def _load_chroma(self, colour_scheme_ref: str | None) -> ChromaSpec:
        if colour_scheme_ref is not None:
            payload = self.object_registry.resolve_payload(
                colour_scheme_ref,
                expected_kind="colour-scheme",
            )
        else:
            candidates = [
                entry.payload
                for entry in self.object_registry.list_entries()
                if entry.kind == "colour-scheme"
            ]
            if len(candidates) != 1:
                raise ValueError("Unable to resolve an unambiguous default colour scheme")
            payload = candidates[0]
        content = payload.get("content")
        role_mapping = content.get("roles") if isinstance(content, dict) else None
        if not isinstance(role_mapping, dict) and isinstance(content, dict):
            role_mapping = content

        palette: dict[str, str] = {}
        if isinstance(role_mapping, dict):
            for role_name, colour_value in role_mapping.items():
                if isinstance(colour_value, dict):
                    foreground = colour_value.get("fg")
                else:
                    foreground = colour_value
                if isinstance(foreground, str):
                    palette[str(role_name)] = self._ansi_rgb_to_hex(foreground)
        return ChromaLoader.load({"id": str(payload.get("id", "default")), "palette": palette})

    def _append_pane_output(self, pane_udi: str, output: str) -> None:
        history = self.pane_histories.setdefault(pane_udi, [])
        if history:
            history.append("")
        history.extend(output.splitlines() or [""])

    def _menu_lines(self) -> list[str]:
        lines = [f"[{self.menu.title}]"]
        lines.extend(f"{item.id}) {item.label}" for item in self.menu.items if item.enabled)
        return lines

    def _terminal_layout(self) -> tuple[int, int, int]:
        terminal_size = shutil.get_terminal_size((120, 40))
        total_width = max(60, terminal_size.columns)
        total_height = max(18, terminal_size.lines)
        gap = 2
        inner_width = max(42, total_width - gap)
        left_width = inner_width // 2
        right_width = inner_width - left_width
        pane_height = max(12, total_height - 4)
        return left_width, right_width, pane_height

    def _pane_widths_and_height(self, pane_count: int) -> tuple[list[int], int]:
        if pane_count <= 0:
            return [], 0
        if pane_count == 2:
            left_width, right_width, pane_height = self._terminal_layout()
            return [left_width, right_width], pane_height

        terminal_size = shutil.get_terminal_size((120, 40))
        total_width = max(60, terminal_size.columns)
        total_height = max(18, terminal_size.lines)
        pane_height = max(12, total_height - 4)
        gap = 2
        total_gap = gap * (pane_count - 1)
        usable = max(pane_count, total_width - total_gap)
        base_width = usable // pane_count
        widths = [base_width for _ in range(pane_count)]
        remainder = usable - (base_width * pane_count)
        for index in range(remainder):
            widths[index] += 1
        return widths, pane_height

    def set_input_target(self, pane_udi: str, enabled: bool = True) -> tuple[bool, str | None]:
        if pane_udi not in self.panes:
            message = self._emit_diagnostic(
                RuntimeDiagnostic(
                    code="focus-target-not-found",
                    message=f"Input target pane was not found: {pane_udi}",
                    source_udi=pane_udi,
                )
            )
            return False, message

        if enabled:
            self.active_pane = pane_udi
            self.active_input_target = pane_udi
        elif self.active_input_target == pane_udi:
            self.active_input_target = None
        return True, None

    def select(self, key: str) -> tuple[bool, str | None]:
        menu_item = next((item for item in self.menu.items if item.id == key), None)
        if menu_item is None:
            message = self._emit_diagnostic(
                RuntimeDiagnostic(
                    code="unknown-menu-selection",
                    message=f"Unknown menu selection: {key}",
                    source_udi=self.menu.id,
                )
            )
            self._append_pane_output(self.active_pane, message)
            return True, message
        if not menu_item.enabled:
            message = self._emit_diagnostic(
                RuntimeDiagnostic(
                    code="menu-item-disabled",
                    message=f"Menu item {key} is disabled",
                    source_udi=menu_item.udi,
                )
            )
            self._append_pane_output(self.active_pane, message)
            return True, message
        if menu_item.action not in {"execute_capability", "quit"}:
            message = self._emit_diagnostic(
                RuntimeDiagnostic(
                    code="menu-item-unsupported-action",
                    message=f"Menu item {key} has unsupported action: {menu_item.action}",
                    source_udi=menu_item.udi,
                )
            )
            self._append_pane_output(self.active_pane, message)
            return True, message
        target_pane = menu_item.resolved_target_pane
        if not menu_item.capability:
            message = self._emit_diagnostic(
                RuntimeDiagnostic(
                    code="menu-item-not-executable",
                    message=f"Menu item {key} is not executable",
                    source_udi=menu_item.udi,
                )
            )
            self._append_pane_output(self.active_pane, message)
            return True, message
        if menu_item.action == "execute_capability" and not target_pane:
            message = self._emit_diagnostic(
                RuntimeDiagnostic(
                    code="menu-item-not-executable",
                    message=f"Menu item {key} is not executable",
                    source_udi=menu_item.udi,
                )
            )
            self._append_pane_output(self.active_pane, message)
            return True, message
        if menu_item.action == "execute_capability" and target_pane not in self.panes:
            message = self._emit_diagnostic(
                RuntimeDiagnostic(
                    code="pane-not-in-framework",
                    message=f"Target pane is not part of the composed framework: {target_pane}",
                    source_udi=menu_item.udi,
                )
            )
            self._append_pane_output(self.active_pane, message)
            return True, message
        try:
            resolved_capability = self.capability_registry.resolve(menu_item.capability)
        except CapabilityNotFoundError:
            message = self._emit_diagnostic(
                RuntimeDiagnostic(
                    code="capability-not-found",
                    message=f"Capability not found: {menu_item.capability}",
                    source_udi=menu_item.udi,
                )
            )
            self._append_pane_output(self.active_pane, message)
            return True, message
        capability_handler = self.capability_handlers.get(str(resolved_capability.udi or resolved_capability.name))
        if capability_handler is None:
            message = self._emit_diagnostic(
                RuntimeDiagnostic(
                    code="capability-handler-not-registered",
                    message=f"No runtime handler registered for capability: {menu_item.capability}",
                    source_udi=menu_item.udi,
                )
            )
            self._append_pane_output(self.active_pane, message)
            return True, message
        if menu_item.action == "quit":
            capability_handler(
                ContextGraphBuilder.build(
                    initiating_object=menu_item.udi or f"prismata.example.menu_item.test_{key}",
                    menu_item_udi=menu_item.udi or f"prismata.example.menu_item.test_{key}",
                    menu_udi=self.menu.id,
                    pane_udi=self.active_pane,
                    framework_udi=self.framework.id,
                    capability_udi=str(resolved_capability.udi or resolved_capability.name),
                )
            )
            return False, None

        context = ContextGraphBuilder.build(
            initiating_object=menu_item.udi or f"prismata.example.menu_item.test_{key}",
            menu_item_udi=menu_item.udi or f"prismata.example.menu_item.test_{key}",
            menu_udi=self.menu.id,
            pane_udi=target_pane,
            framework_udi=self.framework.id,
            capability_udi=str(resolved_capability.udi or resolved_capability.name),
        )
        output = capability_handler(context)
        self.pane_states = PaneOutputInjector.inject(
            self.pane_states,
            target_pane,
            output,
        )
        self._append_pane_output(target_pane, output)
        self.active_pane = target_pane
        self.active_input_target = target_pane
        return True, output

    def resolve_local_region(
        self,
        pane_udi: str,
        *,
        x: int,
        y: int,
        width: int,
        height: int,
    ) -> dict[str, int]:
        pane_region = self.pane_regions.get(pane_udi)
        if pane_region is None:
            raise KeyError(f"Pane region is not available before render: {pane_udi}")
        return {
            "x": pane_region["x"] + x,
            "y": pane_region["y"] + y,
            "width": min(width, max(0, pane_region["width"] - x)),
            "height": min(height, max(0, pane_region["height"] - y)),
        }

    def render(self) -> str:
        pane_order = [pane_udi for pane_udi in self.framework.panes if pane_udi in self.panes]
        if not pane_order:
            pane_order = list(self.panes.keys())
        pane_widths, pane_height = self._pane_widths_and_height(len(pane_order))
        menu_lines = self._menu_lines()
        menu_owner_pane = self.framework_runtime.resolve_menu_target(self.menu.id)
        if menu_owner_pane is None:
            raise ValueError(f"Framework menu has no pane binding: {self.menu.id}")
        if menu_owner_pane not in pane_order:
            raise ValueError(f"Framework menu resolves to non-composed pane: {menu_owner_pane}")
        rendered_columns: list[list[str]] = []
        chroma_payload = self.chroma if self.chroma is not None else {"id": "default", "palette": {}}
        self.pane_regions = {}
        self.input_regions = {}
        current_x = 0
        for index, pane_udi in enumerate(pane_order):
            pane_width = pane_widths[index] if index < len(pane_widths) else pane_widths[-1]
            pane_runtime = PaneRuntime(self.panes[pane_udi])
            pane_runtime.pane.size = {"width": pane_width, "height": pane_height}
            self.pane_regions[pane_udi] = {"x": current_x, "y": 0, "width": pane_width, "height": pane_height}
            current_x += pane_width + 2
            pinned_lines = list(menu_lines) if pane_udi == menu_owner_pane else []
            top_padding_lines = 1
            if pane_udi == self.active_input_target:
                pinned_lines.append("Selection: ")
                prepared_pinned = PaneRuntime._prepare_content_lines(
                    content_lines=[],
                    pinned_lines=pinned_lines,
                    width=max(1, pane_width - 2),
                    top_padding_lines=top_padding_lines,
                    visible_rows=max(0, pane_height - 3),
                    scroll_to_end=True,
                )
                selection_index = next(
                    (
                        line_index
                        for line_index in range(len(prepared_pinned) - 1, -1, -1)
                        if prepared_pinned[line_index].startswith("Selection:")
                    ),
                    len(prepared_pinned) - 1,
                )
                input_y = min(max(2, 2 + max(0, selection_index)), max(2, pane_height - 2))
                self.input_regions[pane_udi] = self.resolve_local_region(
                    pane_udi,
                    x=1,
                    y=input_y,
                    width=max(1, pane_width - 2),
                    height=1,
                )
            border_payload = self._resolve_border_payload(pane_udi, pane_runtime.pane)
            pane_lines = pane_runtime.render_frame(
                chroma=chroma_payload,
                border=border_payload,
                width=pane_width,
                height=pane_height,
                content_lines=list(self.pane_histories.get(pane_udi, [])),
                pinned_lines=pinned_lines,
                top_padding_lines=top_padding_lines,
                terminal_colour_mode=self.terminal_colour_mode,
            ).splitlines()
            if pane_runtime.border_diagnostics:
                for border_diagnostic in pane_runtime.border_diagnostics:
                    report_key = f"{pane_udi}:{border_diagnostic}"
                    if report_key in self._reported_render_diagnostics:
                        continue
                    self._reported_render_diagnostics.add(report_key)
                    self._emit_diagnostic(
                        RuntimeDiagnostic(
                            code="border-glyph-fallback",
                            message=f"Border glyph fallback applied: {border_diagnostic}",
                            source_udi=pane_udi,
                        )
                    )
            if pane_runtime.colour_diagnostics:
                for colour_diagnostic in pane_runtime.colour_diagnostics:
                    report_key = f"{pane_udi}:{colour_diagnostic}"
                    if report_key in self._reported_render_diagnostics:
                        continue
                    self._reported_render_diagnostics.add(report_key)
                    self._emit_diagnostic(
                        RuntimeDiagnostic(
                            code="colour-role-fallback",
                            message=f"Colour role fallback applied: {colour_diagnostic}",
                            source_udi=pane_udi,
                        )
                    )
            rendered_columns.append(pane_lines)

        if not rendered_columns:
            return ""
        row_count = min(len(column) for column in rendered_columns)
        return "\n".join("  ".join(column[row] for column in rendered_columns) for row in range(row_count))

    def run(
        self,
        input_fn: Callable[[str], str] = input,
        output_fn: Callable[[str], None] = print,
    ) -> None:
        while True:
            output_fn(self.render())
            selection = input_fn("Selection: ").strip()
            continue_running, message = self.select(selection)
            if not continue_running:
                output_fn("Goodbye.")
                return
