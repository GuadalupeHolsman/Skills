# Handoff · Reel 5 de loomlock: "Presencemaxxing"

Este documento es para el Claude que va a producir el Reel 5 de punta a punta. Contiene la historia, el plano por plano, la dirección visual, el sonido, cómo producirlo, las skills a usar, el triple chequeo y todos los archivos de referencia.

**Fuente de verdad:** el storyboard v2 de los 5 reels de loomlock. Tenés copia del Reel 5 en `storyboard/storyboard_reel5.html` (abrilo en un navegador) y en `storyboard/storyboard_reel5.png` (captura con los planos dibujados). Si algo de este documento choca con el storyboard, gana el storyboard y se lo consultás a Lupe.

En el plan era el primero en publicarse (semana del 1 al 7 de diciembre), a partir de un animatic hecho en Motion. **Antes de arrancar, preguntale a Lupe si ya se publicó.** Si ya salió, este handoff sirve para una versión mejorada (por ejemplo, con Locky en 3D). El animatic de Motion no está en el repo; si Lupe lo tiene, pedíselo.

---

## 0. Qué tenés que entregar

1. Las hojas de referencia del reel (sección 6).
2. Un prompt completo por plano, en inglés, listo para pegar en la herramienta de video. Se pegan en el chat uno por uno y también se guardan en `reels/handoff_reel5/PROMPTS.md`.
3. El montaje final: `reels/entregas/reel5_presencemaxxing.mp4`, 1080x1920, 30 fps, unos 15 s.
4. Dos versiones más: `reel5_presencemaxxing_sin_musica.mp4` (solo efectos, para usar un audio en tendencia de Instagram) y `reel5_presencemaxxing_clean.mp4` (sin textos, para corregirlos sin regenerar).
5. Un informe corto del triple chequeo (sección 8), con lo que revisaste y lo que corregiste.

---

## 1. Reglas de trabajo (obligatorias)

- **Usá skills y plugins para todo.** Antes de cada etapa, cargá con la herramienta Skill las skills de la sección 7 y seguí lo que indican. Priorizá las de **motion**: `motion-art-direction`, `motion-graphics-direction` y `animation-principles`. Si alguna no está disponible, usá la más parecida de la lista de skills y decí cuál usaste.
- **Usá todo lo que puedas:** skills de motion, de edición, de captions, de color, de sonido y de publicación. No improvises un paso que tenga una skill.
- **Triple chequeo antes de entregar** (sección 8): tres pasadas distintas, y se reporta cada una.
- **Muestra antes de lo largo.** Antes de cualquier proceso largo (generar todos los clips, renderizar, exportar el final), mandale a Lupe una muestra (1 o 2 planos, un cuadro o una hoja de contacto) y esperá su "dale".
- **Los prompts se pegan en el chat**, uno por uno, además de guardarse en archivo. Lupe adjunta las referencias y pega un solo prompt por plano. No separar en "prompt de imagen" y "prompt de video".
- **Updates cortos y frecuentes** mientras trabajás.
- **Escribí en español** (rioplatense, como Lupe). Los prompts para la IA y los textos en pantalla van en inglés, salvo que Lupe pida la versión en español.
- **Git:** commit y push de todo en la rama de trabajo cuando termines cada etapa.

---

## 2. La idea

Parodia de los tutoriales de "maxxing" (looksmaxxing y similares): en tres pasos, Locky pasa de zombi del scroll a impecable, mientras una barra de presencia tipo videojuego sube del 8 % al 100 %.

| | |
|---|---|
| Duración | 15 s |
| Formato | Vertical 9:16, 1080x1920, 30 fps |
| Estilo | 2D plano estilo stickers de tutorial (o Locky 3D sobre fondo plano) |
| Loop | Opcional: que el saludo final empalme con el primer cuadro |
| Gancho | "presencemaxxing, a tutorial" sobre Locky sucio, con la barra al 8 % |
| Portada | Locky sucio con moscas y la palabra presencemaxxing grande |
| Palabra clave | presencemaxxing |
| Para quién | Al amigo que va por el "día 61 de un video más" |
| Tono | Burla a la autooptimización, nunca a la apariencia física. El sucio es Locky, no el espectador |

