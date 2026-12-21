# loomlock · "Do your 30" — animación de palitos con narrador (v3)

Formato: 9:16, 1080x1920, 30 fps, 46,8 s. Archivo: `out/loomlock_stick-30_9x16.mp4`.
Muñequito de palitos dibujado a marcador, narrador que cuenta una historia con humor, subtítulos
palabra por palabra con la palabra actual en amarillo. Sin pantallas de la app y sin explicar el producto:
la llave aparece una sola vez, sin narración, y la historia hace el resto.

## Guion (narrador, en inglés)

> This is Sam. Sam has thirty minutes before dinner. The plan: cook something real. Call grandma.
> Read a few pages. Maybe finally learn three chords. But first, one quick video. Then one more.
> Then a guy fixing a rusty knife. Then a cat. Thirty minutes later, Sam knows a lot about knives.
> And nothing else happened. Sound familiar? Yeah. Us too. So the next day, Sam tries something different.
> Pasta. Grandma, on speaker. Ten pages. Three chords. Badly. But loudly. Same thirty minutes.
> Very different Sam. Do your thirty.

## Escenas

| # | Palabras | Qué se ve |
|---|---|---|
| 1 | This is Sam… before dinner | Sam saluda; aparece el reloj 30:00 |
| 2 | The plan… three chords | Cuatro cuadros con "?" que se llenan: cocinar, abuela, leer, guitarra |
| 3 | But first, one quick video | Sam saca el celular |
| 4 | Then one more / a rusty knife / a cat | Montaje de poses en el sillón, un corte por frase: sentado, acostado de costado, cabeza abajo con las piernas arriba. Tarjetas de videos (play, cuchillo, gato) y el reloj que corre |
| 5 | Thirty minutes later | De noche, Sam derretido en el piso, reloj en rojo |
| 6 | Sam knows a lot about knives | Sentado en el piso, globo de pensamiento con un cuchillo |
| 7 | And nothing else happened | Los cuatro cuadros tachados |
| 8 | Sound familiar? Yeah. Us too. | Sam se encoge de hombros; aparecen dos amigos igual |
| 9 | So the next day… something different | Sale el sol; la llave de Locky toca el celular (sin narración sobre el producto) |
| 10 | Pasta… Three chords | Los cuatro cuadros en amarillo con check |
| 11 | Badly. But loudly. | Sam toca la guitarra: notas torcidas, después notas enormes |
| 12 | Same thirty minutes. Very different Sam. | Brazos arriba, reloj, estrellitas |
| 13 | Do your thirty | Placa: "Do your 30." / "Scan a key." / "Live now, post later." |

## Audio

- Voz: ElevenLabs, voz "Chris – Charming, Down-to-Earth" (americana), eleven_multilingual_v2. `audio/tts.py`.
- Música: ElevenLabs music (pizzicato, marimba, ukelele, ~96 BPM), `audio/bed.mp3`, cortada a la historia en `audio/build.py`:
  juguetona en el plan, la misma música lenta y apagada mientras scrollea, se frena en "Thirty minutes later",
  silencio hasta el día siguiente y vuelve desde el principio.
- Efectos sintetizados (pops, swipes, reloj, notas que bajan, guitarra desafinada y después fuerte).
- Master: -14,7 LUFS / -0,9 dBTP.

## Versiones anteriores

- v1: voz "Amir", final con un celular dibujado y "The apps pause. Calls and messages still work.". Descartada: la voz no gustó y se sentía publicidad. Audio en `audio/v1/`.
