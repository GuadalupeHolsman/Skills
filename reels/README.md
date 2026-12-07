# Reels loomlock

Producción de los reels del storyboard v2. Prioridad: **Reel 3 (Navidad)**, después **Reel 1 (Autoplay)**.

| Carpeta | Qué hay |
|---|---|
| `reel3/` | `build_reel3.py` arma el diorama de cartón, la animación y las 9 cámaras en Blender; `post_reel3.py` hace la post (nieve, grano, brillo, textos, música) |
| `reel1/` | `textures_reel1.py` genera el feed con autoplay, la etiqueta y la pantalla de bloqueo; `build_reel1.py` arma la escena; `post_reel1.py` hace la post |
| `lib/post.py` | Post compartida: cartelitos de papel, globitos, textos palabra por palabra, nieve, grano, brillo, síntesis de audio |
| `fonts/` | Montserrat 500–800 (licencia OFL) |
| `ESTILOS.md` | Referencias de estilo y recetas técnicas para los dos reels |
| `previews/` | Cuadros de estilo |

## Cómo se renderiza

```bash
# Reel 3 (12 fps, stop-motion)
blender -b --factory-startup -P reels/reel3/build_reel3.py -- 3d/locky/Locky_rig.blend ASSETS/ reel3.blend
blender -b reel3.blend -a                                   # o por tramos
python3 reels/reel3/post_reel3.py FRAMES/ OUT/                # versión con textos
python3 reels/reel3/post_reel3.py FRAMES/ OUT/ --clean        # sin textos, para After Effects

# Reel 1 (30 fps)
python3 reels/reel1/textures_reel1.py src/app-screens TEX/
blender -b --factory-startup -P reels/reel1/build_reel1.py -- TEX/ ASSETS/ reel1.blend
python3 reels/reel1/post_reel1.py FRAMES/ ASSETS/ OUT/
```

`ASSETS/` lleva el arte real de la llave (`key_front.png`) y el logo (`logo_white.png`), rasterizados desde
`src/keys/locky-key.svg` y `logo.svg`.

## Decisiones

- **Reel 3:** se anima y renderiza a 12 fps (stop-motion "en dos") y se entrega a 30 fps repitiendo cuadros.
  Nieve, grano y textos van en post, como pide el storyboard.
- **Textos en post** y versión `--clean` sin textos, para corregirlos en After Effects sin volver a renderizar.
- **Sonido:** música y efectos de la biblioteca de Mixkit (licencia gratis para uso comercial en video). Detalle de cada sonido en `SONIDO.md`. Con `--no-music` sale una versión solo con efectos, para poner un audio en tendencia en Instagram.
- **Apps ladronas (Reel 3):** los íconos reales de YouTube (ventana), Instagram (chimenea) y TikTok (sótano), impresos como papel. Glifos de *simple-icons* (CC0) con los colores de cada marca, generados con `reel3/make_icons.js`. Son marcas de sus dueños.
- **Feed del Reel 1:** genérico, sin logos reales.
- **Pantalla "Apps off" del Reel 1:** armada sobre la pantalla real *You're Experience Ready!* porque no hay captura
  del estado bloqueado. Cambiarla por la captura real si existe.
- Render en CPU (sin GPU): 720×1280 escalado a 1080×1920.
