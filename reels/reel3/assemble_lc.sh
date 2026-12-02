#!/usr/bin/env bash
# Fetch the 15 ligne-claire render parts, decode them into one frame sequence and run the edit (texts, snow, grade, sound).
#   bash reels/reel3/assemble_lc.sh
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"; cd "$ROOT"
FR=/tmp/claude-0/reels/frames_lc; OUTD=/tmp/claude-0/reels/post_lc; mkdir -p "$FR" "$OUTD"
STARTS=(0 44 88 132 176 220 264 308 352 396 440 484 528 572 616)
for i in $(seq 1 15); do
  p=$(printf "%02d" $i); [ $i -ge 13 ] && p="${p}b"            # 13-15 were re-rendered (icons without the glossy band)
  b="claude/zealous-cray-upoog2-reel3lc-p$p"
  git fetch -q origin "$b"
  git show "FETCH_HEAD:reels/out/reel3lc_p$p.mkv" > "/tmp/claude-0/reels/reel3lc_p$p.mkv"
  ffmpeg -loglevel error -y -i "/tmp/claude-0/reels/reel3lc_p$p.mkv" -start_number "${STARTS[$((i-1))]}" "$FR/f_%04d.png"
done
n=$(ls "$FR" | wc -l); echo "frames: $n"; [ "$n" -eq 660 ] || { echo "MISSING FRAMES"; exit 1; }
python3 reels/reel3/post_reel3.py "$FR" "$OUTD"
ffmpeg -loglevel error -y -i "$OUTD/reel3_navidad.mp4" -c:v libx264 -preset slow -crf 22 -c:a copy -movflags +faststart reels/entregas/reel3_navidad_lineaclara.mp4
ls -la reels/entregas/reel3_navidad_lineaclara.mp4
