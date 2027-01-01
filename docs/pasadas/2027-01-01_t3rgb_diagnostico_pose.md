# Reporte de pasada — 2027-01-01 — Diagnóstico por articulación de pose T3

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T10` — diagnóstico de solo lectura expresamente acordado; no es nueva validación de pose ni de la base, no cambia umbrales, pesos ni solver.
- **Fase del PLAN_PRODUCTO:** `2` — capacidad editable/integrada en desarrollo.
- **Historia de usuario / objetivo anatómico:** «La foto Jenni026_02 falla con errores de posición; quiero saber qué articulaciones fallan y la escala del torso para decidir si faltan puntos o si el problema es de correspondencia/pose, sin bajar umbrales.»
- **Entrega verificable:** al ajustar pose desde Foto (3D o 2D), se escribe un JSON de solo lectura en `docs/references/motor_proporciones/t3_rgb_v2/pose_diag_R1/POSE_DIAGNOSTICO.json` con ruta, estado, RMS, máximo, profundidad, motivo, umbrales vigentes, escala del torso y los 15 joints con observado, proyectado, error y confianza. No modifica g_motor, g_reticula, estado, candidato, assets ni umbrales.
- **Prueba de aceptación:** `--tests` y `--selftest`; ejecutar el ajuste 3D aceptado y el 2D rechazado en el harness y comprobar que el JSON existe en ambos, contiene 15 joints, la escala del torso y el estado correcto; verificar que `motor_t3.c/.h` y umbrales no cambiaron. Clic nativo pendiente si no se usa CUA.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** se probará en harness headless equivalente de la UI C; no se usará CUA. La app que el usuario tiene abierta no se cerrará ni se sustituirá a la fuerza; el binario nuevo se instalará por renombrado y quedará para el próximo arranque.
- **Método de medición de precisión (obligatorio si `BASE_ANATOMICA`):** no aplica.
- **Medidas de la base (obligatoria si `PRODUCTO`):** R1–R6 no validados, R7 0/368233, `measurement_fit=false`, T3 NO APROBADO. Este diagnóstico no valida anatomía.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6 casos, umbral 6/6:
  1. `--tests` en `TODO OK`.
  2. `--selftest` RC0 con autotests vigentes.
  3. El ajuste 3D aceptado escribe JSON con `cam_3d=1`, `ok=1`, 15 joints y torso_px > 0.
  4. El ajuste 2D rechazado escribe JSON con `cam_3d=0`, `ok=0`, motivo RMS 2D, 15 joints y torso_px > 0.
  5. No se tocan umbrales/pesos/solver: hashes de `motor_t3.c` y `motor_t3.h` iguales; `MOTOR_T3_MAX_RMS_*` siguen 28/18.
  6. Clic real en la ventana nativa.
- **Herramientas existentes que reutilizo:** `photo_analyze`, `motor_pose_app`, `motor_t3_pose_fit`, `motor_t3_pose_fit_3d`, harness headless de Foto y build/selftest existentes.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No.
- **Integración en el generador (obligatoria si `BASE_ANATOMICA`):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si `BASE_ANATOMICA`):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO — DIAGNÓSTICO DE POSE INTEGRADO; CLIC NATIVO PENDIENTE`

## Pedido literal del usuario

> «acabo de medir con otra foto y ya está intentando detectar la foto aunque tiene errores de posicion creo que a la reticula le faltan puntos para detectar cambios de posicion. vamos muy bien»

Y, antes:

> «Si en una foto de prueba falla la ruta principal 3D, registrar el residuo individual por cada uno de los 15 joints y la escala del torso… antes de evaluar cualquier normalización.»

## Punto de partida

- Árbol: `a20d485` + cambios de trabajo; `motor_t3.c`/`motor_t3.h` intactos. `g_pose.ok` ya se usa en la etiqueta tras la corrección anterior.
- Foto aportada: `C:\Users\Jesus\Downloads\jenni026\jenni026_02.jpg` (JPG 3089×5397). La app la reduce a 435×760. No se copia al repositorio.
- No hay `.txt` de los 15 puntos manuales de la captura. La app en ejecución tiene la foto y los puntos en memoria; `app_free` los guardaría en `%APPDATA%\Trazo\referencia.txt`, pero no se cerró la ventana. No se usó CUA ni memoria del proceso.
- Sonda local con los puntos automáticos de la app (copia BMP reducida temporal): `AUTO_JOINTS_OK=1`, `FIT3_OK=1 cam3d=0 rms=58.101280 max=113.075928 ok=0 reason=RMS 2D alto (58.1 px)`. Es decir, con esos puntos el refinamiento 3D no mejora al 2D y la ruta principal cae al rechazo 2D. La captura del usuario con puntos ajustados a mano muestra 33,10 px y 3D con profundidad 1,05 rad; son entradas distintas.
- Conclusión provisional: en esta pose los puntos automáticos son simétricos y no representan el cuerpo sentado; el problema de puntos existe. Además, la pose manual aún no pasa profundidad ni RMS. No se cambian umbrales.

## Cambio único

- Se añade a `screens_photo.c` una escritura JSON de diagnóstico, sin UI nueva, después de `motor_pose_app` y antes de cualquier decisión de continuar. Incluye 15 joints (nombre, observado, proyectado, error, confianza), torso_px, RMS, máximo, profundidad, motivo, ruta 2D/3D, umbrales y estado. Solo lectura respecto del motor.
- No se tocan umbrales, pesos, solver, g_motor, g_reticula, estado, candidato ni assets. No se normaliza nada ni se relaja ningún gate.
- Copia de seguridad: `build/backup_diagnostico_pose_20270101/` con `screens_photo.c`, app instalada y respaldo. No se incluye la foto privada.

## Verificación

