# Reporte de pasada — 2027-01-02 — T3-RGB: semilla conectada al solver 3D (`motor_t3_pose_fit_3d_from_seed`)

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama T3-RGB; refinamiento de pose 3D desde semilla.
- **Fase del PLAN_PRODUCTO:** `4` — comprobación externa.
- **Historia de usuario / objetivo:** conectar el banco de semillas al solver real para que `motor_t3_pose_fit_3d` no borre la semilla: añadir `motor_t3_pose_fit_3d_from_seed`, reconstruir `p->bone_mats` desde `p->pose_rot`, llenar `p->pose_rot` con los `c_target` reales y conservar `motor_t3_pose_fit`/`motor_t3_pose_fit_3d` sin cambiar su comportamiento.
- **Entrega verificable:** declaración en `motor_t3.h`; `pose_prepare_from_seed`, `pose3_fit_impl` y wrappers en `motor_t3.c`; `trazo_pose_seed_init` llenando `pose_rot`; sondas GCC en `build/` (no versionadas).
- **Prueba de aceptación (definida antes de probar):** (1) compila con GCC sin warnings en los archivos tocados; (2) la semilla llena `pose_rot[4..7]` con los `c_target` reales y conserva los signos que dan una pose sentada real en el rig; (3) `from_seed` no reinicia `pose_rot`, refina desde la semilla y acumula ángulos; (4) la semilla de pie se acepta con `pose_ok=1` y RMS≈0; (5) se aplican los gates actuales sin cambios; (6) `motor_t3_pose_fit_3d` sin semilla sigue reiniciando y la sonda previa de 6 semillas no cambia. **Resultado: 1–4 y 6 se cumplen; 5 se cumple como hallazgo (la sentada queda rechazada por profundidad 1.43 rad > 0.75). La semilla sentada NO es aceptada por el motor.**
- **Prueba en la app nativa:** **NO REALIZADA.** `screens_photo.c:966-968` sigue llamando a `motor_t3_pose_fit_3d`; no se modificó ni se instaló la app (`5D211EF5…`).
- **Método:** GCC directo, sin Python. Sondas `build/probe_seed_axes.c` (rig real) y `build/test_pose_seed_fit.c` (API nueva); modelo `assets/models/motor/t3_modelo_motor_v1.bin` (T3 no aprobado).
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 históricos retirados; R7 0/368233; ninguna base aprobada.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No.
- **Integración en el generador:** el motor C ya tiene `motor_t3_pose_fit_3d_from_seed`; la app todavía no lo llama. No es pose de ref04 ni validación de R7.
- **Marcas 2D — prioridad y estado:** no se horneó ref04; R7 0/368233.
- **Resultado de la puerta:** **NO PASA como PRODUCTO** (sin prueba en la app nativa; `PROTOTIPO_EXTERNO_NO_INTEGRADO / NO_SUFICIENTE_PRODUCTO` en lo que respecta a la app). En el núcleo C la semilla ya se conserva y se refina; la sentada queda rechazada por el gate vigente. No se ejecutó `tools/check_scope.py` por la prohibición de Python externo.

## Estado en una línea

`NÚCLEO CONECTADO / NO SUFICIENTE PRODUCTO` — `from_seed` parte de `pose_rot`, conserva y refina la semilla; pie `pose_ok=1`; sentada `pose_ok=0` por `depth_ambiguity=1.43 rad > 0.75`; app sin llamar; `arm_abd_rad` reservado; R7 0/368233.

## Pedido literal del usuario (resumen)

> Añadir `motor_t3_pose_fit_3d_from_seed` sin tocar campos de `MotorT3Pose`; preparar `p->bone_mats` y cámara 2D desde `p->pose_rot`; extraer `pose3_fit_impl(..., use_seed)`; llenar `pose_rot` con los `c_target` reales (5/6 brazos, 11/12 rodillas, 13/14 tobillos) y aplicar `arm_abd_rad`.

## Cambio único

- **`app/src/main/c/motor_t3.h`**: declaración de `motor_t3_pose_fit_3d_from_seed` justo después de `motor_t3_pose_fit_3d` (línea 150), con comentario de contrato.
- **`app/src/main/c/motor_t3.c`**:
  - `pose_prepare_from_seed` (línea 804): reconstruye `p->bone_mats` desde reposo aplicando `p->pose_rot[c]` con `pose_rotvec3` + `pose_rotate_bone_R`; actualiza articulaciones; ajusta similitud 2D con el torso `{2,3,4,9,10}`; calcula `rms_px`, `max_px`, `reproj_px` y calidad 2D inicial.
  - `pose3_fit_impl` (línea 855): si `use_seed`, usa `pose_prepare_from_seed`; si no, llama a `motor_t3_pose_fit` como antes. El cuerpo LM es el existente.
  - **Acumulación:** al confirmar, con `use_seed` suma `x[6+3c+k]` sobre el `p->pose_rot[c][k]` de la semilla; sin semilla lo sobrescribe como antes. `depth_ambiguity` usa `pose_rot` acumulado para los huesos (y `x` para la cámara) en la ruta sembrada.
  - **Conservación:** si el LM no mejora la semilla, en la ruta sembrada se usa `x=0` y se evalúa la semilla con cámara 3D y los gates 3D (`pose_evaluate_quality(..., 1)`). En la ruta normal se conserva la semilla 2D anterior, sin cambio de comportamiento.
  - `motor_t3_pose_fit_3d` y `motor_t3_pose_fit_3d_from_seed` (1015-1020) delegan en `pose3_fit_impl` con 0/1.
