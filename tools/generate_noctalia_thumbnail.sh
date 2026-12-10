#!/usr/bin/env bash
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
magick "$root/assets/noctalia-thumbnail-base.svg" \
  \( -background none "$root/assets/cachysaver-logo.svg" -resize 842x \) \
  -gravity northwest -geometry +57+50 -compose over -composite \
  -quality 90 "$root/noctalia/thumbnail.webp"
