# Guía de estilo: dos Reels (1080x1920, 30 fps, Blender 5.3 Cycles en CPU)

Guía práctica para producir los dos Reels. Los valores son puntos de partida probados en la práctica, no reglas: siempre conviene renderizar un cuadro de prueba a 540x960 antes de lanzar la secuencia.

Skills del repo que conviene cargar: `blender-materials`, `blender-lighting`, `blender-cameras` (DOF, distancia focal), `blender-animation` y `animation-principles` (curvas, overshoot), `beat-sync-editing` (cortes al BPM), `ffmpeg-kinetic-captions` y `title-kinetic-typography` (texto palabra por palabra), `ffmpeg-color-grading-chromakey` (etalonaje), `viral-video-platform-specs` (exportación) y `video-ffmpeg`.

---

## Común a los dos Reels

### Render en CPU (Cycles)
- Muestras: 64–128 con denoise **OpenImageDenoise** y adaptive sampling con umbral 0.02. Subir a 256 solo en planos con mucho desenfoque de fondo.
- Rebotes de luz: max bounces 6, diffuse 3, glossy 4, transmission 6 (el domo y el vidrio la necesitan). Desactivar caustics y usar Filter Glossy 0.5–1.0.
- Activar **Persistent Data** para que una secuencia no recargue la escena en cada cuadro. Con 4 CPU, un tile de 2048 rinde bien.
- Sin desplazamiento real (micropolígonos): todo el relieve fino va con **Bump**. Cuesta poco en CPU.
- Color: view transform **AgX**, look Base Contrast. El etalonaje fuerte va después, en FFmpeg.
- Exportar PNG de 16 bits o EXR, y codificar el video al final, nunca desde Blender.
- API de Blender 5.x: `action.fcurves` ya no existe (se quitó en 5.0). Para acceder a las curvas hay que usar `bpy_extras.anim_utils.action_get_channelbag_for_slot(action, slot).fcurves`.

### Instagram: zonas seguras en 1080x1920
Instagram no publica márgenes para Reels orgánicos. Lo más prudente es usar los de anuncios de Meta: 14 % arriba, 35 % abajo y 6 % a cada lado.

| Zona | Píxeles | Qué la tapa |
|---|---|---|
| Arriba | y 0–270 (mínimo 220) | Barra "Reels", cámara, estado del teléfono |
| Abajo | y 1250–1920 (mínimo y 1500) | Usuario, caption de 1–2 líneas, audio, botón Seguir |
| Derecha | x 940–1080 entre y 900 y 1800 | Columna de me gusta, comentar, compartir, guardar y audio |
| Izquierda | x 0–65 | Margen |

