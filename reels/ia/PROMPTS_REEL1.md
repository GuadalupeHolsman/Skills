# Reel 1 · "Autoplay con advertencia" — prompts (v5, con IA)

Decisiones cerradas con Lupe (7 dic 2026):
- Etiqueta: **WARNING: AUTOPLAY CAN STEAL YOUR EVENING**
- Locky: **no aparece** (solo producto)
- Key: **Locky Moves 141 · Focus** (card negra con Locky blanco con la compu) → `reels/ia/ref/key_moves_141_focus.png`

Flujo: primero se generan las 3 hojas de referencia con Nano Banana. Después, en la herramienta de video (Kling 3.0, o Seedance/Higgsfield como en el Reel 3), cada escena lleva **las hojas que dice "ATTACH"** + su prompt. Clips de 5 s, varias tomas, después se recortan al pulso. Ningún texto de pantalla va en la imagen: todo va en edición.

---

## HOJAS DE REFERENCIA (Nano Banana)

### Hoja A · El celular en el estudio
Adjuntar: nada (o `reels/ia/ref/key_moves_141_focus.png` solo si querés la key en la misma hoja; mejor no).
```
Product reference sheet for a 3D commercial, 16:9, 2K. A single generic modern smartphone with NO brand, NO logo, NO camera-bump branding and NO Apple design cues beyond a clean slab shape. Photographed in a premium dark product studio like an Apple / ManvsMachine product film.

Show the SAME phone four times in a clean row on a near-black seamless studio background with a dark grey floor that reflects very softly: (1) front view, screen on, (2) three-quarter front view, (3) side profile showing the thin frame, (4) back view.

PHONE DESIGN (keep identical in all four views): deep glossy black glass front, very thin uniform black bezels, rounded corners, a small centred pill-shaped cutout at the top of the screen. Frame in brushed titanium metal (#8E8A85), flat sides with softly rounded edges, fine brushed texture running along the edge. Matte frosted black glass back with a simple square camera module with two lenses, no logo, no text anywhere. Proportions about 147 x 72 x 8 mm.

SCREEN (views 1 and 2): a generic vertical video feed: a blurred colourful clip filling the screen, with a few small plain white UI circles on the right edge and a thin progress line at the bottom. NO app logos, NO icons from real apps, NO readable text, NO letters.

LIGHT: two thin vertical strip softboxes at the sides and behind, drawing long continuous specular highlight lines along the rounded metal edges and across the glass; a large soft key light at 45 degrees; very dim top fill. Cool, crisp, high-contrast, cinematic.

No text, no labels, no captions, no watermarks in the image.
```

### Hoja B · La etiqueta de advertencia
Adjuntar: nada. (Es la única hoja con texto adentro: revisar la ortografía letra por letra.)
```
Prop reference sheet for a 3D commercial, 16:9, 2K. A health-warning sticker label in the style of EU cigarette pack warnings, shown alone on a near-black studio background, flat front view large in the centre, plus a smaller angled view on the right showing its thickness and one slightly lifted corner.

LABEL DESIGN: a rectangular sticker in off-white coated paper (#F4F1EA), portrait-ish proportions to fit the lower half of a smartphone screen. Thick solid black border (about 9 percent of the label width). Inside, black text in bold condensed geometric sans serif, all caps, extra bold (like Montserrat ExtraBold), centred, high contrast, set in three lines exactly:
"WARNING:"
"AUTOPLAY CAN STEAL"
"YOUR EVENING"
Spell every word exactly as written. No other text, no logos, no pictures, no barcode.

MATERIAL: real printed paper sticker, subtle paper fibre texture, matte black ink very slightly different in sheen from the paper, thin white cut edge visible on the angled view, one corner gently curling up. Realistic, tactile, not a flat graphic.

LIGHT: soft studio key light from the upper left, gentle shadow under the lifted corner.

No other text, no watermarks.
```

