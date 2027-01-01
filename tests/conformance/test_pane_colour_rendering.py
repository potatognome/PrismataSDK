from core.border import BorderLoader
from core.chroma import ChromaLoader
from ui.panes import Pane, PaneRuntime, apply_role_palette


def test_apply_role_palette_resolves_all_declared_roles():
    pane = Pane(id="pane.main", colour_roles=["fg", "bg", "accent"])
    palette = {"fg": "#ffffff", "bg": "#101010", "accent": "#00ffaa"}

    resolved = apply_role_palette(pane, palette)

    assert resolved == {"fg": "#ffffff", "bg": "#101010", "accent": "#00ffaa"}


def test_apply_role_palette_uses_default_for_missing_roles():
    pane = Pane(id="pane.main", colour_roles=["fg", "bg", "accent"])
    palette = {"fg": "#ffffff"}

    resolved = apply_role_palette(pane, palette, default_colour="#222222")

    assert resolved == {"fg": "#ffffff", "bg": "#222222", "accent": "#222222"}


def test_pane_runtime_render_includes_multi_colour_segments():
    pane = Pane(id="pane.main", colour_roles=["fg", "bg", "accent"])
    runtime = PaneRuntime(pane=pane)

    rendered = runtime.render({"fg": "#eeeeee", "bg": "#111111", "accent": "#ff9900"})

    assert rendered["resolved_role_colours"]["fg"] == "#eeeeee"
    assert rendered["resolved_role_colours"]["bg"] == "#111111"
    assert rendered["resolved_role_colours"]["accent"] == "#ff9900"
    assert rendered["colour_segments"] == [
        {"role": "fg", "colour": "#eeeeee"},
        {"role": "bg", "colour": "#111111"},
        {"role": "accent", "colour": "#ff9900"},
    ]


def test_pane_runtime_render_uses_existing_resolution_without_palette():
    pane = Pane(id="pane.main", colour_roles=["fg", "bg"])
    runtime = PaneRuntime(pane=pane, resolved_role_colours={"fg": "#fafafa", "bg": "#0f0f0f"})

    rendered = runtime.render()

    assert rendered["resolved_role_colours"] == {"fg": "#fafafa", "bg": "#0f0f0f"}
    assert rendered["colour_segments"] == [
        {"role": "fg", "colour": "#fafafa"},
        {"role": "bg", "colour": "#0f0f0f"},
    ]


def test_pane_runtime_render_frame_draws_visible_text_border():
    pane = Pane(id="pane.main", title="Demo Pane", size={"width": 18, "height": 6}, border_pattern="single-line")
    runtime = PaneRuntime(pane=pane)

    frame = runtime.render_frame()

    assert "Demo Pane" in frame
    assert "┌" in frame
    assert "│" in frame


def test_pane_runtime_applies_chroma_and_border_from_registry_payloads():
    pane = Pane(id="pane.main", colour_roles=["primary-surface", "border-fg"], border_role="default")
    chroma = ChromaLoader.load({
        "id": "default",
        "palette": {"primary-surface": "#112233", "border-fg": "#334455"},
    })
    border = BorderLoader.load({"id": "single-line", "style": "single-line"})

    runtime = PaneRuntime(pane=pane)
    rendered = runtime.render(chroma.palette)
    rendered = runtime.apply_chroma(chroma)
    rendered = runtime.apply_border(border)

    assert rendered["resolved_role_colours"]["primary-surface"] == "#112233"
    assert rendered["resolved_role_colours"]["border-fg"] == "#334455"
    assert rendered["border_pattern"] == "single-line"
    assert rendered["applied_chroma"] == {"default": {"primary-surface": "#112233", "border-fg": "#334455"}}
    assert rendered["applied_border"] == {"single-line": "single-line"}


def test_pane_runtime_uses_registry_border_glyphs_from_cmf_payload():
    pane = Pane(id="pane.main", title="Glyph Pane", size={"width": 16, "height": 6})
    runtime = PaneRuntime(pane=pane)
    border_payload = {
        "id": "single-line",
        "kind": "border-pattern",
        "content": {
            "glyphs": {
                "top": "─",
                "bottom": "─",
                "left": "│",
                "right": "│",
                "top_left": "┌",
                "top_right": "┐",
                "bottom_left": "└",
                "bottom_right": "┘",
            }
        },
    }

    frame = runtime.render_frame(border=border_payload)

    assert frame.startswith("┌")
    assert "┐" in frame.splitlines()[0]
    assert frame.endswith("┘")


