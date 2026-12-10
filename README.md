# Screensaver Cachy

An Omarchy-inspired animated ASCII screensaver built as a native **Noctalia 5 plugin** for CachyOS desktops. It uses Noctalia's idle API and full-screen Wayland layer surfaces. It cycles through assemble, digital rain, dissolve, and signal wave effects independently on each output after 150 seconds idle and disappears on user input. No extra daemon or browser is required.

The screensaver is visual only. Noctalia still handles locking, display power, and suspend independently. Set the screensaver timeout below your lock/suspend timeout.

## Develop locally

Requires Noctalia 5.4 or newer with plugin API 36 or newer. Tested against Noctalia 5.6 on CachyOS Niri.

```bash
mkdir -p ~/.local/share/noctalia/plugins
ln -s "$(pwd)/plugin" ~/.local/share/noctalia/plugins/screensaver-cachy
noctalia msg plugins enable kadhir/screensaver-cachy
```

Then set the idle timeout and accent in Noctalia Settings → Plugins. For an immediate preview:

```bash
noctalia msg plugin kadhir/screensaver-cachy:idle all show
noctalia msg plugin kadhir/screensaver-cachy:idle all hide
```

## Package

`plugin/` is the distributable plugin directory. Place it under `$XDG_DATA_HOME/noctalia/plugins/screensaver-cachy` and enable it in Noctalia. A future CachyOS package can ship this directory under `/usr/share` and copy it into the user plugin directory on activation. Noctalia plugins are desktop-specific; CachyOS itself does not define a universal screensaver plugin API.

## Project

Licensed under MIT. This is an independent community project, not an official CachyOS or Omarchy component.
