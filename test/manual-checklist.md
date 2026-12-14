# Manual acceptance checklist

- [ ] On a fresh CachyOS + niri session, run `./install.sh --integrate`, add the niri rule, log out/in, and confirm idle at the configured timeout opens CachySaver fullscreen.
- [ ] Choose `y` at the installer preview prompt; confirm the animation appears and any key closes it without locking the session.
- [ ] Press a key and move the mouse in separate runs. Confirm each closes the terminal and `swayidle` runs `cachysaver --stop`.
- [ ] With Noctalia Caffeine on, wait past the saver timeout and confirm CachySaver stays closed.
- [ ] With Caffeine off and CachySaver enabled, confirm the saver appears and the widget does not change Monitor off, Lock, or Lock & Suspend settings.
- [ ] With an older CachySaver executable, confirm the widget shows an update message and refuses to toggle.
- [ ] Set a custom `ascii_art_path`; confirm the rendered art changes.
- [ ] Exclude an effect and confirm it is never chosen across repeated runs.
- [ ] Run `cachysaver --list-effects` with default settings and confirm 38 effects (37 TTE plus Cachy Halo); watch one full shuffled cycle and confirm no effect repeats before the cycle ends.
- [ ] Run `cachysaver --preview-effect cachy_halo`; confirm the wordmark reveals, an orbit circles it, and the preview closes after one cycle without locking.
- [ ] With two outputs and `outputs = "all"`, confirm one fullscreen instance appears on each output.
- [ ] Run `./uninstall.sh`; confirm installed binaries and the marked autostart block are removed while personal config remains.
