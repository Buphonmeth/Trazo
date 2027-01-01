# Foto → forma del cuerpo y pose (en progreso)

## Lo que ya existe

- Carga de una foto y detección/edición manual de 15 puntos 2D en `photo.c`.
- `photo_analyze` mide canon, hombro/cadera, cintura/cadera, torso/pierna e inclinaciones.
- `Look` lleva esa geometría a `CharSpec` y al Avatar 2D procedural.
- Modelo MPFB femenino adulto con piel, ojos, pestañas, cejas, pelo y ropa reales.

## Primer paso técnico dado

`tools/blender_mpfb_pose.py`:

1. Crea mujer adulta MPFB con piel y cabello reales.
2. Añade el **armature estándar MPFB** (`HumanService.add_builtin_rig(base, "default")`).
   El rig tiene más de 150 huesos: pelvis, columna, cuello, cabeza, clavículas,
   hombros, brazos, antebrazos, manos, dedos, muslos, piernas, pies y dedos.
3. Añade objetivos IK vacíos para muñeca y pie izquierda/derecha.
4. Aplica restricciones IK a los brazos (`lowerarm02.L/R`) y piernas
   (`lowerleg02.L/R`) con `chain_count=4`.

La prueba demuestra que:

- el skinning del armature deforma la malla MPFB;
- mover un objetivo IK cambia la articulación correspondiente;
- se puede renderizar la modelo posada con Cycles;
- el archivo de salida es `assets/blender/pose_test.blend`.

El experimento todavía no está integrado en la app. La prueba inicial tiene las
manos demasiado abiertas y el hombro se deforma cuando el objetivo está fuera del
alcance cómodo de la cadena; falta calibrar en espacio mundo y probablemente
añadir controladores de hombro/pole targets.

## Lo que falta para cerrar la función

1. **Probar la pose con los huesos correctos** y ángulos/o targets limitados al
   rango articular; añadir pole targets para codos y rodillas.
2. **Exportar los 15 puntos de `photo.c` a JSON normalizado** y convertir sus
   coordenadas a objetivos 2D/espacio mundo.
3. **Estimar profundidad** (Y) o al menos una pose 2D en el plano de la cámara;
   en una sola foto frontal no se puede recuperar con exactitud la profundidad.
4. **Conectar la forma del cuerpo:** los 11 parámetros de `BodyProportions` ya
   identificados se asignan a targets MPFB; hoy los cuatro cuerpos son
   pre-renderizados, no morphs en vivo.
5. **Render bajo demanda:** un job local de Blender que reciba forma + pose +
   ropa y devuelva una imagen; el render tarda decenas de segundos, no es tiempo
   real.
6. **Integrar en la interfaz:** cargar foto, confirmar puntos, aplicar forma/pose,
   mostrar confianza y resultado.

## Prioridad

La siguiente tajada es hacer que la pose de prueba use objetivos con los huesos
de muñeca/ tobillo correctos y limitar el alcance de IK; después exportar puntos
de una foto y pasarlos al script como `pose_joints.json`.
