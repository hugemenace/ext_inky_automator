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


# Usage stats never start in a background Blender or from a working copy, so the
# script lets them start, and replaces the send so that nothing leaves the machine.
SCRIPT = """
usage_stats = scenes.addon("common.usage_stats")
usage_stats._in_background = lambda: False
usage_stats._packaged = lambda host: True
usage_stats._send = lambda url, beacon, done: done(usage_stats.Outcome.FAILED)
usage_stats.start(scenes.addon().HOST)

scenes.call("view3d.inky_automator_configure")
scenes.call("wm.inky_automator_toggle_automation")
scenes.call("wm.inky_automator_toggle_automation")
scenes.call("wm.inky_automator_hide_sidebar_panel")

scenes.record("counts", usage_stats._state.counts())
usage_stats.stop()
"""


def test_the_panel_buttons_are_counted(blender: Session, tmp_path: Path) -> None:
    outcome = run(blender, SCRIPT, tmp_path)

    assert outcome.errors == []
    assert outcome.results["counts"] == {
        "view3d.inky_automator_configure": 1,
        "wm.inky_automator_hide_sidebar_panel": 1,
        "wm.inky_automator_toggle_automation": 2,
    }
