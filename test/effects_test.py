"""Check the installed TTE can complete every default CachySaver effect."""
import concurrent.futures
import subprocess
from pathlib import Path

root = Path(__file__).resolve().parents[1]
art = root / "branding/screensaver.txt"
names = subprocess.check_output([root / "bin/cachysaver-effects", "--list"], text=True).splitlines()
assert len(names) == len(set(names)) == 39, f"expected 39 unique effects, got {len(names)}"
assert names.count("cachy_halo") == 1
assert names.count("cachy_tide") == 1
halo = subprocess.run(
    [root / "bin/cachysaver-halo", "--input-file", art, "--frame-rate", "20", "--duration", "0.1"],
    stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=5,
)
assert halo.returncode == 0 and b"\x1b[H" in halo.stdout, halo.stderr.decode(errors="replace")
names.remove("cachy_halo")
tide = subprocess.run(
    [root / "bin/cachysaver-tide", "--input-file", art, "--frame-rate", "20", "--duration", "0.1"],
    stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=5,
)
assert tide.returncode == 0 and b"\x1b[H" in tide.stdout, tide.stderr.decode(errors="replace")
names.remove("cachy_tide")


def check(name):
    argv = ["tte", "--input-file", str(art), "--frame-rate", "0", "--canvas-width", "100", "--canvas-height", "40", "--anchor-canvas", "c", "--anchor-text", "c", name]
    try:
        completed = subprocess.run(argv, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=45)
    except subprocess.TimeoutExpired:
        return name, "timed out"
    return name, completed.stderr.decode(errors="replace")[:160] if completed.returncode else ""


with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    results = list(pool.map(check, names))
failures = [(name, error) for name, error in results if error]
for name, error in failures:
    print(f"{name}: {error}")
assert not failures, f"{len(failures)} effects failed"
print(f"{len(names)} TTE effects, Cachy Halo, and Cachy Tide rendered and exited: PASS")