La historia en 4 partes:

| Tiempo | Parte | Qué pasa |
|---|---|---|
| 0–2,8 s | Antes | Locky sucio y sin dormir. Presencia: 8 % |
| 2,8–5,8 s | Paso 1 | Darse cuenta de que el feed te tira. 3 % |
| 5,8–12 s | Pasos 2 y 3 | Escanear la key (64 %) y aprovechar el momento (100 %) |
| 12–15 s | Cierre | "presencemaxxing: complete" |

---

## 3. Plano por plano

| # | Tiempo | Qué se ve | Texto en pantalla | Sonido |
|---|---|---|---|---|
| 01 | 0–2,8 s | Locky desaliñado, con ojeras, líneas de olor y moscas, se duerme parado. Barra de presencia al 8 % | "presencemaxxing, a tutorial" · globo: "Day 61 of one more video" | Beat de tutorial, zumbido de moscas |
| 02 | 2,8–5,8 s | Locky encorvado se inclina hacia un feed que no termina. La barra baja al 3 % | "Step 1: Catch the feed pulling you out" · globo: "Still scrolling?" | Scroll en loop |
| 03 | 5,8–9,2 s | La key gira hasta el ícono de escaneo, salen anillos y el feed se cae. Locky llega a medio limpiar con el pulgar arriba. La barra sube al 64 % | "Step 2: Scan your loomlock key" · "Scan in." · "One scan. Apps off." | Escaneo: campanita y anillos |
| 04 | 9,2–12 s | Locky casi impecable junto a una flor sonriente; se le cae la última mancha y su color se entibia entre chispas. La barra llega al 100 % | "Step 3: Max out the moment" · "30 loomlocked minutes" (subrayado) | Arpegio brillante |
| 05 | 12–15 s | Cierre en azul de marca: check amarillo, logo, y Locky reluciente saluda entre chispas | "presencemaxxing: complete" · "Build a better day." · "loomlock.com" · "Never felt better." | Acorde final |

Detalles que importan:

- **La barra de presencia** es el hilo del reel: 8 % → 3 % → 64 % → 100 %, con el porcentaje grande. Sube y baja con rebote, en el beat.
- **Los tres estados de Locky** (sucio, a medio limpiar, reluciente) se logran con capas encima: manchas, ojeras dibujadas, líneas de olor, moscas y chispas. **La forma, los colores y la cara de Locky no cambian** (ojos sin pupilas). Las "ojeras" son trazos dibujados debajo de los ojos, no cambios en los ojos.
- **Cámara** fija y frontal, solo con pequeños zooms para marcar cada paso.
- **El escaneo** del plano 03 muestra el ícono de escaneo del dorso de la key real.

---

## 4. Dirección visual

**Estilo:** stickers recortados con borde blanco sobre papel lavanda, como un tutorial de redes con barra de progreso de videojuego. Animación limitada: cada elemento aparece con pop (escala con rebote) y las poses de Locky cambian por reemplazo.

| Elemento | Cómo va |
|---|---|
| Paleta | Papel lavanda #EEF0FB, azul de marca #303BB1, tinta #14173D, amarillo #FDEE21 (barra y chispas) |
| Fondo | Papel lavanda con grano sutil |
| Stickers | Vectores planos con borde blanco de sticker y una sombra corta. Garabatos dibujados a mano: moscas, líneas de olor, chispas |
| Locky | **No se cambia nada.** Se usa tal cual las referencias de `ref/locky/`, convertido a sticker (borde blanco), o en 3D sobre el mismo fondo plano. La suciedad son capas encima |
| Key | Arte real, sin chip. Frente y dorso en `ref/key/` |
| Barra de presencia | Barra tipo videojuego, amarilla, con el porcentaje grande en Montserrat 800 |
| Pasos | "Step 1/2/3" en píldoras azules |
| Luz | No aplica: es plano. La profundidad la dan las sombras de los stickers |
| Cámara | Fija, frontal. Solo pequeños zooms para marcar cada paso |

