# loomlock · "The 30-minute challenge" — palitos + narrador

Formato: 9:16, 1080x1920, 30 fps, 50,9 s. Archivo: `out/loomlock_challenge-30_9x16.mp4`.
Mismo mundo que el video de Sam, pero formato reto: un reloj grande que avanza con cada "Minute…",
una barra de progreso, sellos ("CHALLENGE", "DONE.", "YOUR TURN") y un cierre que desafía a quien mira
y le pide etiquetar a alguien (eso hace que el video se comparta).

## Guion (narrador, en inglés, voz "Chris")

> Okay. Here's a challenge. Thirty minutes. One thing. No switching. Sounds easy? Sam thought so too.
> Sam picks one thing: guitar. Scans a key. Timer on. Minute one: easy. Minute three: still easy.
> Minute five: Sam's thumb starts scrolling. On nothing. Minute nine: Sam suddenly needs to organize the spices.
> Alphabetically. Minute fourteen: Sam checks the time. Twice. Minute twenty: something weird happens.
> Sam forgets about the time. Minute twenty-nine. Thirty. Sam did it. One whole song. Most of the right chords.
> Your turn. Pick one thing. Thirty minutes. Tag someone who won't make it to ten. Do your thirty.

## Escenas

| Palabras | Qué se ve |
|---|---|
| Here's a challenge | Sam saluda y señala; sello azul "CHALLENGE" |
| 30 minutes / 1 thing / no switching | Tarjeta con las tres reglas, cada una con su check |
| Sounds easy? | Sam con las manos en la cintura, confiado |
| picks one thing: guitar | Libro, olla y guitarra flotan; se queda con la guitarra |
| Scans a key. Timer on. | La llave de Locky toca el celular; aparece el reloj 00:00 |
| Minute 1, 3 | Sam en un banquito tocando; el celular en la mesita de al lado |
| Minute 5: the thumb | El pulgar scrollea en el aire; aparece un celular punteado "de nada" |
| Minute 9: spices | Sam ordena los frascos; en "Alphabetically" quedan A-B-C-D-E-F |
| Minute 14: checks the time. Twice. | Sam mira el reloj dos veces, el reloj late |
| Minute 20: something weird | Luz cálida, muchas notas, el reloj se desvanece: Sam se olvida del tiempo |
| 29 → 30 | El reloj vuelve corriendo, 30:00 en rojo, rayos, confeti, sello "DONE." |
| Sam did it… most of the right chords | Sam festeja; una nota gris torcida |
| Your turn / Pick one thing | Reloj en 00:00, sello "YOUR TURN", tres opciones |
| Tag someone… | Pastilla "@someone", un amigo nervioso, sello "10 MIN?" |
| Do your thirty | Placa amarilla: "the 30-minute challenge" / "Do your 30." / "Scan a key." / "Live now, post later." |

## Audio

- Voz: ElevenLabs "Chris – Charming, Down-to-Earth", eleven_multilingual_v2 (614 caracteres). Las pausas largas se
  recortan a 0,32 s en `audio/build.py` para que el reto tenga ritmo.
- Música: ElevenLabs music, "game show" con pizzicato, marimba y un woodblock tipo reloj, 112 BPM (`audio/bed.mp3`).
  En "something weird happens" se aleja (filtrada); se corta medio segundo antes de "Thirty." para que entre la campana.
- Efectos sintetizados: sello, checks, llave, el reloj que rueda en cada minuto, "twice", campana y confeti.
- Master: -15,6 LUFS / -0,8 dBTP.
