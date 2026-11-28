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


from tests.module_files import load


rules = load("modules/lib/theme_rules.py")
theme = load("modules/config/theme.py")

Viewport = rules.Viewport
ViewportState = rules.ViewportState

SOLID = Viewport("SOLID", False)
SOLID_WIREFRAMES = Viewport("SOLID", True)
WIREFRAME_WIREFRAMES = Viewport("WIREFRAME", True)


def resolve(mode: str, *viewports: object) -> dict[str, str]:
    return rules.resolve(ViewportState(mode, tuple(viewports)))


def test_mesh_edit_mode_keeps_dark_edit_colours() -> None:
    assert resolve("EDIT_MESH", SOLID) == {"wire": "TEXT_DIM", "wire_edit": "SHADOW", "vertex": "SHADOW"}


def test_curve_surface_curves_and_lattice_edit_modes_use_light_edit_colours() -> None:
    for mode in ("EDIT_CURVE", "EDIT_SURFACE", "EDIT_CURVES", "EDIT_LATTICE"):
        shades = resolve(mode, SOLID)

        assert (shades["wire_edit"], shades["vertex"]) == ("TEXT_DIM", "TEXT_DIM"), mode


def test_other_modes_use_inkys_edit_colours() -> None:
    for mode in ("OBJECT", "SCULPT", "EDIT_ARMATURE", "EDIT_TEXT", "PAINT_WEIGHT"):
        shades = resolve(mode, SOLID)

        assert (shades["wire_edit"], shades["vertex"]) == ("INKY", "INKY"), mode


def test_the_wireframe_overlay_over_surfaces_makes_wires_dark() -> None:
    for shading in ("SOLID", "MATERIAL", "RENDERED"):
        assert resolve("OBJECT", Viewport(shading, True))["wire"] == "SHADOW", shading
        assert resolve("OBJECT", Viewport(shading, False))["wire"] == "TEXT_DIM", shading


def test_wireframe_shading_keeps_wires_light_even_with_the_overlay_on() -> None:
    assert resolve("OBJECT", WIREFRAME_WIREFRAMES)["wire"] == "TEXT_DIM"


def test_wires_follow_the_viewports_in_edit_mode_too() -> None:
    assert resolve("EDIT_CURVE", SOLID_WIREFRAMES)["wire"] == "SHADOW"


def test_one_viewport_with_wires_over_surfaces_makes_wires_dark() -> None:
    assert resolve("OBJECT", SOLID, WIREFRAME_WIREFRAMES, SOLID_WIREFRAMES)["wire"] == "SHADOW"
    assert resolve("OBJECT", SOLID, WIREFRAME_WIREFRAMES)["wire"] == "TEXT_DIM"


def test_no_viewports_keeps_wires_light() -> None:
    assert resolve("OBJECT")["wire"] == "TEXT_DIM"


def test_inky_has_a_colour_for_every_setting_the_rules_change() -> None:
    assert set(resolve("OBJECT", SOLID)) == set(theme.INKY_VALUES)
