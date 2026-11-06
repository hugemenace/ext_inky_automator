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

from bpy.types import Context
from bpy.props import BoolProperty

from ... import HOST
from .tabs import TABS
from ...common import ui
from ...common.host import package
from ...common.preference_store import PreferenceStore
from ...common.usage_stats import UsageStatsPreferences


class InkyAutomatorPreferences(UsageStatsPreferences, bpy.types.AddonPreferences):
    bl_idname = package()

    tab: ui.tab_property(TABS)

    automate_theme: BoolProperty(
        name="Theme Automation",
        description=(
            "Dynamically change Blender's theme colors based on your working context. When off, Inky's static "
            "defaults are used"
        ),
        default=True,
    )

    def draw(self, context: Context) -> None:
        ui.draw_preferences(self, HOST, TABS)


STORE = PreferenceStore(InkyAutomatorPreferences)


def register() -> None:
    STORE.register()


def unregister() -> None:
    STORE.unregister()
