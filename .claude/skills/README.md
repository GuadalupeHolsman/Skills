# Skills de 3D, render, optimización y video

Claude Code carga solas todas las carpetas de `.claude/skills/` cuando se abre este repo.

## Empezar

```bash
bash .claude/skills/3d-toolchain-setup/scripts/install_3d_tools.sh   # Blender 5.3, gltf-transform, gltfpack, FFmpeg, moviepy
blender -b --factory-startup -P .claude/skills/3d-toolchain-setup/scripts/smoke_test.py -- /tmp/smoke   # prueba completa
```

## Qué hay

| Área | Skills |
|---|---|
| Instalación y elección de render | `3d-toolchain-setup` (Cycles / EEVEE / Workbench, ajustes rápidos, GPU, servidores sin GPU) |
| Blender: modelado | `blender-create-model`, `blender-create-greybox`, `blender-create-environment`, `blender-character-artist`, `blender-procedural-geometry`, `blender-convert-2d-3d`, `blender-convert-3d-2d`, `blender-create-visual-target-2d` |
| Blender: materiales, luz, cámara, render | `blender-materials`, `blender-lookdev`, `blender-lighting`, `blender-light-camera`, `blender-cameras`, `blender-render`, `blender-uv-bake` |
| Blender: rig y animación | `blender-rigging`, `blender-rig-animate`, `blender-animation`, `blender-cloth-sim`, `blender-motion-state-inspection` |
| Blender: optimización y exportación | `blender-review-optimize`, `blender-game-export`, `blender-setup` |
| Optimización 3D (glTF) | `gltf-optimize`, `threejs-model-optimizer`, `threejs-asset-pipeline` |
| three.js (web 3D) | `threejs-fundamentals`, `threejs-geometry`, `threejs-materials`, `threejs-textures`, `threejs-lighting`, `threejs-shaders`, `threejs-loaders`, `threejs-animation`, `threejs-interaction`, `threejs-react-three-fiber`, `threejs-webgpu` |
| three.js: rendimiento y efectos | `threejs-performance`, `threejs-performance-debugging`, `threejs-postprocessing`, `threejs-post-processing-advanced` |
| Video | `video-ffmpeg`, `video-editing`, `video-manim`, `video-playwright-recording` |
| Video: post para Reels | `ffmpeg-kinetic-captions`, `title-kinetic-typography`, `ffmpeg-color-grading-chromakey`, `viral-video-platform-specs`, `animation-principles`, `beat-sync-editing` |

## Probado en este repo (servidor de 4 CPU, sin GPU)

- Blender 5.3.0 render Cycles 640x360, 32 muestras + denoise: 4,8 s. Workbench: 2,6 s. Animación de 24 cuadros (Cycles 16 muestras): 16,5 s.
- EEVEE sin GPU (Mesa por software): ~30 s por cuadro. En máquinas sin GPU conviene Cycles.
- GLB de 403 KB optimizado: 79 KB (web), 48 KB (mobile), 40 KB (Draco).

## Recomendados que no se copiaron acá

- **Skills oficiales de Remotion** (video con React): `npx skills add remotion-dev/skills`. No se copian porque Remotion tiene licencia propia (gratis para personas y equipos chicos; las empresas pagan).
- **Blender MCP** (Claude maneja un Blender abierto en tu computadora): [ahujasid/blender-mcp](https://github.com/ahujasid/blender-mcp) (GPL-3.0). Es un add-on + servidor MCP; se instala en la computadora donde corre Blender con interfaz, no en este repo.

Origen y licencias de las skills copiadas: `THIRD_PARTY_NOTICES.md`.
