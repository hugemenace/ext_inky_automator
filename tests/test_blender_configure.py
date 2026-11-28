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


OVERLAY = {
    "show_floor": False,
    "show_axis_x": False,
    "show_axis_y": False,
    "show_axis_z": False,
    "show_cursor": False,
    "show_stats": True,
}

SHADING = {
    "light": "MATCAP",
    "studio_light": "inky-default.exr",
    "show_cavity": True,
    "cavity_type": "BOTH",
    "cavity_ridge_factor": 1.0,
    "cavity_valley_factor": 1.0,
    "curvature_ridge_factor": 1.0,
    "curvature_valley_factor": 1.0,
}

PRELUDE = """
import bpy

configure = scenes.addon("modules.configure.configure")
matcaps = scenes.addon("modules.lib.matcaps")
OVERLAY = ("show_floor", "show_axis_x", "show_axis_y", "show_axis_z", "show_cursor", "show_stats")
SHADING = (
    "light", "studio_light", "show_cavity", "cavity_type",
    "cavity_ridge_factor", "cavity_valley_factor", "curvature_ridge_factor", "curvature_valley_factor",
)


# `studio_light` reads as the HDRI outside Solid shading, so the shading is read in Solid.
def settings(space):
    shading_type = space.shading.type
    space.shading.type = "SOLID"
    overlay = {name: getattr(space.overlay, name) for name in OVERLAY}
    shading = {name: getattr(space.shading, name) for name in SHADING}
    space.shading.type = shading_type

    return [overlay, shading]


def distinct(values):
    unique = []

    for value in values:
        if value not in unique:
            unique.append(value)

    return unique
"""


def test_configure_sets_every_3d_viewport_and_keeps_its_shading_type(blender: Session, tmp_path: Path) -> None:
    script = PRELUDE + """
spaces = configure.view_3d_spaces()
types = [space.shading.type for space in spaces]
scenes.record("result", scenes.call("view3d.inky_automator_configure"))
scenes.record("spaces", len(spaces))
scenes.record("types", sorted(set(types)))
scenes.record("kept", [space.shading.type for space in spaces] == types)
scenes.record("settings", distinct(settings(space) for space in spaces))
"""
    outcome = run(blender, script, tmp_path)

    assert outcome.errors == []
    assert outcome.results["result"] == ["FINISHED"]
    assert outcome.results["spaces"] > 1
    assert len(outcome.results["types"]) > 1
    assert outcome.results["kept"] is True
    assert outcome.results["settings"] == [[OVERLAY, SHADING]]
    assert "save the startup file (File > Defaults > Save Startup File)" in outcome.output


def test_the_matcap_is_installed_once_and_again_when_it_differs(blender: Session, tmp_path: Path) -> None:
    script = PRELUDE + """
shipped = matcaps.shipped_matcap().read_bytes()
installed = matcaps.installed_matcap()
installed.unlink(missing_ok=True)
scenes.record("first", matcaps.install_matcap())
scenes.record("second", matcaps.install_matcap())
installed.write_bytes(b"an earlier matcap")
scenes.record("changed", matcaps.install_matcap())
scenes.record("replaced", installed.read_bytes() == shipped)
lights = [light.name for light in bpy.context.preferences.studio_lights if light.type == "MATCAP"]
scenes.record("listed", lights.count("inky-default.exr"))
"""
    results = run(blender, script, tmp_path).results

    assert results == {"first": True, "second": False, "changed": True, "replaced": True, "listed": 1}


def test_a_failed_install_still_sets_everything_but_the_matcap(blender: Session, tmp_path: Path) -> None:
    script = PRELUDE + """
def fail():
    raise OSError("The studio lights folder is read-only")


configure.install_matcap = fail
space = configure.view_3d_spaces()[0]
light = space.shading.light
scenes.record("result", scenes.call("view3d.inky_automator_configure"))
overlay, shading = settings(space)
scenes.record("overlay", overlay)
scenes.record("cavity", shading["show_cavity"])
scenes.record("light", space.shading.light == light)
"""
    outcome = run(blender, script, tmp_path)

    assert outcome.results["result"] == ["FINISHED"]
    assert outcome.results["overlay"] == OVERLAY
    assert outcome.results["cavity"] is True
    assert outcome.results["light"] is True
    assert "The studio lights folder is read-only" in outcome.output
