# Reel 4 · cómo se arma

```
npm i                                   # three.js
NODE_PATH=$(npm root -g) node render.js clean frames_clean   # 537 cuadros sin textos
NODE_PATH=$(npm root -g) node render.js text  frames_text    # capa de textos (PNG transparente)
python3 mix.py audio/music/72.mp3 audio/sfx audio/mix        # música a 124 BPM + efectos
./build.sh audio/mix ../entregas                             # final, _sin_musica, _clean
```

- `scene.html`: toda la animación. `CUTS` tiene los cortes en cuadros; `CAPS`, los textos. `render(f)` dibuja el cuadro `f`. Abrí `scene.html?f=130` en un servidor local para ver un cuadro.
  - Query `?bg=navy|lav|blue` cambia el fondo (por defecto `navy`) y `?lk=none|shadow|both` la separación de Locky (halo + luz de contra).
- `rig.js`: el rig 2D de Locky. Mueve el arte oficial sin redibujarlo: huesos con skinning en brazos y piernas, deformador de flexión del cuerpo y un **giro 3D falso** (`turn`, de −1 a 1) que ensancha o esconde el costado y acorta el frente.
- Animación de Locky (en `scene.html`):
  - `secondary(f)`: resortes amortiguados que siguen la aceleración real (candado, flexión, brazos, piernas, aplastamiento, retraso de la cara). También suaviza brazos, piernas y giro para que nunca salten de un cuadro al otro.
  - `gazePost` / `applyGaze` / `applyReach`: en la caída (04–06), Locky mira los posts que pasan. Los ojos saltan de post en post cada ~13 cuadros, la cara y el giro los siguen con retraso y estira el brazo hacia el post.
  - `blendFromPrev`: continuidad entre los cortes 04→08; Locky arranca cada plano donde terminó el anterior.
  - Apertura y cierre: el teléfono solo, grande y apagado (`phoneLayout(1)`, `scrMode.off`). Al final Locky salta fuera de cuadro y el teléfono vuelve a ese encuadre, así el cuadro 536 = cuadro 0.
- `render.js`: `FRAMES=10,20,30` renderiza solo esos cuadros; `COVER=1` usa la cara de susto de la portada; `Q='bg=lav'` pasa parámetros a la escena.
- `mix.py`: estira la música a 124 BPM y la alinea para que un downbeat caiga en el cuadro 360 (el drop). El plano 11 usa la música de una vuelta antes, así el loop es continuo. Los efectos van en la lista `ev(...)` (cuadro, id de Mixkit, ganancia).
- `build.sh`: `LIM=-3.8` baja el limitador si algún tema pasa de −1,5 dBTP después del AAC.
- Midnight Funk: `MIN_DROP=35 python3 mix.py audio/music/1147.mp3 audio/sfx audio/mix_1147` y `LIM=-3.8 ./build.sh audio/mix_1147 <dir>`; renombrar con sufijo `_midnight_funk`.
