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

## v5 · tercera vuelta (8 dic): sin OMG / Good news / pregunta, música A, layout corregido
Versión final de **20,3 s**. El análisis con los errores marcados está en `reels/previews/reel1_v5_analisis_1.jpg` y `_2.jpg`; la muestra corregida, en `reel1_v5_correccion_muestra.jpg`.
- **Música**: tema real de Mixkit, *Tech House vibes* (id 130), con su drop alineado al escaneo: `python3 sound_v5.py OUT 130`. Termina con un fade de 1,8 s.
- **Tipografía**: Montserrat ExtraBold en dos tamaños, 100 (títulos) y 64 (secundarios). Texto blanco, coral para lo que es de loomlock y amarillo solo para WARNINGS. Todo dentro de la zona segura.
- **Cámara**: encuadres fijos (`HK0/HK1`, `LBL`, `MAIN` en `index.html`). El celular siempre está entero, con la base por arriba de y 1500 (zona del caption de Instagram) y los botones a la izquierda de x 940.
- **Estructura**:
  - 0–5,6 s: gancho; WARNINGS cae a 3,39 s.
  - 5,8 s (`OMG`): la etiqueta cae sobre la pantalla y la cámara se acerca. La etiqueta queda grande en la zona segura, sin título.
  - 7,74 s (`KEY` = `GOOD`): la key entra por la izquierda, delante del celular, y la luz se pone cálida. Aparece "Don't wait for the label."
  - 10,0 s: "Scan your loomlock key." con la key a la vista.
  - 12,1 s (drop): la key escanea el celular, la etiqueta se arranca y aparece la pantalla del límite: contador hasta 45 min y botón "Set limit" → "Limit set". Título "Set your own limit."
  - 15,97 s: la calma con "Build a better day.".
  - 17,9 s: placa con el logo y "Link in bio".
- La pantalla del límite es una maqueta (`#limit`) con el logo tal cual; reemplaza a `app1.webp`. Hay que confirmar con loomlock que la app permite fijar minutos.
- Medición de zonas: `node measure2.js` (en el scratchpad de la sesión) mide con `getBoundingClientRect` los textos, el celular, la etiqueta, la key y los botones.

## v5 · cuarta vuelta (9 dic): chequeo general de diseño
Láminas del chequeo: `reels/previews/reel1_v5_chequeo_1.jpg` y `_2.jpg` (errores 1–12). Muestra corregida: `reel1_v5_chequeo_muestra.jpg`.
- **Portada**: la primera línea del gancho se ve desde el cuadro 0. El celular arranca grande (`BIG`, escala .95) y la cámara se abre al entrar WARNINGS (`HK1`). Los textos secundarios pasan de 64 a 72.
- **Golpes más suaves** en `post_v3.py`: flash 0,2 en SLAM y 0,3 en el drop; aberración 6/8/7. Los títulos se leen en los golpes.
- **Feed quieto mientras se lee la etiqueta**: no hay swipes entre 2,9 y 8,2 s y se sacó la "espiada". Hay que correr `feed_build.py` antes de renderizar.
- **Plano corto de la key** (`KEYC`, 7,74–9,1 s): entra rápido, le pasa un reflejo de luz (`#ksh`; la key no se toca) y la pantalla y la etiqueta del fondo se desenfocan. Después la cámara vuelve con un acercamiento lento hasta el escaneo.
- **Pantalla del límite legible**: zoom `LIM` (×1,25) y letras más grandes. La key sale de cuadro después del escaneo y vuelve en la calma.
- **Placa final**: se abre con un círculo, sin fundido. El bloque (frase, logo de 760 px, pastilla coral "Link in bio") va centrado en la zona segura.

