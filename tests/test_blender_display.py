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


from pathlib import Path
from tooling.lib.blender_session import Session, run


PRELUDE = """
import bpy
import json

viewports = scenes.addon("modules.lib.viewports")
store = scenes.addon("modules.preferences.preferences").STORE
preferences = scenes.preferences()
view_3d = bpy.context.preferences.themes[0].view_3d
node_editor = bpy.context.preferences.themes[0].node_editor


def factors():
    return sorted({
        getattr(space.shading, name) for space in viewports.view_3d_spaces() for name in viewports.CAVITY_FACTORS
    })
"""


def test_front_faces_change_only_the_front_face_alpha(blender: Session, tmp_path: Path) -> None:
    script = PRELUDE + """
view_3d.face_front = (0.2, 0.4, 0.6, 0.0)
back = tuple(view_3d.face_back)
scenes.record("hidden", preferences.show_front_faces)
preferences.show_front_faces = True
scenes.record("inky", [round(channel * 255) for channel in view_3d.face_front])

view_3d.face_front[3] = 0.6
preferences.show_front_faces = False
scenes.record("off", [round(channel * 255) for channel in view_3d.face_front])
scenes.record("read off", preferences.show_front_faces)
preferences.show_front_faces = True
scenes.record("on", [round(channel * 255) for channel in view_3d.face_front])
scenes.record("read on", preferences.show_front_faces)
scenes.record("back", tuple(view_3d.face_back) == back)
"""
    results = run(blender, script, tmp_path).results

    assert results["hidden"] is False
    assert results["inky"] == [51, 102, 153, 128]
    assert results["off"] == [51, 102, 153, 0]
    assert results["read off"] is False
    assert results["on"] == [51, 102, 153, 153]
    assert results["read on"] is True
    assert results["back"] is True


def test_cavity_strength_sets_every_ridge_and_valley_in_every_3d_viewport(blender: Session, tmp_path: Path) -> None:
    script = PRELUDE + """
scenes.record("default", preferences.cavity_strength)
spaces = viewports.view_3d_spaces()
scenes.record("spaces", len(spaces))

for level in ("LOW", "HIGH", "MEDIUM"):
    preferences.cavity_strength = level
    scenes.record(level, [preferences.cavity_strength, factors()])

spaces[0].shading.cavity_ridge_factor = 0.7
scenes.record("custom", preferences.cavity_strength)
"""
    results = run(blender, script, tmp_path).results

    assert results["default"] == "MEDIUM"
    assert results["spaces"] > 1
    assert results["LOW"] == ["LOW", [0.5]]
    assert results["HIGH"] == ["HIGH", [1.5]]
    assert results["MEDIUM"] == ["MEDIUM", [1.0]]
    assert results["custom"] == ""


def test_noodle_curving_reads_and_writes_the_node_editor_theme(blender: Session, tmp_path: Path) -> None:
    script = PRELUDE + """
node_editor.noodle_curving = 2
scenes.record("read", preferences.noodle_curving)
preferences.noodle_curving = 7
scenes.record("written", node_editor.noodle_curving)
preferences.noodle_curving = 12
scenes.record("clamped", node_editor.noodle_curving)
"""
    results = run(blender, script, tmp_path).results

    assert results == {"read": 2, "written": 7, "clamped": 10}


def test_the_display_settings_are_not_saved_with_the_preferences(blender: Session, tmp_path: Path) -> None:
    script = PRELUDE + """
preferences.show_front_faces = True
preferences.cavity_strength = "HIGH"
preferences.noodle_curving = 7
store.save()
scenes.record("saved", sorted(json.loads(store.path().read_text())["preferences"]))
"""
    results = run(blender, script, tmp_path).results

    assert results["saved"] == ["automate_theme", "send_usage_stats", "show_sidebar_panel"]
