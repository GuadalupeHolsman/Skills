#!/bin/bash
# Render one composition to out/loomlock_read-<name>_9x16.mp4 and print duration + loudness.
set -e
id=$1; name=$2
npx remotion render src/index.ts $id out/raw_$name.mp4 --browser-executable=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell --codec=h264 --crf=17 --audio-codec=aac --audio-bitrate=320k --log=error
ffmpeg -v error -y -i out/raw_$name.mp4 -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -c:a copy -movflags +faststart out/loomlock_read-$name.mp4
rm out/raw_$name.mp4
echo "$name $(ffprobe -v error -show_entries format=duration -of csv=p=0 out/loomlock_read-$name.mp4) s  $(ffmpeg -nostats -i out/loomlock_read-$name.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E '^\s+(I|Peak):' | tr -s ' ' | tr '\n' ' ')"
