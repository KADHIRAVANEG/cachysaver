"""Exercise user installation without touching the active desktop."""
import os
import subprocess
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix="cachysaver-test-") as temp:
    home = Path(temp)
    env = dict(os.environ, HOME=temp, XDG_CONFIG_HOME=str(home / "config"), XDG_DATA_HOME=str(home / "data"))
    for _ in range(2):
        subprocess.run([root / "install.sh", "--integrate"], env=env, check=True, capture_output=True)
    niri = (home / "config/niri/config.kdl").read_text()
    assert niri.count("BEGIN CACHYSAVER AUTOSTART") == 1
    assert "timeout 180" in (home / "config/swayidle/cachysaver.conf").read_text()
    assert (home / ".local/bin/cachysaver").is_symlink()
    subprocess.run([root / "uninstall.sh"], env=env, check=True, capture_output=True)
    assert "CACHYSAVER AUTOSTART" not in (home / "config/niri/config.kdl").read_text()
    assert not (home / ".local/bin/cachysaver").exists()
    assert (home / "config/cachysaver/config.toml").exists()
print("install twice and uninstall: PASS")
