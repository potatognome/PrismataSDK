"""UI runtime primitives for the PrismataSDK migration."""

from .frameworks import UIFramework, UIFrameworkRuntime, resolve_menu_target
from .menus import Menu, MenuItem, route_menu
from .panes import Pane, PaneRuntime
from .terminal import colourize, detect_colour_mode

__all__ = [
    "Pane",
    "PaneRuntime",
    "Menu",
    "MenuItem",
    "UIFramework",
    "UIFrameworkRuntime",
    "resolve_menu_target",
    "route_menu",
    "detect_colour_mode",
    "colourize",
]
