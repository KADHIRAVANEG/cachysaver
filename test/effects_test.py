"""Check the installed TTE can complete every default CachySaver effect."""
import concurrent.futures
import re
import runpy
import subprocess
import tempfile
from pathlib import Path
from unittest.mock import patch

root = Path(__file__).resolve().parents[1]
art = root / "branding/screensaver.txt"
names = subprocess.check_output([root / "bin/cachysaver-effects", "--list"], text=True).splitlines()
assert len(names) == len(set(names)) == 46, f"expected 46 unique effects, got {len(names)}"
assert names.count("cachy_halo") == 1
assert names.count("cachy_tide") == 1
assert names.count("cachy_radiance") == 1
assert names.count("cachy_signal") == 1
assert names.count("cachy_prism") == 1
assert names.count("cachy_mosaic") == 1
assert names.count("cachy_butterfly") == 1
assert names.count("cachy_aurora") == 1
assert names.count("cachy_drive") == 1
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
motion = runpy.run_path(str(root / "bin/cachysaver-motion"))
with tempfile.TemporaryDirectory(prefix="cachysaver-colors-") as temp:
    config_dir = Path(temp) / "niri"
    config_dir.mkdir()
    (config_dir / "noctalia.kdl").write_text('focus-ring { active-color "#ffafd1" }')
    with patch.dict("os.environ", {"XDG_CONFIG_HOME": temp}):
        assert "\x1b[1;38;2;" in motion["color_styles"]()[3]
    (config_dir / "noctalia.kdl").unlink()
    with patch.dict("os.environ", {"XDG_CONFIG_HOME": temp}):
        assert motion["color_styles"]()[3] == "\x1b[1;36m"
plain = lambda value: re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", value)
drive_early = plain(motion["drive"](["ABC"], 0.3, 120, 45))
assert "▀" in drive_early and "ABC" not in drive_early
drive_pieces = plain(motion["drive"](["ABC"], 0.6, 120, 45))
assert "▪" in drive_pieces and "ABC" not in drive_pieces
assert "ABC" in plain(motion["drive"](["ABC"], 0.85, 120, 45))
for effect in ("cachy_radiance", "cachy_signal", "cachy_prism", "cachy_mosaic", "cachy_butterfly", "cachy_aurora", "cachy_drive"):
    frame = motion["DRAW"][effect]
    midpoint = 0.9 if effect == "cachy_butterfly" else 0.92 if effect == "cachy_drive" else 0.7 if effect == "cachy_radiance" else 0.79 if effect == "cachy_signal" else 0.6
    assert "ABC" in plain(frame(["ABC", "DEF"], midpoint, 40, 12))
    assert not plain(frame(["ABC", "DEF"], 1.0, 40, 12)).strip()
    completed = subprocess.run(
        [root / "bin/cachysaver-motion", "--effect", effect, "--input-file", art,
         "--frame-rate", "20", "--duration", "0.1"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=5,
    )
    assert completed.returncode == 0 and b"\x1b[H" in completed.stdout, completed.stderr.decode(errors="replace")
    names.remove(effect)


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
print(f"{len(names)} TTE effects and nine custom animations rendered and exited: PASS")
