<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/cachysaver-brand-dark.png">
  <img src="assets/cachysaver-brand-light.png" alt="CachySaver" width="640">
</picture>

CachySaver is an animated terminal screensaver for **CachyOS with niri**. It rotates through [TerminalTextEffects](https://github.com/ChrisBuilds/terminaltexteffects) effects and its own **Cachy Halo** animation, drawing a customizable ASCII wordmark. It is inspired by [Omarchy's screensaver](https://omarchy.org/screensaver/) and is an independent community project.

The default wordmark is **CACHYOS**, drawn in the Delta Corps Priest 1 style used by Omarchy. On first install, you can choose another name, ASCII font, and terminal font. The optional Noctalia bar widget has no text label: a filled monitor in the current theme's accent color means automatic animations are on; an outlined monitor in the normal text color means they are off. The colors follow Noctalia's wallpaper palette.

## Idle behavior

The recommended integration uses **Noctalia v5's native idle action**. The bar widget controls automatic launch, not an immediate preview.

| Caffeine | CachySaver toggle | Idle result |
| --- | --- | --- |
| On | Either | Caffeine keeps the display awake; CachySaver stays closed. |
| Off | On | CachySaver starts after the configured timeout and shows animations. |
| Off | Off | CachySaver stays closed; Noctalia's other idle actions still apply. |

The toggle changes only CachySaver's idle action. Noctalia's Monitor off, Lock, and Lock & Suspend actions keep their configured behavior, so an enabled Monitor off action may turn the display off while CachySaver is running. During upgrade from older CachySaver versions, setup restores the Monitor off and Lock & Suspend enabled values saved by the old integration once, then removes that backup. CachySaver is visual only; it does not secure the session or replace a lock screen. Noctalia's [native idle actions respect Caffeine](https://docs.noctalia.dev/noctalia/v5.6.0/services/idle/).

## Requirements

CachyOS or another Arch-based system with niri is the supported desktop setup.

| Requirement | Purpose |
| --- | --- |
| Bash, GNU coreutils, util-linux | Installer, process handling, and `flock` |
| Python 3.11 or newer | Configuration and custom animations |
| TerminalTextEffects (`tte`) | Terminal animation effects |
| Kitty, Foot, or Alacritty | At least one terminal is required |
| niri and jq | Fullscreen window placement on the supported desktop |
| FIGlet or pyfiglet | Generate a custom display name |
| Noctalia v5 with plugin API 24 | Required for `--widget`, installed and running |
| swayidle | Required for `--integrate` without Noctalia |
| swaylock | Optional, used only when `lock_after = true` |

The default terminal font is `FantasqueSansM Nerd Font Mono`. Install that font or choose an installed family during branding. Terminals may substitute another font when it is missing.

Run the installer as your normal user. It checks dependencies before copying files. On Arch systems it asks before installing missing system packages with `sudo pacman -S --needed`. If no supported terminal is available, it installs Kitty. Missing TerminalTextEffects is installed for your user with `uv tool install terminaltexteffects`, after approval. Noctalia must be installed and started separately using its [installation documentation](https://docs.noctalia.dev/).

Unattended installation requires dependencies to be available already. Without an interactive terminal, missing dependencies cause installation to stop with a message. Declining installation also stops the installer. On other distributions, install the listed dependencies with your package manager first.

## Install from AUR

CachySaver is available on the [AUR](https://aur.archlinux.org/packages/cachysaver) for Arch Linux and derivatives, including CachyOS. The supported desktop is niri.

With Noctalia installed and running, install the package and configure it as your normal desktop user:

```bash
paru -S cachysaver
cachysaver --setup --widget
```

You can use `yay -S cachysaver` instead. Install Kitty, Foot, or Alacritty if you do not already have a supported terminal. The AUR helper resolves the TerminalTextEffects dependency. Add `kadhiravaneg/cachysaver:toggle` to your Noctalia bar, choose your delay, then enable automatic animations when ready:

```bash
cachysaver --timeout 300
cachysaver --enable
```

The AUR build uses FIGlet **Standard** for its default wordmark. Delta is excluded because its redistribution permission has not been confirmed. For fullscreen preview setup without Noctalia, run `cachysaver --setup` and configure your idle manager separately.

Update with your AUR helper, for example `paru -Syu`, and remove the package with `sudo pacman -R cachysaver` after running `cachysaver --disable`. Per-user settings remain after removal. The package's updater directs you to your package manager.

If switching from a source installation, remove the old user installation first so `~/.local/bin/cachysaver` does not shadow `/usr/bin/cachysaver`. Check the active executable with `readlink -f "$(command -v cachysaver)"`.

## Install from source with Noctalia

From this checkout:

```bash
./install.sh --widget
```

On a first interactive install, press Enter to keep the defaults or enter a display name, ASCII font, and terminal font. At the end, the installer asks whether to open a preview. Choose `y` to see the animations immediately, then press any key in the fullscreen screensaver window to close it. Use `--preview` to open it without the prompt, or `--no-preview` to skip the prompt in a scripted install. The installer copies the program into `~/.local/share/cachysaver`, creates `~/.local/bin/cachysaver`, and places editable settings in `~/.config/cachysaver`. It installs the Noctalia plugin and its native idle action **off by default**; click the bar widget to enable automatic animations. It removes an older CachySaver `swayidle` autostart block if one exists and preserves your branding and configuration on later runs.

The terminal installer shows a compact, colorful CACHYSAVER block logo when the terminal is wide enough. It falls back to a short title in narrow terminals and prints plain text in logs or when `NO_COLOR=1` is set.

Add **`kadhiravaneg/cachysaver:toggle`** to your Noctalia bar. Click the icon to enable or disable automatic animations; hover to read its state. If CachySaver previously ran under `swayidle`, stop that already-running process once or log out and back in. If your `cachysaver` bar widget still uses the older `cachyos/cachysaver:toggle` ID, rerun `./install.sh --widget --no-preview` to migrate it automatically.

The installer automatically adds a marked fullscreen rule to `~/.config/niri/config.kdl`. It validates the candidate config before writing and saves the previous file as `config.kdl.cachysaver-backup`. Reinstalling adds no duplicate managed rule. Niri reloads its configuration automatically, so new CachySaver windows open fullscreen.

## Install with swayidle (niri without Noctalia)

```bash
./install.sh --integrate
```

This writes `~/.config/swayidle/cachysaver.conf` and adds a marked `swayidle` autostart block to niri. The fullscreen rule is installed automatically. Log out and back in to activate the swayidle autostart. Automatic animations start off on first install; run `cachysaver --enable` when ready. You can also wire the [example swayidle config](config/swayidle.conf.example) yourself. The `swayidle` route uses the persistent CachySaver toggle, but **Noctalia Caffeine behavior is only guaranteed with the native Noctalia integration**.

## Use and customize

```bash
cachysaver                 # preview now
cachysaver --preview       # preview without locking after it closes
cachysaver --preview-effect cachy_halo  # watch Cachy Halo once
cachysaver --preview-effect cachy_tide  # watch the wave animation once
cachysaver --preview-effect cachy_radiance  # watch particles gather into the wordmark
cachysaver --preview-effect cachy_signal    # watch scanlines resolve the wordmark
cachysaver --preview-effect cachy_prism     # watch diagonal color bands cross the wordmark
cachysaver --preview-effect cachy_mosaic    # watch colored pieces assemble the wordmark
cachysaver --preview-effect cachy_butterfly # watch butterflies transform into the wordmark
cachysaver --preview-effect cachy_aurora    # watch color waves paint the wordmark
cachysaver --preview-effect cachy_drive     # watch a pixel car split into the wordmark
cachysaver --stop          # close an active preview or idle saver
cachysaver --status        # running or stopped
cachysaver --enabled       # enabled or disabled for automatic idle launch
cachysaver --disable       # disable automatic launch and close an active saver
cachysaver --enable        # enable automatic launch
cachysaver --list-effects  # list effects in the rotation
```

The default idle timeout is **180 seconds**. Edit `~/.config/cachysaver/config.toml` for the timeout, terminal, font size, output selection, effect filters, and other options. See [cachysaver.toml.example](cachysaver.toml.example) for every setting. `outputs = "primary"` targets the focused niri output; `"all"` starts one terminal per output. CachySaver discovers TTE effects from the installed `tte --help`, adds nine custom effects (`cachy_halo`, `cachy_tide`, `cachy_radiance`, `cachy_signal`, `cachy_prism`, `cachy_mosaic`, `cachy_butterfly`, `cachy_aurora`, and `cachy_drive`), then shuffles eligible effects without repeating one until the rotation finishes. With TTE 0.15.0, the default selection contains **37 TTE effects plus nine custom animations**. `dev_worm` is excluded for compatibility with older releases. Use `excluded_effects = ["dev_worm", "cachy_halo", "cachy_tide", "cachy_radiance", "cachy_signal", "cachy_prism", "cachy_mosaic", "cachy_butterfly", "cachy_aurora", "cachy_drive"]` if you prefer only the TTE effects.

Radiance gathers colored points into your wordmark, Signal reveals it through scanlines, Prism runs diagonal color bands across it, Mosaic assembles colored pieces, Butterfly turns a flapping butterfly into each letter, Aurora paints the wordmark between moving color waves, and Drive brings a pixel sports car into view before splitting it into colored pieces that reassemble as the wordmark. These effects derive hues from Noctalia's generated Niri accent when available, so wallpaper changes affect their colors. Without a Noctalia accent, the text effects use the terminal's themed ANSI colors and Drive's car uses a shaded blue palette.

After changing `idle_timeout`, rerun `./install.sh --widget` for Noctalia or `./install.sh --integrate` for `swayidle`. Restart `swayidle` or log out if using the latter.

Regenerate the wordmark with interactive prompts:

```bash
./install.sh --rebrand
```

For an unattended install, pass the choices directly:

```bash
./install.sh --widget --name "CACHYOS" --font delta --terminal-font "DejaVu Sans Mono"
```

`logo_font` is a FIGlet font (`delta` is bundled); `font_family` and `font_size` control the terminal text. You can edit `~/.config/cachysaver/branding/screensaver.txt` directly or set `ascii_art_path` to another text file. An explicit `ascii_art_path` takes precedence over generated branding. The bundled font's author and source are credited in [fonts/README.md](fonts/README.md).

### ASCII and terminal fonts

The **ASCII font** makes the large wordmark that TTE animates. These are useful starting points:

| ASCII font | Look | Digits | Availability |
| --- | --- | --- | --- |
| `delta` | Omarchy-style dense blocks | No | Bundled with CachySaver |
| `ansi_shadow` | Bold shaded blocks; a good choice for `JOKER53` | Yes | PyFiglet |
| `slant` | Angled letters | Yes | Arch FIGlet or PyFiglet |
| `big` | Wide, clean letters | Yes | Arch FIGlet or PyFiglet |
| `shadow` | Classic outline with depth | Yes | Arch FIGlet or PyFiglet |
| `isometric1` | Large 3D lettering | Yes | PyFiglet |
| `standard` | Compact and readable | Yes | Arch FIGlet or PyFiglet |

`delta` supports letters, spaces, and apostrophes. CachySaver rejects names with digits when that font is selected rather than silently dropping the digits. The [Arch `figlet` package](https://archlinux.org/packages/extra/x86_64/figlet/files/) includes `slant`, `big`, `shadow`, and `standard`; install PyFiglet for `ansi_shadow` and `isometric1`. If both renderers are installed, CachySaver tries FIGlet first and then PyFiglet for fonts FIGlet does not have.

At the **Terminal font** prompt, press Enter to keep `FantasqueSansM Nerd Font Mono`. This is the font used to display the ASCII characters in the fullscreen terminal, separate from the ASCII font above. To see installed terminal font families, run `fc-list : family | sort -u`. Use `fc-match "FantasqueSansM Nerd Font Mono"` to check the default on your system.

## Uninstall

```bash
./uninstall.sh
```

The script removes the user-installed program and plugin, disables the CachySaver Noctalia idle action, and removes the marked `swayidle` autostart block. It keeps your personal CachySaver config and branding. Remove the niri window rule manually if you added it.

## Verify

```bash
python test/install_test.py
python test/banner_test.py
python test/noctalia_integration_test.py
python test/launcher_test.py
python test/effects_test.py
lua test/widget_guard_test.lua
bash -n bin/cachysaver bin/cachysaver-noctalia install.sh uninstall.sh
shellcheck bin/cachysaver bin/cachysaver-noctalia install.sh uninstall.sh
```

The integration test uses a fake Noctalia CLI and does not change your desktop. Desktop checks are in [test/manual-checklist.md](test/manual-checklist.md).

The transparent GitHub logo has [light](assets/cachysaver-logo.svg) and [dark](assets/cachysaver-logo-dark.svg) variants, generated with DejaVu Sans Bold and a terminal-cell symbol. Install DejaVu fonts, then run `uv run --with fonttools python tools/generate_logo.py` to rebuild them and the compact installer logo after changing that font.
The Noctalia store [thumbnail](noctalia/thumbnail.webp) was exported with Noctalia's thumbnail generator using a [real CachySaver terminal capture](assets/noctalia-terminal-preview.png) from niri.

## License

CachySaver code is licensed under [MIT](LICENSE). The bundled FIGlet font is credited separately in [fonts/README.md](fonts/README.md).


### Change the idle delay

In Noctalia, open the CachySaver widget settings and change **Animation idle timeout (seconds)**. This setting controls the shared CachySaver delay on this computer.

From a terminal, query or set the delay:

```bash
cachysaver --timeout
cachysaver --timeout 300
```

Values from 1 to 86400 seconds are accepted. Noctalia receives the new delay immediately. For the swayidle integration, restart the CachySaver swayidle process after changing the delay.

The outlined README wordmark uses DejaVu Sans Bold, covered by [its font license](assets/wordmark-font-LICENSE.txt).

## Update

For a user installation, run:

```bash
cachysaver --update
```

The updater requires Git and internet access. It downloads the latest stable GitHub release into a temporary checkout and reruns its installer with your existing Noctalia or swayidle integration. Your branding, saved delay, and animation toggle are preserved. Run it as your normal user. Package-managed installations should be updated through the package manager.

The installer runs without interactive prompts during an update. If dependencies are missing, run the release installer interactively to approve their installation.

The installer includes the manual. Run `man cachysaver` or `cachysaver --help` for command details.


## AUR package preparation

A release-based PKGBUILD, per-user setup helper, submission metadata and a clean Arch lifecycle test are available in [packaging/aur](packaging/aur/README.md). The package targets niri on Arch Linux and derivatives. See the [test report](packaging/aur/TESTING.md) for coverage and packaging details.
