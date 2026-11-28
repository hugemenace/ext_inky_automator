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


def colour_from_hex(value: str) -> tuple[float, ...]:
    digits = value.removeprefix("#")

    return tuple(int(digits[index:index + 2], 16) / CHANNEL_MAX for index in range(0, len(digits), 2))


# Blender stores each channel of a theme colour as a byte, so a colour that is set reads back as the nearest
# multiple of 1/255. Colours are compared as bytes so that a colour is not set again when nothing would change.
def colour_bytes(colour: Sequence[float]) -> tuple[int, ...]:
    return tuple(round(channel * CHANNEL_MAX) for channel in colour)


# Each colour that is `dark` becomes `light`, and every other colour becomes `dark`.
def flip_colours(
    colours: Mapping[str, Sequence[float]],
    dark: Sequence[float],
    light: Sequence[float],
) -> dict[str, Sequence[float]]:
    return {
        name: light if colour_bytes(colour) == colour_bytes(dark) else dark
        for name, colour in colours.items()
    }


# Setting a theme colour marks the preferences as changed, and Blender then saves them if auto-save is on.
# If `mark_changed` is false, `is_dirty` is set back afterwards, so these colours alone do not cause a save.
def set_theme_colours(
    preferences: "Preferences",
    section: object,
    colours: Mapping[str, Sequence[float]],
    *,
    mark_changed: bool,
) -> bool:
    was_dirty = preferences.is_dirty
    changed = {
        name: colour
        for name, colour in colours.items()
        if colour_bytes(getattr(section, name)) != colour_bytes(colour)
    }

    for name, colour in changed.items():
        setattr(section, name, colour)

    if changed and not mark_changed:
        preferences.is_dirty = was_dirty

    return bool(changed)
