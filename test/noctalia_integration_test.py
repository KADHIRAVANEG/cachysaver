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
        "idle.behavior.lock.enabled": False,
        "widget.cachysaver.type": "cachyos/cachysaver:toggle",
    }))
    fake = home / "bin/noctalia"
    fake.write_text("""#!/usr/bin/env python3
import json, os, sys
from pathlib import Path
p = Path(os.environ['CACHYSAVER_TEST_STATE'])
s = json.loads(p.read_text())
a = sys.argv[1:]
if a[:2] == ['msg', 'config-get']:
    if a[2] not in s:
        print('error: path not found: ' + a[2], file=sys.stderr)
        sys.exit(int(os.environ.get('CACHYSAVER_TEST_MISSING_GET_STATUS', '1')))
    print(str(s[a[2]]).lower())
elif a[:2] == ['msg', 'config-set']:
    if a[2] == 'idle.behavior.lock-and-suspend.enabled' and a[2] not in s:
        print('error: path not found: ' + a[2], file=sys.stderr)
        sys.exit(1)
    value = a[3]
    s[a[2]] = value == 'true' if value in ('true', 'false') else value
    p.write_text(json.dumps(s))
    print('ok')
else:
    sys.exit(2)
""")
    fake.chmod(0o755)
    for name in ("tte", "kitty"):
        stub = home / "bin" / name
        stub.write_text("#!/bin/sh\nprintf '%s\\n' launched >> \"$CACHYSAVER_TEST_LAUNCHES\"\n")
        stub.chmod(0o755)
    launches = home / "launches"
    env = dict(os.environ, HOME=temp, XDG_CONFIG_HOME=str(home / "config"),
               XDG_RUNTIME_DIR=str(home / "runtime"), CACHYSAVER_TEST_STATE=str(state_path),
               CACHYSAVER_TEST_LAUNCHES=str(launches),
               PATH=str(home / "bin") + os.pathsep + os.environ["PATH"])
    subprocess.run([root / "bin/cachysaver-noctalia", "setup"], env=env, check=True)
    ready = subprocess.run([root / "bin/cachysaver", "--widget-capability"], env=env, check=True, capture_output=True, text=True)
    assert ready.stdout.strip() == "cachysaver-noctalia-safe-v4"
    for _ in range(10):
        assert subprocess.run([root / "bin/cachysaver", "--widget-capability"], env=env, timeout=3, capture_output=True).returncode == 0
    assert not launches.exists(), "a readiness probe must never launch a terminal or renderer"
    state = json.loads(state_path.read_text())
    assert state["idle.behavior.cachysaver.action"] == '"command"'
    assert state["idle.behavior.cachysaver.timeout"] == "180"
    assert state["idle.behavior.cachysaver.enabled"] is False
    assert (home / "config/cachysaver/disabled").exists()
    assert state["widget.cachysaver.type"] == '"kadhiravaneg/cachysaver:toggle"'
    assert state["idle.behavior.screen-off.enabled"] is True
    assert state["idle.behavior.lock-and-suspend.enabled"] is True
    assert state["idle.behavior.lock.enabled"] is False
    subprocess.run([root / "bin/cachysaver", "--enable"], env=env, check=True)
    assert json.loads(state_path.read_text())["idle.behavior.cachysaver.enabled"] is True
    subprocess.run([root / "bin/cachysaver", "--disable"], env=env, check=True)
    state = json.loads(state_path.read_text())
    assert state["idle.behavior.cachysaver.enabled"] is False
    assert state["idle.behavior.screen-off.enabled"] is True
    assert state["idle.behavior.lock-and-suspend.enabled"] is True
    assert state["idle.behavior.lock.enabled"] is False
    subprocess.run([root / "bin/cachysaver", "--enable"], env=env, check=True)
    state = json.loads(state_path.read_text())
    assert state["idle.behavior.cachysaver.enabled"] is True
    assert state["idle.behavior.screen-off.enabled"] is True
    assert state["idle.behavior.lock-and-suspend.enabled"] is True
    assert state["idle.behavior.lock.enabled"] is False
    # A profile without Lock & Suspend must also be supported.
    for missing_status in (1, 0):
        state_path.write_text(json.dumps({"idle.behavior.screen-off.enabled": True}))
        missing_env = {**env, "CACHYSAVER_TEST_MISSING_GET_STATUS": str(missing_status)}
        subprocess.run([root / "bin/cachysaver-noctalia", "setup"], env=missing_env, check=True)
        assert (home / "config/cachysaver/noctalia-integration").exists()
        state = json.loads(state_path.read_text())
        assert state["idle.behavior.screen-off.enabled"] is True
        assert "idle.behavior.lock-and-suspend.enabled" not in state
        subprocess.run([root / "bin/cachysaver", "--disable"], env=missing_env, check=True)
        state = json.loads(state_path.read_text())
        assert state["idle.behavior.screen-off.enabled"] is True
        assert "idle.behavior.lock-and-suspend.enabled" not in state
        subprocess.run([root / "bin/cachysaver", "--enable"], env=missing_env, check=True)
        state = json.loads(state_path.read_text())
        assert state["idle.behavior.screen-off.enabled"] is True
        assert state["idle.behavior.cachysaver.enabled"] is True
        assert "idle.behavior.lock-and-suspend.enabled" not in state
    # Upgrade restores old CachySaver side effects once, then removes the
    # backup. Subsequent toggles leave both user actions unchanged.
    (home / "config/cachysaver/noctalia-idle-backup").write_text("true\n\n")
    state_path.write_text(json.dumps({
        "idle.behavior.screen-off.enabled": False,
        "idle.behavior.cachysaver.enabled": True,
    }))
    subprocess.run([root / "bin/cachysaver-noctalia", "setup"], env=env, check=True)
    state = json.loads(state_path.read_text())
    assert state["idle.behavior.screen-off.enabled"] is True
    assert "idle.behavior.lock-and-suspend.enabled" not in state
    assert not (home / "config/cachysaver/noctalia-idle-backup").exists()
    subprocess.run([root / "bin/cachysaver", "--disable"], env=env, check=True)
    assert json.loads(state_path.read_text())["idle.behavior.screen-off.enabled"] is True
    (home / "config/cachysaver/noctalia-idle-backup").write_text("true\ntrue\n")
    state_path.write_text(json.dumps({
        "idle.behavior.screen-off.enabled": False,
        "idle.behavior.lock-and-suspend.enabled": False,
    }))
    subprocess.run([root / "bin/cachysaver-noctalia", "setup"], env=env, check=True)
    state = json.loads(state_path.read_text())
    assert state["idle.behavior.screen-off.enabled"] is True
    assert state["idle.behavior.lock-and-suspend.enabled"] is True
    assert not (home / "config/cachysaver/noctalia-idle-backup").exists()
    subprocess.run([root / "bin/cachysaver", "--enable"], env=env, check=True)
    subprocess.run([root / "bin/cachysaver", "--disable"], env=env, check=True)
    state = json.loads(state_path.read_text())
    assert state["idle.behavior.screen-off.enabled"] is True
    assert state["idle.behavior.lock-and-suspend.enabled"] is True
    state["idle.behavior.lock.enabled"] = False
    state_path.write_text(json.dumps(state))
    (home / "config/cachysaver/noctalia-idle-backup").write_text("false\nfalse\n")
    subprocess.run([root / "bin/cachysaver-noctalia", "setup"], env=env, check=True)
    assert json.loads(state_path.read_text())["idle.behavior.lock-and-suspend.enabled"] is True
    (home / "config/cachysaver/noctalia-integration").unlink()
    assert subprocess.run([root / "bin/cachysaver", "--widget-capability"], env=env, capture_output=True).returncode != 0
print("Noctalia idle behavior transitions: PASS")