- **C1 PASA — tests.** Build normal RC0 y `TODO OK` en [build.log](../references/motor_proporciones/t3_rgb_v2/pose_diag_R1/build.log).
- **C2 PASA — selftest.** RC0; `MOTOR_T3_PASS`, `MOTOR_REGISTRO_RETICULA_PASS` y `selftest OK: 54 fotogramas, 1520x1000, 1520.0 dp`. `motor_t3.c` conserva SHA `02887db1…` y `motor_t3.h` `67448393…`.
- **C3 PASA — 3D aceptada.** Con la foto de prueba, la ruta principal escribe `route="3d"`, `cam_3d=1`, `ok=1`, RMS **13,1867 px**, máximo **34,6394 px**, profundidad 0,6556 rad, torso observado **313,5219 px** (0,4125 de la altura; imagen 507×760) y **15 joints**. El RMS y el máximo calculados desde los 15 `err_px` coinciden con los del JSON; cada `err_px` coincide con la distancia observado-proyectado. La captura muestra «T3 alineado (3D): error medio 13,19 px». [POSE_DIAGNOSTICO_3D_ACEPTADO.json](../references/motor_proporciones/t3_rgb_v2/pose_diag_R1/POSE_DIAGNOSTICO_3D_ACEPTADO.json) y [pose_3d_aceptada.png](../references/motor_proporciones/t3_rgb_v2/pose_diag_R1/pose_3d_aceptada.png).
- **C4 PASA — 2D rechazada.** Tras abrir Opciones avanzadas y pulsar «Alinear T3 en 2D (sin profundidad)», el diagnóstico escribe `route="2d"`, `cam_3d=0`, `ok=0`, RMS **52,3154 px**, máximo **120,9114 px**, motivo `RMS 2D alto (52.3 px): posible giro fuera de plano o punto mal puesto`, torso observado **313,5219 px** y **15 joints**, también con RMS/máximo y errores por joint consistentes. La captura muestra «T3 NO alineado (2D): error medio 52,32 px». [POSE_DIAGNOSTICO_2D_RECHAZADO.json](../references/motor_proporciones/t3_rgb_v2/pose_diag_R1/POSE_DIAGNOSTICO_2D_RECHAZADO.json) y [pose_2d_rechazada.png](../references/motor_proporciones/t3_rgb_v2/pose_diag_R1/pose_2d_rechazada.png).
- **C5 PASA — sin cambios de puerta.** `motor_t3.c/.h` no tienen diff; los umbrales siguen en **28 px (2D), 18 px (3D), 24 px (torso mínimo) y 0,75 rad (profundidad)**. No se tocaron pesos, solver, `g_pose_ok`, `g_motor`, `g_reticula`, estado ni assets. El diagnóstico solo lee `g_pose`/`g_motor` y escribe su JSON; no decide la aceptación.
- **C6 PENDIENTE — clic real nativo.** No se usó CUA. La ventana abierta (PID 17148, iniciada antes de esta pasada) sigue con la versión anterior en memoria; la nueva app se instaló por renombrado y se cargará al cerrarla y abrirla. Resultado de la pasada: **5/6**; no se declara suficiente el criterio de producto.
- **Comprobación adicional.** El caso de la captura del usuario con puntos manuales (33,10 px y 1,05 rad) no se reprodujo porque sus 15 puntos no están en un archivo y no se cerró ni se leyó la memoria de la app. Con los puntos automáticos de `jenni026_02.jpg` la sonda previa dio 58,1013 px, máximo 113,0759 px y `cam_3d=0`; por eso el diagnóstico de esa ruta 3D que cae a 2D ya queda registrado como `route="2d"` con su motivo. No se cambian umbrales para forzar ese caso.
- **App instalada:** [AvatarTrainingSuite.exe](../../dist/AvatarTrainingSuite.exe), SHA-256 `2042e86efb27db4cc34d8dc5d8e733d9b5f2e9785fd81834674bbc3c74bbedb2`, 1.048.652 B. Anterior `5ee2bd00…` en `dist/AvatarTrainingSuite.exe.viejo56-20270101`.

## Resultado y decisión

- **Resultado:** diagnóstico por articulación integrado en `motor_pose_app` para las dos rutas y probado en harness con pose 3D aceptada y 2D rechazada; ambos JSON contienen 15 joints, torso y umbrales vigentes. Evidencia consolidada: [RESUMEN_DIAGNOSTICO_POSE.json](../references/motor_proporciones/t3_rgb_v2/pose_diag_R1/RESUMEN_DIAGNOSTICO_POSE.json).
- **Decisión:** se mantiene la puerta de pose sin cambios. La pasada es **5/6** (C6 pendiente) y no se declara suficiente PRODUCTO hasta verificar el clic real o que el usuario confirme el uso tras reabrir. El diagnóstico es el dato que faltaba para decidir si el fallo es de puntos, de correspondencia o de escala del torso; **no** autoriza todavía normalizar el umbral ni aplicar el parche de pesos con el orden antiguo de joints.
- **Siguiente acción:** cerrar y reabrir la app para cargar el ejecutable nuevo, medir la foto con los 15 puntos manuales y leer `docs/references/motor_proporciones/t3_rgb_v2/pose_diag_R1/POSE_DIAGNOSTICO.json`; con esos residuos identificar las articulaciones dominantes antes de cambiar nada del solver.

## Registro de alcance

- Capa PRODUCTO: diagnóstico de pose y transparencia; no cambia la aceptación ni la validación anatómica. `measurement_fit=false`, R1–R6 no validados, R7 0/368233, T3 NO APROBADO.
- Activo reutilizable o capacidad de usuario: evidencia por articulación para diagnosticar fallos de pose y decidir la siguiente corrección con datos.
- ¿Se abandonó alguna parte necesaria del flujo? No.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
