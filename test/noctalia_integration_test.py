"""Verify native idle behavior setup and widget state transitions with a fake Noctalia CLI."""
import json
import os
import subprocess
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix="cachysaver-noctalia-") as temp:
    home = Path(temp)
    (home / "bin").mkdir()
    (home / "config/cachysaver").mkdir(parents=True)
    (home / "runtime").mkdir()
    (home / "config/cachysaver/config.toml").write_text((root / "cachysaver.toml.example").read_text())
    state_path = home / "state.json"
    state_path.write_text(json.dumps({
        "idle.behavior.screen-off.enabled": True,
        "idle.behavior.lock-and-suspend.enabled": True,
    }))
    fake = home / "bin/noctalia"
    fake.write_text("""#!/usr/bin/env python3
import json, os, sys
from pathlib import Path
p = Path(os.environ['CACHYSAVER_TEST_STATE'])
s = json.loads(p.read_text())
a = sys.argv[1:]
if a[:2] == ['msg', 'config-get']:
    print(str(s.get(a[2], False)).lower())
elif a[:2] == ['msg', 'config-set']:
    value = a[3]
    s[a[2]] = value == 'true' if value in ('true', 'false') else value
    p.write_text(json.dumps(s))
    print('ok')
else:
    sys.exit(2)
""")
    fake.chmod(0o755)
    env = dict(os.environ, HOME=temp, XDG_CONFIG_HOME=str(home / "config"),
               XDG_RUNTIME_DIR=str(home / "runtime"), CACHYSAVER_TEST_STATE=str(state_path),
               PATH=str(home / "bin") + os.pathsep + os.environ["PATH"])
    subprocess.run([root / "bin/cachysaver-noctalia", "setup"], env=env, check=True)
    state = json.loads(state_path.read_text())
    assert state["idle.behavior.cachysaver.action"] == '"command"'
    assert state["idle.behavior.cachysaver.timeout"] == "180"
    assert state["idle.behavior.cachysaver.enabled"] is True
    assert state["idle.behavior.screen-off.enabled"] is False
    assert state["idle.behavior.lock-and-suspend.enabled"] is False
    subprocess.run([root / "bin/cachysaver", "--disable"], env=env, check=True)
    state = json.loads(state_path.read_text())
    assert state["idle.behavior.cachysaver.enabled"] is False
    assert state["idle.behavior.screen-off.enabled"] is True
    assert state["idle.behavior.lock-and-suspend.enabled"] is True
    subprocess.run([root / "bin/cachysaver", "--enable"], env=env, check=True)
    state = json.loads(state_path.read_text())
    assert state["idle.behavior.cachysaver.enabled"] is True
    assert state["idle.behavior.screen-off.enabled"] is False
    assert state["idle.behavior.lock-and-suspend.enabled"] is False
print("Noctalia idle behavior transitions: PASS")
