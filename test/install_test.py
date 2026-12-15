"""Exercise user installation without touching the active desktop."""
import os
import subprocess
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix="cachysaver-test-") as temp:
    home = Path(temp)
    env = dict(os.environ, HOME=temp, XDG_CONFIG_HOME=str(home / "config"), XDG_DATA_HOME=str(home / "data"))
    env["XDG_RUNTIME_DIR"] = str(home / "runtime")
    (home / "runtime").mkdir()
    for _ in range(2):
        subprocess.run([root / "install.sh", "--integrate"], env=env, check=True, capture_output=True)
    niri = (home / "config/niri/config.kdl").read_text()
    assert niri.count("BEGIN CACHYSAVER AUTOSTART") == 1
    assert niri.count("BEGIN CACHYSAVER FULLSCREEN") == 1
    assert 'match app-id="^cachysaver$"' in niri
    assert "open-fullscreen true" in niri
    assert "timeout 180 'cachysaver --idle'" in (home / "config/swayidle/cachysaver.conf").read_text()
    assert (home / ".local/bin/cachysaver").is_symlink()
    assert (home / "data/cachysaver/bin/cachysaver-halo").is_file()
    assert (home / "data/cachysaver/bin/cachysaver-tide").is_file()
    assert (home / "data/cachysaver/bin/cachysaver-motion").is_file()
    assert (home / "data/cachysaver/bin/cachysaver-banner").is_file()
    assert (home / "data/cachysaver/branding/installer-logo.txt").is_file()
    assert (home / "data/cachysaver/assets/car-sprite.txt").is_file()
    saver = home / ".local/bin/cachysaver"
    assert subprocess.check_output([saver, "--enabled"], env=env, text=True).strip() == "disabled"
    subprocess.run([saver, "--disable"], env=env, check=True)
    assert subprocess.check_output([saver, "--enabled"], env=env, text=True).strip() == "disabled"
    subprocess.run([saver, "--idle"], env=env, check=True)
    assert subprocess.check_output([saver, "--status"], env=env, text=True).strip() == "stopped"
    unrelated = subprocess.Popen(["sleep", "30"])
    try:
        (home / "runtime" / f"cachysaver-{os.getuid()}" / "launcher.pid").write_text(str(unrelated.pid))
        subprocess.run([saver, "--stop"], env=env, check=True)
        assert unrelated.poll() is None, "stop must not signal a process without CachySaver's lock"
    finally:
        unrelated.terminate()
        unrelated.wait(timeout=3)
    pid_path = home / "runtime" / f"cachysaver-{os.getuid()}" / "launcher.pid"
    pid_path.unlink()
    protected = home / "protected"
    protected.write_text("keep")
    pid_path.symlink_to(protected)
    assert subprocess.run([saver, "--status"], env=env, capture_output=True).returncode == 2
    assert protected.read_text() == "keep"
    pid_path.unlink()
    subprocess.run([saver, "--enable"], env=env, check=True)
    assert subprocess.check_output([saver, "--enabled"], env=env, text=True).strip() == "enabled"
    bad_runtime = home / "bad-runtime"
    bad_runtime.mkdir()
    victim = home / "victim"
    victim.mkdir(mode=0o755)
    (bad_runtime / f"cachysaver-{os.getuid()}").symlink_to(victim)
    bad_env = {**env, "XDG_RUNTIME_DIR": str(bad_runtime)}
    assert subprocess.run([saver, "--enabled"], env=bad_env, capture_output=True).returncode == 2
    assert victim.stat().st_mode & 0o777 == 0o755
    injection_marker = home / "injected"
    payload = f"kitty; touch {injection_marker}"
    assert subprocess.run([root / "bin/cachysaver-pick-terminal", payload],
                          env=env, capture_output=True).returncode == 2
    assert not injection_marker.exists()
    original_art = (home / "config/cachysaver/branding/screensaver.txt").read_text()
    assert original_art.strip()
    assert "▄" in original_art
    assert 'logo_font = "delta"' in (home / "config/cachysaver/config.toml").read_text()
    assert 'display_name = "CACHYOS"' in (home / "config/cachysaver/config.toml").read_text()
    subprocess.run([root / "install.sh", "--rebrand", "--name", "NOVA", "--font", "standard", "--terminal-font", "DejaVu Sans Mono"], env=env, check=True, capture_output=True)
    custom_art = (home / "config/cachysaver/branding/screensaver.txt").read_text()
    assert custom_art != original_art
    config = (home / "config/cachysaver/config.toml").read_text()
    assert 'display_name = "NOVA"' in config
    assert 'logo_font = "standard"' in config
    assert 'font_family = "DejaVu Sans Mono"' in config
    subprocess.run([root / "install.sh"], env=env, check=True, capture_output=True)
    assert (home / "config/cachysaver/branding/screensaver.txt").read_text() == custom_art
    marker = home / "config/cachysaver/noctalia-integration"
    marker.touch()
    fake = home / "noctalia"
    fake.write_text("#!/bin/sh\nexit 1\n")
    fake.chmod(0o755)
    env["PATH"] = temp + os.pathsep + env["PATH"]
    assert subprocess.run([root / "uninstall.sh"], env=env, capture_output=True).returncode != 0
    assert saver.is_file() and marker.exists()
    fake.write_text("#!/bin/sh\nexit 0\n")
    subprocess.run([root / "uninstall.sh"], env=env, check=True, capture_output=True)
    assert "CACHYSAVER FULLSCREEN" not in (home / "config/niri/config.kdl").read_text()
    assert "CACHYSAVER AUTOSTART" not in (home / "config/niri/config.kdl").read_text()
    assert not (home / ".local/bin/cachysaver").exists()
    assert not (home / "data/cachysaver/assets/car-sprite.txt").exists()
    assert (home / "config/cachysaver/config.toml").exists()
print("install, rebrand, preserve, uninstall: PASS")
