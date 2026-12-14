# Sonido de los reels

Todo el sonido sale de **Mixkit** (mixkit.co): música y efectos gratis para uso comercial en videos, incluidas
redes sociales, sin atribución obligatoria
([licencia de efectos](https://mixkit.co/license/#sfxFree), [licencia de música](https://mixkit.co/license/#musicFree)).
Los archivos no se suben al repo (la licencia no permite redistribuirlos sueltos): `lib/sound.py` los descarga al hacer la post.

El tramo de cada tema se elige solo: la parte más fuerte, empezando en un golpe, para saltar intros tranquilas.

## Reel 3 · Navidad en lo de Locky (v4)

| Momento | Sonido | Mixkit |
|---|---|---|
| Fondo, 0–24,5 s | *Christmas Jokes* (~124 BPM) | [música 1021](https://assets.mixkit.co/music/1021/1021.mp3) |
| Ambiente exterior / interior | *Winter wind loop* / *Campfire crackles* | [1175](https://assets.mixkit.co/active_storage/sfx/1175/1175-preview.mp3), [1330](https://assets.mixkit.co/active_storage/sfx/1330/1330-preview.mp3) |
| Los 4 rebotes en la cúpula | *Boing hit sound* + *Fairy magic sparkle* | [2894](https://assets.mixkit.co/active_storage/sfx/2894/2894-preview.mp3), [871](https://assets.mixkit.co/active_storage/sfx/871/871-preview.mp3) |
| YouTube y TikTok caminando | *Footsteps on the snow* | [539](https://assets.mixkit.co/active_storage/sfx/539/539-preview.mp3) |
| Pincel y paleta | *Writing scribble on paper*, *Writing pencil* | [2369](https://assets.mixkit.co/active_storage/sfx/2369/2369-preview.mp3), [3194](https://assets.mixkit.co/active_storage/sfx/3194/3194-preview.mp3) |
| Paracaídas | *Cartoon falling whistle* + *Air woosh* | [395](https://assets.mixkit.co/active_storage/sfx/395/395-preview.mp3), [1489](https://assets.mixkit.co/active_storage/sfx/1489/1489-preview.mp3) |
| TikTok mareado | *Cartoon dazzle hit and birds* | [746](https://assets.mixkit.co/active_storage/sfx/746/746-preview.mp3) |
| Se miran / miran arriba | *Silly pop cluster*, *Long pop* | [2359](https://assets.mixkit.co/active_storage/sfx/2359/2359-preview.mp3), [2358](https://assets.mixkit.co/active_storage/sfx/2358/2358-preview.mp3) |
| La llave y sus rayos | *Magic sparkle whoosh*, *Christmas magic bell hit*, *Fairy glitter* | [2350](https://assets.mixkit.co/active_storage/sfx/2350/2350-preview.mp3), [939](https://assets.mixkit.co/active_storage/sfx/939/939-preview.mp3), [867](https://assets.mixkit.co/active_storage/sfx/867/867-preview.mp3) |
| Locky orgulloso de su cuadro | *Kids cartoon close bells* | [2256](https://assets.mixkit.co/active_storage/sfx/2256/2256-preview.mp3) |
| Ángeles en la nieve | *Sleigh Bells* | [584](https://assets.mixkit.co/active_storage/sfx/584/584-preview.mp3) |
| Mensaje y logo | *Christmas reveal tones* | [2988](https://assets.mixkit.co/active_storage/sfx/2988/2988-preview.mp3) |

Modelos y texturas 3D: Poly Haven (CC0) — pinos `fir_sapling_medium`, sofá `Sofa_01`, texturas `snow_02`, `white_planks_clean`, `grey_roof_tiles`, `brick_wall_02`, `oak_wood_planks`, `wool_boucle`, `clay_plaster`, cielo `kloppenheim_02_puresky`.

## Reel 1 · Autoplay con advertencia (v5, 20,3 s)

Los tiempos salen de `reel1_v5/reel/timing.js` (todo sobre el pulso de 124 BPM; drop en 12,10 s). **Ningún efecto es sintetizado**: todos son sonidos grabados de Mixkit o de la biblioteca de efectos de **vidIQ**. Los WAV de vidIQ se bajan con `vidiq_sound_effect_search` (`includeAudioUrls`) a la carpeta `REELS_VIDIQ_SFX` con los nombres de la tabla; no se suben al repo.

| Momento | Sonido |
|---|---|
| Cada swipe del feed | vidIQ `whoosh-air-swish-compact-01` (→ `swish.wav`) y `whoosh-short-low-01` (→ `whoosh_low.wav`), alternados |
| La etiqueta cae y se estampa, 3,39 s | `whoosh_low` + vidIQ `boom-dramatic-reveal-01` (→ `reveal.wav`) + *Quick zoom impact* [772](https://assets.mixkit.co/active_storage/sfx/772/772-preview.mp3) + *Paper slide* [1530](https://assets.mixkit.co/active_storage/sfx/1530/1530-preview.mp3) |
| "Oh my god.", 5,81 s | Corte de la música + *Hard pop click* [2364](https://assets.mixkit.co/active_storage/sfx/2364/2364-preview.mp3) |
| "Good news.", 7,26 s | *Fast whoosh transition* [1490](https://assets.mixkit.co/active_storage/sfx/1490/1490-preview.mp3) |
| Entra la key, 8,71 s | *Air woosh* [1489](https://assets.mixkit.co/active_storage/sfx/1489/1489-preview.mp3) |
| Antes del drop | *Cinematic trailer riser* [790](https://assets.mixkit.co/active_storage/sfx/790/790-preview.mp3), termina justo en el drop |
| Drop / escaneo, 13,55 s | vidIQ `boom-cinematic-impact-01` (→ `cine.wav`) + [772](https://assets.mixkit.co/active_storage/sfx/772/772-preview.mp3) |
| La etiqueta se arranca | vidIQ `foley-paper-tear-01` (→ `tear.wav`) + *Duct tape* [3102](https://assets.mixkit.co/active_storage/sfx/3102/3102-preview.mp3) + swish |
| Placa final, 19,84 s | *Sweeping sparkle presentation intro* [2633](https://assets.mixkit.co/active_storage/sfx/2633/2633-preview.mp3) |

Música de fondo: *Tech House vibes* (Alejandro Magaña, Mixkit, id 130; licencia libre de Mixkit), cortada para que su drop caiga en el escaneo (12,10 s) y con fade final de 1,8 s: `python3 sound_v5.py OUT 130`. El boceto sintetizado (`music()`) queda solo como respaldo. Alternativas probadas: B *Deep Urban* (623) y C *Hazy After Hours* (132).

Master −14 LUFS, pico −1,9 dBFS (limitador antes del AAC). `_sin_musica` = solo los efectos.

## Reel 1 · Autoplay con advertencia (v4)

| Momento | Sonido | Mixkit |
|---|---|---|
| Fondo | *Take this Higher* (~123 BPM, pop). Su drop (segundo 29 del tema) cae justo en el escaneo (9,4 s) | [música 1012](https://assets.mixkit.co/music/1012/1012.mp3) |
| La etiqueta vuela y se estampa en "WARNINGS" | whoosh + *Quick zoom impact* + *Paper slide* | [1492](https://assets.mixkit.co/active_storage/sfx/1492/1492-preview.mp3), [772](https://assets.mixkit.co/active_storage/sfx/772/772-preview.mp3), [1530](https://assets.mixkit.co/active_storage/sfx/1530/1530-preview.mp3) |
| "Oh my god." | corte de la música (pausa) + *Hard pop click* | [2364](https://assets.mixkit.co/active_storage/sfx/2364/2364-preview.mp3) |
| "Good news." | *Fast whoosh transition* + *Happy bells notification* | [1490](https://assets.mixkit.co/active_storage/sfx/1490/1490-preview.mp3), [600](https://assets.mixkit.co/active_storage/sfx/600/600-preview.mp3) |
| Antes del drop | *Cinematic trailer riser* | [790](https://assets.mixkit.co/active_storage/sfx/790/790-preview.mp3) |
| Drop / escaneo | *Quick zoom impact* + *Magic notification ring* | [772](https://assets.mixkit.co/active_storage/sfx/772/772-preview.mp3), [2344](https://assets.mixkit.co/active_storage/sfx/2344/2344-preview.mp3) |
| La etiqueta se arranca | *Duct tape bandage* | [3102](https://assets.mixkit.co/active_storage/sfx/3102/3102-preview.mp3) |
| Cierre | *Sweeping sparkle presentation intro* + *Hard pop click* | [2633](https://assets.mixkit.co/active_storage/sfx/2633/2633-preview.mp3), [2364](https://assets.mixkit.co/active_storage/sfx/2364/2364-preview.mp3) |

Mezcla: la música baja un instante bajo cada golpe; master normalizado a −14 LUFS (el nivel de Instagram), pico real −1,5 dBTP, sin saturación.

Para usar un tema en tendencia de Instagram: subir la versión `_sin_musica` (solo efectos) y elegir el audio en la app.

## Imagen de stock (Reel 1)

Videos de **Mixkit** (licencia gratis para uso comercial), recortados a vertical. `lib/stock.py` los descarga al armar las texturas.

| Uso | Clip |
|---|---|
| Feed: baile en la calle | [51295](https://mixkit.co/free-stock-video/five-young-people-dancing-a-choreography-in-the-street-51295/) |
| Feed: perro en el río | [1494](https://mixkit.co/free-stock-video/dog-catches-a-ball-in-a-river-1494/) |
| Feed: omelette | [42910](https://mixkit.co/free-stock-video/woman-flipping-her-egg-omelet-42910/) |
| Feed: skate | [34382](https://mixkit.co/free-stock-video/boy-doing-a-pirouette-with-a-skateboard-in-a-park-34382/) |
| Feed: fiesta | [46874](https://mixkit.co/free-stock-video/funny-group-of-friends-dancing-at-a-party-46874/) |
| Feed: baile en la cancha | [51314](https://mixkit.co/free-stock-video/talented-urban-woman-dancing-at-night-on-a-basketball-court-51314/) |
| Feed (ronda 7): confeti, vino, trompeta, brindis, baile pared amarilla, corgi, gato, cantante, cupcake, nena en el pasto, fuego, perro sonriendo, teclado, karate, arcade, papel | 39968, 39976, 40408, 40486, 45468, 45867, 47711, 47779, 48179, 48593, 49279, 50667, 44146, 47133, 48246, 52371 (mixkit.co/free-stock-video/…-ID) |
| Foto de la advertencia | [43385](https://mixkit.co/free-stock-video/girl-using-her-cell-phone-at-night-43385/) |

## Reel 1 v5 · ronda de sonido "feed real" (sound_v5.py)
- Cada video del feed suena con su propia canción (fragmento de un tema Mixkit distinto por video) más foley de la librería vidIQ donde corresponde: perro en el río (agua + ladrido), fiesta (público "ooh"), cancha (pique de pelota). El sonido cambia cuando el video siguiente está a mitad de pantalla, como en TikTok.
- "WARNINGS" (3.27 s): el feed baja bajo el golpe.
- El cartel de advertencia (5.81 s) corta el sonido del feed en seco: golpe grave + impacto cinemático. Después, el feed que sigue pasando detrás del cartel se oye apagado (pasa-bajos).
- Un "pop" por cada línea de texto, en el momento exacto en que aparece.
- Llave: whoosh al entrar, brillo con el destello. Escaneo: ding de confirmación + impacto. Etiqueta arrancada: papel. Contador 0→45: un tic suave cada 5 min. Botón "Set limit": click + ding. Teléfono que se apaga: click. Logo: cierre suave.
- Versión con música: la música sólo entra después del cartel (antes suenan las canciones del feed).
- Temas Mixkit del feed (en orden de aparición): 138, 34, 128, 132, 146, 623, 32 (omelette, la corta el cartel), y apagados detrás del cartel 489, 875, 400, 127, 50, 738 (en caché, no se suben al repo).

- Ronda 9: el scroll suena más fuerte y con más barullo (canciones que se pisan, saturación suave); el cartel corta todo en seco.

## Reel 2 · "How long is your feed?" (reel2/sound_r2.py)
- Música: Mixkit 623 (124 BPM, igual que el tempo del reel). El script elige el punto de arranque para que la parte más fuerte caiga después de que la llave atrapa la cinta y la parte suave quede en las nubes.
- Efectos (librería vidIQ grabada + Mixkit): golpe grave y whoosh al arrancar; un whoosh antes de cada hito y un "pop" al llegar (puerta, cancha, Colpatria, Eiffel, Burj; ding en el Burj); campanita y whoosh al entrar a las nubes; redoble mientras entra la llave; al atrapar la cinta, golpe + cinta métrica que se rebobina (clics grabados que se aceleran) hasta el aterrizaje; impacto y rebote al aterrizar; pops en cada línea de texto; cierre con swish y ding cuando cae la llave en la placa final.
- Mezcla: la música baja bajo cada golpe; master a −14 LUFS, pico −1,5 dBTP.

## Imagen de stock (Reel 2)
- Cielo del atardecer: foto de **Atsadawut Chaiseeha** en Unsplash ([Mv3mEpWDhSM](https://unsplash.com/photos/pink-and-purple-clouds-in-sky-Mv3mEpWDhSM)), licencia Unsplash (uso comercial permitido, sin obligación de crédito). Recortada y usada como fondo del cielo en `reel2/reel3d/sky.jpg`.
- La Tierra vista desde el espacio: **NASA Blue Marble** (dominio público), copia de 4096×2048 del ejemplo de `three-globe` (jsDelivr), en `reel2/reel3d/earth.jpg`. Las nubes sobre el planeta son procedurales.
- Mano que sostiene el teléfono: modelo "generic-hand" de WebXR Input Profiles (Amazon, licencia MIT), en `reel2/reel3d/models/hand_right.glb`. Se posa y se suaviza en `reel2/reel3d/hand.js` con three-subdivide (Stephens Nunnally, licencia MIT, en `vendor/addons/subdiv/`). El antebrazo y la manga son geometría propia.
- One World Trade Center: modelo propio y simplificado (541 m hasta la punta de la antena).
- Marca de cada edificio: `ding` de vidIQ, re-afinado un paso más arriba en cada objeto (0, +2, +4, +7 y +9 semitonos), sobre un `pop` suave.
- Fotos del feed (`reel2/reel3d/feed/p1–p8.jpg`, recortadas a 600×600), todas de Unsplash con licencia Unsplash. Ninguna lleva logos de apps reales:
  - p1 perro pinscher: **Amie Barron** (hz_BchTSLX8)
  - p2 recital: **Austin Neill** (kKlVSrFbjYY)
  - p3 brunch: **Mettfluencer Mett Lifestyle** (6EE7hP87FVc)
  - p4 bahía con playa: **Sarah Brown** (H08uUvz25Og)
  - p5 perro en el agua: **Magdalena Smolnicka** (p-XghHh9mis)
  - p6 escenario de recital: **Aditya Sethia** (T0TyVwTLlMA)
  - p7 tazas de café: **Flash Dantz** (ul37npXbla8)
  - p8 playa: **Bernd Dittrich** (QGVig-pPejs)
- Sonido nuevo en el paso al espacio (`T.SPACE`): `boom_impact` + `wh_long_low` + `pop`, de la biblioteca de vidIQ, igual que el resto.
