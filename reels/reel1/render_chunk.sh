#!/usr/bin/env bash
# Render one range of Reel 1 on a fresh Linux machine and pack it as a near-lossless video.
#   bash reels/reel1/render_chunk.sh START END SAMPLES OUT.mkv
set -euo pipefail
START=$1; END=$2; SAMPLES=${3:-6}; OUT=$4
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"; W="$(mktemp -d)"
bash "$ROOT/.claude/skills/3d-toolchain-setup/scripts/install_3d_tools.sh" --only blender
command -v ffmpeg >/dev/null || (apt-get update -qq && apt-get install -y -qq ffmpeg)
python3 -m pip install -q numpy pillow 2>/dev/null || python3 -m pip install -q --break-system-packages numpy pillow
python3 -I "$ROOT/reels/reel1/textures_reel1.py" "$ROOT/src/app-screens" "$W/tex1"
blender -b --factory-startup --python-exit-code 1 -P "$ROOT/reels/reel1/build_reel1.py" -- "$W/tex1" "$ROOT/reels/assets" "$W/reel1.blend"
mkdir -p "$W/frames"
blender -b "$W/reel1.blend" -P "$ROOT/reels/lib/render_range.py" -- "$W/frames/f_" 67 "$START" "$END" "$SAMPLES"
ffmpeg -loglevel error -y -framerate 30 -start_number "$START" -i "$W/frames/f_%04d.png" -c:v libx264 -preset slow -crf 8 -pix_fmt yuv444p "$OUT"
ls -la "$OUT"