- **Caja segura para texto clave:** x 65–940, y 270–1250. Los titulares van entre y 300 y 1150.
- **Cuadrícula del perfil:** muestra un recorte central 3:4 (1080x1440, de y 240 a y 1680). La portada tiene que funcionar dentro de ese recorte.
- Fuentes: [Hopper HQ](https://www.hopperhq.com/blog/instagram-reel-size/), [Kapwing](https://www.kapwing.com/video-editor/instagram-reels/safe-zone), [Ignite Social Media](https://www.ignitesocialmedia.com/content-creation/what-are-the-safe-zones-for-tiktoks-and-instagram-reels/). Siempre hay que comprobarlo en la vista previa de la app.

### Exportación
```bash
ffmpeg -framerate 30 -i out/%04d.png -i mix.wav \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -crf 17 -preset slow \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
  -c:a aac -b:a 192k -ar 48000 -af loudnorm=I=-14:TP=-1:LRA=11 \
  -movflags +faststart -r 30 reel.mp4
```
Para la mezcla: -14 LUFS integrados, -1 dBTP de pico real, estéreo a 48 kHz.

### Sincronizar sonido e imagen
- El pico del SFX cae en el **cuadro de contacto**.
- Los whoosh empiezan 6–10 cuadros antes, para que su pico llegue al impacto.
- Los pops pueden ir 1 cuadro antes de la aparición.
- Tolerancia que se percibe (ITU-R BT.1359): el audio puede adelantarse hasta unos 45 ms o atrasarse hasta unos 125 ms. Si hay duda, mejor que la imagen llegue antes que el sonido.

---

## Reel A: «Navidad en lo de Locky» (papercraft y stop-motion)

Paleta en sRGB, que es como se escriben los hex en Blender:

| Color | Hex |
|---|---|
| Noche | #14121F |
| Ámbar | #FFB547 |
| Crema | #F4F1EA |
| Cartón | #C9A57A |
| Verde | #8BD982 |

### Referencias
1. **An Almost Christmas Story** (Disney+, David Lowery, 2024; CG de Maere Studios). Mundo de cartón corrugado y doblado, hecho en CG que imita stop-motion y miniatura. Es la referencia más cercana. [Entrevista de Disney](https://thewaltdisneycompany.com/an-almost-christmas-story-david-lowery/), [Animation Magazine](https://animationmagazine.net/2024/11/an-almost-christmas-story-alfonso-cuaron-and-david-lowery-discuss-their-disney-holiday-tale), [Wikipedia](https://en.wikipedia.org/wiki/An_Almost_Christmas_Story)
2. **Shed, «Joyeuses Fêtes»** (Montreal). CG con aspecto de stop-motion: personajes de madera y fieltro, máquinas de cartón. [Stash](https://stashmedia.tv/?p=93378)
3. **Picturesmith, «Merry Foxmas»**. Zootropo de papel real filmado con motion control. Sirve de referencia de luz cálida sobre papel. [Creativepool](https://creativepool.com/picturesmith/projects/merry-foxmas-a-paper-craft-zoetrope)
4. **Wabi Sabi Studios, «Lost & Found»** (2018). Stop-motion con imperfección material y luz práctica muy cálida. [Dragonframe](https://www.dragonframe.com/blog/lost-found-wabi-sabi-studios/)
5. **Tearaway** (Media Molecule). Celebra las propiedades del papel, no solo su forma low-poly: pliegues, cortes y dobleces. [PlayStation Blog](https://blog.eu.playstation.com/2013/09/13/building-your-own-papercraft-world-with-tearaway/)
6. **Sprite Fright** (Blender Studio). Pasar la animación de unos a dos con interpolación stepped desde el NLA. [Blender Studio](https://studio.blender.org/blog/animation-motivation-advice)
7. Herramientas:
   - Tutorial de cartón corrugado procedural de Sanctus: [BlenderArtists](https://blenderartists.org/t/procedural-cardboard-material-blender-tutorial/1337249)
   - Cartón procedural CC0: [BlendSwap 30464](https://blendswap.com/blend/30464)
   - Add-on gratuito Stop Motion Style Animator: [extensions.blender.org](https://extensions.blender.org/add-ons/stop-motion-style-animator/)

### Escala y cámara (el "look miniatura")
- **Modelar a escala real de maqueta**, en unidades métricas: la casa mide unos 40 cm de ancho, los personajes 5–8 cm y las paredes de cartón 3–4 mm. El desenfoque de Blender depende de la escala de la escena: con la casa a escala humana hace falta f/0.3 para lograr lo mismo.
- **Lente:**
  - 50 mm para planos generales.
  - 85–100 mm para personajes.
  - Sensor de 36 mm con sensor fit Auto. En vertical se aplica al alto.
- **Diafragma:**
  - f/2.8 para un solo personaje a 30–40 cm. Profundidad de campo de unos 8 mm: muy macro.
  - f/4–5.6 para planos de casa entera.
  - Fórmula aproximada: profundidad ≈ 2·N·c·u²/f², con c = 0.03 mm.
- **Foco:**
  - Usar un empty como `dof.focus_object` sobre los ojos del personaje.
  - Para cambiar de foco, animar el empty con curvas stepped.
  - 7 hojas de diafragma con `aperture_rotation`, para que el bokeh de las luces de guirnalda sea poligonal y "de lente real".
- **Motion blur desactivado.** En stop-motion real cada cuadro es una foto de un objeto quieto.
- Altura de cámara baja, a la altura de los ojos del muñeco, con un leve picado de 5–10°. Así la maqueta se ve "grande".

### Cartón corrugado (material)
**Geometría:** paneles con Solidify de 3–4 mm usando `material_offset_rim = 1`. El canto recibe otro material.

**Tipos de onda de referencia:**

| Onda | Espesor | Paso |
|---|---|---|
| C | 4 mm | 7–8 mm |
| B | 3 mm | 6.5 mm |
| E | 1.5 mm | 3.2 mm |

Para la casa se recomienda B.

**Caras (liner):**
- Base #C9A57A.
- Noise Texture (escala 4, detail 8) en un ColorRamp para variar el valor ±10 % y el tono ±0.02. Encima, manchas suaves con un segundo noise a escala 0.8.
- Fibra: Noise en escala 300–600 (detail 15) más un Voronoi fino de motas oscuras, al 5–10 % de mezcla.
- Ondas bajo el liner: Wave Texture en bandas, perfil seno, en coordenadas Object, con el paso de la onda B. Entra al **Bump con fuerza 0.02–0.05**: apenas visibles, pero "venden" el corrugado.
- Roughness 0.8–0.9, Sheen 0.1–0.2 (pelusa de papel), sin especular brillante.

**Canto cortado (rim):**
- Wave Texture en perfil seno, convertida en máscara con ColorRamp: crestas color cartón y huecos casi negros (#3A2C1E).
- Bump fuerte de 0.3.
- Para que el canto no se vea demasiado perfecto: borde levemente más claro (fibra cortada) con un nodo Bevel o Geometry > Pointiness, y un Noise que deforme las bandas.

**Imperfecciones:**
- Pliegues con un Bevel de 1 segmento en las aristas dobladas.
- Rotación aleatoria de ±0.5° por panel. Nada perfectamente a escuadra.
- Cinta adhesiva marrón translúcida en algunas uniones.

### Personajes de papel
- Cartulina crema #F4F1EA, roughness 0.85, **Subsurface 0.05–0.1** con radio pequeño (escala 0.002). Así el papel deja pasar un poco de luz en los bordes.
- Cara impresa o dibujada como textura con línea ligeramente temblorosa.
- Reemplazo de expresiones (bocas u ojos intercambiables) en vez de deformar.
- Bordes de corte visibles: Solidify de 0.3–0.5 mm con un canto algo más claro.

### Nieve de algodón
- **Suelo:**
  - Plano subdividido con Displace (textura Clouds, fuerza 1–2 cm) para hacer montículos.
  - Material crema-blanco #F4F1EA, roughness 1, **Sheen 0.6–1.0** (pelusa), Subsurface 0.3 en tono frío muy leve.
  - Bump de Noise en escala 800 a 0.1 para la fibra.
- **Bolas de algodón:** icoesferas con Displace Voronoi y Noise, más el mismo material. Sumar unas pocas hebras con curvas de pelo **solo en primer plano**, porque en CPU son caras.
- **Nieve que cae:**
  - Discos de papel perforado de 3–5 mm, colgados de hilos visibles, o con partículas.
  - Las posiciones se escalonan al ritmo de los dos (ver abajo).
  - Nada de volumétricos.

### Luces prácticas cálidas
- **Guirnalda:**
  - Esferas de 3–4 mm con Emission #FFB547 o Blackbody a 2200–2400 K, fuerza 10–30.
  - Cada 3–4 bombillas, una Point light de radio 2–5 mm y 0.05–0.2 W que ilumina de verdad. El Light Tree de Cycles maneja bien muchas luces.
  - Cable fino oscuro hecho con una curva bevel.
- **Ventanas:**
  - Plano emisor ámbar detrás de papel vellum: Translucent BSDF mezclado al 70 % con Diffuse.
  - La silueta de un personaje o una cortina proyecta sombra en la ventana.
- **Noche:**
  - World #14121F con fuerza 0.05–0.1.
  - Luz de luna como área fría (azul-violeta, unos 7500 K), 1–3 W, detrás y arriba, como contraluz que recorta los bordes de cartón.
  - El contraste frío/cálido es todo el look.
- **Interior:** una o dos áreas pequeñas cálidas dentro de la casa abierta, para que el corte en sección brille.

### Domo protector ámbar
- Media esfera (UV sphere con Solidify de 2 mm) con Principled:
  - Transmission 1, roughness 0.1–0.2, IOR 1.35.
  - Base ámbar desaturado (#FFD9A0).
  - Coat 0.3.
- **Glow de borde sin volumétricos:**
  - Layer Weight (Facing), pasado por un ColorRamp de 0.6 a 1.0, controla la Emission #FFB547 con fuerza 1–3.
  - El borde brilla y el centro queda transparente.
- **Bloom en post:**
  - En el compositor, Glare en modo Bloom, o en FFmpeg con `split[a][b];[b]curves=all='0/0 0.7/0 1/1',gblur=sigma=25[g];[a][g]blend=all_mode=screen`.
  - Hacerlo en post sale mucho más barato que una luz volumétrica en CPU.
- **"Respiración" del domo:** emisión ±5 % escalonada cada 2 cuadros, con algo de ruido.

### Trucos de stop-motion
- **Animación en dos (12 fps):**
  - Escena a 24 fps con `frame_step = 2`: se renderizan solo 12 cuadros únicos por segundo, la mitad del tiempo de render.
  - Después: `ffmpeg -framerate 12 -i a/%04d.png -vf fps=30 ...`. Produce una cadencia 3:2 (cuadros de 3 y 2) que se lee como stop-motion.
  - Alternativa más regular: animar a 30 fps en dos, con 15 poses por segundo.
- **Curvas:** interpolación Constant, o un modificador **Stepped** (`frame_step = 2`) en cada F-curve. Así la animación se puede diseñar suave y escalonar al final.
- **Jitter por cuadro:**
  - Modificador **Noise** en location: strength 0.0005–0.001 m (0.5–1 mm a escala maqueta), scale 1–2.
  - Rotación: 0.2–0.5°.
  - **Poner el Stepped después del Noise** para que el temblor cambie solo en cada pose.
  - Usar una phase distinta por objeto.
- **Parpadeo de luz:** potencia de luces y emisiones ±3–5 % por pose, con un Noise escalonado. Imita la variación de exposición entre fotos.
- **Texturas que "hierven":** un driver `floor(frame/2)` en la W de las texturas Noise de 4D, o en el offset del Mapping. El grano del papel cambia apenas en cada pose. Amplitud pequeña: solo en bump y en variación de color.
- **Cámara:** fija o con moves suaves de "motion control", escalonados igual que todo lo demás. Nada de cámara en mano.
- **En post:**
  - Grano fino: `noise=alls=5:allf=t`.
  - Viñeta: `vignette=PI/5`.
  - Gate weave mínimo, de 1 px por pose, con `crop` y desplazamientos aleatorios.

### Etalonaje del Reel A
```
colorbalance=rs=-0.03:bs=0.06:rh=0.06:gh=0.02:bh=-0.06, curves=master='0/0.03 0.5/0.48 1/0.97', eq=saturation=1.08
```
Sombras hacia violeta noche, altas hacia ámbar, negros levantados (el papel nunca es negro puro).

### Sonido del Reel A
- Glockenspiel en cada luz que se enciende.
- Cascabeles de trineo en las transiciones.
- Pops suaves de papel cuando aparecen los personajes.
- "Foley" de cartón (arrastre, doblez) en los movimientos grandes.
- Música de caja de música o celesta a volumen bajo.

---

## Reel B: «Autoplay con advertencia» (producto 3D brillante)

### Referencias
1. **ManvsMachine para Apple**:
   - Película del MacBook Air M2: product film en CG con luz de estudio y cortes rítmicos. [Stash](https://www.stashmedia.tv/manvsmachine-supercharges-the-new-macbook-air-m2-for-apple/)
   - «Algorithmic Architecture» para iMac Pro. [mvsm.com](https://mvsm.com/project/imac-pro)
2. **BUCK, «Power to the Pro»** (Apple iMac Pro). [buck.co](https://www.buck.co/work/apple-power-to-the-pro)
3. **Tendril para Apple Vision Pro**. Pipeline de render de producto premium. [LBB](https://lbbonline.com/news/Tendril-Studio-Rethinks-Production-Pipeline-for-Apple-Vision-Pro)
4. **Apple, spots «slo-mo» del iPhone 16 Pro**. Ritmo, impacto y cámara lenta al beat. [Ads of the World](https://www.adsoftheworld.com/campaigns/slo-mo)
5. **Advertencias sanitarias de cigarrillos de la UE**. Referencia gráfica de la etiqueta: borde negro grueso, tipografía en caja alta, alto contraste. [Comisión Europea](https://health.ec.europa.eu/tobacco/product-regulation/health-warnings_en)
6. **Manfrotto, «How to shoot cinematic tech videos like Apple»**. Luz de tira, fondos oscuros, movimientos lentos. [Manfrotto](https://www.manfrotto.com/global-uk/stories/how-to-shoot-cinematic-tech-videos-like-apple/)

### Materiales
- **Vidrio de pantalla:**
  - Principled negro, roughness 0.03, IOR 1.5, Coat 1 (roughness 0.02).
  - La imagen de la pantalla va en **Emission** con fuerza 1.5–3. Mezclarla con el vidrio para que los reflejos de las tiras de luz pasen por encima del contenido.
  - Con AgX, la UI no debe pasar de 0.9 en valor, o el blanco se quema.
- **Marco metálico:**
  - Metallic 1, roughness 0.25–0.35.
  - Anisotropic 0.4–0.6 con tangente a lo largo del borde, para el cepillado.
  - Color titanio #8E8A85 o aluminio #C8CACC.
- **Espalda de vidrio mate:** roughness 0.35, Coat 1 con roughness 0.05.
- **Etiqueta de advertencia:**
  - Papel estucado: base #F4F1EA o blanco roto, roughness 0.55–0.65, Sheen 0.1.
  - Bump de Noise en escala 400 a 0.02 para la fibra.
  - Tinta negra mate impresa como textura, de roughness 0.7, apenas distinta del papel.
  - Borde negro de 8–10 % del ancho y texto Montserrat 800 en caja alta.
  - Grosor de 0.15 mm con Solidify y canto blanco.
  - Esquina levemente levantada con Simple Deform (Bend, 5–10°) sobre un vertex group.
- **Tarjeta llave:** PVC con roughness 0.3, Coat 0.5, chip dorado (Metallic 1, roughness 0.2, #D4AF37) e impresión en Emission 0.

### Luz de estudio
- **Fondo:** World casi negro. Un HDRI de estudio CC0 de [Poly Haven](https://polyhaven.com/hdris/studio) a fuerza 0.2–0.4, usado **solo para reflejos**: con Light Path > Is Camera Ray se hace negro hacia cámara.
- **Luces:**
  - Key: área grande de 1x0.5 m a 45°.
  - **Dos tiras** de 0.05x1 m a los lados y detrás, para líneas de brillo continuas en los cantos redondeados.
  - Un top fill tenue.
  - Para color de acento: tiras con gel ámbar #FFB547 en el lado de la "advertencia".
- **Suelo:** fondo infinito (cyclorama) gris oscuro con roughness 0.4, para que haya reflejo suave.

### Cámara
- Escala real: el teléfono mide 147x72x8 mm.
- **Lente:** 85–100 mm, a 0.45–0.6 m.
- **Diafragma:** f/4–5.6, para unos 6–12 mm de profundidad.
  - Pantalla nítida: alinear el plano de la pantalla con el plano focal.
  - Desenfoque fuerte de fondo: f/2.8 solo en planos de detalle (chip, borde).
- **Movimiento:** lento y constante (push-in del 5 % en 2 compases). Contrasta con los golpes de la animación.

### Animación con overshoot (la sensación "snappy")
- **Interpolación BACK** en Blender: `kp.interpolation = 'BACK'`, `kp.easing = 'EASE_OUT'`, `kp.back = 1.7`. Con 2.5 el rebote es más agresivo.
- **Por escala, a 30 fps:**

  | Cuadros | Escala |
  |---|---|
  | 0 → 6 | 0 → 1.12 |
  | 6 → 9 | 1.12 → 0.97 |
  | 9 → 12 | 0.97 → 1.0 |

- **Slam de la etiqueta sobre la pantalla:**
  - Cae desde unos 8 cm con ease-in (acelera) en 4–5 cuadros.
  - **Contacto exacto en el cuadro del beat.**
  - Squash de 2 cuadros: escala Z 0.85, XY 1.06.
  - Asienta en 6 cuadros con BACK.
  - La rotación llega con 3° de más y vuelve.
  - El teléfono acusa el golpe: baja 1–2 mm y rebota en 4 cuadros.
- **Impact frame:**
  - 1 cuadro de flash: la etiqueta se ve blanca o invertida, o se dispara un `eq=brightness=0.3`.
  - En el mismo cuadro, un "punch" de escala de 1.04 que vuelve en 6 cuadros.
- **Camera shake:** modificador Noise en la location y rotación de la cámara (strength de 2–4 mm y 0.3°, scale 0.5), con influence animada de 1 a 0 en 6–8 cuadros desde el impacto. También se puede hacer en post con `crop` aleatorio que decae.
- Para las reglas de timing, ver la skill `animation-principles`: entrada ease-out y salida ease-in. Cada elemento tiene un único golpe principal.

### Tipografía cinética a 124 BPM
**Cuadros por beat a 30 fps:** 60/124 × 30 = **14.516**. Un compás de 4 beats son 58.06 cuadros y medio beat son 7.26.

**Cuadro de cada beat (redondeando sobre el acumulado, nunca sumando 15 fijo):**
```
beat:   0  1  2  3  4  5  6   7   8   9   10  11  12  13  14  15  16
frame:  0 15 29 44 58 73 87 102 116 131 145 160 174 189 203 218 232
```
- Medios beats: 0, 7, 15, 22, 29, 36, 44, 51, 58…
- Con 15 cuadros fijos, la imagen se atrasa 7.7 cuadros (0.26 s) cada 16 beats.
- Fórmula: `frame = round(n * 14.516) + offset_del_primer_beat`. El offset se mide en el audio, por ejemplo con `aubio beat` o a ojo sobre la forma de onda.

**Montserrat 800, palabra por palabra:**
- **Ritmo:** una palabra por beat (1 cada 14.5 cuadros) en frases de hasta 4–6 palabras, o una por medio beat (7.26 cuadros) en picos de energía. La palabra clave va sola y más grande, en el downbeat del compás.
- **Entrada de cada palabra (6 cuadros):**
  - Empieza 2 cuadros antes del beat, para que el pico del overshoot coincida con el beat.
  - Escala 0.6 → 1.1 → 1.0, opacidad 0 → 1 en 3 cuadros y desplazamiento Y de +40 px a 0.
- **Duración en pantalla:** 1 compás como mínimo por frase, para que se pueda leer.
- **Tamaño:** 96–140 px de altura de mayúscula, con tracking de -10 a -20.
- **Color:** crema #F4F1EA sobre oscuro, con la palabra clave en ámbar #FFB547.
- **Contorno:** sombra suave negra al 40 %, mejor que un trazo.
- **Posición:** dentro de la caja segura (x 65–940, y 300–1150). Nunca por debajo de y 1250.
- **Implementación:** ASS con etiquetas `\t(\fscx\fscy)` en FFmpeg (skill `ffmpeg-kinetic-captions`, apuntando `fontsdir` a `reels/fonts/`), o texto de Blender con la fuente `reels/fonts/Montserrat-ExtraBold.ttf` si tiene que vivir en 3D.

### Etalonaje del Reel B
Neutro y limpio, con negros profundos pero no aplastados:
```
curves=master='0/0.01 0.25/0.22 0.75/0.8 1/1', eq=saturation=1.03
```
Un toque de bloom solo en la pantalla y en las tiras de luz.

### Sonido del Reel B
- Whoosh antes de cada entrada grande.
- Golpe grave (thump o "slam" de papel con sub) en el contacto de la etiqueta.
- Pops cortos por palabra, en el beat.
- "Click" de tarjeta cuando aparece la key card.
- La pista a 124 BPM manda: los SFX se mezclan 4–6 dB por debajo de la música, salvo el slam.

---

## Fuentes de audio libres (solo enlaces; revisar la licencia de cada archivo)

**SFX:**

| Fuente | Licencia | Notas |
|---|---|---|
| [Freesound](https://freesound.org/search/?f=license:%22Creative+Commons+0%22) | Por sonido. Filtrar por **CC0**. Hay muchos CC BY (con crédito) y algunos BY-NC (no comerciales: evitarlos en el Reel B) | Buscar "sleigh bells", "glockenspiel", "boing", "pop", "whoosh" |
| [Kenney Audio](https://kenney.nl/assets/category:Audio) | **CC0** | [Interface Sounds](https://kenney.nl/assets/interface-sounds), [UI Audio](https://www.kenney.nl/assets/ui-audio), Impact Sounds: pops, clicks e impactos |
| [OpenGameArt](https://opengameart.org/) | Filtrar por CC0 | |
| [Sonniss GDC Game Audio Bundles](https://sonniss.com/gameaudiogdc) | Licencia propia royalty-free: uso comercial permitido, sin crédito. Prohibido redistribuir los archivos sueltos y entrenar IA. [Licencia](https://sonniss.com/gdc-bundle-license/) | Whooshes e impactos de calidad profesional |
| [Pixabay Sound Effects](https://pixabay.com/sound-effects/) | [Pixabay Content License](https://pixabay.com/service/license-summary/), sin crédito obligatorio | |
| [Mixkit SFX](https://mixkit.co/free-sound-effects/) | [Mixkit Free License](https://mixkit.co/license/#sfxFree) | |
| [Zapsplat](https://www.zapsplat.com/sound-effect-category/sleigh-bells/) | Gratis con crédito en la cuenta gratuita | |
| BBC Sound Effects | Licencia RemArc: solo uso personal o educativo | **No sirve** para estos Reels |

**Música navideña libre:**

| Fuente | Licencia | Notas |
|---|---|---|
| [Kevin MacLeod / incompetech](https://incompetech.com/music/royalty-free/) | **CC BY 4.0**: crédito obligatorio, por ejemplo "Título – Kevin MacLeod (incompetech.com), CC BY 4.0" en la descripción. [FAQ](https://incompetech.com/music/royalty-free/faq.html) | Tiene arreglos navideños y clásicos, como [Dance of the Sugar Plum Fairy](https://www.freemusicarchive.org/music/Kevin_MacLeod/Classical_Sampler/Dance_of_the_Sugar_Plum_Fairy) |
| [Free Music Archive](https://freemusicarchive.org/) | CC por pista: usar CC0 o CC BY y evitar las NC/ND | |
| [Musopen](https://musopen.org/) y [Wikimedia Commons, música de dominio público](https://commons.wikimedia.org/wiki/Category:Audio_files_of_Christmas_music) | Grabaciones en dominio público o CC0 de Tchaikovsky (Cascanueces), villancicos, etc. | Verificar cada grabación: la obra puede ser libre y la grabación no |
| [Pixabay Music](https://pixabay.com/music/search/christmas/) | Pixabay Content License | Algunas pistas generan reclamos automáticos de Content ID; guardar el comprobante de descarga |
| Biblioteca de audio de Instagram | Uso en la app. Las cuentas de empresa solo tienen la colección "royalty-free" | Para el Reel B (anuncio) conviene música con licencia comercial clara |

**Ojo:** "royalty-free" no quiere decir "sin copyright". Hay que guardar el enlace y la licencia de cada pista en un `CREDITOS.txt` junto al proyecto.
