#!/usr/bin/env bash
# Optimize a glTF/GLB for real-time use and report size before/after.
#   optimize_glb.sh in.glb out.glb [web|mobile|quality] [--draco]
# Presets: web     = meshopt + quantize + WebP textures <=2048  (default, best size/decoding balance)
#          mobile  = also simplify to 50% and textures <=1024
#          quality = only lossless steps (dedup, prune, weld, instance) + meshopt
# --draco swaps meshopt for Draco (smaller geometry, slower to decode, no animation compression).
set -euo pipefail
in="$1"; out="$2"; preset="${3:-web}"; comp=meshopt; [ "${4:-}" = "--draco" ] && comp=draco
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
case "$preset" in
  quality) gltf-transform optimize "$in" "$out" --compress "$comp" --simplify false --texture-compress false ;;
  web)     gltf-transform optimize "$in" "$out" --compress "$comp" --texture-compress webp --texture-size 2048 ;;
  mobile)  gltf-transform optimize "$in" "$out" --compress "$comp" --texture-compress webp --texture-size 1024 \
             --simplify-ratio 0.5 --simplify-error 0.001 ;;
  *) echo "unknown preset $preset"; exit 2 ;;
esac
gltf-transform validate "$out" >"$tmp/v.txt" 2>&1 && echo "validate: ok" || { echo "validate: FAILED"; cat "$tmp/v.txt"; }
b=$(stat -c%s "$in"); a=$(stat -c%s "$out")
printf '%s -> %s  (%d KB -> %d KB, %d%% smaller, %s, %s)\n' "$in" "$out" $((b/1024)) $((a/1024)) $(( (b-a)*100/b )) "$preset" "$comp"
