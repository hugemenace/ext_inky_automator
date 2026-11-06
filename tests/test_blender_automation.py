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


from pathlib import Path
from tooling.lib.blender_session import Session, run


SHADOW = [0, 0, 0]
TEXT_DIM = [166, 166, 166]
WHITE = [228, 228, 228]

INKY = {"wire": WHITE, "wire_edit": SHADOW, "vertex": SHADOW}

# Background Blender runs no msgbus callbacks and no timers, so the scripts call `update` where those would.
PRELUDE = """
import bpy
import addon_utils

automation = scenes.addon("modules.automation.theme_automation")
preferences = bpy.context.preferences
view_3d = preferences.themes[0].view_3d
space = next(area.spaces.active for area in bpy.data.screens["Layout"].areas if area.type == "VIEW_3D")


def colours():
    names = ("wire", "wire_edit", "vertex")

    return {name: [round(channel * 255) for channel in getattr(view_3d, name)] for name in names}


def handlers():
    return [
        handler.__name__
        for kind in ("depsgraph_update_post", "load_post")
        for handler in getattr(bpy.app.handlers, kind)
        if handler.__module__.startswith(scenes.module_name())
    ]


def switch_mode(obj, mode):
    scenes.make_active([obj])
    bpy.ops.object.mode_set(mode=mode)
    bpy.context.view_layer.update()
"""


def test_the_theme_writer_compares_bytes_and_keeps_clean_preferences_clean(blender: Session, tmp_path: Path) -> None:
    script = PRELUDE + """
themes = scenes.addon("modules.lib.themes")
grey = themes.colour_from_hex("#a6a6a6")
preferences.is_dirty = False
scenes.record("set", themes.set_theme_colours(preferences, view_3d, {"wire": grey}, mark_changed=False))
scenes.record("clean", preferences.is_dirty)
scenes.record("bytes", colours()["wire"])
scenes.record("again", themes.set_theme_colours(preferences, view_3d, {"wire": (0.6512,) * 3}, mark_changed=False))
themes.set_theme_colours(preferences, view_3d, {"wire": (0.0, 0.0, 0.0)}, mark_changed=True)
scenes.record("marked", preferences.is_dirty)
themes.set_theme_colours(preferences, view_3d, {"wire": grey}, mark_changed=False)
scenes.record("kept", preferences.is_dirty)
"""
    results = run(blender, script, tmp_path).results

    assert results == {"set": True, "clean": False, "bytes": TEXT_DIM, "again": False, "marked": True, "kept": True}


def test_mode_switches_change_the_edit_colours(blender: Session, tmp_path: Path) -> None:
    script = PRELUDE + """
bpy.ops.curve.primitive_bezier_curve_add()
curve = bpy.context.active_object
cube = bpy.data.objects["Cube"]
switch_mode(curve, "EDIT")
scenes.record("curve", colours())
switch_mode(curve, "OBJECT")
bpy.ops.object.add(type="LATTICE")
switch_mode(bpy.context.active_object, "EDIT")
scenes.record("lattice", colours())
switch_mode(bpy.context.active_object, "OBJECT")
switch_mode(cube, "EDIT")
scenes.record("mesh", colours())
switch_mode(cube, "OBJECT")
scenes.record("object", colours())
"""
    results = run(blender, script, tmp_path).results

    assert results == {
        "curve": {"wire": TEXT_DIM, "wire_edit": TEXT_DIM, "vertex": TEXT_DIM},
        "lattice": {"wire": TEXT_DIM, "wire_edit": TEXT_DIM, "vertex": TEXT_DIM},
        "mesh": {"wire": TEXT_DIM, "wire_edit": SHADOW, "vertex": SHADOW},
        "object": {"wire": TEXT_DIM, "wire_edit": SHADOW, "vertex": SHADOW},
    }


def test_the_wireframe_overlay_darkens_wires_except_in_wireframe_shading(blender: Session, tmp_path: Path) -> None:
    script = PRELUDE + """
automation.update()
scenes.record("solid", colours()["wire"])
space.overlay.show_wireframes = True
automation.update()
scenes.record("overlay", colours()["wire"])
space.shading.type = "WIREFRAME"
automation.update()
scenes.record("wireframe", colours()["wire"])
"""
    results = run(blender, script, tmp_path).results

    assert results == {"solid": TEXT_DIM, "overlay": SHADOW, "wireframe": TEXT_DIM}


