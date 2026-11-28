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


from typing import Literal, NamedTuple


# `INKY` is the colour Inky's theme gives the setting.
Shade = Literal["SHADOW", "TEXT_DIM", "INKY"]

EDIT_SETTINGS = ("wire_edit", "vertex")

# A mesh's wires and vertices are drawn over its surface, so a dark colour shows clearly. A curve or lattice has
# no surface, so a dark colour is hard to see against the viewport background, and `TEXT_DIM` is used instead.
EDIT_MODE_SHADES: dict[str, Shade] = {
    "EDIT_MESH": "SHADOW",
    "EDIT_CURVE": "TEXT_DIM",
    "EDIT_SURFACE": "TEXT_DIM",
    "EDIT_CURVES": "TEXT_DIM",
    "EDIT_LATTICE": "TEXT_DIM",
}

SURFACE_SHADINGS = frozenset({"SOLID", "MATERIAL", "RENDERED"})


class Viewport(NamedTuple):
    shading: str
    show_wireframes: bool


class ViewportState(NamedTuple):
    mode: str
    viewports: tuple[Viewport, ...]


# Wireframe shading draws no surface, so a viewport in Wireframe shading counts as having
# the wireframe overlay off. If any viewport draws wires over surfaces, `wire` is `SHADOW`.
def resolve(state: ViewportState) -> dict[str, Shade]:
    over_surfaces = any(
        viewport.show_wireframes and viewport.shading in SURFACE_SHADINGS
        for viewport in state.viewports
    )
    edit_shade = EDIT_MODE_SHADES.get(state.mode, "INKY")

    return {
        "wire": "SHADOW" if over_surfaces else "TEXT_DIM",
        **dict.fromkeys(EDIT_SETTINGS, edit_shade),
    }
