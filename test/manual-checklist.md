# Manual acceptance checklist

- [ ] On a fresh CachyOS + niri session, run `./install.sh --integrate`, add the niri rule, log out/in, and confirm idle at the configured timeout opens CachySaver fullscreen.
- [ ] Press a key and move the mouse in separate runs. Confirm each closes the terminal and `swayidle` runs `cachysaver --stop`.
- [ ] While visible, run `systemd-inhibit --list` and confirm a CachySaver sleep blocker is present. Confirm it disappears after exit.
- [ ] Set a custom `ascii_art_path`; confirm the rendered art changes.
- [ ] Exclude an effect and confirm it is never chosen across repeated runs.
- [ ] With two outputs and `outputs = "all"`, confirm one fullscreen instance appears on each output.
- [ ] Run `./uninstall.sh`; confirm installed binaries and the marked autostart block are removed while personal config remains.
