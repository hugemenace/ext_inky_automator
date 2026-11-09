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

from typing import Optional
from bpy.types import Theme

from ..config import theme
from .themes import colour_from_hex


ALPHA = 3

_front_alpha: Optional[float] = None


def _theme() -> Theme:
    preferences = bpy.context.preferences
    assert preferences is not None

    return preferences.themes[0]


def front_faces_shown() -> bool:
    return _theme().view_3d.face_front[ALPHA] > 0


# Only the alpha changes, so the theme's own front face colour is kept. If front faces are shown again, they get
# the alpha they had when they were hidden, or Inky's alpha if they were not hidden since the add-on was loaded.
def show_front_faces(shown: bool) -> None:
    global _front_alpha

    if shown == front_faces_shown():
        return

    face_front = _theme().view_3d.face_front

    if shown:
        face_front[ALPHA] = _front_alpha if _front_alpha is not None else colour_from_hex(theme.FACE_FRONT)[ALPHA]
    else:
        _front_alpha = face_front[ALPHA]
        face_front[ALPHA] = 0.0


def noodle_curving() -> int:
    return _theme().node_editor.noodle_curving


def set_noodle_curving(value: int) -> None:
    _theme().node_editor.noodle_curving = value
