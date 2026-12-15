import os
import subprocess
import tempfile
from pathlib import Path
root = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as temp:
    env = {**os.environ, "XDG_CONFIG_HOME": temp, "XDG_RUNTIME_DIR": temp}
    saver = root / "bin/cachysaver"
    def run(*args):
        return subprocess.run([saver, "--timeout", *args], env=env, capture_output=True, text=True)
    assert run().stdout.strip() == "180"
    assert run("300").returncode == 0
    assert run().stdout.strip() == "300"
    for value in ("0", "-1", "86401", "abc", "1; touch /tmp/cachy-injection"):
        assert run(value).returncode != 0
        assert run().stdout.strip() == "300"
print("timeout persistence and invalid input: PASS")
