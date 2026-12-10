"""Check the install banner in colorful, narrow, and plain output modes."""
import os
import pty
import re
import subprocess
from pathlib import Path

banner = Path(__file__).resolve().parents[1] / "bin/cachysaver-banner"
plain = subprocess.check_output([banner], text=True)
assert "CACHYSAVER" in plain and "\x1b[" not in plain


def terminal_output(columns: int, no_color: bool = False) -> str:
    master, slave = pty.openpty()
    env = dict(os.environ, TERM="xterm-256color", COLUMNS=str(columns))
    if no_color:
        env["NO_COLOR"] = "1"
    else:
        env.pop("NO_COLOR", None)
    process = subprocess.Popen([banner], env=env, stdout=slave, stderr=slave)
    os.close(slave)
    chunks = []
    while True:
        try:
            chunk = os.read(master, 65536)
        except OSError:
            break
        if not chunk:
            break
        chunks.append(chunk)
    os.close(master)
    assert process.wait() == 0
    return b"".join(chunks).decode()


wide = terminal_output(80)
visible_wide = re.sub(r"\x1b\[[0-9;]*m", "", wide)
assert "▗████" in visible_wide and "\x1b[38;2;" in wide
narrow = terminal_output(40)
visible_narrow = re.sub(r"\x1b\[[0-9;]*m", "", narrow)
assert "CACHYSAVER" in visible_narrow and "▗████" not in narrow and "\x1b[38;2;" in narrow
no_color = terminal_output(80, no_color=True)
assert "CACHYSAVER" in no_color and "\x1b[" not in no_color
print("installer banner wide, narrow, and NO_COLOR: PASS")