def test_loading_a_file_subscribes_again(blender: Session, tmp_path: Path) -> None:
    script = PRELUDE + """
subscribed = []
subscribe_rna = bpy.msgbus.subscribe_rna


def recording(key, **arguments):
    if arguments["owner"] is automation._OWNER:
        subscribed.append([key[0].__name__, key[1]])

    subscribe_rna(key=key, **arguments)


bpy.msgbus.subscribe_rna = recording
bpy.ops.wm.read_homefile(use_factory_startup=True)
bpy.msgbus.subscribe_rna = subscribe_rna
scenes.record("subscribed", subscribed)
scenes.record("handlers", handlers())
scenes.record("colours", colours())
"""
    results = run(blender, script, tmp_path).results

    assert results == {
        "subscribed": [["View3DOverlay", "show_wireframes"], ["View3DShading", "type"], ["Window", "workspace"]],
        "handlers": ["_on_depsgraph_update", "_on_load"],
        "colours": {"wire": TEXT_DIM, "wire_edit": SHADOW, "vertex": SHADOW},
    }


def test_automation_leaves_clean_preferences_clean_and_the_restore_marks_them(blender: Session, tmp_path: Path) -> None:
    script = PRELUDE + """
preferences.is_dirty = False
automation.update()
scenes.record("clean", preferences.is_dirty)
space.overlay.show_wireframes = True
preferences.is_dirty = True
automation.update()
scenes.record("changed", preferences.is_dirty)
preferences.is_dirty = False
automation.set_enabled(False)
scenes.record("restored", preferences.is_dirty)
"""
    results = run(blender, script, tmp_path).results

    assert results == {"clean": False, "changed": True, "restored": True}


def test_the_toggle_turns_automation_off_and_on(blender: Session, tmp_path: Path) -> None:
    script = PRELUDE + """
automation.update()
scenes.record("started", [handlers(), bpy.app.timers.is_registered(automation._first_update)])
scenes.call("wm.inky_automator_toggle_automation")
scenes.record("off", [scenes.preferences().automate_theme, handlers(), colours()])
scenes.call("wm.inky_automator_toggle_automation")
scenes.record("on", [scenes.preferences().automate_theme, handlers()])
automation.update()
scenes.record("updated", colours())
"""
    results = run(blender, script, tmp_path).results

    assert results == {
        "started": [["_on_depsgraph_update", "_on_load"], True],
        "off": [False, [], INKY],
        "on": [True, ["_on_depsgraph_update", "_on_load"]],
        "updated": {"wire": TEXT_DIM, "wire_edit": SHADOW, "vertex": SHADOW},
    }


def test_disabling_the_add_on_restores_inkys_colours(blender: Session, tmp_path: Path) -> None:
    script = PRELUDE + """
automation.update()
addon_utils.disable(scenes.module_name(), default_set=True)
scenes.record("disabled", [handlers(), colours()])
"""
    results = run(blender, script, tmp_path).results

    assert results == {"disabled": [[], INKY]}


def test_disabling_the_add_on_with_automation_off_keeps_the_users_colours(blender: Session, tmp_path: Path) -> None:
    script = PRELUDE + """
scenes.preferences().automate_theme = False
view_3d.wire = (1.0, 0.0, 0.0)
addon_utils.disable(scenes.module_name(), default_set=True)
scenes.record("wire", colours()["wire"])
"""
    results = run(blender, script, tmp_path).results

    assert results == {"wire": [255, 0, 0]}


# Usage stats never start in a background Blender or from a working copy, so the
# script lets them start, and replaces the send so that nothing leaves the machine.
def test_the_toggle_is_counted(blender: Session, tmp_path: Path) -> None:
    script = """
usage_stats = scenes.addon("common.usage_stats")
usage_stats._in_background = lambda: False
usage_stats._packaged = lambda host: True
usage_stats._send = lambda url, beacon, done: done(usage_stats.Outcome.FAILED)
usage_stats.start(scenes.addon().HOST)
scenes.call("wm.inky_automator_toggle_automation")
scenes.record("counts", usage_stats._state.counts())
usage_stats.stop()
"""
    outcome = run(blender, script, tmp_path)

    assert outcome.errors == []
    assert outcome.results["counts"] == {"wm.inky_automator_toggle_automation": 1}
