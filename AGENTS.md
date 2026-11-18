# Inky Automator

A companion extension for the Inky theme, in pure Python with no native module. It does two things:

- **Configure**, an operator that sets the viewport settings a theme file cannot hold: the matcap, cavity and overlays of every 3D Viewport in the open file.
- **Theme automation**, which changes a few of the 3D Viewport's theme colours as the mode, the wireframe overlay and the shading change, and puts Inky's own colours back when it is turned off. Ctrl W in the 3D Viewport flips the colours between dark and light until the next change.

Both are in the 3D Viewport sidebar's Inky tab, and theme automation is in the preferences' General tab too. The sidebar tab also has three display settings, which change the theme and the viewports as soon as they are set: front faces in the Face Orientation overlay, the cavity's strength, and the curve of node editor links. The extension never installs or applies the theme, and does not check that Inky is the current theme.

The shared conventions in `tooling/agents/conventions.md` apply here too. Read them before changing anything:

@tooling/agents/conventions.md


## Layout

```
ext_inky_automator/
├── __init__.py               METADATA and HOST, then the common.bootstrap call
├── blender_manifest.toml
├── ext.toml                  year and the files the zip includes
├── assets/matcaps/           inky-default.exr, and the licence of the Blender matcap it copies
├── modules/
│   ├── config/               Inky's colours, the viewport settings Configure sets, the cavity levels, the panel's
│   │                         tab, the keymap and the preferences' labels, descriptions and defaults
│   ├── preferences/          InkyAutomatorPreferences, with its General, Keymap and About tabs, and the usage
│   │                         stats setting
│   ├── lib/                  the theme rules, the theme writer, the matcap installer, the 3D Viewport spaces, the
│   │                         display settings' theme and cavity accessors, and the flip operator's poll checks
│   ├── automation/           theme automation's handlers and subscriptions, and its toggle and flip operators
│   ├── configure/            the Configure operator
│   ├── ui/                   the sidebar panel and its hide operator
│   └── postload/             the keymap
├── tests/                    pytest, including the Blender tests
├── common/                   ← ext_common (submodule)
└── tooling/                  ← ext_tooling (submodule, never shipped)
```

The feature groups are `automation`, `configure` and `ui`. They keep the default `ORDER` of 0. `postload` registers the keymap at `ORDER` 100.


## Rules for This Repository

- **Inky's colours are copied from Inky.** `config/theme.py` holds the `#rrggbb` values Inky's build writes for the `shadow`, `text_dim` and `white` tokens, `INKY_VALUES`, the colours Inky's template gives `wire`, `wire_edit` and `vertex`, and `FACE_FRONT`, the colour it gives `face_front`. If Inky changes any of them, change them here too.
- **Theme code stays in this extension**, not in `common`, since no other extension with code is expected to change Blender's theme.
- **`lib/theme_rules.py` and `lib/themes.py` import nothing from Blender or from the rest of the extension**, so pytest loads them from their files through `tests/module_files.py`. The rules return a shade for each setting, `SHADOW`, `TEXT_DIM` or `INKY`, and `automation` maps each shade to its colour.
- **Every operator idname, panel and preference name is permanent.** See Compatibility in the conventions. The matcap's file name, `inky-default.exr`, is permanent too, because every `.blend` file that uses it stores the name as `shading.studio_light`. A new version of the matcap replaces the file's contents under the same name.
- **The panel's tab is `config.panels.SIDEBAR_TAB`**, "Inky", not `common.ui.sidebar_tab`, which gives the extension's full name. The tab is named after the theme, so that another Inky extension can share it.


## Testing

- **pytest without Blender** covers every row of the theme rules, and the theme writer with a fake theme and preferences.
- **The Blender tests** (`tests/test_blender_*.py`) zip the working tree as `package.py` would, install it into a throwaway profile on each of `BLENDER_MIN` and `BLENDER_LATEST`, and run each test's script in a background Blender, through `ext_tooling`'s harness (see the conventions). They cover the theme writer against Blender's own theme, each mode's colours, the wireframe overlay and Wireframe shading, the flip and what ends it, the flip's poll and keymap item, subscribing again after a file loads, `is_dirty`, the toggle, the hide button, disabling the extension, Configure on every 3D Viewport of the factory startup, the matcap install, a failed install, each display setting reading and writing Blender's values, the display settings staying out of the preference file, the panel and preference tabs drawing, and the usage stats.
- **Background Blender runs no msgbus callbacks and no timers**, so the tests call `update()` where those would.
- **The profile is shared** by every test on one Blender. Its config folder is emptied before each run, but its datafiles and usage stats file are not. So the matcap test removes the installed matcap first, and one test counts every panel button.
- **Snapshots.** `tests/snapshots/registration.json` holds everything the extension registers. If a change is intended, rewrite it with `EXT_UPDATE_SNAPSHOTS=1` and check the diff.
- **Checked by hand** in a running Blender: switching workspaces and toggling the wireframe overlay from the interface, Ctrl W flipping the colours in Object Mode and Edit Mode and still running Sculpt Mode's face set binding, how the colours look on meshes, curves and lattices in each state, and the display settings' box in the sidebar, with each setting redrawing the viewports and node editors as it changes.


## How the Modules Fit Together

### Theme Automation