**Reglas de marca de todos los reels:**
- "loomlock" en minúscula, "Locky" con mayúscula. Montserrat hasta 800. Azul de marca #303BB1.
- La key se **escanea** ("Scan"), nunca se "toca" ("tap"). Se dice "loomlock keys", nunca "NFC keys".
- Key: arte real en alta, sin chip. El ícono de escaneo es el del dorso.
- Escaneo: celular de frente con la pantalla prendida; la key toca atrás, arriba, y asoma por arriba del celular.
- Se burla del hábito, nunca de la persona. El villano es el feed.
- El mejor cuadro va primero. Se entiende sin sonido. Locky o la key aparecen en los primeros 2 segundos.
- Sin logos de apps reales en pantallas ni feeds.

**Zona segura de Instagram (1080x1920):** texto clave entre x 65–940 e y 270–1250. Nada importante abajo de y 1500 ni en la columna derecha (x 940–1080 entre y 900 y 1800). La portada tiene que funcionar en el recorte central 3:4 (y 240 a 1680).

---

## 5. Sonido

| Momento | Sonido sugerido (Mixkit, licencia gratis comercial) |
|---|---|
| Fondo | Beat liviano de tutorial, de 124 BPM |
| Locky sucio (01) | Zumbido de moscas |
| El feed (02) | Scroll en loop (swipes) |
| Escaneo (03) | *Magic notification ring* (2344) + anillos |
| Paso 3 (04) | Arpegio brillante + *Sweeping sparkle* (2633) |
| Cada sticker que aparece | *Hard pop click* (2364), bajo |
| Cierre (05) | Acorde final |

Los links de los efectos de Mixkit están en `reels/SONIDO.md` del repo. Mezcla: la música baja un instante bajo cada golpe y el master queda en −14 LUFS con pico real de −1,5 dBTP. El pico de cada efecto cae en el cuadro de contacto; los whoosh empiezan 6–10 cuadros antes. Música a 124 BPM: un pulso cada 0,484 s, o sea 14,5 cuadros a 30 fps.

---

## 6. Cómo producirlo

**Camino recomendado:** el storyboard pedía pulir el animatic de Motion en After Effects. Como el 2D recortado del Reel 3 no le gustó a Lupe, proponé dos caminos y que elija:

- **A · Locky en 3D sobre fondo plano** (lo que el storyboard sugería "si sobra tiempo"): Locky animado con IA (o con el rig de `ref/locky/Locky_rig.blend`) sobre papel lavanda, con la barra, los textos y los stickers en 2D en edición.
- **B · 2D stickers pulido**: todo en motion graphics, pero con animación fluida (no recortado rígido), siguiendo `animation-principles`.

Pasos:

1. **Referencias.** Locky ya está (`ref/locky/`). Armá con Nano Banana las capas de suciedad (manchas, moscas, líneas de olor), la flor sonriente y la key real, siempre sobre la imagen real de Locky.
2. **Prompts por plano** (si se usa IA): uno por plano, con la cláusula de Locky.
3. **Motion graphics en edición:** barra de presencia, píldoras "Step", globos de texto, stickers con pop, chispas.
4. **Textos, sonido, exportación y triple chequeo.**

**Cláusula de Locky** (va en todos los prompts donde aparece):

```
LOCKY — DO NOT CHANGE THE CHARACTER AT ALL. Use the attached Locky image exactly as it is; the character is already designed, do not create, redesign or add anything. Same shape, proportions, colours, shackle, arms and legs. His eyes are simple round white eyes with a black outline and NO pupils: no pupils, no irises, no eye highlights, no eyelashes, no eyebrows. Same small simple mouth. No clothes, no accessories, no extra details, no new features. Only animate him.
```

