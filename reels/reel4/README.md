# Reel 4 · cómo se arma

```
npm i                                   # three.js
NODE_PATH=$(npm root -g) node render.js clean frames_clean   # 537 cuadros sin textos
NODE_PATH=$(npm root -g) node render.js text  frames_text    # capa de textos (PNG transparente)
python3 mix.py audio/music/72.mp3 audio/sfx audio/mix        # música a 124 BPM + efectos
./build.sh audio/mix ../entregas                             # final, _sin_musica, _clean
```

- `scene.html`: toda la animación. `CUTS` tiene los cortes en cuadros; `CAPS`, los textos. `render(f)` dibuja el cuadro `f`. Abrí `scene.html?f=130` en un servidor local para ver un cuadro.
- `render.js`: `FRAMES=10,20,30` renderiza solo esos cuadros; `COVER=1` usa la cara de susto de la portada.
- `mix.py`: estira la música a 124 BPM y la alinea para que un downbeat caiga en el cuadro 360 (el drop). El plano 11 usa la música de una vuelta antes, así el loop es continuo. Los efectos van en la lista `ev(...)` (cuadro, id de Mixkit, ganancia).
- Para cambiar de tema: `python3 mix.py audio/music/1147.mp3 audio/sfx audio/mix` y volver a correr `build.sh`.
