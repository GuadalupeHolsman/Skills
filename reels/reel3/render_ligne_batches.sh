#!/usr/bin/env bash
# Render frames in the ligne-claire look in short Blender sessions (the software GPU driver crashes after ~10 renders).
#   bash render_ligne_batches.sh BLEND OUT_PREFIX PCT BATCH FRAME [FRAME ...]
BLEND=$1; OUT=$2; PCT=$3; BATCH=$4; shift 4
HERE="$(cd "$(dirname "$0")" && pwd)"
frames=("$@"); i=0
while [ $i -lt ${#frames[@]} ]; do
  chunk=("${frames[@]:$i:$BATCH}")
  todo=(); for f in "${chunk[@]}"; do [ -f "$(printf '%sligne_%04d.png' "$OUT" "$f")" ] || todo+=("$f"); done
  if [ ${#todo[@]} -gt 0 ]; then
    for attempt in 1 2 3; do
      blender -b "$BLEND" -P "$HERE/toon_style.py" -- ligne "$OUT" "$PCT" "${todo[@]}" > /dev/null 2>&1
      todo2=(); for f in "${todo[@]}"; do [ -f "$(printf '%sligne_%04d.png' "$OUT" "$f")" ] || todo2+=("$f"); done
      todo=("${todo2[@]}"); [ ${#todo[@]} -eq 0 ] && break
    done
  fi
  i=$((i + BATCH)); echo "batch done up to index $i"
done
