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
from ..config import panels as panels_config
from ..config import automation as automation_config
from ...common.preference_store import PreferenceStore
from ...common.usage_stats import UsageStatsPreferences


def _update_automate_theme(self: "InkyAutomatorPreferences", context: Context) -> None:
    from ..automation import theme_automation

    theme_automation.set_enabled(self.automate_theme)


class InkyAutomatorPreferences(UsageStatsPreferences, bpy.types.AddonPreferences):
    bl_idname = package()

    tab: ui.tab_property(TABS)

    automate_theme: BoolProperty(
        name=automation_config.AUTOMATION_LABEL,
        description=automation_config.AUTOMATION_DESCRIPTION,
        default=automation_config.AUTOMATION_DEFAULT,
        update=_update_automate_theme,
    )

    show_sidebar_panel: BoolProperty(
        name=panels_config.SIDEBAR_PANEL_LABEL,
        description=panels_config.SIDEBAR_PANEL_DESCRIPTION,
        default=panels_config.SIDEBAR_PANEL_DEFAULT,
    )

    def draw(self, context: Context) -> None:
        ui.draw_preferences(self, HOST, TABS)


STORE = PreferenceStore(InkyAutomatorPreferences)


def register() -> None:
    STORE.register()


def unregister() -> None:
    STORE.unregister()
