from __future__ import annotations

from typing import Mapping, Any


def detect_colour_mode(
    *,
    force: str | None = None,
    stream: Any | None = None,
    environ: Mapping[str, str] | None = None,
) -> str:
    env = dict(environ or {})
    mode = (force or env.get("PRISMATA_COLOR") or "auto").strip().lower()

    if mode in {"always", "ansi", "on", "true", "1"}:
        return "ansi"
    if mode in {"never", "mono", "off", "false", "0"}:
        return "mono"

    if "NO_COLOR" in env:
        return "mono"
    if env.get("CI", "").strip().lower() in {"1", "true", "yes"}:
        return "mono"
    if env.get("TERM", "").strip().lower() in {"", "dumb"}:
        return "mono"

    if stream is not None and hasattr(stream, "isatty"):
        try:
            if not bool(stream.isatty()):
                return "mono"
        except Exception:
            return "mono"

    return "ansi"


def parse_hex_colour(value: str | None) -> tuple[int, int, int] | None:
    if not isinstance(value, str):
        return None
    raw = value.strip()
    if raw.startswith("#") and len(raw) == 7:
        try:
            return (int(raw[1:3], 16), int(raw[3:5], 16), int(raw[5:7], 16))
        except ValueError:
            return None
    return None


def colourize(text: str, *, fg_hex: str | None = None, bg_hex: str | None = None, mode: str = "mono") -> str:
    if mode != "ansi":
        return text

    codes: list[str] = []
    fg = parse_hex_colour(fg_hex)
    if fg is not None:
        codes.append(f"38;2;{fg[0]};{fg[1]};{fg[2]}")
    bg = parse_hex_colour(bg_hex)
    if bg is not None:
        codes.append(f"48;2;{bg[0]};{bg[1]};{bg[2]}")

    if not codes:
        return text
    return f"\x1b[{';'.join(codes)}m{text}\x1b[0m"
