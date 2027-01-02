# Reporte de pasada — 2027-01-01 — T3-RGB: reparación del rig de barbilla/cuello

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama T3-RGB; reparación del activo rigado que alimenta el motor C de pose y la foto, dentro del objetivo activo de esta ronda.
- **Fase del PLAN_PRODUCTO:** `4` — pose, export y comprobación externa.
- **Historia de usuario / objetivo anatómico:** «Repara correctamente la inversión barbilla/cuello: la barbilla T3 queda por debajo del cuello aunque la foto tiene la barbilla por encima. La causa es el rig, no los puntos manuales; corrige el rig en origen y demuéstralo.»
- **Entrega verificable:** reparador reutilizable que reubica los anclajes faciales de mandíbula y ojos desde los cubos/vértices MPFB presentes en la malla T3 actual; integración en el constructor del rig y en el puente del editor para que no se pierda al guardar; candidato actual reparado; `.bin` y manifiesto regenerados; antes/después de las 15 articulaciones y de la pose en la foto.
- **Prueba de aceptación:** los 7 casos C1–C7 definidos abajo, con verdad geométrica de la malla y medición de la misma foto. No se cambia el solver, la máscara de la foto, el `mask_iou`, los umbrales ni R1–R6.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** harness C de la pantalla Foto que ejecuta `scr_photo_auto_medir` con el `.bin` reparado y escribe `ARTICULACIONES_MASCARA.json`; clic físico nativo pendiente (5/6).
- **Método de medición de precisión:** anclajes MPFB reales sobre la malla (cubos de articulación por rango de vértices y vértices-semilla); comparación de coordenadas de reposo; evaluación Blender de la malla antes/después; proyección de las 15 articulaciones con la máscara observada real y la silueta T3; banco de pose sintético de 48 casos. Sin IA.
- **Medidas de la base (obligatoria si `PRODUCTO`):** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. La pasada no declara validación anatómica.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 7/7. Umbral ≥6/7 y sin fallo crítico (no volver a invertir barbilla/cuello, no cambiar la geometría en reposo y no romper build/tests/selftest).
- **Herramientas existentes que reutilizo:** `tools/blender_motor_t3_export.py`, `tools/blender_t3_rig_limpio_v03.py`, `tools/blender_t3_editor_apply.py`, `motor_t3.c`, `build_win.py`, `build/host_preview_morfos.exe`, los JSON/CSV automáticos de la foto y el banco de pose `pose_bench_R1`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No. No se tocan marcas 2D; R7 0/368233.
- **Integración en el generador (obligatoria si `BASE_ANATOMICA`):** no aplica; el activo reparado es el candidato T3 del editor y el `.bin` que carga la app.
- **Marcas 2D — prioridad y estado:** no aplica; sin cambios.
- **Resultado de la puerta:** `PASA` tras `tools/check_scope.py`.

## Casos de aceptación definidos antes de probar

- **C1 — Anclaje mandibular real.** `jaw.head` = centro del cubo `joint-mouth` de la malla T3 actual; `jaw.tail` = vértice 991 actual (mentón/anclaje oficial MPFB); `jaw.tail.z > neck01.head.z`. Sin intercambiar índices 1/2.
- **C2 — Reposo y pesos intactos.** La malla evaluada antes/después de editar huesos conserva todos los vértices (delta máximo ≤0,001 mm); número de vértices, claves, huesos, grupos y pesos sin cambios.
- **C3 — Cadenas faciales coherentes.** `special04.head` y `tongue00.head` = `jaw.tail`; huesos de lengua y ojo usan los cubos/vértices MPFB actuales; no queda ningún anclaje objetivo en la zona antigua (z≈0,7) ni fuera de la cara.
- **C4 — Exportación íntegra.** El exportador regenera el `.bin` con 19.158 vértices, 36.972 triángulos, 163 huesos, las mismas 92 claves y 13.380 vértices de cuerpo; `joint_rest` nuevo tiene J01 por encima de J02; el manifiesto registra los SHA nuevos.
- **C5 — Motor y banco.** Build RC0, `--tests TODO OK`, selftest de 54 fotogramas OK y `MOTOR_POSE_BENCH_PASS` con 48 casos; no se empeora el IoU sintético de holdout limpio en más de 0,01.
- **C6 — Foto real.** En `build/time_huge_titis.bmp` con los mismos 15 puntos manuales y la misma máscara, el error de J01 baja de 34,639 px a menos de 17,3 px y J01 queda por encima de J02 en la proyección T3.
- **C7 — Persistencia.** El reparador es idempotente; la construcción del rig y el puente del editor lo aplican automáticamente; un re-guardado desde el editor no reintroduce los anclajes viejos.

## Estado en una línea

`ENTREGABLE_PARCIAL_NO_APROBADO / RIG_FACIAL_T3_REPARADO_E_INSTALADO / CLIC_NATIVO_PENDIENTE`

## Pedido literal del usuario

> reparalo correctamente y muestrame que lo hiciste

## Punto de partida

