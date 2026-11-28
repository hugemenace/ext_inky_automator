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


import bpy

from bpy.types import Context, SpaceView3D


CAVITY_FACTORS = ("cavity_ridge_factor", "cavity_valley_factor", "curvature_ridge_factor", "curvature_valley_factor")


def view_3d_spaces() -> list[SpaceView3D]:
    return [
        space
        for screen in bpy.data.screens
        for area in screen.areas
        for space in area.spaces
        if isinstance(space, SpaceView3D)
    ]


# If the context is not in a 3D Viewport, the first 3D Viewport space of the file is used.
def _current_space(context: Context) -> SpaceView3D | None:
    if isinstance(context.space_data, SpaceView3D):
        return context.space_data

    return next(iter(view_3d_spaces()), None)


# If the ridge and valley factors differ from each other, there is no single factor, so the result is `None`.
def cavity_factor(context: Context) -> float | None:
    space = _current_space(context)

    if space is None:
        return None

    factors = {getattr(space.shading, name) for name in CAVITY_FACTORS}

    return factors.pop() if len(factors) == 1 else None


def set_cavity_factor(factor: float) -> None:
    for space in view_3d_spaces():
        for name in CAVITY_FACTORS:
            setattr(space.shading, name, factor)
