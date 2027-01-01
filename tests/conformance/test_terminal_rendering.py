from ui.terminal import colourize, detect_colour_mode


class _TTY:
    def __init__(self, value: bool) -> None:
        self._value = value

    def isatty(self) -> bool:
        return self._value


def test_detect_colour_mode_honours_force_values():
    assert detect_colour_mode(force="always", stream=_TTY(False), environ={}) == "ansi"
    assert detect_colour_mode(force="never", stream=_TTY(True), environ={}) == "mono"


def test_detect_colour_mode_uses_auto_policy():
    assert detect_colour_mode(stream=_TTY(False), environ={"TERM": "xterm"}) == "mono"
    assert detect_colour_mode(stream=_TTY(True), environ={"TERM": "xterm"}) == "ansi"
    assert detect_colour_mode(stream=_TTY(True), environ={"TERM": "dumb"}) == "mono"
    assert detect_colour_mode(stream=_TTY(True), environ={"TERM": "xterm", "NO_COLOR": "1"}) == "mono"
    assert detect_colour_mode(stream=_TTY(True), environ={"TERM": "xterm", "CI": "true"}) == "mono"


def test_colourize_emits_escape_codes_only_in_ansi_mode():
    text = "hello"
    ansi = colourize(text, fg_hex="#112233", mode="ansi")
    mono = colourize(text, fg_hex="#112233", mode="mono")

    assert ansi.startswith("\x1b[")
    assert ansi.endswith("\x1b[0m")
    assert mono == text
