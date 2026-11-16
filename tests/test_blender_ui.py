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


# Background Blender cannot draw, so this test draws the panel and every preference tab into a
# recorder that checks each property and operator the draw names against what is registered. The
# toggle is drawn with automation on and off, and the panel is hidden while its preference is off.
SCRIPT = """
scenes.record("on", scenes.draw_everything())
scenes.preferences().automate_theme = False
scenes.record("off", scenes.draw_everything())
scenes.preferences().show_sidebar_panel = False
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
    assert results["hidden"]["drawn"] == {**DRAWN, "VIEW3D_PT_inky_automator": "hidden"}
