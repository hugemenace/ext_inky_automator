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

from bpy.types import Context
from bpy.props import IntProperty, BoolProperty, EnumProperty

from ... import HOST
from .tabs import TABS
from ...common import ui
from ...common.host import package
from ..config import panels as panels_config
from ..config import display as display_config
from ..config import automation as automation_config
from ...common.preference_store import PreferenceStore
from ...common.usage_stats import UsageStatsPreferences


CAVITY_ITEMS = [
    (identifier, name, f"Set every ridge and valley factor to {factor}", index)
    for index, (identifier, name, factor) in enumerate(display_config.CAVITY_LEVELS)
]

# Blender shows no item as selected if an enum's getter returns a value that no item has.
NO_ITEM = -1


def _update_automate_theme(self: "InkyAutomatorPreferences", context: Context) -> None:
    from ..automation import theme_automation

    theme_automation.set_enabled(self.automate_theme)


def _get_show_front_faces(self: "InkyAutomatorPreferences") -> bool:
    from ..lib import theme_settings

    return theme_settings.front_faces_shown()


def _set_show_front_faces(self: "InkyAutomatorPreferences", value: bool) -> None:
    from ..lib import theme_settings

    theme_settings.show_front_faces(value)


# If the viewport's ridge and valley factors match no level, no level is shown as selected.
def _get_cavity_strength(self: "InkyAutomatorPreferences") -> int:
    from ..lib import viewports

    factor = viewports.cavity_factor(bpy.context)
    levels = display_config.CAVITY_LEVELS

    return next((index for index, (_, _, level) in enumerate(levels) if level == factor), NO_ITEM)


def _set_cavity_strength(self: "InkyAutomatorPreferences", value: int) -> None:
    from ..lib import viewports

    _, _, factor = display_config.CAVITY_LEVELS[value]
    viewports.set_cavity_factor(factor)


def _get_noodle_curving(self: "InkyAutomatorPreferences") -> int:
    from ..lib import theme_settings

    return theme_settings.noodle_curving()


def _set_noodle_curving(self: "InkyAutomatorPreferences", value: int) -> None:
    from ..lib import theme_settings

    theme_settings.set_noodle_curving(value)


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

    # The display settings read and write Blender's theme and 3D Viewports,
    # which keep their own values, so the preference store does not save them.
    show_front_faces: BoolProperty(
        name=display_config.FRONT_FACES_LABEL,
        description=display_config.FRONT_FACES_DESCRIPTION,
        get=_get_show_front_faces,
        set=_set_show_front_faces,
        options={"SKIP_SAVE"},
    )

    cavity_strength: EnumProperty(
        name=display_config.CAVITY_LABEL,
        description=display_config.CAVITY_DESCRIPTION,
        items=CAVITY_ITEMS,
        get=_get_cavity_strength,
        set=_set_cavity_strength,
        options={"SKIP_SAVE"},
    )

    noodle_curving: IntProperty(
        name=display_config.NOODLE_CURVING_LABEL,
        description=display_config.NOODLE_CURVING_DESCRIPTION,
        min=display_config.NOODLE_CURVING_MIN,
        max=display_config.NOODLE_CURVING_MAX,
        get=_get_noodle_curving,
        set=_set_noodle_curving,
        options={"SKIP_SAVE"},
    )

    def draw(self, context: Context) -> None:
        ui.draw_preferences(self, HOST, TABS)


STORE = PreferenceStore(InkyAutomatorPreferences)


def register() -> None:
    STORE.register()


def unregister() -> None:
    STORE.unregister()