## v5 · quinta vuelta (9 dic): solo el teléfono
- **Solo el teléfono, sobre negro**: sin estudio, piso, tubos de luz, brillo, sombra, reflejo, rayos, chispas ni polvo. La luz es neutra en todo el video. Todo lo que pasa, pasa en la pantalla.
- **Cámara**: el teléfono siempre está centrado en x. En el gancho (`HK`, .8) y en el resto (`MAIN`, .9) ocupa el espacio bajo el título. Los únicos acercamientos son a la pantalla: la etiqueta (`LBL`) y el límite (`LIM`). Se sacaron el plano corto de la key y el teléfono acostado.
- **Key**: entra abajo a la izquierda, escanea y sale. No vuelve.
- **Cierre sin placa**: el teléfono se apaga y quedan "Build a better day." con el logo debajo, centrados sobre negro. Sin "Link in bio".
- **Post** (`post_v3.py`): solo un bloom neutro suave y grano leve. Sin flashes, aberración ni viñeta.
- **Entregas**: `reel1_autoplay_v5.mp4` sin música (efectos solos), `reel1_autoplay_v5_con_musica.mp4` (alternativa, tema A) y `reel1_autoplay_v5_clean.mp4` sin textos ni música.
- **Revisión de centrado** (todo medido cada 0,5 s con `measure2.js`):
  - Los textos estaban centrados en la zona segura asimétrica (x 502). Ahora `#caps` va de x 140 a 940, centrado en 540, y sigue respetando los botones de Instagram.
  - La etiqueta estaba corrida 16 px: ahora `left:60px` sobre el frente del teléfono.
  - La key va centrada debajo de la pantalla, escanea el medio del vidrio y cae.
  - El teléfono está casi de frente (`ry` −3) y queda derecho en la calma.
  - Cada línea de texto aparece entera, para que nunca quede descentrada a medio aparecer.
  - La etiqueta se despega hacia abajo dentro del teléfono.
  - El pulso del escaneo va en lavanda de marca.
  - El bloque del cierre (frase + logo) va centrado en el área visible.

## Ronda 6 · más autoplay al principio
- Todo lo que pasa desde WARNINGS se corrió 8 tiempos (3.87 s): el video dura 24.2 s.
- Los primeros ~7 s son feed pasando solo, 6 videos (bailarina, perro, skate, fiesta, cancha, bailarina), y recién después aterriza la omelette donde cae el cartel.
- El texto del gancho entra con el feed ya andando: "Did you know they're" en 2.4 s (T.L1), "gonna start putting" en 4.4 s (T.L2), WARNINGS en 7.14 s.
- Los nombres de cuenta del feed van por clip (ACC en index.html), así cada video tiene su cuenta correcta aunque cambie el orden.
- Cada video del feed tiene su canción propia (SLOT_AUDIO en sound_v5.py, 13 slots).

## Ronda 7 · doomscroll
- El feed pasa un video nuevo cada 0.5-0.7 s sin parar (15 videos antes del cartel); la omelette aterriza 0.6 s antes de que caiga el cartel.
- 16 clips Mixkit nuevos (lista en SONIDO.md); cuentas ficticias por clip en ACC. Cada video tiene su fragmento de canción (TRACKS en sound_v5.py) y foley por clip (FOLEY).
- Dynamic Island centrada (#pill left 172px: la pantalla mide 468 px).
- lib/stock.py ya no deja archivos vacíos si falla una descarga; feed_build.py cae a 720p si no hay 1080p.

## Ronda 8 · texto fluido y scroll más rápido
- Todo desde WARNINGS se adelantó 4 tiempos: el reel dura 22.2 s (SLAM 5.32, OMG 7.74, DROP 14.03).
- Scroll: un video nuevo cada ~0.4-0.5 s (gesto de 0.28-0.30 s), 16 videos antes de la omelette.
- Texto: las palabras entran una tras otra cada T.WS = 0.12 s (sube y aparece); cada palabra ya ocupa su lugar final, así que el renglón queda centrado. El segundo renglón de cada par entra T.G2 = 0.32 s después del primero. El gancho: L1 3.42 s, L2 4.17 s, WARNINGS 5.20 s.

## Ronda 9 · scroll más ruidoso y key más visible
- Sonido del scroll: cada canción se pisa 0.3 s con la siguiente, todo saturado (tanh) como un parlante de celular al máximo, swipes más fuertes; el cartel lo corta en seco con el golpe más fuerte del reel.
- Key: reborde lavanda claro (#A9AFF2) con filo azul (#303BB1), brillo que respira y crece hasta el escaneo (--g), y sombra que la despega del teléfono. La imagen de la key no se toca.
