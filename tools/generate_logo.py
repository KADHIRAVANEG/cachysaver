#!/usr/bin/env python3
"""Build transparent README wordmarks from CachySaver's bundled Delta font."""
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
ART = subprocess.check_output([ROOT / "bin/cachysaver-brand", "CACHYSAVER", "delta"], text=True).splitlines()
CELL_W, CELL_H = 8, 12
X, Y = 18, 17
BLOCKS = {"█": (0, CELL_H), "▀": (0, CELL_H // 2), "▄": (CELL_H // 2, CELL_H // 2)}


def write_logo(path: Path, colors: tuple[str, str, str]) -> None:
    start, middle, end = colors
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1012" height="142" viewBox="0 0 1012 142" role="img" aria-labelledby="title desc">',
        '  <title id="title">CachySaver</title>',
        '  <desc id="desc">CACHYSAVER in colorful geometric block letters on a transparent background.</desc>',
        '  <defs>',
        '    <linearGradient id="wordmark" gradientUnits="userSpaceOnUse" x1="18" y1="0" x2="994" y2="0">',
        f'      <stop offset="0%" stop-color="{start}"/>',
        f'      <stop offset="52%" stop-color="{middle}"/>',
        f'      <stop offset="100%" stop-color="{end}"/>',
        '    </linearGradient>',
        '  </defs>',
        '  <g fill="url(#wordmark)">',
    ]
    for row, line in enumerate(ART):
        for column, char in enumerate(line):
            if char == " ":
                continue
            top, height = BLOCKS[char]
            parts.append(f'    <rect x="{X + column * CELL_W}" y="{Y + row * CELL_H + top}" width="{CELL_W}" height="{height}"/>')
    parts += ['  </g>', '</svg>']
    path.write_text("\n".join(parts) + "\n")


write_logo(ROOT / "assets/cachysaver-logo.svg", ("#087D91", "#315AB5", "#793FA9"))
write_logo(ROOT / "assets/cachysaver-logo-dark.svg", ("#54E0C8", "#64A4FF", "#C987FF"))

# Pair adjacent block columns into Unicode quadrant glyphs for an 80-column terminal.
quadrants = " ▘▝▀▖▌▞▛▗▚▐▜▄▙▟█"
compact = []
for line in ART:
    cells = []
    for index in range(0, len(line), 2):
        left = line[index]
        right = line[index + 1] if index + 1 < len(line) else " "
        bits = ((left in "▀█") << 0) | ((right in "▀█") << 1) | ((left in "▄█") << 2) | ((right in "▄█") << 3)
        cells.append(quadrants[bits])
    compact.append("".join(cells).rstrip())
(ROOT / "branding/installer-logo.txt").write_text("\n".join(compact) + "\n")
