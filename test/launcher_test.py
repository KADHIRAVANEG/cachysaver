"""Exercise the real launcher and stop path without opening a desktop window."""
import os
import subprocess
import tempfile
import time
from pathlib import Path

root = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix="cachysaver-launcher-") as temp:
    home = Path(temp)
    for directory in ("bin", "config/cachysaver/branding", "runtime"):
        (home / directory).mkdir(parents=True)
    (home / "config/cachysaver/config.toml").write_text((root / "cachysaver.toml.example").read_text())
    (home / "config/cachysaver/branding/screensaver.txt").write_text("TEST\n")
    for name, script in {
        "tte": "#!/bin/sh\nexit 0\n",
        "niri": "#!/bin/sh\nexit 1\n",
        "kitty": "#!/bin/sh\nprintf '%s\\n' launched >> \"$CACHYSAVER_TEST_LAUNCHES\"\nexec sleep 30\n",
    }.items():
        path = home / "bin" / name
        path.write_text(script)
        path.chmod(0o755)
    env = {**os.environ, "HOME": temp, "XDG_CONFIG_HOME": str(home / "config"),
           "XDG_RUNTIME_DIR": str(home / "runtime"),
           "CACHYSAVER_TEST_LAUNCHES": str(home / "launches"),
           "PATH": str(home / "bin") + os.pathsep + os.environ["PATH"]}
    saver = root / "bin/cachysaver"
    launcher = subprocess.Popen([saver, "--idle"], env=env,
                                stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    try:
        for _ in range(100):
            if subprocess.check_output([saver, "--status"], env=env, text=True).strip() == "running":
                break
            time.sleep(0.05)
        else:
            raise AssertionError("launcher never entered running state")
        for _ in range(100):
            if (home / "launches").exists():
                break
            time.sleep(0.05)
        else:
            raise AssertionError("fake terminal never launched")
        subprocess.run([saver, "--disable"], env=env, check=True)
        launcher.wait(timeout=5)
        assert subprocess.check_output([saver, "--status"], env=env, text=True).strip() == "stopped"
        assert subprocess.run([saver, "--idle"], env=env, timeout=3).returncode == 0
        launches = home / "launches"
        assert len(launches.read_text().splitlines()) == 1
        subprocess.run([saver, "--enable"], env=env, check=True)
        assert subprocess.run([saver, "--idle"], env=env, timeout=3).returncode == 0
        assert len(launches.read_text().splitlines()) == 1, "idle retry must not reopen a terminal"
    finally:
        if launcher.poll() is None:
            launcher.terminate()
            launcher.wait(timeout=5)
print("launcher stop and disabled idle: PASS")