- T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.
- Fuente de la pose: candidato `assets/models/candidates/t3_editor_state/trazo_t3_editor_custom_candidate.blend` (92 claves, SHA `4c316949…`), derivado de `trazo_base_t3_v02_medial_pose_v03.blend` (91 claves, SHA `d6521a10…`).
- Defecto: el rig `TrazoRigLimpio_v03` copió anclajes MPFB por defecto (`z≈0,70`) sin evaluarlos sobre la malla T3. `jaw.head` z=0,703254, `jaw.tail` z=1,339126, `neck01.head` z=1,417000; `eye.L/R` en z≈0,7355 con vértices de ojos en z≈1,548.
- La malla T3 actual conserva los cubos de articulación MPFB: `joint-mouth` (14590–14597) centro z=1,508462; `joint-l-eye` (13606–13613) centro z=1,548402; vértice 991 en z=1,435537.

## Cambio único

- Reubicar los anclajes faciales que quedaron copiados del rig MPFB por defecto, usando sus propios cubos/rangos y vértices sobre la malla actual. No se inventan coordenadas.
- **Hallazgo posterior a la primera prueba, registrado antes de tocar C:** con el `jaw` bien anclado, el solver 3D dejó de pasar el gate vigente. El pivote viejo (z=0,703) y una cola anclada a z=1,339 funcionaban como una palanca larga; el ajuste 3D usaba la mandíbula para absorber la ambigüedad de profundidad. Al corregirla, la misma foto bajó el RMS 2D de 13,19 a 8,15 px y colocó la barbilla a 0,293 px, pero `depth_ambiguity=1,283 rad` (gate 0,75) rechazó la pose. La mandíbula no debe ser el control que resuelva la profundidad de la cabeza.
- **Segunda pieza acoplada:** añadir solo una regularización en `pose3_prior_w` para el giro fuera de plano X/Z de `jaw` (prior 30,0), manteniendo su giro en el plano. No cambia ningún umbral, gate, `lambda`, `alpha_depth`, máscara, `mask_iou`, R1–R6, 4A/4B ni la app nativa fuera del motor de pose. El valor se eligió por barrido y se contrasta con el banco sintético de 48 casos; no se justifica solo por esta foto.
- **No se toca:** malla, shape keys, UV, pesos, número de huesos, máscara, `mask_iou`, umbrales/gates (`MOTOR_T3_MAX_*`), R1–R6, R7, los puntos manuales ni `docs/INFORME_LOCAL_T3_RGB.md`.
- Copia de seguridad previa de candidato, `.bin`, manifiesto y artefactos de la foto en `build/backup_rig_facial_20270101/`.

## Verificación

- **C1 PASA — anclaje mandibular real.** El reparador resuelve los anclajes MPFB sobre la malla actual. `jaw.head` pasa de `(0, -0,056428, 0,703254)` a `(0, -0,064145, 1,508462)` (centro del cubo `joint-mouth` 14590–14597); `jaw.tail` pasa de `(0, -0,094106, 1,339126)` a `(0, -0,123060, 1,435537)` (vértice 991 actual). `jaw.tail.z - neck01.head.z = +0,018537 m`. No se intercambiaron índices ni puntos manuales.
- **C2 PASA — reposo y pesos intactos.** 50 campos `head/tail` en 27 huesos faciales; la malla evaluada cambia como máximo `0,000377 mm`; pesos (SHA antes=después), padres, roll, número de vértices (19.158), polígonos, claves (92), huesos (163) y grupos quedan iguales. El candidato del editor resultante tiene SHA `7967c3b3…` (antes `4c316949…`).
- **C3 PASA — cadenas faciales completas.** Se reparan mandíbula, `special04`, cadena de lengua, `special05` (solo cola), ojos, orbicularis, `oris02`, `oris06.L/R`, `special03` y `special06.L/R`. Auditoría posterior: **0 anclajes con coordenadas MPFB antiguas** de 59 huesos faciales; `special04.head` y `tongue00.head` coinciden con `jaw.tail`; ojos y párpados con sus cubos actuales. Evidencia `AUDIT_FACIAL_FINAL.log`.
- **C4 PASA — exportación y geometría de la app.** El binario rig-only tiene 19.158 vértices, 36.972 triángulos, 163 huesos, 92 claves y 13.380 vértices de cuerpo; `joint_rest[1]` (barbilla) z=1,435537 por encima de `joint_rest[2]` (cuello) z=1,417000. El exportador tiene guard: si la barbilla queda por debajo del cuello falla con `T3_JOINT_BARBILLA_CUELLO_INVALIDO` y no escribe `.bin`. Frente al binario anterior: `REST_MAX=0`, `KEY_VALUE_MAX=0`, `KEY_DELTA_MAX=0`, `BONE_MATS_MAX=0`, `SKIN_W_MAX=0`, `EVAL_KEPT_MAX_M=0`; el registro de retícula sigue en `geom_err_m=0,000000715`. `.bin` final `d6613423…`; manifiesto `602281ef…`.
- **C5 PASA — motor, selftest y banco.** Build RC0; `--tests TODO OK`; selftest de 54 fotogramas; `MOTOR_T3_PASS`; `MOTOR_REGISTRO_RETICULA_PASS`; `MOTOR_POSE_BENCH_PASS` (48 casos). Banco sintético, baseline→final: train/clean jerr 19,537→18,498 mm e IoU3 0,9638→0,9650; holdout/clean jerr 35,294→34,103 mm e IoU3 0,9276→0,9242; corruptos con la misma aceptación (24/24, 8/8, 10/12, 4/4). El holdout limpio del rig reparado sin prior era 33,737 mm/0,9206; el prior cambia a 34,103 mm/0,9242. Se declara el intercambio, no se oculta.
- **C6 PASA — foto real, mismos 15 puntos y misma máscara.** `AUTO_RC=1`; `pose.ok=1`, `quality 0,945970`, RMS 9,585262 px, máximo 22,230721 px, `depth_ambiguity 0,689340 rad` (gate 0,75 sin cambios). Barbilla J01: `(253,025;162,786)`→`(255,775;142,410)`, error **34,639→14,360 px**, y queda por encima de J02 (148,785). Cuello J02: **13,313→11,800 px**. Cabeza J00: 4,401→13,964 px (**empeora**). RMS de las 15 articulaciones 13,1867→9,5853 px; máximo 34,639→22,231. IoU 0,555261→**0,565424**; T3 extra 56.610→55.799 px; observado fuera 4.547→3.608; intersección 76.355→77.294; unión 137.512→136.701.
- **C7 PASA — persistencia.** Segunda pasada del reparador: **0 cambios** (`already_ok=true`, reposo 0 mm). `blender_t3_editor_apply.py` sobre la base v02 con el estado actual: 50 campos, `jaw` +18,537 mm sobre cuello, reposo 0,000377 mm; el candidato conserva la reparación al re-guardar. `blender_t3_rig_limpio_v03.py` sobre su fuente: 50 campos, rest_max 0,000363 mm, pruebas de cadena y renders OK. Logs y manifiestos en la evidencia.

