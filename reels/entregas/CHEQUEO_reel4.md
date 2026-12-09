# Reel 4 · "Yep, that's me" · triple chequeo

Entregas (en esta carpeta):
- `reel4_yep_thats_me.mp4`: final con música ("Stripped Bare"), efectos y textos
- `reel4_yep_thats_me_sin_musica.mp4`: solo efectos, para usar un audio en tendencia
- `reel4_yep_thats_me_clean.mp4`: sin textos (con música y efectos)
- `midnight_funk/`: las mismas tres versiones con "Midnight Funk" (Mixkit 1147)
- `reel4_portada.jpg`: portada (Locky cayendo con cara de susto entre los posts + "just one more")

Cómo se hizo: todo por código, sin IA.
- **Locky:** es el `locky.svg` oficial, movido por un rig 2D (`reels/reel4/rig.js`) que no redibuja el arte. Tiene huesos en brazos y piernas, flexión del cuerpo, giro 3D falso y resortes de movimiento secundario.
- **El mundo:** es 3D en three.js, con estilo liquid glass realista: posts y notificaciones de vidrio esmerilado, teléfono de titanio y vidrio, reloj con cristal, anillos de vidrio coral.
- **Fondo:** navy oscuro y poco saturado, con viñeta.
- **Render:** se hace cuadro a cuadro con Playwright. Las fuentes están en `reels/reel4/` (ver su README).

## Cambios de esta versión (pedidos de Lupe)
- **Narrativa:**
  - Arranca con el teléfono solo, grande y apagado. Se prende en 7:58 ("Just checking the time."), la cámara se aleja y Locky cae a la punta del teléfono en el pulso (cuadro 26).
  - Al final Locky salta fuera de cuadro, la pantalla se apaga y el teléfono vuelve a ese encuadre, así que el loop cierra solo.
- **Distracción:** en la caída Locky mira los posts que pasan.
  - Los ojos saltan de post en post y la cara y el giro 3D los siguen.
  - Estira el brazo hacia el post.
  - En "ok. LAST one." queda hipnotizado, y la notificación le pega mientras mira para otro lado.
  - Después encuentra el reloj con la mirada y, más tarde, la llave.
- **Continuidad:** del plano 04 al 08 es una sola caída. Locky arranca cada plano donde terminó el anterior, y el acercamiento del 05 es un empuje de cámara, no un salto.
- **Sin vibración:**
  - Se sacó la oscilación de ~8 Hz del plano 08.
  - Los resortes ahora están amortiguados.
  - Las sacudidas de cámara son de baja frecuencia y quedan 2: notificación y llave.
  - El "jelly" de los golpes es más lento.
  - Brazos, piernas y giro tienen un suavizado temporal.
- **Profundidad:** Locky tiene halo fino, luz de contra y sombra de contacto, con contraste de 2,6:1 contra el fondo (antes 1,27:1). Se sacaron las burbujas y píldoras de vidrio, las bandas de luz, las líneas de velocidad y las de viento.

## Pasada 1 · Técnica
| Chequeo | Resultado |
|---|---|
| Formato | 1080x1920 · 30 fps · H.264 high yuv420p · AAC 48 kHz estéreo · 17,9 s (537 cuadros = 37 pulsos a 124 BPM) · faststart, en las 6 versiones |
| Sonido | Stripped Bare: −14,4 LUFS / −2,2 dBTP (las 3 versiones). Midnight Funk: −14,6 LUFS / −2,9 dBTP; sin música −14,5 / −2,8 |
| Cuadros | Sin cuadros negros. 2 blancos a propósito (98–99, destello al entrar al túnel). Los únicos saltos grandes entre cuadros, fuera de los cortes, son el zoom a la pantalla del 03, a propósito |
| Sincronía | Los 10 cortes no cambiaron y siguen a ≤0,45 cuadros del pulso. Lo nuevo también cae en el pulso: el aterrizaje en el teléfono (26, pulso en 26,1) y el salto final (despegue en 519, pulso en 519,7). Cada uno tiene su efecto (2364 y 1490) |
| Versiones | Están las 6, más la portada |

