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


MATCAP_NAME = "inky-default.exr"

OVERLAY_SETTINGS = {
    "show_floor": False,
    "show_axis_x": False,
    "show_axis_y": False,
    "show_axis_z": False,
    "show_cursor": False,
    "show_stats": True,
}

# `studio_light` only accepts a matcap while `light` is `MATCAP`, so `light` is set first.
SHADING_SETTINGS = {
    "light": "MATCAP",
    "studio_light": MATCAP_NAME,
    "show_cavity": True,
    "cavity_type": "BOTH",
    "cavity_ridge_factor": 1.0,
    "cavity_valley_factor": 1.0,
    "curvature_ridge_factor": 1.0,
    "curvature_valley_factor": 1.0,
}

MATCAP_SETTINGS = ("light", "studio_light")
