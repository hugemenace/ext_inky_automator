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


# Background Blender cannot draw, so this test draws the panel and every preference tab into a
# recorder that checks each property and operator the draw names against what is registered.
# The toggle is drawn with automation on and off, and the panel is hidden by its own button.
SCRIPT = """
scenes.record("on", scenes.draw_everything())
scenes.preferences().automate_theme = False
scenes.record("off", scenes.draw_everything())
scenes.call("wm.inky_automator_hide_sidebar_panel")
scenes.record("preference", scenes.preferences().show_sidebar_panel)
scenes.record("hidden", scenes.draw_everything())
"""

DRAWN = {
    "VIEW3D_PT_inky_automator": "drawn",
    "preferences GENERAL": "drawn",
    "preferences KEYMAP": "drawn",
    "preferences ABOUT": "drawn",
}


def test_the_panel_and_every_preference_tab_draw(blender: Session, tmp_path: Path) -> None:
    results = run(blender, SCRIPT, tmp_path).results

    for state in ("on", "off", "hidden"):
        assert results[state]["problems"] == []

    assert results["on"]["drawn"] == DRAWN
    assert results["off"]["drawn"] == DRAWN
    assert results["preference"] is False
    assert results["hidden"]["drawn"] == {**DRAWN, "VIEW3D_PT_inky_automator": "hidden"}


# Each operator, run from a script in each scene where its poll passes, finishes or reports a message.
def test_no_operator_lets_an_exception_escape_when_run_from_a_script(blender: Session, tmp_path: Path) -> None:
    assert run(blender, 'scenes.record("escaped", scenes.sweep_operators())\n', tmp_path).results["escaped"] == []
