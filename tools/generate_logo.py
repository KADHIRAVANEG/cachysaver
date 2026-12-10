#!/usr/bin/env python3
"""Build the README wordmark from CachySaver's bundled Delta ASCII font."""
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
ART = subprocess.check_output([ROOT / "bin/cachysaver-brand", "CACHYSAVER", "delta"], text=True).splitlines()
CELL_W, CELL_H = 8, 12
X, Y = 62, 39
PALETTE = {"█": (0, CELL_H), "▀": (0, CELL_H // 2), "▄": (CELL_H // 2, CELL_H // 2)}

pieces = [
    '<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="198" viewBox="0 0 1100 198" role="img" aria-labelledby="title desc">',
    '  <title id="title">CachySaver</title>',
    '  <desc id="desc">CACHYSAVER in a bold, block-shaped ASCII wordmark on a dark card.</desc>',
    '  <rect width="1100" height="198" rx="22" fill="#101619"/>',
    '  <rect x="0.5" y="0.5" width="1099" height="197" rx="21.5" fill="none" stroke="#314047"/>',
    '  <g fill="#F1F6F4">',
]
for row, line in enumerate(ART):
    for column, char in enumerate(line):
        if char == " ":
            continue
        top, height = PALETTE[char]
        pieces.append(f'    <rect x="{X + column * CELL_W}" y="{Y + row * CELL_H + top}" width="{CELL_W}" height="{height}"/>')
pieces += [
    '  </g>',
    '  <rect x="62" y="170" width="976" height="2" rx="1" fill="#35434A"/>',
    '  <rect x="62" y="170" width="162" height="2" rx="1" fill="#74D9CF"/>',
    '</svg>',
]
(ROOT / "assets/cachysaver-logo.svg").write_text("\n".join(pieces) + "\n")
