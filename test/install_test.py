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
    assert "timeout 180 'cachysaver --idle'" in (home / "config/swayidle/cachysaver.conf").read_text()
    assert (home / ".local/bin/cachysaver").is_symlink()
    assert (home / "data/cachysaver/bin/cachysaver-halo").is_file()
    assert (home / "data/cachysaver/bin/cachysaver-tide").is_file()
    assert (home / "data/cachysaver/bin/cachysaver-motion").is_file()
    assert (home / "data/cachysaver/bin/cachysaver-banner").is_file()
    assert (home / "data/cachysaver/branding/installer-logo.txt").is_file()
    assert (home / "data/cachysaver/assets/car-sprite.txt").is_file()
    saver = home / ".local/bin/cachysaver"
    assert subprocess.check_output([saver, "--enabled"], env=env, text=True).strip() == "enabled"
    subprocess.run([saver, "--disable"], env=env, check=True)
    assert subprocess.check_output([saver, "--enabled"], env=env, text=True).strip() == "disabled"
    subprocess.run([saver, "--idle"], env=env, check=True)
    assert subprocess.check_output([saver, "--status"], env=env, text=True).strip() == "stopped"
    subprocess.run([saver, "--enable"], env=env, check=True)
    assert subprocess.check_output([saver, "--enabled"], env=env, text=True).strip() == "enabled"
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
    subprocess.run([root / "uninstall.sh"], env=env, check=True, capture_output=True)
    assert "CACHYSAVER AUTOSTART" not in (home / "config/niri/config.kdl").read_text()
    assert not (home / ".local/bin/cachysaver").exists()
    assert not (home / "data/cachysaver/assets/car-sprite.txt").exists()
    assert (home / "config/cachysaver/config.toml").exists()
print("install, rebrand, preserve, uninstall: PASS")