### Hoja C · La key Focus
Adjuntar: `reels/ia/ref/key_moves_141_focus.png` (y si hay, el dorso liso negro de Drive › Keys › Retail › Locky Moves).
```
Product reference sheet for a 3D commercial, 16:9, 2K. Use the attached image of the loomlock key card as the ONLY reference for its design: reproduce the front artwork EXACTLY as in the image (the same white line drawing, same position, same size, same proportions). Do not redraw, restyle, simplify or add anything to the drawing. The character's eyes stay exactly as in the image.

Show the SAME key card three times on a near-black studio background with a dark grey softly reflective floor: (1) flat front view, large, (2) three-quarter view standing slightly tilted, showing the card thickness, (3) back view: plain matte black with no artwork and no text.

CARD: a credit-card-sized PVC card with rounded corners, matte-satin black surface with a soft gentle sheen, the white printed artwork on the front only, about 0.8 mm thick with a clean edge.

LIGHT: two thin strip lights at the sides drawing soft highlight lines along the rounded edges, soft key light at 45 degrees. Premium, calm, product-film look.

No extra text, no added logos, no watermarks.
```

---

## PROMPTS POR ESCENA (herramienta de video)

Bloque fijo que ya va dentro de cada prompt: usar solo las referencias, no rediseñar celular, etiqueta ni key, 9:16, 5 s, sin texto.

### Escena 1 · Autoplay (0–1,6 s) — texto en edición: "Did you know..."
ATTACH: Hoja A
```
Use the attached image as the only reference for the smartphone and the studio. Keep the phone exactly as in the reference: same glossy black glass, same brushed titanium frame, same proportions, no brand, no logo. Do not redesign anything. Premium 3D product commercial in the style of an Apple product film, photoreal, vertical 9:16, 5 seconds, one continuous shot, smooth precise motion. No text, no captions, no letters, no app logos, no watermarks.

SCENE: a near-black product studio with a dark grey floor that reflects very softly. The phone stands upright at a slight three-quarter angle in the centre of the frame, screen facing the camera, alone. Nobody is in the shot and no hand touches it.

ACTION: the screen plays a generic vertical video feed by itself: blurred colourful clips swipe up automatically one after another every half second (autoplay), with a few small plain white UI circles on the right edge. The swipes feel endless and hypnotic. Nothing else moves.

CAMERA: tight close-up on the screen and the top edge of the frame, very slow continuous push-in (about 5 percent), 100 mm lens look, shallow depth of field with the screen sharp.

LIGHT & MOOD: cold, hard, bluish-white studio light; two thin strip lights draw crisp highlight lines along the metal edges. The screen's colourful glow spills onto the glass and the floor. Slightly uneasy, hypnotic. Keep the top third of the frame dark and clean (space for a title).
```

### Escena 2 · La etiqueta se estampa (1,6–3,4 s) — "they're gonna start putting WARNINGS on phones?!"
ATTACH: Hoja A + Hoja B
```
Use the attached images as the only reference: the smartphone sheet and the warning label sheet. Keep the phone and the label exactly as in the references: same phone design, same off-white paper label with the thick black border and the same black text. Do not redesign, rewrite or re-letter the label. Premium 3D product commercial, photoreal, vertical 9:16, 5 seconds, one continuous shot. No captions, no extra text besides what is printed on the label, no watermarks.

SCENE: the same near-black product studio with the softly reflective dark grey floor. The phone stands upright in the centre, screen facing the camera, still autoplaying a blurred colourful generic video feed with no app logos.

ACTION: the warning label drops from above the frame, accelerating, and slaps flat onto the lower half of the phone screen with one hard, sharp impact exactly like a sticker being stamped on: a brief squash on contact, the phone dips 1-2 mm and bounces back, the label settles with a tiny overshoot and stays stuck, one corner very slightly lifted. A tiny puff of dust catches the light on impact. The feed keeps playing above the label.

CAMERA: medium close-up of the whole phone, static, with a short sharp camera shake on the impact that settles within a quarter of a second.

LIGHT & MOOD: cold hard studio light, strip highlights on the metal edges, the paper label catching a crisp white highlight. Sudden, punchy, slightly comic.
```

