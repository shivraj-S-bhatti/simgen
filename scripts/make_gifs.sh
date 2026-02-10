#!/usr/bin/env bash
# Convert task MP4s to GIFs for README (480px, 10 fps, palette). Run from repo root.
# Requires: ffmpeg
set -e
REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO_ROOT"

for task in reach pick_place push; do
  src="data/videos/${task}/${task}_000.mp4"
  dst="data/videos/${task}/${task}_000.gif"
  if [[ ! -f "$src" ]]; then echo "Skip (missing): $src"; continue; fi
  echo "Converting $src -> $dst"
  ffmpeg -y -i "$src" -vf "fps=10,scale=480:-1:flags=lanczos,split[s0][s1];[s0]palettegen[p];[s1][p]paletteuse" -loop 0 "$dst"
done
echo "Done."
