# loomlock · "Do your 30" — animación de palitos con narrador

Formato: 9:16, 1080x1920, 30 fps, 40,6 s. Archivo: `out/loomlock_stick-30_9x16.mp4`.
Estilo de los videos "what can you do in 30 minutes?" que circulan en TikTok e Instagram:
un muñequito de palitos dibujado a marcador (las líneas "hierven", se redibujan cada 4 cuadros)
y un narrador que cuenta una historia. Subtítulos palabra por palabra con la palabra actual
resaltada en amarillo (se entiende sin sonido).

## Guion (narrador, en inglés)

> This is Sam. Sam has thirty minutes. In thirty minutes, Sam could cook a real dinner. Call grandma.
> Read forty pages. Or finally learn three chords. But first, Sam checks one thing. One video.
> Then another. And another. Thirty minutes later, Sam looks up. No dinner. No grandma. No pages.
> No chords. Sound familiar? Yeah. Us too. So the next day, Sam scans a key. The apps pause.
> Calls and messages still work. And Sam cooks. Calls grandma. Reads. Plays. Same thirty minutes.
> Do your thirty.

## Escenas

| # | Palabras | Qué se ve |
|---|---|---|
| 1 | This is Sam… | Sam saluda; aparece el reloj 30:00 |
| 2 | In 30 minutes… chords | Cuatro cuadros con "?" que se llenan: cocinar, llamar a la abuela, leer, guitarra |
| 3 | But first… | Sam saca el celular |
| 4 | One video… another | Sam en el sillón, scrolleando; el reloj corre 00:00→30:00; ventana de día |
| 5 | 30 minutes later | Ventana de noche, reloj en rojo, Sam levanta la vista |
| 6 | No dinner… No chords | Los cuatro cuadros en gris, tachados uno por uno |
| 7 | Sound familiar? Yeah. Us too. | Sam se encoge de hombros; aparecen dos amigos igual (humor, sin juzgar) |
| 8 | So the next day… scans a key | Sale el sol; la llave de la experiencia (Locky) llega al celular y se escanea |
| 9 | The apps pause. Calls and messages still work. | Celular dibujado: las apps se ponen grises y aparece una pausa; llamadas y mensajes siguen en color |
| 10 | And Sam cooks… Plays | Los cuatro cuadros en amarillo, cada uno con su check |
| 11 | Same 30 minutes | Sam con los brazos arriba, reloj 30:00 |
| 12 | Do your 30 | Placa amarilla: "Do your 30." / "Scan a key." / "Live now, post later." |

El celular dibujado de la escena 9 es una ilustración genérica, no una pantalla de la app de loomlock.
El celular siempre queda con Sam.

## Audio

- Voz: ElevenLabs, voz "Amir – Calm, Natural Storyteller", modelo eleven_multilingual_v2 (491 caracteres).
  Se agregan pausas entre frases (`audio/build.py`, `GAPS`).
- Música y efectos: sintetizados en código (lofi a 92 BPM): parte A juguetona, el scroll sin batería,
  un "tape stop" en "Thirty minutes later", notas que bajan en cada "No", y el groove vuelve más brillante
  con la llave. La música baja sola cuando habla el narrador.
- Master: -14,5 LUFS / -1,0 dBTP.

## Cómo rehacerlo

```
MOTION_REEL_SKILL=<skill motion-reel> uv run -q audio/build.py   # mix.wav + words.json
node sheet.mjs 15,108,389,588,816,1126 out/s1                    # hoja de contactos
npx remotion render src/index.ts Stick out/raw.mp4 ...           # render
```
