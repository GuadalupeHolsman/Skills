# Versión 3D

`reel2.html` usa three.js 0.170 (`npm i three@0.170.0` en esta carpeta). Se sirve con `python3 -m http.server` desde la carpeta de arriba y se renderiza con `node ../tools/render3.js http://127.0.0.1:8765/3d/reel2.html salida.mp4`. El audio es `../audio/reel2.wav`.

HDRI y textura de madera: Poly Haven (CC0), en `hdr/`.
Para re-renderizar un tramo: `FROM=300 TO=360 node ../tools/render3.js ...` (cuadros a 30 fps).
