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

from typing import cast
from bpy.types import Panel, Context, UILayout

from ...common.preferences import get_preferences
from ..config.panels import SIDEBAR_TAB, ACTION_BUTTON_SCALE
from ..preferences.preferences import InkyAutomatorPreferences


class VIEW3D_PT_inky_automator(Panel):
    bl_idname = "VIEW3D_PT_inky_automator"
    bl_label = "Automator"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = SIDEBAR_TAB

    @classmethod
    def poll(cls, context: Context) -> bool:
        return get_preferences(InkyAutomatorPreferences).show_sidebar_panel

    def draw(self, context: Context) -> None:
        layout = cast(UILayout, self.layout)

        row = layout.row()
        row.scale_y = ACTION_BUTTON_SCALE
        row.operator("view3d.inky_automator_configure", icon="SHADING_SOLID")

        preferences = get_preferences(InkyAutomatorPreferences)
        automated = preferences.automate_theme

        layout.separator(factor=0.5)
        layout.operator(
            "wm.inky_automator_toggle_automation",
            icon="CHECKBOX_HLT" if automated else "CHECKBOX_DEHLT",
            depress=automated,
        )

        col = layout.box().column()
        col.use_property_split = True
        col.use_property_decorate = False
        col.prop(preferences, "show_front_faces")
        col.row().prop(preferences, "cavity_strength", expand=True)
        col.prop(preferences, "noodle_curving")

        layout.separator(factor=0.5)
        layout.operator("wm.inky_automator_hide_sidebar_panel", icon="HIDE_ON")


CLASSES: tuple[type[Panel], ...] = (
    VIEW3D_PT_inky_automator,
)


def register() -> None:
    for cls in CLASSES:
        bpy.utils.register_class(cls)


def unregister() -> None:
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)
