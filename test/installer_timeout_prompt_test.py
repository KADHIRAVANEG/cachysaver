"""Run installer timing prompts against an isolated Noctalia config."""
import json
import os
import pty
import select
import subprocess
import tempfile
import time
from pathlib import Path

root = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as temp:
    home = Path(temp)
    (home / "bin").mkdir()
    (home / "config/cachysaver").mkdir(parents=True)
    (home / "config/cachysaver/config.toml").write_text((root / "cachysaver.toml.example").read_text())
    state = home / "state.json"
    state.write_text(json.dumps({"widget.cachysaver.type": "kadhiravaneg/cachysaver:toggle"}))
    cli = home / "bin/noctalia"
    cli.write_text("""#!/usr/bin/env python3
import json,os,sys
from pathlib import Path
p=Path(os.environ['TEST_STATE'])
s=json.loads(p.read_text())
a=sys.argv[1:]
if a[:2]==['msg','config-get']:
    if a[2] not in s: sys.exit(1)
    print(s[a[2]])
elif a[:2]==['msg','config-set']:
    s[a[2]]=a[3]
    p.write_text(json.dumps(s))
""")
    cli.chmod(0o755)
    env = {**os.environ, "HOME": temp, "XDG_CONFIG_HOME": temp+"/config",
           "XDG_DATA_HOME": temp+"/data", "XDG_RUNTIME_DIR":temp,
           "TEST_STATE":str(state), "PATH":str(home/"bin")+os.pathsep+os.environ["PATH"]}
    for answer, expected in (("300",300), ("",300), ("0",300), ("abc",300)):
        master, slave = pty.openpty()
        proc = subprocess.Popen(["bash", str(root/"install.sh"), "--widget", "--no-preview"],
                                stdin=slave, stdout=slave, stderr=slave, env=env)
        os.close(slave)
        output=b""
        sent=False
        deadline=time.monotonic()+15
        while time.monotonic()<deadline and proc.poll() is None:
            if select.select([master],[],[],.1)[0]:
                try: output+=os.read(master,65536)
                except OSError: break
            if b"Animation idle timeout in seconds" in output and not sent:
                os.write(master,(answer+"\n").encode())
                sent=True
        try: code=proc.wait(timeout=3)
        finally:
            if proc.poll() is None: proc.kill()
            os.close(master)
        assert sent, output
        assert (code==0)==(answer in ("300","")), output
        cfg=subprocess.check_output([home/".local/bin/cachysaver","--timeout"],env=env,text=True)
        assert int(cfg)==expected
        saved=json.loads(state.read_text())
        assert int(saved["idle.behavior.cachysaver.timeout"])==expected
        assert int(saved["widget.cachysaver.idle_timeout"])==expected
print("installer timeout input, Enter, invalid input, saved config and widget timing: PASS")