Corregido en esta pasada:
- Midnight Funk daba −1,3 dBTP después del AAC. Se bajó su limitador (`LIM=-3.8`) y ahora da −2,9.
- Al principio el aterrizaje (29) y el salto final (523) quedaban ~3 cuadros fuera del pulso. Se movieron al pulso.
- Un render de la capa de texto se cortó por timeout. El script de render ahora rellena solo los cuadros que falten.

## Pasada 2 · Marca y personajes
| Chequeo | Resultado |
|---|---|
| Locky | Arte oficial del SVG: misma forma y colores, ojos blancos redondos sin pupilas, iris, cejas ni pestañas. El giro 3D solo cambia el ancho visible del costado y del frente; el dibujo no se toca |
| Key | Arte real de la Locky Moves Sparkle. El dorso es liso, del color de la key (no hay dorso real en las referencias) |
| Escaneo | Plano 11: el celular de frente con la app real; la key detrás, asomando por arriba, con los anillos coral |
| Apps y medios | Posts, avatares y videos son fotos y clips reales con licencia (créditos en `reels/reel4/media/photos/CREDITS.md` y `media/vid/CREDITS.md`). Sin logos de apps reales |
| Textos | Iguales al storyboard. "loomlock" en minúscula, "Scan" (nunca "tap"), "loomlock key" |
| Continuidad | El mismo teléfono, luz y fondo en 01–03 y 11. Una sola caída continua en 04–08 |

Para que decida Lupe:
- La captura real de la app dice "You're Experience Ready!" y "tap in". Se ve chica en el plano 11, pero no respeta las reglas de marca.
- El logo y "Build a better day." están entre y 1455 y 1635, abajo de la línea de 1500, para no tapar el celular.
- En el salto final Locky pasa ~4 cuadros por encima del texto "7:58 a.m. Actually…".
- Cambio respecto del handoff: los posts tienen texto chico legible (usuarios, likes y descripciones genéricos e inventados), para que se vean reales.

## Pasada 3 · Espectador y loop
| Chequeo | Resultado |
|---|---|
| Loop (imagen) | Diferencia entre el cuadro 536 y el 0: 0,2/255, invisible. Los dos muestran el teléfono grande, apagado y sin Locky |
| Loop (audio) | La música del plano 11 es la que viene justo antes de la del arranque, así que el empalme es continuo, con fades de 4 ms en la unión |
| Sin sonido | La historia se lee entera con los textos, el reloj y la mirada de Locky |
| Gancho | El teléfono se prende en el cuadro 2–8, el texto aparece desde el cuadro 2 y Locky cae en el segundo 0,9 |
| 9:14 | El reloj marca 9:14 con el rótulo amarillo, visible ~2 s |
| Zona segura | Textos dentro de x 65–940 / y 270–1250. La excepción es el logo, ver arriba |
| Portada 3:4 | "just one more" y Locky entran enteros en el recorte y 240–1680 |

Lo que no se pudo verificar desde acá: no puedo escuchar el audio. La sincronía se midió con análisis de señal; el gusto de la música y el balance de los efectos los tiene que escuchar Lupe.

## Revisión: Locky 2D nuevo (diciembre 9)
- Sin halo ni luz detrás de Locky; se separa del fondo con sombra.
- Giro 3D limitado: el costado negro ya no se estira.
- Brazos firmes (codo apenas doblado), relajados o con intención; nunca abiertos en cruz.
- Rebote de brazos más suave; anticipación, estiramiento y aplastamiento en saltos y caídas.
- Re-renderizados los 3 videos (Stripped Bare −14.4 LUFS / −2.2 dBTP) y los 3 de Midnight Funk (−14.6 / −2.9). Loop: diferencia 0.36/255.
- Portada nueva (cuadro 140): cara centrada, entra en el recorte 3:4.
