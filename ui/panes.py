from __future__ import annotations

from dataclasses import dataclass, field
import textwrap
from typing import Any

from core.border import BorderSpec
from core.chroma import ChromaSpec
from ui.terminal import colourize


@dataclass(slots=True)
class Pane:
    """Schema-friendly pane descriptor for the migrated UI runtime."""

    id: str
    udi: str | None = None
    kind: str = "pane"
    title: str = ""
    position: dict[str, Any] | None = None
    size: dict[str, Any] | None = None
    visible: bool = True
    enabled: bool = True
    colour_scheme: str | None = None
    colour_roles: list[str] = field(default_factory=list)
    border_role: str | None = None
    border_pattern: str | None = None


@dataclass(slots=True)
class PaneRuntime:
    """Runtime pane object used by preview and framework composition."""

    pane: Pane
    resolved_role_colours: dict[str, str] = field(default_factory=dict)
    applied_chroma: dict[str, dict[str, str]] = field(default_factory=dict)
    applied_border: dict[str, str] = field(default_factory=dict)
    resolved_border_glyphs: dict[str, str] = field(default_factory=dict)
    border_diagnostics: list[str] = field(default_factory=list)
    colour_diagnostics: list[str] = field(default_factory=list)

    _GLYPH_KEYS = (
        "top",
        "bottom",
        "left",
        "right",
        "top_left",
        "top_right",
        "bottom_left",
        "bottom_right",
    )

    def resolve_role_colours(self, role_palette: dict[str, str], default_colour: str = "#000000") -> dict[str, str]:
        resolved = apply_role_palette(self.pane, role_palette, default_colour=default_colour)
        tracked_roles = list(self.pane.colour_roles)
        if self.pane.border_role and self.pane.border_role not in tracked_roles:
            tracked_roles.append(self.pane.border_role)
        self.colour_diagnostics = [f"colour-role-not-found:{role}" for role in tracked_roles if role not in role_palette]
        self.resolved_role_colours = resolved
        return resolved

    def apply_chroma(self, chroma: ChromaSpec | dict[str, Any], default_colour: str = "#000000") -> dict[str, Any]:
        if isinstance(chroma, dict):
            palette = dict(chroma.get("palette", {}))
            name = str(chroma.get("name") or chroma.get("id") or "default")
        else:
            palette = dict(getattr(chroma, "palette", {}))
            name = str(getattr(chroma, "name", getattr(chroma, "id", "default")))

        resolved_role_colours = self.resolve_role_colours(palette, default_colour=default_colour)
        self.applied_chroma[name] = palette
        return {
            "id": self.pane.id,
            "kind": self.pane.kind,
            "resolved_role_colours": resolved_role_colours,
            "applied_chroma": self.applied_chroma,
            "border_pattern": self.pane.border_pattern or self.pane.border_role,
            "applied_border": self.applied_border,
        }

    def apply_border(self, border: BorderSpec | dict[str, Any]) -> dict[str, Any]:
        if isinstance(border, dict):
            name = str(border.get("name") or border.get("id") or "default")
            style = str(border.get("style") or border.get("pattern") or border.get("id") or "single-line")
            raw_glyphs = border.get("glyphs")
            if not isinstance(raw_glyphs, dict):
                content = border.get("content")
                raw_glyphs = content.get("glyphs") if isinstance(content, dict) else None
        else:
            name = str(getattr(border, "name", getattr(border, "id", "default")))
            style = str(getattr(border, "style", getattr(border, "pattern", "single-line")))
            raw_glyphs = getattr(border, "glyphs", None)

        normalized_glyphs, diagnostics = self._normalize_glyphs(raw_glyphs, style)
        self.resolved_border_glyphs = normalized_glyphs
        self.border_diagnostics = diagnostics

        self.applied_border[name] = style
        self.pane.border_pattern = style
        if self.pane.border_role is None:
            self.pane.border_role = name

        return {
            "id": self.pane.id,
            "kind": self.pane.kind,
            "border_pattern": style,
            "border_role": self.pane.border_role,
            "applied_border": self.applied_border,
            "border_diagnostics": self.border_diagnostics,
            "resolved_role_colours": self.resolved_role_colours,
            "applied_chroma": self.applied_chroma,
        }

    @classmethod
    def _default_unicode_glyphs(cls, style: str) -> dict[str, str]:
        if style == "double-line":
            return {
                "top": "═",
                "bottom": "═",
                "left": "║",
                "right": "║",
                "top_left": "╔",
                "top_right": "╗",
                "bottom_left": "╚",
                "bottom_right": "╝",
            }
        return {
            "top": "─",
            "bottom": "─",
            "left": "│",
            "right": "│",
            "top_left": "┌",
            "top_right": "┐",
            "bottom_left": "└",
            "bottom_right": "┘",
        }

    @classmethod
    def _default_ascii_glyphs(cls) -> dict[str, str]:
        return {
            "top": "-",
            "bottom": "-",
            "left": "|",
            "right": "|",
            "top_left": "+",
            "top_right": "+",
            "bottom_left": "+",
            "bottom_right": "+",
        }

    @classmethod
    def _normalize_glyphs(cls, raw_glyphs: Any, style: str) -> tuple[dict[str, str], list[str]]:
        base = cls._default_unicode_glyphs(style)
        diagnostics: list[str] = []
        if not isinstance(raw_glyphs, dict):
            return base, diagnostics

        normalized = dict(base)
        for key in cls._GLYPH_KEYS:
            value = raw_glyphs.get(key)
            if not isinstance(value, str) or not value:
                diagnostics.append(f"glyph-missing:{key}")
                continue
            if value.startswith("\\u") and len(value) == 6:
                try:
                    value = value.encode("ascii").decode("unicode_escape")
                except UnicodeDecodeError:
                    diagnostics.append(f"glyph-invalid-escape:{key}")
                    continue
            if len(value) != 1:
                diagnostics.append(f"glyph-multi-char:{key}")
                continue
            glyph = value[0]
            if ord(glyph) < 32:
                diagnostics.append(f"glyph-non-printable:{key}")
                continue
            normalized[key] = glyph

        return normalized, diagnostics

    def render_frame(
        self,
        role_palette: dict[str, str] | None = None,
        default_colour: str = "#000000",
        chroma: ChromaSpec | dict[str, Any] | None = None,
        border: BorderSpec | dict[str, Any] | None = None,
        width: int | None = None,
        height: int | None = None,
        content_lines: list[str] | None = None,
        pinned_lines: list[str] | None = None,
        top_padding_lines: int = 1,
        scroll_to_end: bool = True,
        terminal_colour_mode: str = "mono",
    ) -> str:
        """Render a minimal ASCII-style pane frame for terminal demo output."""
        if role_palette is not None:
            resolved_role_colours = self.resolve_role_colours(role_palette, default_colour=default_colour)
        else:
            resolved_role_colours = self.resolved_role_colours

        if chroma is not None:
            render_payload = self.apply_chroma(chroma, default_colour=default_colour)
            resolved_role_colours = render_payload["resolved_role_colours"]

        if border is not None:
            self.apply_border(border)

        size = self.pane.size or {"width": 40, "height": 12}
        pane_width = int(width or size.get("width", 40))
        pane_height = int(height or size.get("height", 12))

        border_pattern = str(self.pane.border_pattern or self.pane.border_role or "single-line")
        choice = self.resolved_border_glyphs or self._default_unicode_glyphs(border_pattern)
        pad = max(0, pane_width - 2)
        title_text = self.pane.title or self.pane.id
        header = f" {title_text[: max(0, pad - 1)]}".ljust(pane_width - 1)
        body_width = max(1, pane_width - 2)
        border_role = str(self.pane.border_role or "border")
        border_colour = resolved_role_colours.get(border_role, default_colour)
        content_colour = (
            resolved_role_colours.get("default")
            or resolved_role_colours.get("primary-surface")
            or next(iter(resolved_role_colours.values()), default_colour)
        )
        wrapped_content = self._prepare_content_lines(
            content_lines=content_lines or [],
            pinned_lines=pinned_lines or [],
            width=body_width,
            top_padding_lines=top_padding_lines,
            visible_rows=max(0, pane_height - 3),
            scroll_to_end=scroll_to_end,
        )

        lines: list[str] = []
        top = choice["top_left"] + (choice["top"] * max(0, pane_width - 2)) + choice["top_right"]
        lines.append(colourize(top, fg_hex=border_colour, mode=terminal_colour_mode))

        for row in range(1, pane_height - 1):
            if row == 1:
                content = header[:body_width]
            else:
                content_index = row - 2
                content = wrapped_content[content_index] if content_index < len(wrapped_content) else ""
            line_content = content[:body_width].ljust(body_width)
            lines.append(
                colourize(choice["left"], fg_hex=border_colour, mode=terminal_colour_mode)
                + colourize(line_content, fg_hex=content_colour, mode=terminal_colour_mode)
                + colourize(choice["right"], fg_hex=border_colour, mode=terminal_colour_mode)
            )

        bottom = choice["bottom_left"] + (choice["bottom"] * max(0, pane_width - 2)) + choice["bottom_right"]
        lines.append(colourize(bottom, fg_hex=border_colour, mode=terminal_colour_mode))
        return "\n".join(lines)

    @staticmethod
    def _prepare_content_lines(
        content_lines: list[str],
        pinned_lines: list[str],
        width: int,
        top_padding_lines: int,
        visible_rows: int,
        scroll_to_end: bool,
    ) -> list[str]:
        def _wrap(lines: list[str]) -> list[str]:
            wrapped_lines: list[str] = []
            for raw_line in lines:
                line = str(raw_line)
                if line == "":
                    wrapped_lines.append("")
                    continue
                wrapped_lines.extend(
                    textwrap.wrap(
                        line,
                        width=width,
                        replace_whitespace=False,
                        drop_whitespace=False,
                        break_long_words=True,
                        break_on_hyphens=False,
                    )
                    or [""]
                )
            return wrapped_lines

        wrapped_pinned = _wrap(pinned_lines)
        pinned = ([""] * max(0, top_padding_lines)) + wrapped_pinned
        dynamic = _wrap(content_lines)
        if wrapped_pinned and dynamic:
            pinned.append("")

        if visible_rows <= 0:
            return []

        if len(pinned) >= visible_rows:
            return pinned[-visible_rows:]

        dynamic_rows = visible_rows - len(pinned)
        if len(dynamic) <= dynamic_rows:
            return pinned + dynamic

        if scroll_to_end:
            return pinned + dynamic[-dynamic_rows:]

        return pinned + dynamic[:dynamic_rows]

    def render(
        self,
        role_palette: dict[str, str] | None = None,
        default_colour: str = "#000000",
        chroma: ChromaSpec | dict[str, Any] | None = None,
        border: BorderSpec | dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        if role_palette is not None:
            resolved_role_colours = self.resolve_role_colours(role_palette, default_colour=default_colour)
        else:
            resolved_role_colours = self.resolved_role_colours

        if chroma is not None:
            render_payload = self.apply_chroma(chroma, default_colour=default_colour)
            resolved_role_colours = render_payload["resolved_role_colours"]

        if border is not None:
            render_payload = self.apply_border(border)
            border_style = render_payload["border_pattern"]
        else:
            border_style = self.pane.border_pattern or self.pane.border_role

        colour_segments = [
            {"role": role, "colour": resolved_role_colours.get(role, default_colour)} for role in self.pane.colour_roles
        ]

        return {
            "id": self.pane.id,
            "kind": self.pane.kind,
            "title": self.pane.title,
            "position": self.pane.position or {"x": 0, "y": 0},
            "size": self.pane.size or {"width": 0, "height": 0},
            "visible": self.pane.visible,
            "enabled": self.pane.enabled,
            "colour_scheme": self.pane.colour_scheme,
            "colour_roles": self.pane.colour_roles,
            "colour_segments": colour_segments,
            "border_role": self.pane.border_role,
            "border_pattern": border_style,
            "resolved_role_colours": resolved_role_colours,
            "applied_chroma": self.applied_chroma,
            "applied_border": self.applied_border,
            "resolved_border_glyphs": self.resolved_border_glyphs,
            "border_diagnostics": self.border_diagnostics,
            "colour_diagnostics": self.colour_diagnostics,
        }


def apply_role_palette(pane: Pane, role_palette: dict[str, str], default_colour: str = "#000000") -> dict[str, str]:
    roles = list(pane.colour_roles)
    if pane.border_role and pane.border_role not in roles:
        roles.append(pane.border_role)
    return {role: role_palette.get(role, default_colour) for role in roles}


class PaneLoader:
    """Loads pane descriptors from CMF-like registry payloads."""

    @staticmethod
    def load(payload: dict[str, Any]) -> Pane:
        required = {"id", "udi", "kind", "version"}
        missing = sorted(required - set(payload))
        if missing:
            raise ValueError(f"Pane payload missing required fields: {', '.join(missing)}")

        content = payload.get("content")
        if not isinstance(content, dict):
            content = {}
        metadata = payload.get("metadata")
        if not isinstance(metadata, dict):
            metadata = {}

        return Pane(
            id=str(payload["id"]),
            udi=str(payload["udi"]),
            kind=str(payload["kind"]),
            title=str(content.get("title") or metadata.get("name") or payload["id"]),
            position=content.get("position"),
            size=content.get("size"),
            visible=bool(content.get("visible", True)),
            enabled=bool(content.get("enabled", True)),
            colour_scheme=content.get("colour_scheme"),
            colour_roles=(
                list(content.get("colour_roles", []))
                if isinstance(content.get("colour_roles"), list)
                else [str(content["colour_role"])]
                if isinstance(content.get("colour_role"), str)
                else []
            ),
            border_role=content.get("border_role"),
            border_pattern=content.get("border_pattern"),
        )


def resolve_pane_location(pane: Pane, context: dict[str, Any] | None = None) -> dict[str, int]:
    """Resolve pane location using fixed, relative, or split rules."""

    position = pane.position or {}
    mode = str(position.get("mode", "fixed"))
    context = context or {}

    if mode == "fixed":
        return {
            "x": int(position.get("x", 0)),
            "y": int(position.get("y", 0)),
        }

    if mode == "relative":
        anchors = context.get("anchors", {})
        anchor_id = position.get("anchor")
        anchor = anchors.get(anchor_id, {"x": 0, "y": 0})
        return {
            "x": int(anchor.get("x", 0)) + int(position.get("dx", 0)),
            "y": int(anchor.get("y", 0)) + int(position.get("dy", 0)),
        }

    if mode == "split":
        orientation = str(position.get("orientation", "horizontal"))
        index = int(position.get("index", 0))
        ratio = float(position.get("ratio", 0.5))
        width = int(context.get("width", 0))
        height = int(context.get("height", 0))

        if orientation == "horizontal":
            split_x = int(width * ratio)
            return {"x": 0 if index == 0 else split_x, "y": 0}

        split_y = int(height * ratio)
        return {"x": 0, "y": 0 if index == 0 else split_y}

    raise ValueError(f"Unsupported pane position mode: {mode}")