### Escena 3 · Zoom a la advertencia (3,4–4,15 s) — "Oh my god."
ATTACH: Hoja A + Hoja B
```
Use the attached images as the only reference: the smartphone sheet and the warning label sheet. Keep the phone and the label exactly as in the references; the label text must stay exactly as printed in the reference: "WARNING: AUTOPLAY CAN STEAL YOUR EVENING". Do not rewrite or invent any letters. Premium 3D product commercial, photoreal, vertical 9:16, 5 seconds, one continuous shot. No captions, no extra text, no watermarks.

SCENE: the same dark studio. The warning label is stuck on the lower half of the phone screen, one corner slightly lifted, the blurred video feed still glowing around it.

ACTION: nothing moves except the camera; the screen glow flickers softly around the label edges.

CAMERA: a fast, snappy zoom-in (whip push) from the whole phone to an extreme close-up of the label, filling most of the frame, landing with a small overshoot and settling. The paper fibre texture and the matte black ink are clearly visible. The text stays sharp and readable.

LIGHT & MOOD: cold, hard light raking across the paper so the fibre and the lifted corner show. Dramatic, "oh no" moment.
```

### Escena 4 · Good news: la luz cambia (4,15–5,2 s) — "Good news."
ATTACH: Hoja A + Hoja B
```
Use the attached images as the only reference: the smartphone sheet and the warning label sheet. Keep the phone and the label exactly as in the references. Do not redesign anything. Premium 3D product commercial, photoreal, vertical 9:16, 5 seconds, one continuous shot. No captions, no extra text, no watermarks.

SCENE: the same dark studio. The phone stands upright in the centre with the warning label stuck on the lower half of its screen.

ACTION: the lighting changes mood: the cold bluish-white light fades down and a warm amber light (#FFB547) sweeps in from the right side like a slow sunrise, washing over the phone. A soft amber glint travels along the metal edge of the frame from bottom to top and a gentle warm glow blooms behind the phone. The phone itself does not move.

CAMERA: medium shot of the whole phone, very slow push-in.

LIGHT & MOOD: transition from cold and hard to warm, soft and hopeful. Amber strip highlights on the edges, warm reflection on the floor. A feeling of relief, "good news".
```

### Escena 5 · Entra la key (5,2–7,3 s) — sin texto
ATTACH: Hoja A + Hoja B + Hoja C
```
Use the attached images as the only reference: the smartphone sheet, the warning label sheet and the key card sheet. Keep the phone, the label and the key card exactly as in the references. THE KEY CARD: reproduce it exactly as in the key reference: black card with rounded corners and the same white line drawing on the front, same position and size; do not redraw, restyle or add anything to the drawing. Premium 3D product commercial in the style of an Apple product film, photoreal, vertical 9:16, 5 seconds, one continuous shot, smooth precise motion. No captions, no extra text, no watermarks.

SCENE: the same dark studio with the softly reflective floor, now lit warm. The phone stands upright with the warning label on the lower half of its screen.

ACTION: the camera orbits around the phone; as it passes, the black key card floats into frame from the right, slowly rotating in mid-air with its front artwork facing the camera, gliding like a hero product reveal. It settles hovering beside the phone at the height of the screen. Elegant, weightless, controlled motion.

CAMERA: slow continuous orbit of about 60 degrees around the phone, eye level, 85 mm lens look, ending with the phone and the key both in frame, key in the right third.

LIGHT & MOOD: warm amber key light (#FFB547) with soft lavender rim light (#858EE5) from behind; strip highlights glide along the phone frame and along the card edges as they turn. Building tension, premium, calm.
```

