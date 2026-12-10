# CachySaver

A terminal screensaver for CachyOS + niri, inspired by [Omarchy's screensaver](https://omarchy.org/screensaver/) and powered by [TerminalTextEffects](https://github.com/ChrisBuilds/terminaltexteffects). It shuffles the full TTE effect set and plays every eligible effect once before reshuffling. With TTE 0.15.0 and the default config, that is all 37 effects in Omarchy's `ttfx` set. It is an independent community project.

## Requirements

- niri, swayidle, Python 3.11+, Bash, `flock`, and one of kitty, foot, or Alacritty. `jq` is needed to place windows on specific outputs.
- TTE: `paru -S python-terminaltexteffects` (AUR), or `uv tool install terminaltexteffects`.
- FIGlet for name and ASCII font generation: `sudo pacman -S figlet`, or `uv tool install pyfiglet`. The Arch package depends on `figlet`.
- Optional: `swaylock` if `lock_after = true`. Locking stays off by default. Your existing Noctalia lock/suspend settings can run independently.

## Install on CachyOS + niri

```bash
./install.sh --integrate
```

This copies files to `$XDG_DATA_HOME/cachysaver` (default `~/.local/share/cachysaver`), puts an editable configuration and logo at `$XDG_CONFIG_HOME/cachysaver` (default `~/.config/cachysaver`), creates `~/.local/bin/cachysaver`, writes a dedicated swayidle config, and adds one marked swayidle autostart block to niri's `config.kdl`. On first interactive install it asks for a display name (default `CACHY'OS`), ASCII font (default `delta`, the Delta Corps Priest 1 style used by Omarchy), and terminal font. Running it again updates the program without replacing your branding or duplicating the autostart block. Without `--integrate`, the script asks before editing niri when run interactively.

**Add the window rule manually** to `~/.config/niri/config.kdl` from [config/niri-window-rule.kdl.example](config/niri-window-rule.kdl.example):

```kdl
window-rule {
    match app-id="^cachysaver$"
    open-fullscreen true
}
```

Then log out and back in so niri reads the rule and starts swayidle. The installer prints these instructions. Check the window app ID with `niri msg windows` if your terminal behaves differently. Niri can match and fullscreen the terminal at creation; CachySaver uses `niri msg` to move a named window to its intended output when `outputs = "all"`.

If you want to wire swayidle yourself, copy [config/swayidle.conf.example](config/swayidle.conf.example) into your swayidle config and run `swayidle -C /path/to/config` from niri autostart. Keep its timeout in sync with `idle_timeout` in the TOML file.

## Run and configure

```bash
cachysaver                 # start now
cachysaver --stop          # stop all instances (also used by swayidle resume)
cachysaver --status
cachysaver --enabled       # enabled or disabled for automatic idle launch
cachysaver --disable       # turn off automatic launch; stop an active saver
cachysaver --enable        # turn automatic launch back on
cachysaver --list-effects  # show the active rotation
```

Edit `~/.config/cachysaver/config.toml`. Use `ascii_art_path` to point at another text file, or edit `~/.config/cachysaver/branding/screensaver.txt`. `included_effects` and `excluded_effects` filter the rotation; `dev_worm` is excluded by default for compatibility with older TTE versions. TTE 0.15.0 does not include it, so all 37 current effects play. The effect list is discovered from the installed `tte --help`, so it follows TTE upgrades. `outputs = "primary"` targets the currently focused output; `"all"` starts one terminal per connected niri output. `frame_rate` controls TTE speed. After changing `idle_timeout`, rerun `./install.sh --integrate` to regenerate swayidle's timeout line, then restart swayidle or log out and back in.

To regenerate the logo or select a new font, run `./install.sh --rebrand` for prompts. For an unattended install, use `./install.sh --integrate --name "YOUR NAME" --font delta --terminal-font "DejaVu Sans Mono"`. `font_family` and `font_size` in the TOML file control the fullscreen terminal text; `logo_font` controls FIGlet's ASCII lettering. `figlet -I2` or `pyfiglet -l` lists installed ASCII fonts. A custom `ascii_art_path` takes precedence over generated branding.

## Noctalia bar widget

Run `./install.sh --widget` to copy and enable the optional Noctalia v5 bar widget. In Noctalia bar settings add the plugin widget `cachyos/cachysaver:toggle`. Clicking it enables or disables **automatic idle launch**; it does not show the screensaver immediately. Turning it off also closes an active saver. The choice persists across login and reboot. The plugin source is in `noctalia/` and is packaged under `/usr/share/cachysaver/noctalia/` for distribution. This integration requires Noctalia v5 and is separate from niri's idle launch.

The bundled Delta Corps Priest 1 FIGlet font is credited in `fonts/README.md`. CachySaver adds an apostrophe glyph to support its default name.

On a missing TTE dependency, `cachysaver` prints its install commands. Without a supported terminal, it runs directly in the current interactive TTY. Press any key to exit the terminal renderer if swayidle's resume command is unavailable. The renderer hides the cursor while active and restores it on exit. CachySaver does not inhibit system sleep, so your normal idle suspend policy can still run. Because a screensaver is not a lock screen, it should not be used as one.

## Arch package

`PKGBUILD` builds from this checkout with `makepkg -si`. Its TTE dependency is the AUR package `python-terminaltexteffects`; if the package manager cannot resolve AUR dependencies automatically, install that first. For per-user config and niri wiring, run `./install.sh --integrate` from this checkout afterward.

## Uninstall

```bash
./uninstall.sh
```

It removes the installed user files, dedicated swayidle file, and marked niri autostart block. It leaves your personal config and branding in place. Remove the manually added niri window rule yourself.

## Verify

Run `bash -n bin/* install.sh uninstall.sh`, `shellcheck bin/* install.sh uninstall.sh`, and `python -m py_compile bin/cachysaver-config`. See [test/manual-checklist.md](test/manual-checklist.md) for desktop acceptance checks.
