# Juan Valdez × loomlock · Dubai: videos

## Qué hay
| Archivo | Qué es |
|---|---|
| `borrador_reel1.mp4` | Reel 1 "From the farm to a table in Dubai", 16 s, 9:16 |
| `borrador_reel2.mp4` | Reel 2 "Still scrolling?", 14 s |
| `borrador_reel3.mp4` | Reel 3 "POV: your only notification is the aroma", 15 s |
| `cierre_end-card.mp4` | Cierre limpio (3 s) para usar en los 3 Reels |
| `notificaciones_reel3.mp4` | Gráfico de notificaciones limpio (2 s), toma 1 de Reel 3 |

Los borradores tienen los textos en pantalla, los tiempos y los movimientos de cámara del storyboard.
Las tomas de stock ya tienen clip (ver `STOCK.md`). Cada toma que falta tiene una etiqueta: **IA · pendiente**, **STOCK · pendiente** o **LLAVE REAL · filmar**.
Todavía no tienen música ni efectos de sonido.

## Prompts para las tomas de IA (9:16, sin la llave ni Locky)
1. **R1-S1 · Montañas (3 s):** Cinematic aerial drone shot over lush Colombian coffee farm mountains at sunrise, morning mist, golden light, slow forward move, vertical 9:16.
2. **R1-S2 · Cerezas (3 s):** Close-up of hands picking ripe red coffee cherries from a branch, soft natural light, shallow depth of field, static camera, vertical.
3. **R1-S3 · Grano (3 s):** Macro slow motion of a roasted coffee bean dropping into a cup of black coffee, small splash, dark moody background, vertical.
4. **R1-S4 · Skyline (3 s):** Camera pulls back from a coffee cup on a table by a large window with the Dubai skyline at golden hour, elegant, vertical.
5. **R3-S5 · Mesa de cata (2 s):** Coffee tasting table with several cups, window with the Dubai skyline, soft daylight, slow lateral move, elegant, vertical 9:16.

## Cómo cambiar una toma pendiente por el clip real
`node tools/render.js <esta carpeta> salida.mp4 <0|1|2> "" '{"0":"clips/r1s1.mp4"}'`
(el número de la toma empieza en 0). Los clips se recortan solos al largo de la toma.

## Toma de la llave R2-S3 (provisoria)
- Fuente: video de Gemini de la llave sobre el posavasos (`key_in`, no incluido). La IA inventó el arte de la tarjeta y redibujó a Locky.
- `tools/keyfix2.py` pega el arte real (`llave_referencia/llave-experiencia_frente.jpg`) encima de la tarjeta, que no se mueve en el video.
- Se usan los cuadros 166–213 (2 s): el teléfono se apoya al lado de la llave. Durante el escaneo la mano y el teléfono tapan la tarjeta y el arte inventado se colaba, por eso se dejó fuera.
- Antes de publicar hay que filmarla de verdad, igual que R1-S5 (sigue con la llave de muestra).
