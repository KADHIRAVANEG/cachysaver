# Manual acceptance checklist

- [ ] On a fresh CachyOS + niri session, run `./install.sh --integrate`, add the niri rule, log out/in, and confirm idle at the configured timeout opens CachySaver fullscreen.
- [ ] Choose `y` at the installer preview prompt; confirm the animation appears and any key closes it without locking the session.
- [ ] Press a key and move the mouse in separate runs. Confirm each closes the terminal and `swayidle` runs `cachysaver --stop`.
- [ ] With Noctalia Caffeine on, wait past the saver timeout and confirm CachySaver stays closed.
- [ ] With Caffeine off and CachySaver enabled, confirm the saver appears and monitor-off/suspend actions remain disabled until the widget is turned off.
- [ ] Set a custom `ascii_art_path`; confirm the rendered art changes.
- [ ] Exclude an effect and confirm it is never chosen across repeated runs.
- [ ] Run `cachysaver --list-effects` with default settings and confirm 37 effects; watch one full shuffled cycle and confirm no effect repeats before the cycle ends.
- [ ] With two outputs and `outputs = "all"`, confirm one fullscreen instance appears on each output.
- [ ] Run `./uninstall.sh`; confirm installed binaries and the marked autostart block are removed while personal config remains.