Base de cada prompt (se completa por plano):

```
Use the attached images as the only reference: the Locky character sheet and the key card. Keep everything exactly as in the references; do not redesign anything. [LOCKY CLAUSE]. Locky on a flat lavender paper background (#EEF0FB) with subtle grain, front view, static camera, social-media tutorial look. Dirt, flies and smell lines are hand-drawn sticker overlays on top of Locky, not changes to Locky. Vertical 9:16, 5 seconds. No text, no captions, no watermarks.
SCENE: …
ACTION: …
MOOD: …
```

---

## 7. Skills y plugins a usar

Cargá cada una antes de la etapa correspondiente y seguí sus instrucciones.

| Etapa | Skills |
|---|---|
| Dirección y lenguaje de movimiento | `motion-art-direction`, `motion-graphics-direction`, `animation-principles`, `shot-composition` |
| Guion, gancho y textos | `social-media-skills:reels-script`, `social-media-skills:hook-writer`, `social-media-skills:short-form-video-script`, `loomlock-art-desk:brand-rules`, `social-media-skills:meme-and-culture` |
| Referencias con IA | `social-media-skills:nano-banana`, `social-media-skills:image-prompt` |
| Video con IA | `social-media-skills:ai-video` + la de la herramienta: `social-media-skills:kling`, `social-media-skills:veo-3`, `social-media-skills:runway`, `social-media-skills:luma` |
| Montaje al pulso | `video-editing`, `beat-sync-editing`, `video-ffmpeg` (o `social-media-skills:capcut` si se monta en CapCut) |
| Textos animados | `ffmpeg-kinetic-captions`, `title-kinetic-typography`, `social-media-skills:captions-and-clipping` |
| Color | `ffmpeg-color-grading-chromakey` |
| Logo y cierre | `logo-animation` |
| Sonido | `social-media-skills:ai-music-and-sound` |
| Exportación y publicación | `viral-video-platform-specs`, `social-media-skills:platform-specs-and-validation`, `social-media-skills:instagram-reels-publishing`, `social-media-skills:thumbnail-design` (portada) |
| Animación de Locky en 3D (camino A) | `blender-animation`, `blender-rig-animate`, `blender-materials`, `blender-render`, `3d-toolchain-setup` |
| Assets de marca en el Drive | `loomlock-art-desk:find-art` |

En el repo también está `reels/lib/post.py`, que ya resuelve textos palabra por palabra, grano, brillo y mezcla de audio. Se puede reutilizar.

---

## 8. Triple chequeo (obligatorio antes de entregar)

Son tres pasadas, en orden. Cada una se reporta con lo que se revisó y lo que se corrigió. Si una falla, se corrige y se vuelve a pasar esa pasada.

**Pasada 1 · Técnica**
- [ ] `ffprobe`: 1080x1920, 30 fps, H.264 yuv420p, AAC 48 kHz, duración ~15 s, `faststart`.
- [ ] Hoja de contacto de 1 cuadro por segundo: sin cuadros negros, saltos ni clips repetidos.
- [ ] Sonido medido: −14 LUFS integrado y pico real ≤ −1,5 dBTP. Sin saturación.
- [ ] Sincronía: cada golpe en su cuadro de contacto (desfase máximo de 2 cuadros).
- [ ] Existen las tres versiones: final, `_sin_musica` y `_clean`.

**Pasada 2 · Marca y contenido**
- [ ] Locky es idéntico a las referencias en cada plano: sin pupilas, mismos colores, misma forma. La suciedad son capas encima.
- [ ] La key es el arte real, sin chip.
- [ ] La barra marca 8 %, 3 %, 64 % y 100 % en los planos correctos.
- [ ] El tono se burla del hábito, nunca de la apariencia física ni del espectador.
- [ ] Textos exactos al storyboard, sin errores de ortografía. "loomlock" en minúscula, "Scan" y nunca "tap".
- [ ] Sin logos de apps reales.
- [ ] Continuidad entre planos: los objetos, la luz y el color no cambian de una toma a otra.

