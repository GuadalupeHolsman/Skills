#!/usr/bin/env bash
# Render one range of Reel 3 in the ligne-claire look (EEVEE + Freestyle) on a fresh Linux machine.
#   bash reels/reel3/render_chunk_ligne.sh START END OUT.mkv
set -uo pipefail
START=$1; END=$2; OUT=$3
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"; W="$(mktemp -d)"
bash "$ROOT/.claude/skills/3d-toolchain-setup/scripts/install_3d_tools.sh" --only blender
(apt-get update -qq && apt-get install -y -qq ffmpeg mesa-vulkan-drivers libvulkan1 libegl1 libgl1-mesa-dri) > /dev/null 2>&1 || true
blender -b --factory-startup --python-exit-code 1 -P "$ROOT/reels/reel3/build_reel3.py" -- "$ROOT/3d/locky/Locky_rig.blend" "$ROOT/reels/assets" "$W/reel3.blend" > "$W/build.log" 2>&1 || { tail -20 "$W/build.log"; echo "EXIT=build_failed"; exit 1; }
bash "$ROOT/reels/reel3/render_ligne_batches.sh" "$W/reel3.blend" "$W/f_" 80 6 $(seq "$START" "$END")
n=$(ls "$W"/f_ligne_*.png 2>/dev/null | wc -l); echo "rendered $n frames"
ffmpeg -loglevel error -y -framerate 24 -start_number "$START" -i "$W/f_ligne_%04d.png" -c:v libx264 -preset slow -crf 10 -pix_fmt yuv444p "$OUT"
ls -la "$OUT"
