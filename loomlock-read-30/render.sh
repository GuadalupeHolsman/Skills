#!/bin/bash
# Render one composition to out/loomlock_read-<name>.mp4 at exactly -14 LUFS, and print duration + loudness.
set -e
id=$1; name=$2
npx remotion render src/index.ts $id out/raw_$name.mp4 --browser-executable=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell --codec=h264 --crf=17 --audio-codec=aac --audio-bitrate=320k --log=error
I=$(ffmpeg -nostats -i out/raw_$name.mp4 -af ebur128 -f null - 2>&1 | grep -E '^\s+I:' | tail -1 | awk '{print $2}')
G=$(python3 -c "print(round(-14.0 - float('$I'), 2))")
ffmpeg -v error -y -i out/raw_$name.mp4 -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -af "volume=${G}dB,alimiter=limit=0.85:level=disabled:attack=1:release=60" -c:a aac -b:a 320k -movflags +faststart out/loomlock_read-$name.mp4
rm out/raw_$name.mp4
echo "$name $(ffprobe -v error -show_entries format=duration -of csv=p=0 out/loomlock_read-$name.mp4) s  gain ${G} dB  $(ffmpeg -nostats -i out/loomlock_read-$name.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E '^\s+(I|Peak):' | tr -s ' ' | tr '\n' ' ')"