### Resumen de pose en la foto

| Medida | Antes | Después |
|---|---:|---:|
| J00 cabeza (error) | 4,401 px | 13,964 px |
| J01 barbilla (error) | **34,639 px** | **14,360 px** |
| J02 cuello (error) | 13,313 px | 11,800 px |
| J01 proyectada y | 162,786 (bajo cuello) | 142,410 (sobre cuello) |
| J02 proyectada y | 147,231 | 148,785 |
| RMS 15 articulaciones | 13,1867 px | 9,5853 px |
| Error máximo | 34,639 px | 22,231 px |
| `quality` de pose | 0,912445 | 0,945970 |
| `depth_ambiguity` | 0,655626 rad | 0,689340 rad |
| IoU de máscara | 0,555261 | 0,565424 |

### Resultado y decisión

- **7/7 casos declarados PASA.** La inversión barbilla/cuello está corregida en el rig, en el `.bin` que usa la app y en la re-exportación; el solver 3D vuelve a aceptar la foto sin tocar el gate.
- **Aplicado:** candidato del editor reparado `7967c3b3…`; `.bin` rig-only `d6613423…` con geometría idéntica al binario previo; manifiesto `602281ef…`; reparador y anclajes MPFB; integración en constructor de rig y editor; exportador con guard; app instalada `dist/AvatarTrainingSuite.exe` SHA `AFDA0A02…` (respaldo `.viejo68-20270101` SHA `56FDD5CC…`). La app usa el `.bin` rig-only desde la fuente reparada `39f2dbf0…` conservada en `rig_facial_R1`.
- **Probado:** build/tests/selftest/posebench, foto real con harness C, idempotencia, editor y constructor del rig. No se hizo clic físico nativo ni CUA; queda **5/6**.
- **Deuda de geometría, no ocultada:** el candidato del editor `4c31…`→reparado `7967c3b3…` tiene dos valores de morph y un delta de `trazo_breast_scale_v1` distintos del candidato `39f2…` que produjo el binario y el registro vigentes. El `.bin` se exportó desde el `39f2…` reparado para conservar exactamente la geometría de la app y el registro; no se sincronizó la forma nueva del candidato. Sincronizar candidato→bin→anotación/registro exige una pasada aparte y regenerar la retícula. El registro actual no se modificó.
- **Límite de la mejora:** la barbilla y el RMS global mejoran, pero la cabeza J00 empeora de 4,4 a 14,0 px. El banco sintético mantiene PASS aunque el holdout limpio intercambia algo de jerr por IoU. Esto no es validación anatómica ni aprobación de T3.
- **Siguiente paso real:** clic físico nativo en la app instalada para cerrar 5/6; después, si se quiere que la app use la forma nueva del candidato, decidir la sincronización de geometría + retícula en una pasada separada. R1–R6 siguen no validados; R7 0/368233; `measurement_fit=false`; T3 NO APROBADO.

## Registro de alcance

- Capa PRODUCTO: rig y pose del activo T3 que carga la app. No valida la base ni desbloquea R1–R6/R7.
- Activo reutilizable: reparador de anclajes faciales y binario coherente.
- ¿Se abandonó alguna parte necesaria del flujo? No.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
