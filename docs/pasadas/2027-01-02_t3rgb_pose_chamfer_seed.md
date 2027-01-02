# Reporte de pasada — 2027-01-02 — T3-RGB: DT2D exacta y banco de semillas de pose (`trazo_pose_chamfer_seed.h`)

> **CORRECCIÓN POSTERIOR (2027-01-02).** Este reporte presentaba la cabecera como «integrada» y la puerta como «PASA». No es correcto: `trazo_pose_chamfer_seed.h` es una cabecera aislada, no incluida ni llamada por ningún `.c` de la app; no inicializa `motor_t3_pose_fit_3d` (la función no acepta semilla) y no se validó sobre ref04. La prueba es real, pero solo un lazo cerrado sintético que valida el núcleo en aislamiento. Estado real: **NO INTEGRADO EN APP / `PROTOTIPO_EXTERNO_NO_INTEGRADO / NO_SUFICIENTE_PRODUCTO`; R7 0/368233; T3 NO APROBADO.** Los datos originales se conservan como registro de la sonda, no como evidencia de integración.

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama T3-RGB; inicialización de pose para ref04.
- **Fase del PLAN_PRODUCTO:** `4` — comprobación externa.
- **Historia de usuario / objetivo:** el usuario aportó una Transformada de Distancia Euclidiana 2D exacta y un banco de 6 semillas de pose paramétricas para elegir la semilla ganadora con Chamfer/penetración y «inicializar `motor_t3_pose_fit_3d` directamente en la cuenca correcta (por ejemplo, Sentada frontal en ref04)».
- **Entrega verificable:** cabecera `app/src/main/c/trazo_pose_chamfer_seed.h` con `trazo_dt2d_compute`, `trazo_pose_seed_init`, `trazo_get_canonical_seeds` y `trazo_eval_pose_seeds`; sonda C aislada en `build/` (no versionada) con GCC directo; logs. **No hay integración en la app.**
- **Criterios técnicos de humo definidos por el agente (no son la aceptación de producto):** (1) compila con GCC; (2) DT2D correcta en un caso conocido (cuadrado 5×5 en 16×16: centro-fg=0, centro-borde=2, esquina-fg=√72); (3) no usa campos inexistentes de `MotorT3Pose` (`yaw`, `pitch`, `scale`, `pose3_params`) sino el rig real de `MotorT3`; (4) acepta máscaras 0/1 de la app y 0/255 de PNG; (5) cada máscara sintética 256×256 generada con una semilla devuelve esa misma semilla como ganadora; (6) no modifica app, modelo, atlas ni R7. **6/6 en sonda aislada; la puerta de producto NO se cumple.**
- **Prueba en la app nativa:** **NO REALIZADA.** No se modificó la app y ningún `.c` de la app incluye la cabecera.
- **Método:** GCC directo, sin Python. Sonda `build/test_pose_seed.c` que carga `assets/models/motor/t3_modelo_motor_v1.bin`, genera con el rig real una máscara 256×256 para cada una de las 6 semillas y llama a `trazo_eval_pose_seeds` con el banco completo.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 históricos retirados; R7 **0/368233**.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No.
- **Integración en el generador:** **no integrado.** `trazo_pose_seed_init` construye un `MotorT3Pose` real y `trazo_eval_pose_seeds` devuelve la semilla ganadora, escala y traslación estimadas; el resultado sería entrada para un refinamiento futuro, no pose aprobada. Hoy ningún `.c` de la app incluye la cabecera y `pose_fit_3d` no acepta semilla.
- **Marcas 2D — prioridad y estado:** no se horneó ref04; R7 0/368233.
- **Resultado de la puerta:** **NO PASA como PRODUCTO:** sin prueba en la app nativa; `PROTOTIPO_EXTERNO_NO_INTEGRADO / NO_SUFICIENTE_PRODUCTO`. 6/6 solo en sonda aislada; no es aprobación de pose ni de R7. No se ejecutó `tools/check_scope.py` por la prohibición de Python externo.

## Estado en una línea

`NO INTEGRADO EN APP / NO SUFICIENTE PRODUCTO` — DT2D exacta y ranking de 6 semillas probados solo en sonda aislada con el rig real T3; `motor_t3_pose_fit_3d` sigue sin aceptar semilla, la app no usa la cabecera y falta la validación de la pose de ref04.

## Pedido literal del usuario

> Aquí tienes el código en C puro (`trazo_pose_chamfer_seed.h`) para calcular la Transformada de Distancia 2D (Felzenszwalb & Huttenlocher exacta en O(W·H)) de la máscara observada y evaluar un banco de poses semilla paramétricas sobre MotorT3 / MotorT3Pose. … Devuelve la semilla ganadora y el ranking completo para inicializar `motor_t3_pose_fit_3d` directamente en la cuenca correcta (por ejemplo, Sentada frontal en ref04).

