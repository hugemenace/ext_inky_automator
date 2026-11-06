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

from typing import Any
from collections.abc import Mapping
from bpy.types import Context, Operator, SpaceView3D

from ... import HOST
from ..config import viewport
from ..lib.matcaps import install_matcap
from ...common.errors import report_error
from ...common.operators import OperatorResult


CONFIGURED_MESSAGE = (
    "Configured every 3D Viewport in this file. To use these settings in new files, save the startup file "
    "(File > Defaults > Save Startup File)"
)


def _set(data: Any, settings: Mapping[str, Any]) -> None:
    for name, value in settings.items():
        setattr(data, name, value)


# `studio_light` only lists matcaps in Solid shading, so each viewport is switched to Solid while its
# shading is set, then switched back. The matcap is kept for when the viewport is next in Solid shading.
def _set_solid_shading(space: SpaceView3D, settings: Mapping[str, Any]) -> None:
    shading_type = space.shading.type
    space.shading.type = "SOLID"
    _set(space.shading, settings)
    space.shading.type = shading_type


def view_3d_spaces() -> list[SpaceView3D]:
    return [
        space
        for screen in bpy.data.screens
        for area in screen.areas
        for space in area.spaces
        if isinstance(space, SpaceView3D)
    ]


# Blender does not undo changes to screens, so the operator is not undoable.
class VIEW3D_OT_inky_automator_configure(Operator):
    bl_idname = "view3d.inky_automator_configure"
    bl_label = "Configure"
    bl_description = "Set Inky's matcap, cavity and overlays in every 3D Viewport of this file"
    bl_options = {"REGISTER"}

    def execute(self, context: Context) -> OperatorResult:
        shading = dict(viewport.SHADING_SETTINGS)

        # If the matcap cannot be installed, every other setting is still set.
        try:
            install_matcap()
        except OSError as error:
            report_error(context, HOST, error)

            for name in viewport.MATCAP_SETTINGS:
                del shading[name]

        for space in view_3d_spaces():
            _set(space.overlay, viewport.OVERLAY_SETTINGS)
            _set_solid_shading(space, shading)

        self.report({"INFO"}, CONFIGURED_MESSAGE)

        return {"FINISHED"}


CLASSES: tuple[type[Operator], ...] = (
    VIEW3D_OT_inky_automator_configure,
)


def register() -> None:
    for cls in CLASSES:
        bpy.utils.register_class(cls)


def unregister() -> None:
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)