def test_pane_runtime_falls_back_when_registry_border_glyphs_are_invalid():
    pane = Pane(id="pane.main", title="Fallback Pane", size={"width": 16, "height": 6})
    runtime = PaneRuntime(pane=pane)
    invalid_border = {
        "id": "double-line",
        "kind": "border-pattern",
        "content": {
            "glyphs": {
                "top": "=",
                "bottom": "=",
                "left": "||",
                "right": "||",
                "top_left": "╔",
                "top_right": "╗",
                "bottom_left": "╚",
                "bottom_right": "╝",
            }
        },
    }

    frame = runtime.render_frame(border=invalid_border)

    assert "║" in frame
    assert any(item.startswith("glyph-multi-char:left") for item in runtime.border_diagnostics)
    assert any(item.startswith("glyph-multi-char:right") for item in runtime.border_diagnostics)


def test_pane_runtime_render_frame_emits_ansi_in_ansi_mode():
    pane = Pane(
        id="pane.main",
        title="Ansi Pane",
        size={"width": 16, "height": 6},
        colour_roles=["default"],
        border_role="edge",
    )
    runtime = PaneRuntime(pane=pane)

    frame = runtime.render_frame(
        role_palette={"default": "#11aa22", "edge": "#3344ee"},
        terminal_colour_mode="ansi",
    )

    assert "\x1b[" in frame
    assert "\x1b[38;2;51;68;238m" in frame
    assert "Ansi Pane" in frame


def test_pane_runtime_render_frame_uses_border_colour_for_middle_glyphs():
    pane = Pane(
        id="pane.main",
        title="Ansi Pane",
        size={"width": 16, "height": 6},
        colour_roles=["default"],
        border_role="edge",
    )
    runtime = PaneRuntime(pane=pane)

    frame = runtime.render_frame(
        role_palette={"default": "#11aa22", "edge": "#3344ee"},
        terminal_colour_mode="ansi",
    )

    border_segment = "\x1b[38;2;51;68;238m│\x1b[0m"
    content_segment = "\x1b[38;2;17;170;34m"
    middle_row = frame.splitlines()[2]

    assert middle_row.startswith(border_segment)
    assert content_segment in middle_row
    assert middle_row.endswith(border_segment)


def test_pane_runtime_tracks_missing_colour_role_diagnostics():
    pane = Pane(id="pane.main", colour_roles=["default", "missing-role"])
    runtime = PaneRuntime(pane=pane)

    resolved = runtime.resolve_role_colours({"default": "#ffffff"}, default_colour="#000000")

    assert resolved["missing-role"] == "#000000"
    assert "colour-role-not-found:missing-role" in runtime.colour_diagnostics


def test_pane_runtime_render_frame_wraps_and_scrolls_content():
    pane = Pane(id="pane.main", title="Scrollable", size={"width": 24, "height": 8}, border_pattern="single-line")
    runtime = PaneRuntime(pane=pane)

    frame = runtime.render_frame(
        width=24,
        height=8,
        content_lines=[
            "first line that is intentionally long",
            "second line that is intentionally long",
            "third line that is intentionally long",
            "latest marker",
        ],
    )

    assert "latest marker" in frame
    assert "first line that is" not in frame


def test_pane_runtime_render_frame_does_not_insert_separator_without_pinned_lines():
    pane = Pane(id="pane.main", title="NoPinned", size={"width": 24, "height": 8}, border_pattern="single-line")
    runtime = PaneRuntime(pane=pane)

    frame = runtime.render_frame(
        width=24,
        height=8,
        content_lines=["line one", "line two"],
        pinned_lines=[],
        top_padding_lines=1,
        scroll_to_end=False,
    )
    lines = frame.splitlines()

    line_one_index = next(i for i, line in enumerate(lines) if "line one" in line)
    line_two_index = next(i for i, line in enumerate(lines) if "line two" in line)
    assert line_two_index == line_one_index + 1
