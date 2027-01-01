from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class UIFramework:
    """Framework descriptor for pane layout and menu routing."""

    id: str
    kind: str = "ui-framework"
    panes: list[str] = field(default_factory=list)
    menus: list[str] = field(default_factory=list)
    pane_bindings: list[dict[str, str]] = field(default_factory=list)
    menu_routes: dict[str, str] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class UIFrameworkRuntime:
    """Runtime representation of a composed UI framework."""

    framework: UIFramework
    panes: list[str] = field(default_factory=list)
    menu_routes: dict[str, str] = field(default_factory=dict)

    def _pane_slots(self) -> dict[str, str]:
        metadata = self.framework.metadata or {}
        pane_slots = metadata.get("pane_slots")
        if isinstance(pane_slots, dict):
            return {str(slot): str(target) for slot, target in pane_slots.items()}
        return {}

    def _resolve_slot_target(self, route: str | None) -> str | None:
        if route is None:
            return None
        if not route.startswith("slot:"):
            return route

        slot_name = route.split(":", 1)[1]
        target = self._pane_slots().get(slot_name)
        if target is None:
            return None

        pane_ids = set(self.panes or self.framework.panes)
        if pane_ids and target not in pane_ids:
            return None
        return target

    def resolve_menu_target(self, menu_id: str) -> str | None:
        route = self.menu_routes.get(menu_id)
        resolved = self._resolve_slot_target(route)
        if resolved is not None:
            return resolved

        if self.framework.menu_routes:
            framework_route = self.framework.menu_routes.get(menu_id)
            return self._resolve_slot_target(framework_route)
        return None

    def compose(self) -> dict[str, Any]:
        layout = self.framework.metadata.get("layout", "default") if self.framework.metadata else "default"
        return {
            "id": self.framework.id,
            "kind": self.framework.kind,
            "panes": self.panes or self.framework.panes,
            "menus": self.framework.menus,
            "pane_bindings": self.framework.pane_bindings,
            "menu_routes": self.menu_routes or self.framework.menu_routes,
            "metadata": self.framework.metadata,
            "layout": layout,
        }


def resolve_menu_target(framework: UIFramework, menu_id: str) -> str | None:
    runtime = UIFrameworkRuntime(framework=framework)
    return runtime.resolve_menu_target(menu_id)


class UIFrameworkLoader:
    """Loads a UI framework from a CMF-like registry payload."""

    @staticmethod
    def load(payload: dict[str, Any]) -> UIFramework:
        required = {"id", "udi", "kind", "version"}
        missing = sorted(required - set(payload))
        if missing:
            raise ValueError(f"UI framework payload missing required fields: {', '.join(missing)}")

        content = payload.get("content")
        if not isinstance(content, dict):
            content = {}
        if "menu_routes" in content:
            raise ValueError("Framework menu_routes are derived from pane_bindings")
        if "menu" in content:
            raise ValueError("Framework menu must be declared through content.menus")

        panes = content.get("panes", [])
        if isinstance(panes, dict):
            pane_ids = list(panes.values())
        else:
            pane_ids = list(panes)

        raw_menus = content.get("menus", [])
        menus = [str(menu_id) for menu_id in raw_menus] if isinstance(raw_menus, list) else []

        raw_bindings = content.get("pane_bindings", [])
        pane_bindings: list[dict[str, str]] = []
        seen_bound_menus: set[str] = set()
        pane_set = {str(pane) for pane in pane_ids}
        menu_set = set(menus)
        for binding in raw_bindings if isinstance(raw_bindings, list) else []:
            if not isinstance(binding, dict):
                continue
            pane_id = binding.get("pane")
            menu_id = binding.get("menu")
            if isinstance(pane_id, str) and isinstance(menu_id, str):
                if pane_set and pane_id not in pane_set:
                    raise ValueError(f"pane_bindings references unknown pane: {pane_id}")
                if menu_set and menu_id not in menu_set:
                    raise ValueError(f"pane_bindings references unknown menu: {menu_id}")
                if menu_id in seen_bound_menus:
                    raise ValueError(f"pane_bindings includes duplicate menu binding: {menu_id}")
                seen_bound_menus.add(menu_id)
                pane_bindings.append({"pane": pane_id, "menu": menu_id})

        metadata_source = payload.get("metadata")
        metadata = dict(metadata_source) if isinstance(metadata_source, dict) else {}
        if "pane_slots" not in metadata and isinstance(content.get("pane_slots"), dict):
            metadata["pane_slots"] = dict(content["pane_slots"])
        if "layout" not in metadata and isinstance(content.get("layout"), str):
            metadata["layout"] = str(content["layout"])

        menu_routes: dict[str, str] = {}
        for binding in pane_bindings:
            menu_routes[binding["menu"]] = binding["pane"]

        return UIFramework(
            id=str(payload["id"]),
            kind=str(payload["kind"]),
            panes=[str(pane) for pane in pane_ids],
            menus=menus,
            pane_bindings=pane_bindings,
            menu_routes=menu_routes,
            metadata=metadata,
        )
