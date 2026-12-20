# AUR preparation

CachySaver targets niri on Arch Linux and derivatives, including CachyOS. AUR availability does not imply support for every compositor. Noctalia is optional.

## Build

Install the AUR dependency `python-terminaltexteffects` first. In this directory:

```sh
makepkg --verifysource
makepkg -si
```

The PKGBUILD downloads the v0.12.11 source archive and verifies its SHA-256 checksum. AUR builds generate their banners with FIGlet Standard and use `logo_font = "standard"`. The package contains MIT app code and BSD-3-Clause FIGlet-generated assets with the FIGlet notice. It adds the adjacent per-user setup helper. The package installs no services, modifies no desktop configuration during pacman installation, and downloads no code from package hooks.

## User setup

Run as the desktop user:

```sh
cachysaver --setup --widget
```

Noctalia must already be installed and running. For fullscreen preview setup without Noctalia, run `cachysaver --setup`. Configure your own idle manager for automatic launch in that case.

The helper creates configuration only when absent, installs a validated niri fullscreen rule with a backup, and leaves animations disabled on first setup. Use `cachysaver --timeout 300` and `cachysaver --enable` when ready.

For a custom wordmark:

```sh
cachysaver-brand KADHIR standard > ~/.config/cachysaver/branding/screensaver.txt
```

Use Kitty, Foot, or Alacritty. A terminal is optional in package metadata because any one of those providers can satisfy the runtime requirement. Install niri and jq for the supported desktop and output placement.

## Update and removal

Use your AUR helper or rebuild the package to update. System installations reject `cachysaver --update`.

Run `cachysaver --disable` before removal, then `sudo pacman -R cachysaver`. Pacman removes package-owned files. Personal configuration, the Noctalia widget copy and niri rules remain user-owned. Remove those through your desktop settings if desired.

A previous user installation in `~/.local/bin` can take precedence over `/usr/bin`. Remove the old user installation before switching, and verify `readlink -f "$(command -v cachysaver)"` resolves to `/usr/bin/cachysaver`.

## Clean Arch lifecycle test

The test installs real Arch packages and builds the actual AUR TerminalTextEffects dependency in a disposable container. Run it with a writable copy of this directory mounted at `/work`, with the dependency's reviewed PKGBUILD saved there as `tte-PKGBUILD`:

```sh
docker run --rm -v "$PWD:/work" archlinux:base-devel bash /work/test-clean-arch.sh
```

The test exercises installation, a package-release upgrade from 0.12.11-3 to 0.12.11-4, repeated per-user setup, 300-second delay preservation, custom ASCII preservation, effect discovery, the manual, system updater rejection and pacman removal.

A container validates packaging and command behavior. Fullscreen placement, Noctalia GUI behavior, keyboard dismissal and GPU rendering require a niri desktop session.

## Before submission

The AUR submission consists of `PKGBUILD`, `.SRCINFO` and `cachysaver --setup`. Do not upload downloaded archives, test logs or binary packages. The maintainer contact matches the repository Git identity. The Delta font is excluded from the AUR binary package because the inspected source headers provide attribution without explicit redistribution terms. See [the font review](FONT-LICENSE.md). The source archive remains the existing upstream release, while the PKGBUILD installs Standard-font assets.
