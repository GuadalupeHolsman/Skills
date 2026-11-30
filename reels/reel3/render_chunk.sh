#!/usr/bin/env bash
# Render one range of Reel 3 (12 fps) on a fresh Linux machine and pack it as a near-lossless video.
#   bash reels/reel3/render_chunk.sh START END OUT.mkv
set -euo pipefail
START=$1; END=$2; OUT=$3
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"; W="$(mktemp -d)"
bash "$ROOT/.claude/skills/3d-toolchain-setup/scripts/install_3d_tools.sh" --only blender
command -v ffmpeg >/dev/null || (apt-get update -qq && apt-get install -y -qq ffmpeg)
blender -b --factory-startup --python-exit-code 1 -P "$ROOT/reels/reel3/build_reel3.py" -- "$ROOT/3d/locky/Locky_rig.blend" "$ROOT/reels/assets" "$W/reel3.blend"
mkdir -p "$W/frames"
blender -b "$W/reel3.blend" -P "$ROOT/reels/lib/render_range.py" -- "$W/frames/f_" 67 "$START" "$END"
ffmpeg -loglevel error -y -framerate 12 -start_number "$START" -i "$W/frames/f_%04d.png" -c:v libx264 -preset slow -crf 8 -pix_fmt yuv444p "$OUT"
ls -la "$OUT"
