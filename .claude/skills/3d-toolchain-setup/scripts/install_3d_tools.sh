#!/usr/bin/env bash
# Installs the 3D / video toolchain on Linux x64 (cloud container or workstation).
# Idempotent: re-running skips what is already installed.
#   BLENDER_VERSION=5.3.0 bash install_3d_tools.sh          # everything
#   bash install_3d_tools.sh --only blender                  # one part: blender | gltf | video | python
set -euo pipefail
BLENDER_VERSION="${BLENDER_VERSION:-5.3.0}"
PREFIX="${PREFIX:-/opt}"
ONLY="${2:-all}"; [ "${1:-}" = "--only" ] || ONLY=all
SUDO=""; [ "$(id -u)" -ne 0 ] && command -v sudo >/dev/null && SUDO=sudo
want() { [ "$ONLY" = all ] || [ "$ONLY" = "$1" ]; }

if want blender; then
  if command -v blender >/dev/null && blender --version 2>/dev/null | grep -q "Blender ${BLENDER_VERSION%.*}"; then
    echo "blender: $(blender --version | head -1) already installed"
  else
    series="${BLENDER_VERSION%.*}"; base="https://download.blender.org/release/Blender${series}"
    tarball="blender-${BLENDER_VERSION}-linux-x64.tar.xz"; tmp="$(mktemp -d)"
    curl -fsSL -o "$tmp/$tarball" "$base/$tarball"
    curl -fsSL -o "$tmp/sums" "$base/blender-${BLENDER_VERSION}.sha256"
    (cd "$tmp" && grep " $tarball\$" sums | sha256sum -c -)
    $SUDO tar -xJf "$tmp/$tarball" -C "$PREFIX"
    $SUDO ln -sf "$PREFIX/blender-${BLENDER_VERSION}-linux-x64/blender" /usr/local/bin/blender
    rm -rf "$tmp"
    # runtime libs headless Blender needs on minimal images (+ Mesa so EEVEE/Workbench run without a GPU)
    if command -v apt-get >/dev/null; then
      $SUDO apt-get update -qq >/dev/null 2>&1 || true
      $SUDO apt-get install -y -qq libxi6 libxxf86vm1 libxfixes3 libxrender1 libgl1 libxkbcommon0 libsm6 libegl1 libegl-mesa0 libgl1-mesa-dri mesa-vulkan-drivers libvulkan1 >/dev/null 2>&1 || true
    fi
    blender --version | head -1
  fi
fi

if want gltf; then
  npm ls -g @gltf-transform/cli >/dev/null 2>&1 || npm i -g @gltf-transform/cli gltfpack obj2gltf
  echo "gltf-transform $(gltf-transform --version)"; { gltfpack -h 2>&1 || true; } | head -1
fi

if want video; then
  command -v ffmpeg >/dev/null || { command -v apt-get >/dev/null && $SUDO apt-get install -y -qq ffmpeg; }
  ffmpeg -version | head -1
fi

if want python; then
  # moviepy (video composition), trimesh (mesh inspection), pillow (contact sheets)
  python3 -m pip install -q --upgrade moviepy trimesh pillow numpy 2>/dev/null \
    || python3 -m pip install -q --break-system-packages --upgrade moviepy trimesh pillow numpy
  python3 -c "import moviepy, trimesh; print('moviepy', moviepy.__version__, '| trimesh', trimesh.__version__)"
  # Manim needs cairo/pango system libs; install only if asked: pip install manim
fi
echo "done"
