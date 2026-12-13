from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import re
import shutil
from typing import Callable, Any

import yaml

from capabilities.registry import Capability
from core.chroma import ChromaLoader, ChromaSpec
from ui.frameworks import UIFramework, UIFrameworkLoader
from ui.menus import Menu, MenuLoader
from ui.panes import Pane, PaneLoader, PaneRuntime


@dataclass(slots=True)
class RuntimeContext:
    initiating_object: str
    related_objects: list[str] = field(default_factory=list)
    execution_path: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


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


class PaneOutputInjector:
    """Route functional capability output to a target pane."""

    @staticmethod
    def inject(pane_states: dict[str, str], target_pane_udi: str, output: str) -> dict[str, str]:
        updated = dict(pane_states)
        updated[target_pane_udi] = output
        return updated


class HelloUDIRuntimeEngine:
    """Load and run the structural Hello UDI demonstration."""

    def __init__(self, sdk_root: str | Path | None = None) -> None:
        self.sdk_root = Path(sdk_root or Path(__file__).resolve().parents[1])
        self.framework: UIFramework
        self.panes: dict[str, Pane]
        self.menu: Menu
        self.capability: Capability
        self.pane_states: dict[str, str] = {}
        self.pane_histories: dict[str, list[str]] = {}
        self.chroma: ChromaSpec | None = None
        self.active_menu_pane: str = "prismata.example.pane.lh_test"
        self._load()

    @staticmethod
    def _load_yaml(path: Path) -> dict[str, Any]:
        payload = yaml.safe_load(path.read_text(encoding="utf-8"))
        if not isinstance(payload, dict):
            raise TypeError(f"{path} must contain a YAML mapping")
        return payload

    def _load(self) -> None:
        framework_payload = self._load_yaml(
            self.sdk_root / "examples" / "registry" / "ui_frameworks" / "two_pane.yaml"
        )
        self.framework = UIFrameworkLoader.load(framework_payload)

        pane_paths = [
            self.sdk_root / "examples" / "registry" / "panes" / "lh_test_pane.yaml",
            self.sdk_root / "examples" / "registry" / "panes" / "rh_test_pane.yaml",
        ]
        self.panes = {}
        for pane_path in pane_paths:
            pane_payload = self._load_yaml(pane_path)
            pane = PaneLoader.load(pane_payload)
            if pane.udi:
                self.panes[pane.udi] = pane

        menu_payload = self._load_yaml(
            self.sdk_root / "examples" / "registry" / "menus" / "test_menu.yaml"
        )
        self.menu = MenuLoader.load(menu_payload)

        self.capability = Capability.load_from_file(
            self.sdk_root / "examples" / "capabilities" / "hello_udi" / "hello_udi.yaml"
        )
        self.pane_states = {pane_udi: "" for pane_udi in self.panes}
        self.pane_histories = {pane_udi: [] for pane_udi in self.panes}
        self.chroma = self._load_default_chroma()
        for pane in self.panes.values():
            if not pane.colour_roles:
                pane.colour_roles = ["default", "primary-surface", "menu_surface", "border"]

    @staticmethod
    def _ansi_rgb_to_hex(value: str) -> str:
        if not value.startswith("ansi:rgb(") or not value.endswith(")"):
            return value
        parts = re.findall(r"\d+", value)
        if len(parts) != 3:
            return value
        red, green, blue = (max(0, min(255, int(part))) for part in parts)
        return "#{:02x}{:02x}{:02x}".format(red, green, blue)

    def _load_default_chroma(self) -> ChromaSpec:
        payload = self._load_yaml(
            self.sdk_root / "examples" / "registry" / "colour-scheme.d" / "default.colour-scheme.object.yaml"
        )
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

    def select(self, key: str) -> tuple[bool, str | None]:
        if key == "0":
            return False, None

        menu_item = next((item for item in self.menu.items if item.id == key), None)
        if menu_item is None:
            message = f"Unknown menu selection: {key}"
            self._append_pane_output(self.active_menu_pane, message)
            return True, message
        if menu_item.action == "quit":
            return False, None
        if menu_item.action != "execute_capability" or not menu_item.capability or not menu_item.target_pane:
            message = f"Menu item {key} is not executable"
            self._append_pane_output(self.active_menu_pane, message)
            return True, message

        context = ContextGraphBuilder.build(
            initiating_object=menu_item.udi or f"prismata.example.menu_item.test_{key}",
            menu_item_udi=menu_item.udi or f"prismata.example.menu_item.test_{key}",
            menu_udi=self.menu.id,
            pane_udi=menu_item.target_pane,
            framework_udi=self.framework.id,
            capability_udi=menu_item.capability,
        )
        output = HelloUDICapability.execute(context)
        self.pane_states = PaneOutputInjector.inject(
            self.pane_states,
            menu_item.target_pane,
            output,
        )
        self._append_pane_output(menu_item.target_pane, output)
        self.active_menu_pane = menu_item.target_pane
        return True, output

    def render(self) -> str:
        left_udi = "prismata.example.pane.lh_test"
        right_udi = "prismata.example.pane.rh_test"
        left_pane = PaneRuntime(self.panes[left_udi])
        right_pane = PaneRuntime(self.panes[right_udi])
        left_width, right_width, pane_height = self._terminal_layout()

        left_content = list(self.pane_histories.get(left_udi, []))
        right_content = list(self.pane_histories.get(right_udi, []))
        left_menu_lines: list[str] = []
        right_menu_lines: list[str] = []
        menu_lines = self._menu_lines()
        if self.active_menu_pane == left_udi:
            left_menu_lines = menu_lines
        else:
            right_menu_lines = menu_lines

        left_pane.pane.size = {"width": left_width, "height": pane_height}
        right_pane.pane.size = {"width": right_width, "height": pane_height}
        chroma_payload = self.chroma if self.chroma is not None else {"id": "default", "palette": {}}
        left_lines = left_pane.render_frame(
            chroma=chroma_payload,
            width=left_width,
            height=pane_height,
            content_lines=left_content,
            pinned_lines=left_menu_lines,
        ).splitlines()
        right_lines = right_pane.render_frame(
            chroma=chroma_payload,
            width=right_width,
            height=pane_height,
            content_lines=right_content,
            pinned_lines=right_menu_lines,
        ).splitlines()

        return "\n".join(left + "  " + right for left, right in zip(left_lines, right_lines))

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
