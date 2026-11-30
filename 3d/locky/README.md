# Locky · rig y caminata de prueba

Hecho a partir de `BaseLocky2026.fbx`. El GLB base (`LockyBase2026.glb`) no se usó: el cuerpo y el arco del candado
tienen la escala aplicada dos veces (aparecen al doble de tamaño y flotando) y trae una esfera suelta.

## Archivos

| Archivo | Qué es |
|---|---|
| `Locky_rig.blend` | Rig completo con controles, para animar en Blender (texturas empaquetadas) |
| `Locky_rig.glb` | Para web / three.js / motores: solo huesos que deforman, caminata `Locky_Walk` (24 cuadros, en loop) y las 26 expresiones como morph targets |
| `Locky_rig.fbx` | Lo mismo para Unity / Unreal (con hueso `root`) |
| `Locky_walk.mp4` | Video de prueba de la caminata |
| `build_rig.py` | Script que arma todo desde el FBX base: `blender -b --factory-startup -P build_rig.py -- BaseLocky2026.fbx salida/` |
| `render_walk.py` | Script del video: `blender -b Locky_rig.blend -P render_walk.py -- frames/f_ 96 32 1080` |

## Cómo está rigueado

**La caja funciona como torso + cabeza.** Se pesa en una mezcla suave de abajo hacia arriba:
`Hips → Spine → Chest → Neck → Head`. Así la caja se inclina, gira y se dobla como un cuerpo.
Los ojos y la boca usan exactamente los mismos pesos que la superficie donde están, así que nunca se despegan.

- **Arco del candado:** hueso propio `Shackle` (hijo de `Head`) para darle rebote o retraso.
- **Piernas:** IK con controles `CTRL_Foot_IK_L/R` (el pie sigue la rotación del control) y polos de rodilla
  `CTRL_Knee_Pole_L/R`. La propiedad `ik_fk` cambia entre IK y FK. Tienen un poco de estiramiento (estilo dibujo animado).
- **Brazos:** FK por defecto (rotar `UpperArm`, `LowerArm`, `Hand`). Para IK, subir `ik_fk` en `CTRL_Hand_IK_L/R`;
  los codos apuntan a `CTRL_Elbow_Pole_L/R`.
- **Squash & stretch:** propiedad `squash` en `CTRL_Torso_Squash` (menos de 1 aplasta, más de 1 estira) y mantiene el volumen.
- **Cara:** el control `CTRL_Face` tiene una propiedad de 0 a 1 por cada expresión, por ejemplo `Eyes_Close`,
  `Eyes_Wink_L`, `Eyes_Joy`, `Mouth_A`, `Mouth_O` o `Mouth_Joy` (14 de ojos y 12 de boca).
- **`root`:** mueve todo el personaje.
- **Colecciones de huesos:** `Controls`, `Face`, `Deform` y `Mechanics` (oculta). Los controles del lado
  izquierdo son azules, los del derecho rojos y los del centro amarillos.

Cambios a la malla:

- Se limpiaron los huesos sobrantes de la punta (`_end_end`) y `Chest` ahora termina donde empieza el cuello.
- Los pesos de brazos y piernas son los del autor, normalizados y con un máximo de 4 huesos por vértice (compatible con motores).
- El cuerpo se rehízo como una malla uniforme (remesh): sus caras planas eran polígonos de 36 lados
  que hacían rayas al doblarse. No tiene texturas, así que no se pierde nada.

## Caminata

Ciclo de 24 cuadros (1 s a 24 fps), dos pasos, avanza 16 cm por ciclo. Los pies quedan fijos en el piso
(el talón apoya primero y el pie despega desde la punta). Además: rebote y balanceo de cadera, torso que gira al contrario,
brazos que se balancean con retraso, rebote del arco y un pequeño squash en cada pisada.
