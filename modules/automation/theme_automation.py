#
#     ▗ ▐▖  ▂▏  ▃▅ ▄▇▛▀▔
#    ▕█▁█▏▟▘▓▌▗▓▀▁ █▙▅▏
#    ▟█▜▓▕█▕█▘▓▘▝▒▏█▒▃▄▖ ▂           ▁  ▂▂▃▅▆▇▛
#    ▟▌▟▌▕█▓▀ ▜▅▆▛ ▀▀▔▔ ▟▓▏  ▅▅   ▄▇█▓▀▐██▛▀▀▔
#    ▔▏▓▘▕▃   ▁▂▂▄▄ ▃  ▗█▛  ▟█▓ ▕██▀▔  ▓█▂▃▖
#   ▗▆▖  ▓█▏▗▇█▒▛▀▔▐█▙ ▟▓▏ ▟█▜█▂▟█▏    ██▀▀▔
#   ███▏▟██▏▟█▒▂▂  ▓██▌█▛▗▆███▒▛▜█▄▂▂▃▃█▙▄▄▄▄▏
#  ▗██▒▓███▏██▓▛▘ ▕█████▌▐█▀▔▐█▙ ▀▜▓▛▀▔▀▀▀▀▔▔
#  ▟█▘██▛▓█▏█▙▂▂▃▃▕██░██▏▝▘  ▕██
#  █▌ ▝▘ ██▏▜▛▛▀▀▔ ▔▔ ▐█▏
#  ▝▏    ▜█▖
#        ▝█▏
#
# Inky Automator: Inky's viewport defaults and adaptive theme colours
# Copyright (C) 2026 Tristan S. & Ian J. (Huge Menace)
# ~~~


import bpy

from typing import Any, Optional
from collections.abc import Mapping
from bpy.types import Scene, Window, Context, Depsgraph, SpaceView3D

from ..config import theme
from ...common.preferences import get_preferences
from ..lib.themes import colour_from_hex, set_theme_colours
from ..preferences.preferences import InkyAutomatorPreferences
from ..lib.theme_rules import Shade, Viewport, ViewportState, resolve


SHADE_COLOURS: dict[Shade, str] = {
    "SHADOW": theme.SHADOW,
    "TEXT_DIM": theme.TEXT_DIM,
}

# The depsgraph handler does not run for a change to any of these, since none of them changes
# depsgraph data. A switch between two workspaces in the same mode only changes `Window.workspace`.
SUBSCRIPTIONS = (
    (bpy.types.View3DOverlay, "show_wireframes"),
    (bpy.types.View3DShading, "type"),
    (bpy.types.Window, "workspace"),
)

_OWNER = object()
_running = False


def theme_colours(shades: Mapping[str, Shade]) -> dict[str, tuple[float, ...]]:
    return {
        setting: colour_from_hex(theme.INKY_VALUES[setting] if shade == "INKY" else SHADE_COLOURS[shade])
        for setting, shade in shades.items()
    }


# If the context has no window, the first window is used.
def _window(context: Context) -> Optional[Window]:
    if context.window is not None:
        return context.window

    window_manager = context.window_manager

    if window_manager is None or not window_manager.windows:
        return None

    return window_manager.windows[0]


def current_state(context: Context) -> ViewportState:
    window = _window(context)
    areas = [] if window is None else [area for area in window.screen.areas if area.type == "VIEW_3D"]
    spaces = [area.spaces.active for area in areas]
    viewports = tuple(
        Viewport(space.shading.type, space.overlay.show_wireframes)
        for space in spaces
        if isinstance(space, SpaceView3D)
    )

    return ViewportState(context.mode, viewports)


def _write(colours: Mapping[str, tuple[float, ...]], mark_changed: bool) -> None:
    preferences = bpy.context.preferences
    assert preferences is not None

    set_theme_colours(preferences, preferences.themes[0].view_3d, colours, mark_changed=mark_changed)


def update() -> None:
    _write(theme_colours(resolve(current_state(bpy.context))), mark_changed=False)


@bpy.app.handlers.persistent
def _on_depsgraph_update(scene: Scene, depsgraph: Depsgraph) -> None:
    update()


# Blender clears every msgbus subscription when a file loads, so they are made again.
@bpy.app.handlers.persistent
def _on_load(*arguments: Any) -> None:
    _subscribe()
    update()


# While an add-on registers, the context has no mode, so the first update runs from a timer.
def _first_update() -> None:
    update()


def _subscribe() -> None:
    bpy.msgbus.clear_by_owner(_OWNER)

    # `fake-bpy-module` types `key` as a struct instance, but Blender also takes a type, to cover every instance.
    for key in SUBSCRIPTIONS:
        bpy.msgbus.subscribe_rna(key=key, owner=_OWNER, args=(), notify=update)  # pyright: ignore[reportArgumentType]


def _start() -> None:
    bpy.app.handlers.depsgraph_update_post.append(_on_depsgraph_update)
    bpy.app.handlers.load_post.append(_on_load)
    _subscribe()
    bpy.app.timers.register(_first_update, first_interval=0.0)


# Inky's theme colours are restored and the preferences are marked as changed. Otherwise, Blender may save the
# temporary automation colours currently in the preferences when an unrelated preference change triggers a save.
def _stop() -> None:
    bpy.app.handlers.depsgraph_update_post.remove(_on_depsgraph_update)
    bpy.app.handlers.load_post.remove(_on_load)
    bpy.msgbus.clear_by_owner(_OWNER)

    if bpy.app.timers.is_registered(_first_update):
        bpy.app.timers.unregister(_first_update)

    _write({setting: colour_from_hex(value) for setting, value in theme.INKY_VALUES.items()}, mark_changed=True)


def set_enabled(enabled: bool) -> None:
    global _running

    if enabled and not _running:
        _start()
    elif not enabled and _running:
        _stop()

    _running = enabled


def register() -> None:
    set_enabled(get_preferences(InkyAutomatorPreferences).automate_theme)


def unregister() -> None:
    set_enabled(False)
