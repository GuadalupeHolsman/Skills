# Serie de lectura · versión 3 (guiones para aprobar)

Hecho con las skills **reels-script** (versión muda primero, gancho de 3 s, lazo al final),
**ai-voiceover** (guion para el oído, voz dirigida, tomas enteras) y **ai-music-and-sound** (brief por beats).
El reto del capítulo queda afuera.

---

## 1. Page 12 · ~20 s

**Idea:** el libro está acostado en la mesita, como lo deja cualquiera, con el señalador asomando en la página 12.
Pasan los días y no se mueve. Se escanea la llave, se lee, y el señalador queda en la 41.
**Lazo:** termina en el mismo encuadre del principio, pero con el señalador en 41.
**¿Quién se lo manda a quién?** A la amiga que hace meses dice "estoy leyendo un libro".

| Tiempo | Imagen (foto real) | Texto en pantalla (versión muda) | Voz (para el oído) |
|---|---|---|---|
| 0–3 s | El libro **acostado** en la mesita, lámpara prendida, señalador con "12". La cámara se acerca al señalador. | **my bookmark hasn't moved in 47 days.** | "My bookmark hasn't moved in forty-seven days." |
| 3–8 s | El mismo encuadre: noche, mañana, noche, mañana, cada vez más rápido; se junta polvo, aparecen tazas. Contador "day 1 → 47". | every night: **"tonight."** | "Every night it's, tonight. Every morning... still twelve." |
| 8–11 s | La llave real de loomlock y el celular (pantalla apagada) que se acerca. | **scan a key.** apps pause. | "So tonight, I scanned a key." |
| 11–16 s | La foto de alguien leyendo en la cama, con un timer 00:00 → 30:00. | **30 minutes later…** | "Thirty minutes later..." |
| 16–18 s | El libro acostado otra vez, mismo encuadre, señalador en "41". | **page 41.** | "...page forty-one." |
| 18–21 s | Tarjeta final amarilla. | Do your 30. / Scan a key. / Live now, post later. | "Do your thirty. Live now, post later." |

**Fotos nuevas (vidIQ, 4 × 12 = 48 créditos):** libro acostado de noche · el mismo de mañana ·
el mismo con polvo y tazas · el mismo con el señalador en 41. La de la persona leyendo ya la tenemos.

---

## 2. The reflex · ~32 s (se queda el concepto, cambia el feed)

**Cambio principal:** cuando la persona "chequea", sube **un celular de verdad** (equipo con marco y pantalla
encendida, sostenido como en la mano) que **tapa el libro**. En la pantalla, un feed genérico sin logos ni apps
reales. Al volver, el renglón resaltado se borró.
Guion recortado y para el oído:

> You open a book. "The tide pulled back slowly, and—" Just checking.
> Wait. Where was I? "The tide pulled back—" One sec. "The tide—" Real quick.
> Nothing buzzed. It's just the reflex.
> So: scan a key. The feed goes quiet... and the reflex lets go.
> "The tide pulled back slowly, and for the first time all summer, she could hear the whole sea."
> Thirty minutes. Just you and the page. Do your thirty.

---

## 3. What fits in 30 minutes of reading? · ~18 s (mismo concepto, otra ejecución)

**Antes:** tarjetas dibujadas sobre fondos de color, con poco peso.
**Ahora:** el mismo mundo de Page 12. Un **reloj de 30:00** fijo arriba que avanza por tramos, y abajo un
**solo libro real que se transforma**: cada ítem es la misma mesita con algo distinto encima. Cada ítem se
"come" un pedazo del reloj, y al final el reloj llega a 30:00 justo en "the last pages of the one you did".

| Tiempo | Imagen | Texto en pantalla | Voz |
|---|---|---|---|
| 0–2 s | El reloj vacío sobre la mesita de noche. | **what fits in 30 minutes of reading?** | "What fits in thirty minutes of reading?" |
| 2–4 s | Un capítulo (marca de página doblada). Reloj: 0 → 10 min. | a chapter. | "A chapter." |
| 4–6 s | Un cuento corto. Reloj: → 15. | a short story. | "A short story." |
| 6–8 s | Unos poemas. Reloj: → 18. | a few poems. | "A few poems." |
| 8–11 s | El libro que nunca empezaste, todavía con el envoltorio. Reloj: → 24. | the first pages of the book you never started. | "The first pages of that book you never started." |
| 11–14 s | Las últimas páginas, "the end." Reloj: → 30:00. | the last pages of the one you did. | "Or the last pages of the one you did." |
| 14–18 s | Tarjeta final. | Do your 30. / Scan a key. / Live now, post later. | "Do your thirty." |

Se dibuja en código sobre la foto de la mesita (sin fotos nuevas), así que no gasta créditos.

---

## Música (brief según la skill ai-music-and-sound)

| Video | Sensación | Tempo | Curva de energía |
|---|---|---|---|
| Page 12 | acústica cálida, guitarra con dedos y piano suave, íntima, nada de lo-fi | 80–90 BPM | baja; se levanta en "30 minutes later" y resuelve en "page 41" |
| The reflex | piano y cuerdas mínimas, casi silencio; se corta en cada "chequeo" | libre | tensión que crece y se suelta cuando se lee la frase entera |
| What fits | indie folk liviano, palmas y guitarra, optimista | 95–105 BPM | ligera y constante, con un golpe en cada ítem |

Hago 2–3 opciones por video y elegís escuchando, antes de editar.

**Licencia (importante para una marca):** la cuenta de ElevenLabs es del plan gratis. Según la skill, en el
plan gratis la música y la voz no tienen derechos comerciales y piden atribución. Para publicar en una
campaña de marca conviene un plan pago de ElevenLabs o una librería con licencia (Epidemic, Artlist,
Soundstripe).

---

## Producción (hecho)

- **Voz:** Chris (ElevenLabs, eleven_multilingual_v2, estabilidad 0.45, similitud 0.8, estilo 0.35, velocidad 1.08),
  elegida por el equipo escuchando tomas enteras. Una toma entera por video, **sin cortes ni aceleración**
  (`audio/v3/voice.py`, guiones en `audio/v3/<video>/script.txt`). Las tres pasaron la transcripción palabra por palabra.
- **Fotos de Page 12** (vidIQ, GPT Image 2.6, 4 × 12 créditos): `public/photos/v3/flat_night.jpg`,
  `flat_morning.jpg`, `flat_dusty.jpg`, `flat_41.jpg`. Mismo encuadre en las cuatro.
- **The reflex:** el celular está dibujado en código (marco, Dynamic Island, barra de estado); la pantalla muestra
  un feed genérico armado con recortes de nuestras fotos, sin apps ni logos reales.
- **Música:** todavía sin música. Dejar el tema de la librería con licencia en `audio/music/lib_page12.(wav|mp3)`,
  `lib_reflex.*` y `lib_fits.*` y volver a correr la mezcla: entra sola debajo de la voz.

Rehacer: `MOTION_REEL_SKILL=<skill motion-reel> uv run -q audio/v3/<video>/edit.py`, después
`./render.sh Page12v3 v3_page12` (o `Reflexv3 v3_reflex`, `Fitsv3 v3_fits`).
