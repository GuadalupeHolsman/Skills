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

**La caja es el cuerpo y es rígida**, como un candado de verdad: nunca se dobla ni se aplasta.
El cuerpo, los ojos y la boca van enteros en el hueso `Chest`, así que la caja se mueve, gira y se inclina
como una sola pieza sobre las piernas (con `Hips`, `Spine` y `Chest`). Brazos y piernas sí se doblan.

- **Arco del candado:** hueso propio `Shackle`, quieto en la caminata. Sirve, por ejemplo, para animar que el candado se abre.
- **Piernas:** IK con controles `CTRL_Foot_IK_L/R` (el pie sigue la rotación del control) y polos de rodilla
  `CTRL_Knee_Pole_L/R`. La propiedad `ik_fk` cambia entre IK y FK. Tienen un poco de estiramiento (estilo dibujo animado).
- **Brazos:** FK por defecto (rotar `UpperArm`, `LowerArm`, `Hand`). Para IK, subir `ik_fk` en `CTRL_Hand_IK_L/R`;
  los codos apuntan a `CTRL_Elbow_Pole_L/R`.
- **Cara:** el control `CTRL_Face` tiene una propiedad de 0 a 1 por cada expresión, por ejemplo `Eyes_Close`,
  `Eyes_Wink_L`, `Eyes_Joy`, `Mouth_A`, `Mouth_O` o `Mouth_Joy` (14 de ojos y 12 de boca).
- **`root`:** mueve todo el personaje.
- **Colecciones de huesos:** `Controls`, `Face`, `Deform` y `Mechanics` (oculta). Los controles del lado
  izquierdo son azules, los del derecho rojos y los del centro amarillos.

Cambios a la malla:

- Se limpiaron los huesos sobrantes de la punta (`_end_end`) y `Chest` ahora termina donde empieza el cuello.
- Los pesos de brazos y piernas son los del autor, normalizados y con un máximo de 4 huesos por vértice (compatible con motores).
- La malla del cuerpo es la original del FBX: como no se dobla, no hace falta tocarla.

## Caminata

Ciclo de 24 cuadros (1 s a 24 fps), dos pasos, avanza 16 cm por ciclo. Sigue la mecánica de una caminata real: contacto → bajada (absorbe el peso) → paso → subida (empuja con la punta). Los pies quedan fijos en el piso
(el talón apoya primero y el pie despega desde la punta). Además: rebote y balanceo de cadera, torso que gira al contrario,
y brazos que se balancean con retraso. La caja no se deforma.