- **`app/src/main/c/trazo_pose_chamfer_seed.h`**:
  - `trazo_seed_mat_to_rotvec` (174) convierte la rotación total de muslo (producto `Ry(±hip_abd)·Rx(-hip_flex)`) a axis-angle para `p->pose_rot[c]`.
  - `trazo_pose_seed_init` recorre las restricciones reales por `c_target`: t=11/12 muslo, t=13/14 tibia; guarda la rotación total en `pose_rot[c]` y la aplica a `bone_mats`.
  - **Signos conservados** (ver medición abajo): `Rx(-hip_flex)`/`Rx(-knee_flex)`, no los signos positivos del mensaje del usuario.
  - **`arm_abd_rad` NO se aplica**: el reposo de T3 ya tiene brazos abajo y girarlo en Y los sube (medición abajo). Queda reservado.
- **No se toca:** app, `screens_photo.c`, atlas, modelo/bin, manifiesto, registro, candidato, R7, ni los archivos de `trazo_r7_bake_uv.h`/`trazo_r7_sym_uv.h`. `motor_t3_pose_fit` y la lógica no sembrada de `motor_t3_pose_fit_3d` quedan como estaban.

## Hallazgos medidos en el rig real

- **Restricciones del bin** (sonda `probe_seed_axes.c`):

```text
c=0 target=5  bone=76   c=1 target=7  bone=78
c=2 target=6  bone=50   c=3 target=8  bone=52
c=4 target=11 bone=22   c=5 target=13 bone=24
c=6 target=12 bone=2    c=7 target=14 bone=4
c=8 target=0  bone=100  c=9 target=1  bone=104
```

  Confirma t=5/6 codos, t=11/12 rodillas, t=13/14 tobillos. También hay restricciones de muñeca (7/8), cabeza (0) y mandíbula (1) que la semilla no toca.

- **Signo de piernas.** Aplicando `hip_flex=1.42`, `knee_flex=-1.42` desde reposo:

```text
variante actual (-hip_flex, -knee_flex): rodillas y=-0.418 z=0.785; tobillos y=-0.410 z=0.454  (sentada, rodillas delante)
variante usuario (+hip_flex, +knee_flex): rodillas y=+0.389 z=0.769; tobillos y=+0.397 z=0.437  (rodillas detrás)
```

  Por eso se conservan los signos actuales; los del parche descrito producirían una pose arrodillada hacia atrás.

- **Brazos.** El reposo ya tiene muñecas en `z=0.919` (caderas `z=0.838`). Aplicando `arm_abd=1.25` con rotación en Y a los huesos de codo (targets 5/6), en los cuatro signos probados:

```text
reposo:                          muñecas z=0.919
sl=-1,sr=+1:                    muñecas z=1.160
sl=+1,sr=-1:                    muñecas z=1.234
sl=-1,sr=-1:                    muñecas z=1.160 / 1.234
sl=+1,sr=+1:                    muñecas z=1.234 / 1.160
```

  Todos suben los brazos. `arm_abd_rad` no se aplica; para ref04 (brazos abajo) el reposo ya es la referencia correcta. Si el usuario quiere otra semántica (p. ej. ángulo desde T-pose), es una decisión aparte.

## Verificación

- **Compilación (GCC directo, RC0):** con `-std=c11 -O2 -Wall -Wextra -Wno-unused-parameter -I app/src/main/c`. Sin errores ni warnings en `motor_t3.c`, `motor_t3.h` ni `trazo_pose_chamfer_seed.h`; logs `build/pose_seed_test/build_fit.log` y `build/pose_seed_test/build_after_fit.log`.
- **Sonda `test_pose_seed_fit.c` (RC0):**