## Cambio único

- **`app/src/main/c/trazo_pose_chamfer_seed.h`** (nuevo, no incluido por `motor_t3.c` ni por la app):
  - **DT2D exacta:** `trazo_dt1d_sq` y `trazo_dt2d_compute` (Felzenszwalb–Huttenlocher en dos pasadas, con control de fallos de memoria y `sqrtf` final). El umbral de foreground es `obs_mask[idx] != 0` en lugar de `>127`: la máscara de `MotorReticula` usa 0/1 y el render de silueta de T3 también; así se aceptan tanto 0/1 como 0/255.
  - **Semillas:** mismos nombres y valores del código aportado — `pie_frontal_neutra`, `sentada_frontal`, `sentada_abierta`, `tres_cuartos_izq`, `tres_cuartos_der`, `perfil_izquierdo` — en `TrazoPoseSeedDef`.
  - **`trazo_pose_seed_init`:** llama a `motor_t3_pose_init`; rota los huesos reales de cadera (`c_target` 11/12) con flexión `Rx(-hip_flex)` y abducción `Ry(±hip_abd)`, y las rodillas (`c_target` 13/14) con `Rx(-knee_flex)`, usando `m->c_bone`, `m->bone_rest_head`, `m->desc_mask` y `p->bone_mats` con la misma composición que `pose_rotate_bone_R` de `motor_t3.c` (skinning real, no simulación cinemática). Fija cámara ortográfica 3D (`cam_3d=1`, `cam_right/up/forward`, `cam_scale=1`, `cam_tx/ty=0`) con yaw/pitch de la semilla.
  - **Campos inexistentes corregidos:** `MotorT3Pose` no tiene `yaw`, `pitch`, `scale` ni `pose3_params`; se usan cámara 3D y matrices de hueso reales. `arm_abd_rad` se conserva en la estructura pero no se aplica (el código aportado tampoco lo aplicaba).
  - **`trazo_eval_pose_seeds`:** calcula bbox observado y DT2D; por semilla evalúa la pose real con `motor_t3_eval_kept_pose`, renderiza la silueta con `motor_t3_render_silhouette`, fija escala uniforme y traslación por bbox/centro y puntúa:
    - `outside_penalty_px` = media de `dt_fg` en los píxeles de la silueta T3 (penaliza invadir fondo),
    - `chamfer_edge_px` = media de `dt_edge` en el borde de la silueta T3,
    - `aspect_err` = `|aspecto_obs − aspect_T3| * 20`,
    - `score = outside*2.5 + chamfer*0.5 + aspect_err`.
  - **Ranking:** devuelve la mejor semilla, nombre, score, métricas, escala y traslación estimadas.
  - **Depuración:** se eliminaron los bloques `#ifdef TRAZO_SEED_DEBUG` antes de publicar; el header compila sin warnings con `-Wall -Wextra`.
- **No se toca:** `motor_t3.c/.h` (no se añadió API de semilla), `screens_photo.c`, app, `trazo_r7_bake_uv.h`, `trazo_r7_sym_uv.h`, atlas TZUV, modelo, bin, manifiesto, registro, candidato ni capa R7.

## Verificación

- **Compilación (GCC directo, RC0):** `build/test_pose_seed.c` + `motor_t3.c`, `-std=c11 -O2 -Wall -Wextra -Wno-unused-parameter -I app/src/main/c -lm`. Sin errores ni warnings del header; los únicos warnings de la compilación están en la sonda de prueba (`-Wmisleading-indentation` en `build/test_pose_seed.c`). Log `build/pose_seed_test/build.log`.
- **DT2D (RC0):** cuadrado 5×5 en máscara 16×16 (píxeles 6..10):

```text
SEED_DT ok=1 center_fg=0.0000 center_edge=2.0000 corner_fg=8.4853 edge_corner=8.4853
```

  El centro (8,8) está a 0 px de foreground y a 2 px del borde de la silueta; la esquina (0,0) está a √72 ≈ 8,4853 px del foreground y del borde más cercanos (6,6). Valores exactos, sin error de radio.

- **Ranking de semillas (RC0, 6/6):** máscaras sintéticas 256×256 generadas con el rig real; en las seis, la semilla ganadora coincide con la que generó la máscara:

