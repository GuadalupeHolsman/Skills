# loomlock · "Stare at this dot" (9:16, 46.2 s, narrado)

Idea de Lupe: retar a quien mira a quedarse 30 segundos mirando un punto, para que sienta cuánto duran,
y de ahí saltar a los 30 minutos. Sin clips: pantalla negra y un punto amarillo.

| Tiempo | Qué pasa |
|---|---|
| 0–4.3 s | Voz: "You have no idea what happens when you stare at this dot. Ready? Go." En pantalla manda "stare at this dot." No se dice cuánto dura: "30 seconds" es la revelación del final. |
| 4.3–34.3 s | Solo el punto (respira), un aro que se llena, sin números (solo el aro; 3-2-1 al final), un tic por segundo y un drone grave. La voz acompaña los mensajes: "Stare at this dot." · "Keep staring." · "Still with me?" · "Almost..." y cuenta "Three. Two. One." con los tics. |
| 34.3 s | Campana y entra el drop: "30 seconds. / felt like forever, right?" |
| +6 beats | "now imagine 30 minutes." |
| +10 beats | "take back 30 minutes a day." |
| +15 beats | El punto crece hasta llenar la pantalla: "#DoYour30 · Do your 30. · Scan a key. · Live now, post later." |

Narración: ElevenLabs eleven_v3, voz Liam (`TX3LPaxmHKxFdv7VOQHJ`, masculina, enérgica), UNA toma continua actuada con tags ([mischievously], [whispers], [intense], [excited], [laughs]), acelerada 18 % con rubberband (sin cambiar el tono) y cortada en líneas (`TEMPO=1.18 python3 audio/takes.py liam=...`). La voz va comprimida 3:1 y la música baja bajo la voz. Descartadas: Chris (v2, robótica), Zara/Fiona (mujer), Matt, Callum, Charlie (`audio/vo_*`).
Sonido: los 30 s quedan bajos a propósito (≈ -30 LUFS) para que el drop golpee (≈ -13 LUFS); total -13.8 LUFS, pico -1.1 dBFS.
Música: track generado con vidIQ (Lyria), cuenta "Lupe 2", job `job_c0deea3d-4fb7-441e-ac71-18383e9daa7c` (`audio/afro.mp3`). Drone, tics, campana y efectos: sintetizados en código (`audio/edit.py`).
