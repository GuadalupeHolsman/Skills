---
name: 3d-toolchain-setup
description: Install, verify and choose the 3D and video toolchain - Blender (Cycles, EEVEE, Workbench), gltf-transform, gltfpack, FFmpeg, moviepy - on a Linux machine or cloud container, and pick the right renderer and settings for speed. Use before any Blender, glTF or video task when the tools may be missing, when a render is too slow, or when choosing between render engines.
---

# 3D toolchain setup

## Install (Linux x64, idempotent)

```bash
bash .claude/skills/3d-toolchain-setup/scripts/install_3d_tools.sh            # everything
bash .claude/skills/3d-toolchain-setup/scripts/install_3d_tools.sh --only blender   # blender | gltf | video | python
BLENDER_VERSION=5.3.0 bash .claude/skills/3d-toolchain-setup/scripts/install_3d_tools.sh
```

What it installs:

| Tool | For | Check |
|---|---|---|
| Blender (official tarball from download.blender.org, SHA-256 verified, linked to `/usr/local/bin/blender`) | modeling, rigging, animation, Cycles/EEVEE rendering, glTF/FBX/USD export | `blender --version` |
| `@gltf-transform/cli` | inspect, validate, optimize glTF (meshopt, Draco, KTX2/WebP, simplify, prune, dedup) | `gltf-transform --version` |
| `gltfpack` (meshoptimizer) | fastest one-shot glTF packing | `gltfpack -h` |
| `obj2gltf` | OBJ to glTF | |
| FFmpeg | encode renders, cut, convert, compress video | `ffmpeg -version` |
| moviepy, trimesh, pillow | Python video composition, mesh inspection, contact sheets | |

In a cloud container everything is lost when the session ends. Re-run the script, or save it as the
environment's setup script so new sessions start with the tools installed.

## Headless servers (no GPU)

EEVEE and Workbench need OpenGL/Vulkan. Without a GPU Blender fails with `Couldn't open libEGL.so.1`.
Install Mesa software rendering:

```bash
apt-get update && apt-get install -y libegl1 libegl-mesa0 libgl1-mesa-dri mesa-vulkan-drivers libvulkan1
```

Software EEVEE is slow (about 30 s per 640x360 frame on 4 CPU cores). On a CPU-only machine use
**Cycles on CPU with few samples and denoising** for finals and **Workbench** for previews - both are
much faster there than software EEVEE.

## Smoke test

```bash
blender -b --factory-startup --python-exit-code 1 -P .claude/skills/3d-toolchain-setup/scripts/smoke_test.py -- /tmp/smoke
bash .claude/skills/gltf-optimize/scripts/optimize_glb.sh /tmp/smoke/scene.glb /tmp/smoke/scene.opt.glb web
ffmpeg -y -framerate 24 -i /tmp/smoke/turntable_%04d.png -c:v libx264 -crf 20 -pix_fmt yuv420p -movflags +faststart /tmp/smoke/turntable.mp4
```

It renders a still with Workbench and Cycles, a 24-frame turntable, and exports a GLB, printing the time of each step.

## Choosing a renderer

| Engine | Use for | Speed tips |
|---|---|---|
| **Cycles** (path tracer, in Blender) | final stills and film, physically correct light, glass, SSS, caustics | GPU (OptiX > HIP/oneAPI > CUDA > Metal) if present; `samples` 64-256 + OpenImageDenoise; adaptive sampling on (noise threshold 0.01-0.05); light tree on; cap bounces (diffuse 2-4, glossy 2-4, transmission 8); `persistent_data` for animations; render at 50% and upscale only for drafts |
| **EEVEE** (real-time rasterizer, in Blender) | stylized, motion graphics, look-dev, fast animation on a GPU | needs a GPU; raise shadow resolution only where seen; turn off raytracing/volumes you do not need; samples 16-64 |
| **Workbench** | previews, blocking, clay/silhouette checks, contact sheets | near-instant; use for every draft before a real render |
| **three.js / Babylon.js** (WebGL/WebGPU) | interactive web 3D | see the `threejs-*` skills; ship glTF optimized with `gltf-optimize` |
| **Game engines** (Godot, Unreal, Unity) | interactive real-time, games | see `blender-game-export` |

Outside Blender, worth knowing: **LuxCoreRender** (unbiased, caustics, Blender add-on), **Mitsuba 3**
(research/differentiable), **appleseed**, **Pixar RenderMan** (non-commercial free), **Octane/Redshift/V-Ray/Arnold**
(commercial, GPU or production). Default to Cycles unless the user asks for one of these.

## Fast render settings (Blender Python)

```python
s = bpy.context.scene
s.render.engine = "CYCLES"
s.cycles.device = "GPU" if gpu_available else "CPU"
s.cycles.samples = 128; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = 0.02
s.cycles.use_denoising = True; s.cycles.denoiser = "OPENIMAGEDENOISE"
s.cycles.max_bounces = 6; s.cycles.diffuse_bounces = 3; s.cycles.glossy_bounces = 3; s.cycles.transparent_max_bounces = 8
s.render.use_persistent_data = True          # reuse BVH between animation frames
s.render.image_settings.file_format = "PNG"   # or OPEN_EXR for compositing; encode video with ffmpeg afterwards
```

GPU setup in headless Blender:

```python
prefs = bpy.context.preferences.addons["cycles"].preferences
for kind in ("OPTIX", "HIP", "ONEAPI", "CUDA", "METAL"):
    try: prefs.compute_device_type = kind; prefs.get_devices(); break
    except TypeError: continue
for d in prefs.devices: d.use = d.type != "CPU"
gpu_available = any(d.use for d in prefs.devices)
```

Render frames as image sequences (a crash loses one frame, not the video) and encode with FFmpeg
(see `video-ffmpeg`). Split long animations across machines with `-s`/`-e` frame ranges.

## Related skills

- Blender: `blender-setup`, `blender-render`, `blender-light-camera`, `blender-lighting`, `blender-materials`, `blender-review-optimize`, `blender-game-export`
- Optimization: `gltf-optimize`, `threejs-model-optimizer`, `threejs-asset-pipeline`, `threejs-performance`
- Video: `video-ffmpeg`, `video-editing`, `video-manim`, `video-playwright-recording`
