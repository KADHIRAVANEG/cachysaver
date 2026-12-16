#!/usr/bin/env python3
"""Build transparent README wordmarks from CachySaver's bundled Delta font."""
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
ART = subprocess.check_output([ROOT / "bin/cachysaver-brand", "CACHYSAVER", "delta"], text=True).splitlines()
CELL_W, CELL_H = 8, 12
X, Y = 18, 17
BLOCKS = {"█": (0, CELL_H), "▀": (0, CELL_H // 2), "▄": (CELL_H // 2, CELL_H // 2)}


def write_logo(path: Path, ink: str, accent: str) -> None:
    from fontTools.ttLib import TTFont
    from fontTools.pens.svgPathPen import SVGPathPen

    font = TTFont("/usr/share/fonts/TTF/DejaVuSans-Bold.ttf")
    glyphs = font.getGlyphSet()
    cmap = font.getBestCmap()
    cursor = 0
    letters = []
    for character in "CachySaver":
        name = cmap[ord(character)]
        pen = SVGPathPen(glyphs)
        glyphs[name].draw(pen)
        letters.append(f'<path transform="translate({cursor} 0)" d="{pen.getCommands()}"/>')
        cursor += font["hmtx"][name][0]
    scale = 0.048
    width = round(152 + cursor * scale + 32)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="160" viewBox="0 0 {width} 160" role="img" aria-labelledby="title desc">',
        '<title id="title">CachySaver</title>',
        '<desc id="desc">A teal C built from terminal cells beside the CachySaver wordmark.</desc>',
        f'<g fill="{accent}">',
    ]
    # Five rows make a C; detached leading cells suggest characters in motion.
    for row, columns in enumerate(((1, 2, 3), (0,), (0,), (0,), (1, 2, 3))):
        for column in columns:
            parts.append(f'<rect x="{28 + column * 18}" y="{34 + row * 18}" width="18" height="18"/>')
    parts += [
        '<rect x="100" y="34" width="12" height="18"/>',
        '<rect x="100" y="106" width="12" height="18"/>',
        '</g>',
        f'<g fill="{ink}" transform="translate(144 111) scale({scale} -{scale})">',
        *letters, '</g>', '</svg>',
    ]
    path.write_text("\n".join(parts) + "\n")


write_logo(ROOT / "assets/cachysaver-logo.svg", "#202C31", "#087F78")
write_logo(ROOT / "assets/cachysaver-logo-dark.svg", "#E6EEF0", "#59C9BA")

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
