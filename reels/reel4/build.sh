#!/usr/bin/env bash
# Build the three deliverables from rendered frames + stems.
# usage: build.sh <mix_dir with music.wav and sfx.wav> <out_dir>
set -euo pipefail
cd "$(dirname "$0")"
MIX=$1; OUT=$2; mkdir -p "$OUT" out
N=${N:-reel4_yep_thats_me}
VID="-c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -r 30 -profile:v high -level 4.1 -movflags +faststart"
AUD="-c:a aac -b:a 256k -ar 48000"

# picture: clean frames, and clean + caption layer
ffmpeg -v error -y -framerate 30 -i ${FC:-frames_clean}/%04d.png -framerate 30 -i ${FT:-frames_text}/%04d.png \
  -filter_complex "[0][1]overlay=format=auto,format=yuv420p[v]" -map "[v]" $VID out/pic_text.mp4
ffmpeg -v error -y -framerate 30 -i ${FC:-frames_clean}/%04d.png $VID out/pic_clean.mp4

meas() { ffmpeg -hide_banner -i "$1" -af ebur128=peak=true -f null - 2>&1 | awk '/I:/{i=$2} END{print i}'; }
norm() { # gain to -14 LUFS, then a look-ahead limiter at -3 dBFS (AAC overshoot margin); one trim pass
  local g i
  i=$(meas "$1"); g=$(python3 -c "print(-14-($i))")
  ffmpeg -v error -y -i "$1" -af "volume=${g}dB,aresample=192000,alimiter=limit=${LIM:--3.0}dB:level=false:attack=1:release=60,aresample=48000" -c:a pcm_f32le out/_n.wav
  i=$(meas out/_n.wav); g=$(python3 -c "print(-14-($i))")
  ffmpeg -v error -y -i "$1" -af "volume=$(python3 -c "print($g+(-14-($(meas "$1"))))")dB,aresample=192000,alimiter=limit=${LIM:--3.0}dB:level=false:attack=1:release=60,aresample=48000" -c:a pcm_f32le "$2"
}
ffmpeg -v error -y -i "$MIX/music.wav" -i "$MIX/sfx.wav" -filter_complex "[0][1]amix=inputs=2:normalize=0" -c:a pcm_f32le out/full_raw.wav
norm out/full_raw.wav out/full.wav
norm "$MIX/sfx.wav" out/sfx.wav

ffmpeg -v error -y -i out/pic_text.mp4 -i out/full.wav -map 0:v -map 1:a -c:v copy $AUD -t ${T:-17.9} -shortest -movflags +faststart "$OUT/$N.mp4"
ffmpeg -v error -y -i out/pic_text.mp4 -i out/sfx.wav  -map 0:v -map 1:a -c:v copy $AUD -t ${T:-17.9} -shortest -movflags +faststart "$OUT/${N}_sin_musica.mp4"
ffmpeg -v error -y -i out/pic_clean.mp4 -i out/full.wav -map 0:v -map 1:a -c:v copy $AUD -t ${T:-17.9} -shortest -movflags +faststart "$OUT/${N}_clean.mp4"
ls -la "$OUT"