**Pasada 3 · Espectador**
- [ ] Mirarlo entero 3 veces seguidas.
- [ ] Se entiende sin sonido.
- [ ] El gancho funciona en el primer segundo y la key (o Locky) aparece en los primeros 2 s.
- [ ] Cada "Step" y su porcentaje se leen antes de pasar al siguiente.
- [ ] Si se hace loop, el saludo final empalma con el primer cuadro.
- [ ] Textos dentro de la zona segura: revisarlo con una plantilla de la interfaz de Instagram superpuesta.
- [ ] La portada funciona en el recorte 3:4.
- [ ] Ritmo: cada texto se puede leer completo antes de que salga.

---

## 9. Archivos incluidos en este handoff

```
reels/handoff_reel5/
├── HANDOFF.md                       este documento
├── storyboard/
│   ├── storyboard_reel5.html        el storyboard v2 del Reel 5 (abrir en un navegador)
│   └── storyboard_reel5.png         captura completa con los 5 planos dibujados
└── ref/
    ├── locky/
    │   ├── locky_hoja_estudio.png   hoja de Locky: frente, 3/4, perfil, espalda
    │   ├── locky_frente.png, locky_tres_cuartos.png, locky_perfil.png, locky_espalda.png
    │   ├── Locky_walk.mp4           prueba de caminata, para ver cómo se mueve
    │   ├── Locky_rig.glb / Locky_rig.blend   el modelo 3D con rig y 26 expresiones
    │   └── Locky_rig_README.md      cómo está rigueado
    ├── key/
    │   ├── key_happy_frente.png     key recomendada, frente
    │   ├── key_happy_dorso_scan.png key recomendada, dorso con el ícono de escaneo
    │   ├── key_negra_clasica.png    alternativa: card negra con el logo blanco
    │   └── key_moves_*.png          alternativas: keys Locky Moves (lisas con Locky dibujado)
    ├── app/
    │   ├── app_scan_experience_ready.webp   pantalla real de la app para el escaneo ("Apps off")
    │   └── app_*.webp               otras pantallas reales de la app
    └── brand/
        ├── logo_white.png, logo_black.png
        └── fonts/                   Montserrat 500–800 (licencia OFL)
```

En el resto del repo hay más material: `reels/SONIDO.md` (efectos con links), `reels/ESTILOS.md` (zonas seguras, exportación y sincronía), `reels/lib/post.py` (post compartida), `reels/ia/` (cómo se hizo el Reel 3 con IA, útil como modelo) y `reels/handoff_reel4/HANDOFF.md` (el handoff del Reel 4, mismo formato). Las demás keys y el arte de marca están en el Drive de loomlock, carpeta "Keys" (Retail › Locky Moves; Phygital › Season 0) y "00 Claude team context" (reglas de marca, de arte y de palabras: leerla antes de escribir textos).

---

## 10. Lo que ya sabemos de Lupe (de los reels anteriores)

- No le gustó el 3D por código ni el 2D recortado del Reel 3: quiere algo que se vea como una película animada o un comercial de verdad, fluido y con continuidad.
- A Locky no se le cambia nada. Ya tiene la imagen; no hay que crear nada más.
- Prefiere un prompt por escena, completo y muy detallado, con las referencias adjuntas, pegado en el chat.
- Quiere que todo se doble y triple chequee antes de que lo vea.
- Le gustan las actualizaciones frecuentes y que le avisen antes de procesos largos.
- Los íconos, logos y keys tienen que ser los reales.

## 11. Para confirmar con Lupe antes de producir

- [ ] Si ya se publicó la versión del animatic de Motion (y si Lupe tiene ese archivo).
- [ ] Camino A (Locky 3D sobre fondo plano) o B (2D stickers pulido).
- [ ] Qué key va: Happy (recomendada), la negra clásica o una Locky Moves.
- [ ] El tema musical.