```text
SEED_MASK pie_frontal_neutra fg=7676   → best=pie_frontal_neutra score=0.3743 chamfer=0.4941 outside=0.0210 scale=123.76225 tx=127.500 ty=234.414
SEED_MASK sentada_frontal      fg=10073  → best=sentada_frontal      score=0.3814 chamfer=0.5142 outside=0.0286 scale=159.21754 tx=127.500 ty=295.137
SEED_MASK sentada_abierta      fg=9696   → best=sentada_abierta      score=0.4253 chamfer=0.5351 outside=0.0212 scale=152.78113 tx=127.500 ty=284.974
SEED_MASK tres_cuartos_izq     fg=7584   → best=tres_cuartos_izq     score=0.3943 chamfer=0.5437 outside=0.0329 scale=125.05466 tx=129.730 ty=235.531
SEED_MASK tres_cuartos_der     fg=7580   → best=tres_cuartos_der     score=0.3862 chamfer=0.5258 outside=0.0332 scale=125.05467 tx=125.270 ty=235.531
SEED_MASK perfil_izquierdo     fg=5181   → best=perfil_izquierdo     score=0.3987 chamfer=0.5482 outside=0.0210 scale=123.49698 tx=133.646 ty=234.139
```

  Las seis devoluciones cumplen `ok=1`. Tiempo total del ejecutable (generar las 6 máscaras + 6 evaluations × 6 semillas = 36 evaluaciones a 256×256): **≈ 0,62 s** en este equipo. Log `build/pose_seed_test/run.log`.

- **Naturaleza de la prueba:** es una prueba **sintética en lazo cerrado**: cada máscara se genera con una semilla de este mismo banco y se comprueba que el evaluador la recupera. Verifica que la DT, el rig, el render y el scorer son consistentes entre sí; **no mide acierto sobre fotos reales ni sobre ref04**. Los scores ~0,37–0,43 son heurísticos y no deben leerse como calidad de pose.
- **Activos:** sin cambios en bin `9BA9C4E4…`, manifiesto `77883319…`, registro `44802A0A…`, candidato `B299A498…`; app `5D211EF5…`.

**Cumplimiento:** 6/6 de los casos técnicos definidos para la sonda aislada. **No es cumplimiento de la puerta de producto ni de R7**; no se declara pose de ref04 ni R7; R7 sigue 0/368233.

## Límites y bloqueo

- **No conectado a `motor_t3_pose_fit_3d`:** la versión actual de `pose_fit_3d` empieza con `motor_t3_pose_fit` por los 15 landmarks y reinicia la pose; no acepta una semilla ni preserva `p->bone_mats` de `trazo_pose_seed_init`. Conectar la semilla ganadora al refinamiento continuo exige una API/optimizador nuevo que parta de la silueta y las DT2D, o refactorizar `motor_t3.c`; no se hizo en esta pasada.
- **La cabecera no está incluida en la app** ni en ningún otro módulo; es un componente C con sonda.
- **No hay pose/cámara T3 de ref04**: el usuario menciona «Sentada frontal en ref04», pero la prueba usa máscaras sintéticas 256×256 y el banco, no `04_sentada_frontal_brazos_abajo.jpg` ni una máscara completa de persona de ref04. La capa R7 (920×521) es un recorte, no una silueta completa.
- Las semillas son **heurísticas**; que el ranking acierte en lazo cerrado no garantiza que la cuenca sea la correcta en una foto real. `arm_abd_rad` está reservado y no rota brazos; no hay landmarks ni confianza por punto; no hay validación de pose 3D verdadera.
- El bloqueo del horneado real de R7 sigue siendo la pose/cámara T3 alineada con ref04, la máscara completa de persona y la auditoría posterior del bake.

## Evidencia

- Cabecera: `app/src/main/c/trazo_pose_chamfer_seed.h` SHA-256 `34893B4E0203FAFEFEB34280563BA1A0B49F815764DED5084A5784BB2D0822B3`.
- Sonda: `build/test_pose_seed.c`; ejecutable `build/pose_seed_test/test_pose_seed.exe` SHA-256 `38BC3E5B7156C67B4D2C6CBF32E406B1EBC5318969CD764270D8C8652542E06A`; logs `build/pose_seed_test/build.log`, `build/pose_seed_test/run.log`.
- Modelo usado: `assets/models/motor/t3_modelo_motor_v1.bin` (T3 no aprobado).
- DT aislada: `build/test_dt.c` (no versionado).

## Registro de alcance

- Evidencia de núcleo (no integrada en app): módulo C de DT2D exacta, inicialización de pose por semilla con rig real y ranking por silueta/Chamfer.
- Activo candidato, no integrado: `trazo_pose_seed_init` (semilla → `MotorT3Pose` real), `trazo_get_canonical_seeds`, `trazo_eval_pose_seeds`.
- Integración real: **NO**; ningún `.c` de la app incluye la cabecera y `motor_t3_pose_fit_3d` no acepta semilla.
- ¿Se abandonó alguna parte necesaria del flujo? No; falta conectar la semilla al refinamiento continuo (`pose_fit_3d` o optimizador de silueta) y validar sobre ref04/máscara real antes de hornear R7.
