"""Exercise real installer prompts with simulated missing jq and sudo/pacman."""
import os
import pty
import select
import subprocess
import tempfile
import time
from pathlib import Path

root = Path(__file__).resolve().parents[1]
for answer, failure in (("n", False), ("y", False), ("y", True)):
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp)
        hook = folder / "hook"
        hook.write_text("""
command() {
  if [[ ${1-} == -v && ${2-} == jq && ! -e $PROMPT_TEST_DIR/installed ]]; then return 1; fi
  builtin command "$@"
}
sudo() {
  printf '%s\\n' "$*" > "$PROMPT_TEST_DIR/sudo-log"
  [[ $PROMPT_TEST_FAIL == false ]] || return 1
  touch "$PROMPT_TEST_DIR/installed"
}
""")
        env = {**os.environ, "HOME": temp, "XDG_CONFIG_HOME": temp + "/config",
               "XDG_DATA_HOME": temp + "/data", "BASH_ENV": str(hook),
               "PROMPT_TEST_DIR": temp, "PROMPT_TEST_FAIL": str(failure).lower()}
        master, slave = pty.openpty()
        process = subprocess.Popen(["bash", str(root / "install.sh"), "--no-preview"],
                                   stdin=slave, stdout=slave, stderr=slave, env=env)
        os.close(slave)
        output = b""
        deadline = time.monotonic() + 15
        sent = False
        while process.poll() is None and time.monotonic() < deadline:
            if select.select([master], [], [], .1)[0]:
                try:
                    output += os.read(master, 65536)
                except OSError:
                    break
            if b"Install missing dependencies" in output and not sent:
                os.write(master, (answer + "\n").encode())
                sent = True
            elif sent:
                os.write(master, b"\n")
        try:
            status = process.wait(timeout=5)
        finally:
            if process.poll() is None:
                process.kill()
            os.close(master)
        assert sent, output.decode(errors="replace")
        log = folder / "sudo-log"
        if answer == "n":
            assert status != 0 and not log.exists()
        else:
            assert log.read_text().strip() == "pacman -S --needed jq"
            assert (status != 0) == failure, output.decode(errors="replace")
        if answer == "n" or failure:
            assert not (folder / "data/cachysaver").exists()
print("installer approval, refusal, sudo arguments, and sudo failure: PASS")
