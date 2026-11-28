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


from typing import Any
from types import SimpleNamespace
from tests.module_files import load


themes = load("modules/lib/themes.py")

GRAY = (166 / 255,) * 3


# Blender marks the preferences as changed whenever a theme color is set.
class Section:
    preferences: Any
    writes: list[str]

    def __init__(self, preferences: Any, **colors: tuple[float, ...]) -> None:
        object.__setattr__(self, "preferences", preferences)
        object.__setattr__(self, "writes", [])

        for name, color in colors.items():
            object.__setattr__(self, name, color)

    def __setattr__(self, name: str, value: Any) -> None:
        self.writes.append(name)
        self.preferences.is_dirty = True
        object.__setattr__(self, name, value)


def theme(dirty: bool, **colors: tuple[float, ...]) -> tuple[Any, Any]:
    preferences = SimpleNamespace(is_dirty=dirty)

    return preferences, Section(preferences, **colors)


def test_a_hex_color_becomes_channels_from_zero_to_one() -> None:
    assert themes.color_from_hex("#a6a6a6") == GRAY
    assert themes.color_from_hex("#ff000080") == (1.0, 0.0, 0.0, 128 / 255)


def test_colors_that_round_to_the_same_bytes_are_equal() -> None:
    assert themes.color_bytes((0.6512, 0.6512, 0.6512)) == themes.color_bytes(GRAY) == (166, 166, 166)


def test_only_colors_that_differ_are_set() -> None:
    preferences, section = theme(False, wire=(0.0, 0.0, 0.0), vertex=GRAY)

    changed = themes.set_theme_colors(preferences, section, {"wire": GRAY, "vertex": (0.6512,) * 3}, mark_changed=True)

    assert changed
    assert section.writes == ["wire"]


def test_nothing_is_set_when_every_color_matches() -> None:
    preferences, section = theme(False, wire=GRAY)

    assert not themes.set_theme_colors(preferences, section, {"wire": GRAY}, mark_changed=True)
    assert section.writes == []


def test_clean_preferences_stay_clean_unless_marked_changed() -> None:
    preferences, section = theme(False, wire=(0.0, 0.0, 0.0))
    themes.set_theme_colors(preferences, section, {"wire": GRAY}, mark_changed=False)

    assert not preferences.is_dirty

    preferences, section = theme(False, wire=(0.0, 0.0, 0.0))
    themes.set_theme_colors(preferences, section, {"wire": GRAY}, mark_changed=True)

    assert preferences.is_dirty


def test_preferences_that_were_already_changed_stay_changed() -> None:
    preferences, section = theme(True, wire=(0.0, 0.0, 0.0))
    themes.set_theme_colors(preferences, section, {"wire": GRAY}, mark_changed=False)

    assert preferences.is_dirty


def test_flipping_makes_dark_colors_light_and_every_other_color_dark() -> None:
    dark, light, white = (0.0,) * 3, GRAY, (228 / 255,) * 3
    colors = {"wire": light, "wire_edit": dark, "vertex": white}

    assert themes.flip_colors(colors, dark, light) == {"wire": dark, "wire_edit": light, "vertex": dark}


def test_flipping_compares_colors_as_bytes() -> None:
    dark, light = (0.0,) * 3, GRAY

    assert themes.flip_colors({"wire": (0.001,) * 3}, dark, light) == {"wire": light}
