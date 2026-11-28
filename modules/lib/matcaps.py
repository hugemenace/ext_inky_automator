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
import shutil

from pathlib import Path

from ...common.host import root
from ..config.viewport import MATCAP_NAME


def shipped_matcap() -> Path:
    return root() / "assets" / "matcaps" / MATCAP_NAME


def installed_matcap() -> Path:
    return Path(bpy.utils.user_resource("DATAFILES", path="studiolights/matcap", create=True)) / MATCAP_NAME


def _is_listed() -> bool:
    preferences = bpy.context.preferences
    assert preferences is not None

    return any(light.type == "MATCAP" and light.name == MATCAP_NAME for light in preferences.studio_lights)


# Blender's install operator adds a second entry for a matcap that is already installed, which shows the old
# image until Blender restarts. Copying the file and refreshing the studio lights replaces the entry instead.
def install_matcap() -> bool:
    source = shipped_matcap()
    target = installed_matcap()

    if target.is_file() and target.read_bytes() == source.read_bytes() and _is_listed():
        return False

    shutil.copyfile(source, target)
    preferences = bpy.context.preferences
    assert preferences is not None
    preferences.studio_lights.refresh()

    return True
