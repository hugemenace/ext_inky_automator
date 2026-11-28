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
# Inky Automator: Companion to Inky with adaptive colors and viewport defaults
# Copyright (C) 2026 Tristan S. & Ian J. (Huge Menace)
# ~~~


from typing import TYPE_CHECKING
from collections.abc import Mapping, Sequence

if TYPE_CHECKING:
    from bpy.types import Preferences


CHANNEL_MAX = 255


def color_from_hex(value: str) -> tuple[float, ...]:
    digits = value.removeprefix("#")

    return tuple(int(digits[index:index + 2], 16) / CHANNEL_MAX for index in range(0, len(digits), 2))


# Blender stores each channel of a theme color as a byte, so a color that is set reads back as the nearest
# multiple of 1/255. Colors are compared as bytes so that a color is not set again when nothing would change.
def color_bytes(color: Sequence[float]) -> tuple[int, ...]:
    return tuple(round(channel * CHANNEL_MAX) for channel in color)


# Each color that is `dark` becomes `light`, and every other color becomes `dark`.
def flip_colors(
    colors: Mapping[str, Sequence[float]],
    dark: Sequence[float],
    light: Sequence[float],
) -> dict[str, Sequence[float]]:
    return {
        name: light if color_bytes(color) == color_bytes(dark) else dark
        for name, color in colors.items()
    }


# Setting a theme color marks the preferences as changed, and Blender then saves them if auto-save is on.
# If `mark_changed` is false, `is_dirty` is set back afterwards, so these colors alone do not cause a save.
def set_theme_colors(
    preferences: "Preferences",
    section: object,
    colors: Mapping[str, Sequence[float]],
    *,
    mark_changed: bool,
) -> bool:
    was_dirty = preferences.is_dirty
    changed = {
        name: color
        for name, color in colors.items()
        if color_bytes(getattr(section, name)) != color_bytes(color)
    }

    for name, color in changed.items():
        setattr(section, name, color)

    if changed and not mark_changed:
        preferences.is_dirty = was_dirty

    return bool(changed)