```text
BEFORE pose_rot[4..7]: c4=(-1.4182,0.0991,0.0852) c5=(1.4200,0.0000,0.0000) c6=(-1.4182,-0.0991,-0.0852) c7=(1.4200,0.0000,0.0000)
FROM_SEED seed=sentada_frontal ok=1 rms=0.0148 max=0.0368 cam3d=1 quality=0.4500 pose_ok=0 depth=1.4307 reason=ambigüedad de profundidad alta (1.43 rad)
NORMAL_FIT seed=sentada_frontal ok=1 rms=1.0703 cam3d=1 quality=0.4488 pose_ok=0 depth=1.5345 reason=ambigüedad de profundidad alta (1.53 rad)
FROM_SEED seed=pie_frontal_neutra ok=1 rms=0.0000 max=0.0001 cam3d=1 quality=1.0000 pose_ok=1 depth=0.0000 reason=
NORMAL_FIT seed=pie_frontal_neutra ok=1 rms=0.0000 cam3d=0 quality=1.0000 pose_ok=1 depth=0.0000 reason=
```

  - **La semilla ya no se pierde:** `sentada_frontal` entra con `c4=(-1.4182,0.0991,0.0852)` y sale con `c4=(-1.4282,0.0985,0.0850)` (incremento del LM acumulado); `c5/c7` pasan de 1.4200 a 1.4203. No se reinicia a cero.
  - **La semilla de pie se acepta** (`pose_ok=1`, calidad 1.0, depth 0).
  - **La semilla sentada se rechaza** por el gate vigente: `pose_ok=0`, `reject_reason="ambigüedad de profundidad alta (1.43 rad)"`. Es el mismo gate de siempre (`MOTOR_T3_MAX_DEPTH_TILT=0.75`), no se cambió.
  - **`motor_t3_pose_fit_3d` sin semilla** sigue reiniciando: con la misma semilla sentada produce `pose_rot` distinto (`c4≈(-1.09,-0.79,-1.08)`, `c5≈(-0.60,-0.34,0.06)`) y con la de pie deja `cam3d=0` al no mejorar. Comportamiento previo conservado.
- **Sonda previa de semillas (RC0):** `test_pose_seed.c` sigue dando **6/6** máscaras que recuperan su semilla, con los mismos scores (0.3743–0.4253). Log `build/pose_seed_test/run_after_fit.log`.
- **Activos:** bin `9BA9C4E4…`, manifiesto `77883319…`, registro `44802A0A…`, candidato `B299A498…` sin cambios; app `5D211EF5…`.

## Límites y bloqueo

- **Gate de profundidad:** la semilla sentada tiene `depth_ambiguity=1.4307 rad` y el gate vigente es `0.75 rad`. Con los mismos gates, `from_seed` no sirve todavía para ref04: `pose_ok=0`. Cambiar el gate o definir una excepción para semillas conocidas es una decisión de contrato que no se tomó aquí.
- **App:** `screens_photo.c` sigue llamando a `motor_t3_pose_fit_3d`; no se compiló ni instaló la app. `from_seed` no está en uso en la app.
- **`arm_abd_rad`:** reservado; no se aplica (medición de brazos arriba). La semilla de pie lleva `hip_abd=0.05` en c4/c6 y por eso `c4=(0,0.05,0)`; no es abducción de brazos.
- **Cámara de semillas no frontales:** `pose_prepare_from_seed` vuelve a ajustar una similitud 2D con el torso y no conserva `cam_right/up/forward` yaw/pitch de la semilla. La sentada frontal (yaw=0, pitch=0.05) se probó; para `tres_cuartos_*`/`perfil_*` la componente de vista de la semilla no se conserva en esta ruta.
- **No es validación de ref04:** no hay pose/cámara T3 de ref04 ni máscara completa; no se horneó R7. **R7 0/368233; `measurement_fit=false`; T3 NO APROBADO.**

## Evidencia

- `app/src/main/c/motor_t3.c` SHA-256 `79191E18101C833AF3232FD1BB89FA5CB2FA48FAC017A4595C34DA379A66448D`.
- `app/src/main/c/motor_t3.h` SHA-256 `8C73DCDB55A02A5FF3DDE33C81DAB3F2B3A9708651EF3B0F3009F854A9F0028B`.
- `app/src/main/c/trazo_pose_chamfer_seed.h` SHA-256 `4E25504F9892E98F51A2CED92BE34331FBA4F5FF8B00E2549BEBBAF0F59F43B9`.
- Sonda nueva: `build/test_pose_seed_fit.c` → `build/pose_seed_test/test_pose_seed_fit.exe` SHA-256 `971E1C5A3A63D05F6021F597A87AA40E19C2B50E1FBA0ADA7D0A5CB4C9447AAB`; log `build/pose_seed_test/run_fit.log`.
- Sonda de ejes: `build/probe_seed_axes.c`; log `build/probe_seed_axes_run.log`.
- Respaldo previo de los tres archivos: `build/backup_pose_seed_fit_20270102/`.

## Registro de alcance

- Evidencia de núcleo (no app): `from_seed` conecta el refinamiento 3D al motor real y conserva la semilla; pie aceptado; sentada rechazada por gate de profundidad.
- Activo candidato, no integrado en app: `motor_t3_pose_fit_3d_from_seed`, `pose_prepare_from_seed`, `trazo_seed_mat_to_rotvec`, `trazo_pose_seed_init` con `pose_rot`.
- ¿Se abandonó alguna parte necesaria del flujo? No se abandonó; quedan pendientes la decisión del gate para poses sentadas, la creación de la app/llamada en `screens_photo.c`, la semántica de `arm_abd_rad`, y ref04 sigue sin pose/cámara/máscara.
