# Reporte de pasada — referencia 04 → MPFB 10x

**Estado: BLOQUEADO EN GEOMETRÍA / PARCIAL. No se proyectó ni horneó textura nueva.**

## Fuente maestra
- `docs/references/elfa_poses/04_sentada_frontal_brazos_abajo.jpg` (920×1371).
- Pose: sentada frontal, brazos junto al torso, muslos hacia delante/afuera.

## Geometría lograda
- Rig MPFB `default` con pesos cargados (163 huesos) sobre `Mujer_Base_MPFB`.
- Brazos: `upperarm02.L/R` girados ±30° sobre eje global Y → brazos junto al torso.
- Muslos/pantorrillas: `upperleg02.L/R` rotados para sentarse (Y ∓22°, X −68°);
  `lowerleg02.L/R` X +72° para flexionar las rodillas.
- Cámara reencuadrada a 920×1371, `ortho_scale` 0.82155; la nariz se alineó a la
  referencia y los hombros se escalaron con el ancho RTMW (177.8→424 px).
- Archivos: `assets/blender/mpfb_posed_ref04.blend`,
  `docs/media/3d/mpfb_pose_ref04_front.png`,
  `docs/media/3d/mpfb_pose_ref04_sidebyside.png`,
  `docs/media/3d/mpfb_pose_ref04_overlay.png`.
- Script: `tools/blender_pose_match_ref04.py`.

## Comprobación de coincidencia (render vs referencia, misma escala)

Al ponerlas lado a lado sigue habiendo diferencias geométricas claras:

- la malla tiene los hombros y la cabeza más anchos/grandes que la referencia;
- el busto de MPFB es más pequeño y queda más bajo que el de la referencia;
- la cintura/cadera y la forma de los muslos no coinciden exactamente;
- el rostro y pelo de la referencia no existen en esta malla;
- las manos/brazos quedan algo más separados del torso que en la referencia.

Esto incumple el paso obligatorio 2 del `PROTOCOLO_COPIA_REFERENCIAS.md` (primero
la geometría debe coincidir en pose, silueta y proporciones; si no coincide, no
hornear recortes ni píxeles selectivos). Por tanto **no se hizo proyección de
textura ni bake** en esta pasada.

## Qué falta para poder continuar

1. Ajustar la forma MPFB para que coincida con la silueta de la referencia
   (busto más grande y alto, hombros/rostro menores, torso/cadera según overlay),
   o reconstruir la superficie desde la referencia.
2. Verificar de nuevo la superposición; no seguir hasta que coincida en las zonas
   a texturizar.
3. Solo entonces hacer la proyección de todos los píxeles de la referencia maestra
   con una única transformación, hornear en UV y validar frontal/girada.


## Intento de deformación TPS (v1, descartado para textura)

Se aplicó una deformación thin-plate-spline en XZ sobre la malla ya posada, con 5
anclas (nariz, hombros y caderas). Se guardó como
`assets/blender/mpfb_refined_ref04.blend` y render
`docs/media/3d/mpfb_refine_ref04_v1.png`, con comparación
`docs/media/3d/mpfb_refine_ref04_v1_sidebyside.png` y overlay
`docs/media/3d/mpfb_refine_ref04_v1_overlay.png`.

Resultado: acercó algunos anchos de hombros/cadera, pero distorsionó el rostro
(ojos/cejas) por extrapolación TPS y no corrigió el busto (sigue más pequeño y
bajo). La superposición sigue fallando; **no se usó para textura ni se considera
malla válida**. Hay que corregir la forma antes del rig (o reconstruir) con
controles propios de cabeza, busto, abdomen y pelvis, no un TPS único de 5 puntos.