- **Starting and stopping.** `automation/theme_automation.py`'s `set_enabled()` starts and stops automation. The group's `register` starts it if the `automate_theme` preference is on, and `unregister` stops it. The preference's update callback imports the module inside the function and calls `set_enabled()`. The `preferences` group can't start it itself: on Reload Scripts it registers before `lib` reloads, so it would run `lib`'s old code.
- **The triggers** all call `update()`:
  - the `depsgraph_update_post` handler, which runs on every mode switch;
  - msgbus subscriptions to the wireframe overlay, the shading type and the window's workspace, which change no depsgraph data. A switch between two workspaces in the same mode only changes `Window.workspace`;
  - the `load_post` handler, which subscribes again, because Blender clears every subscription when a file loads;
  - a one-shot timer when automation starts, because the context has no mode while an extension registers.
- **`update()`** reads `context.mode` and each 3D Viewport of the window's screen, resolves them with `lib/theme_rules.py`, and writes the colours with `lib/themes.py`. It keeps no last colours: the depsgraph handler runs often, but the writer sets nothing unless a colour's bytes differ, because Blender stores each channel of a theme colour as a byte.
- **The flip.** `VIEW3D_OT_inky_automator_flip_wire_colours`, bound to Ctrl W in the 3D View keymap, calls `flip()`. `lib/themes.py`'s `flip_colours` turns each colour that is `SHADOW` into `TEXT_DIM`, and every other colour into `SHADOW`, so Inky's own colours flip too. `flip()` keeps the `ViewportState` it flipped in, and `update()` flips the colours while the state is unchanged. A change to the mode, or to a viewport's shading or wireframe overlay, ends the flip, and so do a file loading, stopping automation and a second Ctrl W. A selection or a transform runs the depsgraph handler but keeps the state, so the flip is kept.
- **The flip's poll** is `lib/polling.py`'s `FLIP_WIRE_COLOURS`. It fails in Sculpt Mode, where Ctrl W runs `sculpt.face_set_edit`, and Blender then passes the key on to that binding. It also fails while automation is off, since there are no automation colours to flip.
- **The rules.** `wire_edit` and `vertex` are `SHADOW` in mesh Edit Mode, `TEXT_DIM` in the curve, surface, curves and lattice Edit Modes, and Inky's own colour in every other mode. `wire` is `SHADOW` if any viewport draws the wireframe overlay over surfaces, in Solid, Material Preview or Rendered shading, and `TEXT_DIM` otherwise.
- **Saving.** Setting a theme colour marks the preferences as changed, and Blender then saves them if auto-save is on. `update()` writes with `mark_changed=False`, which sets `is_dirty` back, so automation's colours alone never cause a save. If something else changes the preferences, Blender saves automation's colours with them, including when Blender quits, since it saves the preferences before it disables extensions. So stopping automation writes Inky's colours with `mark_changed=True`, and Blender saves those instead.
- **Stopping** removes the handlers, the subscriptions and the timer, then writes Inky's colours. It does nothing if automation is not running, so disabling the extension with automation off keeps any colours the user set.

### Configure

- **The matcap.** `lib/matcaps.py` copies `assets/matcaps/inky-default.exr` into the user's `studiolights/matcap` folder and refreshes the studio lights, if the matcap is missing, not listed, or different from the shipped file. Blender's own install operator is not used, because over an installed matcap it adds a second entry, which shows the old image until Blender restarts. If the install fails, the error goes through `common.errors`, and Configure sets everything but the lighting and the matcap.
- **The settings** are the tables in `config/viewport.py`. Configure sets them on every 3D Viewport space in every screen, including one an area keeps while it shows another editor.
- **The matcap is set in Solid shading.** `studio_light` only lists matcaps in Solid shading, and only while `light` is `MATCAP`, so `light` comes first in the table, and each viewport is switched to Solid while its shading is set, then back. Outside Solid shading, `studio_light` reads as the viewport's HDRI.
- **Afterwards** Configure reports in the status bar that saving the startup file keeps the settings for new files. Blender does not undo changes to screens, so Configure is not undoable.

### The Display Settings

- **They are preferences with a getter and a setter**, `show_front_faces`, `cavity_strength` and `noodle_curving`, which read and write Blender's own values, so each shows what is currently set. They are `SKIP_SAVE`, so the preference store never saves or restores them. Each getter and setter imports `lib` inside the function, as `_update_automate_theme` does.
- **Front faces** set only the alpha of the theme's `view_3d.face_front`, so the colour and `face_back` are kept. Turning them off remembers the alpha. Turning them on puts back that alpha, or `FACE_FRONT`'s if they were not turned off since the extension loaded. Blender's default theme gives front faces an alpha of 0.
- **The cavity** levels in `config/display.py` set the World and Screen ridge and valley factors of every 3D Viewport in the file, as Configure does. The getter reads the viewport the panel is in, or the file's first viewport outside one. If its four factors are not all one level's factor, the getter returns `NO_ITEM`, a value no item has, and Blender shows no level as selected. Measured on 4.5.0 and 5.2.3.
- **Noodle curving** is the theme's `node_editor.noodle_curving`, which Blender limits to 0–10.
- **Saving.** Theme changes mark the preferences as changed, so Blender saves them with the theme, unlike automation's colours. The cavity factors are saved in the `.blend` file, like Configure's settings.

### The Panel

`VIEW3D_PT_inky_automator` draws Configure, the toggle operator pressed while automation is on, a box of the display settings, and a Hide This Tab button. The toggle and the hide button are operators rather than the preferences themselves, so that the usage stats count them. The panel's `poll` reads `show_sidebar_panel`, so turning that preference off hides the panel, and the Inky tab with it. Hide This Tab turns it off, and its tooltip says where to turn it back on.
