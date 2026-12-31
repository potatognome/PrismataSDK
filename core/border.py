from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(slots=True)
class BorderSpec:
    name: str
    style: str
    glyphs: dict[str, str]


class BorderLoader:
    """Minimal border loader stub to start border-pattern integration.

    Provides a simple loader that captures border metadata; the preview
    integration will expand on rendering semantics later in the migration.
    """

    @staticmethod
    def load(payload: dict[str, Any]) -> BorderSpec:
        name = str(payload.get("id", payload.get("name", "default")))

        content = payload.get("content")
        if isinstance(content, dict):
            glyphs = content.get("glyphs")
            border_role = content.get("border_role")
        else:
            glyphs = payload.get("glyphs")
            border_role = payload.get("border_role")

        style = str(payload.get("style", payload.get("pattern", payload.get("border_pattern", name))))

        normalized_glyphs: dict[str, str] = {}
        if isinstance(glyphs, dict):
            for key, value in glyphs.items():
                if isinstance(value, str):
                    normalized_glyphs[str(key)] = value
        if isinstance(border_role, str):
            normalized_glyphs.setdefault("border_role", border_role)

        return BorderSpec(name=name, style=style, glyphs=normalized_glyphs)

    @staticmethod
    def apply_to_runtime(runtime: dict[str, Any], border: BorderSpec) -> dict[str, Any]:
        runtime = dict(runtime)
        runtime.setdefault("_border_applied", {})
        runtime["_border_applied"][border.name] = border.style
        return runtime
