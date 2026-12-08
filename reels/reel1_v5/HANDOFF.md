# Handoff · Reel 1 loomlock "Autoplay con advertencia" (v5)

Para seguir en una sesión de Claude Code con internet. Repo: `guadalupeholsman/skills`, rama `claude/zealous-cray-upoog2`. Brief original: "Brief · Reel 1 Autoplay con advertencia" (PDF de Lupe, 7 dic 2026).

## Decisiones cerradas con Lupe
- Etiqueta: **WARNING: AUTOPLAY CAN STEAL YOUR EVENING**
- Locky: **no aparece** (solo producto)
- Key: **Locky Moves 141 · Focus** → `reels/ia/ref/key_moves_141_focus.png`
- Textos (inglés, palabra por palabra al pulso de 124 BPM, drop en 9,4 s): ver `captions()` en `reel/index.html`.

## Qué hay en este paquete
| Archivo | Qué es |
|---|---|
| `PROMPTS_REEL1.md` | 3 hojas de referencia (Nano Banana) + 8 prompts por escena para Kling/Seedance. Guardar en `reels/ia/`. |
| `reel/index.html` + `reel/render.js` | Animatic v3 en HTML/CSS 3D. `setTime(t)` arma cada cuadro; `node reel/render.js frames all` saca 495 PNG (16,5 s a 30 fps) con Playwright + Chrome. |
| `post_v3.py` | Post: bloom, aberración en golpes (1,6 / 3,43 / 9,4 s), flashes, viñeta, grano, encode con audio. Usa `reels/lib/post.py`. `python3 post_v3.py frames OUT.mp4 audio.m4a` |
| `audio.m4a` | Audio provisorio: la mezcla de la v4 anterior (`reels/entregas/reel1_autoplay.mp4`), recortada a 16,5 s. A Lupe **no le gusta**. |
| `animatic_reel1.py` | Versión 2D anterior en Python (v2). Ya superada por la v3. |
| `reel1_autoplay_v5_animatic_v3.mp4`, `reel1_v5_portada.png` | Último render y portada propuesta. |

## Lo que pidió Lupe y quedó pendiente
1. **Feed con videos de stock reales, no imágenes ni gradientes.** Reemplazar los `.tile` de `#feed` en `index.html` por `<video>` de Mixkit (lista en `reels/SONIDO.md` › "Imagen de stock (Reel 1)": 51295, 1494, 42910, 34382, 46874, 51314). Para render cuadro a cuadro: en `setTime` fijar `video.currentTime` y esperar `seeked` antes de la captura, o pre-extraer frames con ffmpeg y usar `<img>`.
2. **Scroll más realista:** arrastre del dedo, suelta con inercia y frenado, algunos clips duran más que un pulso; íconos genéricos (like, comentar, compartir) y barra de progreso. Sin logos de apps reales.
3. **Mejor sonido:** rehacer la mezcla. Opciones: diseño sonoro tipo spot de Apple (pulsos graves, golpe seco en la etiqueta 1,6 s, corte en "Oh my god." 3,43 s, riser a 9,4 s, impacto + tema cálido después) con los efectos de Mixkit de `reels/SONIDO.md` y `reels/lib/sound.py`, o el tema que elija Lupe con el drop en 9,4 s. Master −14 LUFS, pico −1,5 dBTP.
4. Exportar: `reel1_autoplay_v5.mp4`, `reel1_autoplay_v5_sin_musica.mp4`, `reel1_autoplay_v5_clean.mp4` (sin textos: vaciar `captions()`), en `reels/entregas/`.

## Reglas de Lupe (del brief)
- La key y los logos se usan tal cual, sin rediseñar. Sin logos de apps reales en el feed.
- Textos siempre en edición, dentro de la zona segura (x 65–940, y 270–1250).
- Mandar una muestra antes de cualquier proceso largo. Prompts pegados en el chat, uno por uno, además de en archivo.
- Vocabulario: la key se **escanea** ("scan"), no se "toca"; "loomlock keys", no "NFC keys".
- En objetivos/KPIs nunca prometer seguidores ni metas numéricas.

## v5 · hecho en la sesión siguiente (rama `claude/new-session-2i10jn`)
- **Feed con video real**: `feed_build.py` recorta a vertical los 6 clips de Mixkit (1080p) y saca los cuadros de cada "slot" a `reel/feed/` (no se suben); escribe el calendario en `reel/feed.js`. `index.html` los muestra cuadro a cuadro y `setTime` espera que cada imagen esté decodificada antes de la captura.
- **Scroll realista**: arrastre del dedo (punto de toque visible), suelta con inercia y un rebote mínimo; cadencia irregular (algunos clips duran 1 pulso, otros 3–6); una "espiada" a 2,55 s que vuelve atrás; desenfoque según velocidad; íconos genéricos (me gusta, comentar, compartir, más), avatar y líneas de texto vacías, barra de progreso real. Sin logos de apps.
- **Sonido nuevo**: `sound_v5.py` (música sintetizada original + golpes de Mixkit). Detalle en `reels/SONIDO.md`.
- **Textos opcionales**: `node reel/render.js OUT all clean` renderiza sin textos.

Pasos:
```
python3 feed_build.py
node reel/render.js /tmp/fr all            # y /tmp/frc all clean
python3 sound_v5.py /tmp/snd               # mix.m4a y sfx.m4a
python3 post_v3.py /tmp/fr  ../entregas/reel1_autoplay_v5.mp4 /tmp/snd/mix.m4a
python3 post_v3.py /tmp/fr  ../entregas/reel1_autoplay_v5_sin_musica.mp4 /tmp/snd/sfx.m4a
python3 post_v3.py /tmp/frc ../entregas/reel1_autoplay_v5_clean.mp4 /tmp/snd/mix.m4a
```

## v5 · segunda vuelta (comentarios de Lupe, 8 dic)
- **Más lento: dura 23 s** (antes 16,5). Todos los tiempos están en `reel/timing.js` (lo leen `index.html`, `feed_build.py`, `sound_v5.py` y `post_v3.py`). El gancho se arma palabra por palabra hasta 2,7 s, WARNINGS cae a 3,39 s y la frase queda quieta hasta 5,8 s para poder leerla; cada texto siguiente dura entre 1,5 y 3,4 s. Drop en 13,55 s, placa final 19,84 s.
- **Feed más pausado**: 7 swipes en vez de 9; los clips duran 1–5 s y el scroll se acelera recién antes del drop.
- **Sin efectos sintetizados**: todos los efectos son grabados (Mixkit + biblioteca de vidIQ). La música todavía es el boceto sintetizado; para hacerla con IA hacen falta créditos (ElevenLabs: plan gratis casi agotado; vidIQ: 23 créditos, el tema cuesta 25; se renueva el 24 dic).
- `node reel/render.js OUT range A,B [clean]` reparte el render en varios procesos.
