# Inky Automator

Inky's viewport defaults and adaptive theme colours

Inky Automator is a companion extension for the [Inky](https://extensions.hugemenace.co/inky) theme. It sets up Blender's 3D Viewport the way Inky is designed to be used, with one click, and adjusts a few theme colours as you work, so that wireframes, curves and points stay easy to see against Inky's dark viewport. Install Inky first: Inky Automator does not install or apply the theme.

## Features

- One-click setup of every 3D Viewport in the file: Inky's matcap, cavity, statistics, and no floor, axes or 3D cursor
- Installs the matcap Inky is designed around for you, including in Blender 4.5, which does not ship with it
- Wire and vertex colours that change with the mode, so curves and lattices stay visible in Edit Mode while meshes keep their dark wires
- Wire colours that follow the wireframe overlay and Wireframe shading in Object Mode
- A shortcut, Ctrl W, that flips the wire colours between dark and light when the automatic choice doesn't suit what you're looking at
- Theme automation that can be turned off, putting Inky's own colours back
- Quick display settings in the sidebar: show or hide the blue front faces of the Face Orientation overlay, set the cavity to Low, Medium or High, and change how much node links curve
- A sidebar tab that can be hidden once you're set up

## Requirements

- Blender 4.5 LTS or newer.
- The [Inky](https://extensions.hugemenace.co/inky) theme.

## Installation

### From the Huge Menace Extension Repository

This is the recommended way to install, because Blender then keeps Inky Automator up to date.

1. In Blender, open **Edit › Preferences › Get Extensions**.
2. Open the **Repositories** menu, choose **+**, then **Add Remote Repository**.
3. Enter this URL, turn on **Check for Updates on Startup**, and choose **Create**:

   ```
   https://extensions.hugemenace.co/index.json
   ```

4. Search for **Inky Automator** and choose **Install**.

[Inky's page](https://extensions.hugemenace.co/inky) has the same steps, and [extensions.hugemenace.co](https://extensions.hugemenace.co) lists every Huge Menace extension.

### Offline, from GitHub Releases

1. Download `inky_automator-<version>.zip` from the [latest release](https://github.com/hugemenace/ext_inky_automator/releases/latest), or from [Inky's page](https://extensions.hugemenace.co/inky).
2. In Blender, open **Edit › Preferences › Get Extensions**, open the menu beside **Repositories**, and choose **Install from Disk**.
3. Select the zip you downloaded.

Blender doesn't update an extension installed from disk. Install the next release the same way, or switch to the extension repository.

### Your Settings

Inky Automator saves its preferences to `inky_automator_preferences.json` in Blender's config folder, and restores them when it is installed again. Settings carry over when you reinstall, update, or move between the two install methods.

## Using It

Open the 3D Viewport's sidebar (**N**) and choose the **Inky** tab.

- **Configure** sets every 3D Viewport in the open file. To start new files with the same settings, save the startup file afterwards with **File › Defaults › Save Startup File**.
- **Theme Automation** turns the adaptive colours on or off. It is on when you first install Inky Automator.
- **Ctrl W** in the 3D Viewport flips the wire and vertex colours: dark wires turn light, and light ones dark. They stay flipped until you switch modes, change the shading, or toggle the wireframe overlay. Press Ctrl W again to flip them back. It does nothing in Sculpt Mode, where Ctrl W edits face sets, or while Theme Automation is off. You can rebind it on the extension's **Keymap** tab in the preferences.
- Below them, **Front Faces**, **Cavity** and **Noodle Curving** change the theme and viewports straight away, and always show what is currently set. Front Faces only hides the front faces' colour: back faces still show in red. Cavity sets every 3D Viewport in the file.
- **Hide This Tab**, at the bottom, hides the Inky tab once you're set up and have saved your startup file.

Theme Automation is also on the **General** tab of the extension's preferences, where **Show in the Sidebar** brings the Inky tab back. While the tab is hidden, Configure is still in the 3D Viewport's search menu (**F3**).

The full documentation is at [extensions.hugemenace.co/inky/docs](https://extensions.hugemenace.co/inky/docs).

## Reporting Issues

Report bugs and request features on the [issue tracker](https://github.com/hugemenace/ext_inky_automator/issues). For a bug, include your Blender version, operating system and the steps that cause it.

## Development

```
git clone --recursive https://github.com/hugemenace/ext_inky_automator.git
cd ext_inky_automator
python tooling/bootstrap.py
python tooling/bootstrap.py --hook
python tooling/check.py
```

- `--recursive` checks out the submodules: `tooling/`, the shared tooling, and `common/`, the shared extension code. In a clone made without it, run `git submodule update --init`.
- `bootstrap.py` needs Python 3.14, the version CI uses. It creates `.venv` with the development dependencies. Then `--hook` installs git hooks that check the formatting of the staged files and the commit message before each commit.
- `check.py` runs every check a release needs. The smoke test needs `BLENDER_MIN` and `BLENDER_LATEST` set to Blender 4.5.0 and the latest release. Leave it out with `--skip smoke`.

To try your changes in Blender, link the repository into Blender's `extensions/user_default/` folder as `inky_automator`, then enable it in **Preferences › Add-ons**.

## Contributing

Contributions are welcome. Before changing code, read [AGENTS.md](AGENTS.md) for how this repository fits together, and [tooling/agents/conventions.md](https://github.com/hugemenace/ext_tooling/blob/main/agents/conventions.md) for the style, naming and commit conventions every Huge Menace repository follows. Both apply to people and coding agents alike.

- Open an issue to discuss anything large before starting on it.
- Keep each pull request to one change. Its title is a conventional commit, such as `fix: keep the selection after undo`.

## Supporting Huge Menace

Inky Automator is free and open source. If it saves you time, you can support its development on [Patreon](https://www.patreon.com/hugemenace).

## License

Inky Automator is free software, licensed under the GNU General Public License, version 3 or later. See [LICENSE](LICENSE) and [gpl-3.0.txt](gpl-3.0.txt). The matcap, `assets/matcaps/inky-default.exr`, is a copy of one of Blender's own matcaps, which are licensed as CC0 or public domain. See [assets/matcaps/LICENSE.txt](assets/matcaps/LICENSE.txt).
