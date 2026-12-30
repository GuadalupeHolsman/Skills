# loomlock · serie de lectura (#DoYour30 · read)

Cuatro videos 9:16 sobre leer 30 minutos. "Page 12" está hecho con fotos realistas (generadas con ElevenLabs,
modelo gemini-3-pro-image) del mismo cuarto y el mismo libro; los otros tres están dibujados en código (Remotion 4).
El mismo libro (*the long summer*) aparece en los cuatro. Voz: Matt (ElevenLabs eleven_v3, modo expresivo), una sola
toma actuada por video, a velocidad natural: sin acelerar (el acelerado la hacía sonar robótica). El cierre
("Do your thirty. Scan a key. Live now, post later.") es la misma lectura en los cuatro. Música hecha con ElevenLabs
Music, una por video.
Cierre de los cuatro: tarjeta amarilla "Do your 30. / Scan a key. / Live now, post later.".

| Video | Archivo | Duración | Música |
|---|---|---|---|
| Page 12 | `out/loomlock_read-page12.mp4` | 28.4 s | lo-fi 84 BPM |
| The reflex | `out/loomlock_read-reflex.mp4` | 36.2 s | piano íntimo |
| One chapter (reto) | `out/loomlock_read-chapter.mp4` | 24.3 s | afro house 124 BPM, drop en "Go." |
| What fits | `out/loomlock_read-fits.mp4` | 20.6 s | indie pop |

## 1. Page 12 (el señalador, con fotos)
Fotos en `public/photos/`: `night.png` (la mesita de noche, vertical), `reading.png` (alguien leyendo en la cama,
celular boca arriba con la pantalla apagada) y `p41.png` (el señalador en 41). La mañana, los post-its, la telaraña,
el polvo y el contador de días se agregan en código sobre la foto real; la llave es el arte real `locky-key.svg`.

"This is my book. I'm on page twelve. I've been on page twelve... for a while." Mesita de luz ilustrada, el libro
parado con el señalador "12". Pasan los días (contador "day 1 → 47", noche/día en la ventana, se juntan tazas y
post-its "tonight!", crece una telaraña) y el señalador no se mueve. "So tonight, I scan a key. My apps pause. Calls
still come through." (en pantalla: calls · messages · maps · SOS, always on). "Thirty minutes later..." el libro se abre,
las páginas vuelan, el reloj llega a 30:00: "page forty-one!".

## 2. The reflex (idea 3, sin notificaciones)
El problema no es la notificación: es el reflejo de abrir el feed. Una página de *the long summer*; un resaltador
amarillo marca cada palabra cuando Liam la lee. Tres veces se corta ("just checking." / "one sec." / "real quick."):
la página baja, sube un feed genérico (tarjetas abstractas, ninguna app real) cada vez más rápido, y al volver el
resaltado se borró (se perdió el renglón: "wait... where was I?"). "Nothing buzzed. No notification. Just the reflex."
Scan a key: el feed se pausa, las tarjetas se caen, y la frase se lee entera: "The tide pulled back slowly, and for the
first time all summer, she could hear the whole sea." "Thirty minutes. Just you and the page."
Nunca juzga: el narrador habla del reflejo, no de la persona.

## 3. I bet you can't read one chapter in 30 minutes
"I bet you can't read one chapter in thirty minutes. No skimming. No 'just checking.' Scan a key, and the apps pause.
Ready? Go." "Go." cae justo en el drop (la música se midió: grilla de 0.484 s desde 7.787 s). Montaje de 16 beats:
una página por beat, reloj 30:00 → 06:00, barra del capítulo, pensamientos del lector ("okay. hooked.", "wait. WHAT.",
"no way.", "one more page.", "last pages..."). "Done! Six minutes to spare. Your turn."

## 4. What fits in 30 minutes of reading?
Un cambio de imagen y de color en cada ítem: a chapter (página "chapter 1"), a short story (librito amarillo),
a handful of poems (tres poemas abiertos en abanico como una mano de cartas), the first pages of the book you never
started (libro nuevo con brillo de plástico que se abre en la página 1), the last pages of the one you did ("the end."),
thirty minutes every day (una semana que se llena).

## Reglas de marca aplicadas
loomlock en minúscula; "Scan a key", nunca "tap" ni "your key"; el celular nunca se entrega ni se da vuelta (solo se
acerca a la llave); llamadas, mensajes, mapas y SOS siempre funcionan; ninguna pantalla de app inventada (el celular
se muestra apagado, el feed es abstracto); la llave es el arte real `locky-key.svg`; sin cifras ni estadísticas.

## Cómo rehacer
- Voz: `python3 audio/voice.py <video>` (lee `audio/<video>/script.txt`; escribe `take.wav` + `words.json`).
- Mezcla: `MOTION_REEL_SKILL=<skill> uv run -q audio/<video>/edit.py` → `public/<video>/mix.wav` y `src/timing/<video>.json`
  (el cuadro de cada palabra: la imagen sigue a la voz).
- Hoja de control: `node sheet.mjs <frames> out/sX <Composición>`; render: `./render.sh <Composición> <nombre>`.
