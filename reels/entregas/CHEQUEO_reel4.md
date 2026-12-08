# Reel 4 · "Yep, that's me" · triple chequeo

Entregas (en esta carpeta):
- `reel4_yep_thats_me.mp4`: final con música, efectos y textos
- `reel4_yep_thats_me_sin_musica.mp4`: solo efectos, para usar un audio en tendencia
- `reel4_yep_thats_me_clean.mp4`: sin textos (con música y efectos)
- `reel4_portada.jpg`: portada (Locky cayendo con cara de susto + "just one more")

Cómo se hizo: todo por código, sin IA. Locky es el `locky.svg` oficial animado por piezas en 2D. El mundo (celular, túnel de feed, reloj, notificaciones, key Locky Moves · Sparkle) es 3D en three.js, con sombreado toon y contorno. Se renderiza cuadro a cuadro con Playwright. Los archivos fuente están en `reels/reel4/` (ver su README).

Música: **"Stripped Bare"** (Mixkit, id 72, licencia gratuita de Mixkit), llevada de ~130 a 124 BPM. Alternativas ya descargadas en `reels/reel4/audio/music/`: "Midnight Funk" (1147) y "Too Hot" (858).
Efectos (Mixkit): 600 ding · 2894 boing · 1490 whoosh · 395 falling whistle · 772 quick zoom impact · 2364 hard pop · 746 cartoon dazzle · 2149 cartoon punch · 2155 punch impact · 2344 magic ring. El redoble de toms y el platillo están sintetizados.

## Pasada 1 · Técnica
| Chequeo | Resultado |
|---|---|
| Formato | 1080x1920 · 30 fps · H.264 high yuv420p · AAC 48 kHz estéreo · 17,9 s (537 cuadros = 37 pulsos a 124 BPM) · faststart OK en los 3 |
| Sonido | Final −14,5 LUFS / −1,8 dBTP · sin música −14,3 LUFS / −2,1 dBTP |
| Cuadros | Sin cuadros negros. 2 cuadros blancos a propósito (destello al entrar al túnel). Sin clips repetidos |
| Sincronía | Los 10 cortes están a ≤0,45 cuadros del pulso. Los picos de los efectos caen a ≤1,7 cuadros del contacto. Los golpes de la música caen a ~12 ms de la grilla |
| Versiones | Están las tres, más la portada |

Corregido en esta pasada:
- El pico daba +0,7 dBFS (con loudnorm el AAC lo pasaba). Ahora es ganancia + limitador a −3 dBFS: queda en −1,8 dBTP.
- Al mover el drop al contacto real (cuadro 360), los cortes quedaron 3 cuadros fuera del pulso. Se movieron a la grilla.
- Locky se quedaba quieto ~8 cuadros entre pulsos. Ahora respira y se balancea al pulso, también al final del 09, y hay un push-in lento en el 10.
- El audio del mp4 tenía ~20 ms de relleno AAC al final. Ahora se recorta exacto a 17,9 s.

## Pasada 2 · Marca y personajes
| Chequeo | Resultado |
|---|---|
| Locky | Es el arte oficial del SVG en todos los planos: misma forma y colores, sin pupilas, cejas ni pestañas. Las expresiones salen solo de la forma de los ojos y la boca (grandes, en X, cerrados contentos, párpado a media altura) |
| Key | Arte real de la Locky Moves Sparkle, sin chip. **No hay dorso real en las referencias**: el dorso es liso, del color tomado de la key, sin arte inventado |
| Escaneo | Plano 11: celular de frente con la pantalla prendida y la app real; la key detrás, arriba, asomando por arriba del celular, con los anillos coral |
| Apps | Las tarjetas del túnel y las notificaciones son genéricas, sin texto legible ni logos de apps |
| Textos | Iguales al storyboard. "loomlock" en minúscula, "Scan" (nunca "tap") |
| Continuidad | El celular, la luz y la paleta son las mismas en 01–03 y 11, y el túnel es el mismo en 04–09 |

Para que decida Lupe:
- La captura real de la app dice "You're Experience Ready!" y "tap in". Se ve chica en el plano 11, pero no respeta las reglas de marca.
- El logo y "Build a better day." quedan entre y 1455 y 1635, abajo de la línea de 1500. Es para no tapar el celular, que tiene que repetir el encuadre del plano 01.

## Pasada 3 · Espectador y loop
| Chequeo | Resultado |
|---|---|
| Loop (imagen) | Diferencia entre el último cuadro y el primero: 0,66/255, invisible. Misma pose, mismo encuadre, pantalla 7:58, key escondida, sin texto |
| Loop (audio) | La música del plano 11 es la que viene justo antes de la del arranque, así que el empalme es continuo. Con 3 vueltas seguidas no hay clic (el salto en la unión es menor que el típico del tema) |
| Sin sonido | La historia se lee entera con los textos y el reloj |
| Gancho | Locky y la hora 7:58 están desde el cuadro 0, y el texto aparece desde el cuadro 2 |
| 9:14 | El reloj marca 9:14 con el rótulo "9:14" en amarillo, visible ~2 s (cuadros 242–302) |
| Zona segura | Todos los textos están dentro de x 65–940 / y 270–1250, revisado con plantilla superpuesta. La excepción es el logo, ver arriba |
| Portada 3:4 | "just one more" y Locky entran enteros en el recorte y 240–1680 |
| Ritmo de textos | Corregido: "Found the bottom. / Scan your loomlock key." duraba ~0,7 s completo. Ahora sigue hasta el cuadro 424 (mitad del plano 10), ~1,8 s completo |

Lo que no se pudo verificar desde acá: no puedo escuchar el audio. La sincronía y el empalme se midieron con análisis de señal, pero el gusto de la música y el balance de los efectos los tiene que escuchar Lupe.