### Escena 6 · La key se acerca en cámara lenta (7,3–9,4 s) — "Don't wait for the label."
ATTACH: Hoja A + Hoja B + Hoja C
```
Use the attached images as the only reference: the smartphone sheet, the warning label sheet and the key card sheet. Keep the phone, the label and the key card exactly as in the references. THE KEY CARD: exactly as in the key reference, same white line drawing on the black card; do not redraw or change it. Premium 3D product commercial, photoreal, super slow motion like an iPhone "slo-mo" spot, vertical 9:16, 5 seconds, one continuous shot. No captions, no extra text, no watermarks.

SCENE: the same warm-lit dark studio. The phone stands upright with the warning label on the lower half of its screen. The key card hovers in the air next to it.

ACTION: in extreme slow motion, the key card glides towards the back of the phone, tilting slightly so its flat face lines up with the phone. It gets closer and closer, almost touching, and stops a few millimetres away, frozen in anticipation. Tiny dust particles float in the light beam.

CAMERA: close-up, low angle, very slow push-in towards the gap between the card and the phone, shallow depth of field, focus on the card's edge.

LIGHT & MOOD: warm amber light, lavender rim light behind, a soft lens glint on the card edge. Suspense right before the drop.
```

### Escena 7 · El drop: escaneo y la etiqueta sale volando (9,4–12 s) — "Set your own limit."
ATTACH: Hoja A + Hoja B + Hoja C (opcional: `src/app-screens/app1.webp` como referencia del azul de la app)
```
Use the attached images as the only reference: the smartphone sheet, the warning label sheet and the key card sheet. Keep the phone, the label and the key card exactly as in the references. THE KEY CARD: exactly as in the key reference, same white line drawing on the black card; do not redraw or change it. Premium 3D product commercial, photoreal, vertical 9:16, 5 seconds, one continuous shot, one big moment of impact. No captions, no extra text besides the printed label, no watermarks.

SCENE: the same warm-lit dark studio. The phone stands upright with the warning label on the lower half of its screen, still autoplaying the blurred feed. The key card is a few millimetres from the back of the phone.

ACTION: the key card touches the back of the phone (it is being scanned): on contact a soft circular pulse of light ripples out across the phone glass. Instantly the autoplay feed stops and the screen turns into a calm, solid deep blue (#303BB1) with a gentle lavender gradient, no icons, no text. At the same moment the warning label peels off from its lifted corner and flies away out of frame to the upper left, curling and spinning like a sticker ripped off fast. The phone stays perfectly still and peaceful.

CAMERA: medium shot of the whole phone, a quick punch-in of a few percent exactly on the contact, then a slow drift back.

LIGHT & MOOD: a burst of warm amber light on contact, then the scene settles into calm warm light with lavender rim. Satisfying, "wow", release of tension.
```

### Escena 8 · En calma (12–14 s) — "Warning label on autoplay: / yes or no?"
ATTACH: Hoja A + Hoja C
```
Use the attached images as the only reference: the smartphone sheet and the key card sheet. Keep the phone and the key card exactly as in the references. THE KEY CARD: exactly as in the key reference, same white line drawing on the black card; do not redraw or change it. Premium 3D product commercial, photoreal, vertical 9:16, 5 seconds, one continuous shot. No captions, no text, no app icons, no watermarks.

SCENE: the same dark studio, now lit warm and soft. The phone lies flat on the softly reflective dark grey floor, screen up, the screen dark and calm with only a very faint deep blue glow, no icons and no text. The key card lies flat right beside it, front artwork facing up. No warning label anywhere.

ACTION: complete stillness. Only the light moves: a warm amber highlight glides very slowly along the phone's metal edge and across the card. A few dust particles drift in the air.

CAMERA: top-down three-quarter view from above, very slow rise and pull-back, phone and card centred in the lower half of the frame. Keep the upper half of the frame dark and clean (space for the question text).

LIGHT & MOOD: warm, soft, quiet, peaceful. The evening has been saved.
```

### Escena 9 · Placa final (14–16,5 s) — en edición
No se genera. Fondo azul loomlock #303BB1, logo blanco (`reels/assets/logo_white.png`) animado + "Build a better day."
