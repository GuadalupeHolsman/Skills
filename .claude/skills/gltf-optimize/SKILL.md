---
name: gltf-optimize
description: Shrink and speed up glTF/GLB models for web, mobile, AR and game engines with gltf-transform and gltfpack - meshopt or Draco geometry, WebP/KTX2 textures, simplification, LODs, instancing - and measure size before and after. Use when a model is too big, loads slowly, has too many triangles or draw calls, or must meet a size budget.
---

# glTF optimization

Tools: `gltf-transform` and `gltfpack` (install with `3d-toolchain-setup`). Keep the unoptimized source
(.blend or original .glb) in version control; optimization is lossy and should be re-run from the source.

## One command

```bash
bash .claude/skills/gltf-optimize/scripts/optimize_glb.sh in.glb out.glb web        # default
bash .claude/skills/gltf-optimize/scripts/optimize_glb.sh in.glb out.glb mobile     # + 50% simplify, 1024 textures
bash .claude/skills/gltf-optimize/scripts/optimize_glb.sh in.glb out.glb quality    # lossless cleanup + meshopt
bash .claude/skills/gltf-optimize/scripts/optimize_glb.sh in.glb out.glb web --draco
```

It validates the output and prints the size change. Measured on a subdivided test mesh (403 KB):
quality 82 KB, web 79 KB, mobile 48 KB, web + Draco 40 KB.

## Workflow

1. **Inspect** - `gltf-transform inspect in.glb`: look at triangle and vertex counts, texture sizes
   (GPU memory is width x height x 4 x 1.33 regardless of file size), draw calls (meshes x primitives),
   and animation size. Find what dominates before changing anything.
2. **Budget** - typical targets: hero web model < 5 MB and < 200k tris; mobile/AR < 2-3 MB and < 100k tris;
   background props < 20k tris; textures 2048 max on web, 1024 on mobile; < 100 draw calls for a scene.
3. **Clean (lossless)** - `dedup`, `prune`, `weld`, `instance` (repeated meshes become GPU instances),
   `join` (merge meshes that share a material to cut draw calls), `resample` (thin out animation keys).
4. **Geometry** - `simplify --ratio 0.5 --error 0.001` (meshoptimizer; check silhouettes after),
   then compress:
   - **meshopt** (`--compress meshopt`): default. Fast decode, also compresses animation and morph targets.
   - **Draco** (`--compress draco`): smallest static geometry, slower decode, no animation compression.
   - **quantize**: always on in `optimize`; shrinks vertex attributes to 8/16-bit.
5. **Textures** - the biggest win in most files:
   - `--texture-compress webp` (or `avif`): small download, but decoded to full RGBA in GPU memory.
   - **KTX2/Basis** (`gltf-transform etc1s` for color, `uastc` for normal maps; needs the `toktx`
     binary from KTX-Software): stays compressed on the GPU - choose this for big scenes, mobile and VR.
   - Resize with `--texture-size 2048|1024`. Pack ORM (occlusion/roughness/metallic) into one texture.
6. **LOD** - for large scenes export 2-3 levels (`simplify` at ratio 1, 0.5, 0.2) and switch by distance
   (`THREE.LOD`, engine LOD groups).
7. **Verify** - `gltf-transform validate out.glb`, load it in the target viewer, compare a screenshot
   with the original, and check that animation, skinning and morph targets still play.

## Loader requirements

- meshopt: `loader.setMeshoptDecoder(MeshoptDecoder)` (three.js `three/examples/jsm/libs/meshopt_decoder.module.js`).
- Draco: `DRACOLoader` with decoder path; KTX2: `KTX2Loader` with transcoder path and `detectSupport(renderer)`.
- Unity, Unreal and Godot import plain glTF best: for engines skip Draco/meshopt/KTX2 unless the importer supports them.

## gltfpack (fastest, fewer options)

```bash
gltfpack -i in.glb -o out.glb -cc           # meshopt + quantize
gltfpack -i in.glb -o out.glb -cc -si 0.5   # also simplify to 50%
gltfpack -i in.glb -o out.glb -cc -tc       # KTX2 textures (needs basisu support)
```

## In Blender, before export

Apply modifiers deliberately (keep the source), use Decimate (Collapse/Planar) or remesh for high-poly
scans, bake high-poly detail to normal maps (`blender-uv-bake`), merge materials into atlases, delete
hidden faces and unused UV maps/vertex colors, and export with `export_apply=True`. See
`blender-review-optimize` and `blender-game-export`.

## Related

`threejs-model-optimizer`, `threejs-asset-pipeline`, `threejs-performance`, `threejs-loaders`.
