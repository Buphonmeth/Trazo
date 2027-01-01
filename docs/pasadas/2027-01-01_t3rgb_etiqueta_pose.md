# Reporte de pasada — 2027-01-01 — Etiqueta de pose rechazada en Foto

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T10` — corrección de UI expresamente acordada por el usuario tras revisar la pose 3D; no es una validación de pose ni de la base y no sustituye T2 v2/T3/T4.
- **Fase del PLAN_PRODUCTO:** `2` — capacidad editable/integrada en desarrollo.
- **Historia de usuario / objetivo anatómico:** «No quiero que la pantalla diga "T3 alineado" cuando la pose fue rechazada; quiero ver el estado real antes de evaluar cualquier cambio de umbrales.»
- **Entrega verificable:** el texto del lienzo y el color de la pose dependen de `g_pose.ok`, no solo de `g_pose_on`; la etiqueta de un rechazo dice «T3 NO alineado» y el botón de visualización deja de llamarlo «alineado». No se tocan umbrales, pesos, modelos ni estado.
- **Prueba de aceptación:** compilar y pasar tests/selftest; con la foto de prueba, la ruta 3D aceptada muestra «T3 alineado (3D)» y la ruta 2D rechazada muestra «T3 NO alineado (2D)» con un color de rechazo; la etiqueta antigua «alineado» no aparece en el caso rechazado. Clic nativo pendiente si no se usa CUA.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** se probará con harness headless equivalente en la UI C; no se ha pedido CUA en esta pasada, así que el clic físico se declarará pendiente. La app en ejecución no se cerrará ni se sustituirá a la fuerza.
- **Método de medición de precisión (obligatorio si `BASE_ANATOMICA`):** no aplica.
- **Medidas de la base (obligatoria si `PRODUCTO`):** R1–R6 no validados, R7 0/368233, `measurement_fit=false`, T3 NO APROBADO. Este cambio no valida pose ni anatomía.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6 casos, umbral 6/6:
  1. `--tests` en `TODO OK`.
  2. `--selftest` RC0 y autotests de motor vigentes.
  3. Ruta 3D aceptada: lienzo «T3 alineado (3D)».
  4. Ruta 2D rechazada: lienzo «T3 NO alineado (2D)», nunca «T3 alineado».
  5. Pose rechazada con color de rechazo; sin cambios en umbrales/pesos/constantes de pose.
  6. Clic real en la ventana nativa.
- **Herramientas existentes que reutilizo:** pantalla Foto, `g_pose.ok`, harness headless de Foto, build/selftest existentes.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No.
- **Integración en el generador (obligatoria si `BASE_ANATOMICA`):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si `BASE_ANATOMICA`):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO — CORRECCIÓN DE ETIQUETA; NO APROBADO`

## Pedido literal del usuario

> «Asegurar que el texto del lienzo ("T3 alineado") consulte explícitamente el estado real ... para que nunca muestre "T3 alineado" cuando motor_t3_pose_fit o motor_t3_pose_fit_3d rechacen la pose.»

## Punto de partida

- Fase, capa y archivos afectados: `screens_photo.c` (solo UI de pose).
- Estado del árbol: `70cb436`; `motor_t3.c` no se modifica. El informe local `docs/INFORME_LOCAL_T3_RGB.md` tiene una marca de tiempo regenerada por una herramienta y no se incluye en esta pasada.
- Diagnóstico comprobado: la ruta principal es 3D; la 2D alternativa da RMS 52,3 px en la foto de prueba y es rechazada, mientras la 3D da 13,19 px y se acepta. No hay ningún `60.0 px` en los logs actuales revisados. `g_pose_rc.ok` no es el estado adecuado para la etiqueta: `g_pose_rc` es la copia escalada para la retícula y queda invalidada/obsoleta tras la ruta 2D. La pose dibujada es `g_pose`; su veredicto es `g_pose.ok` y se cachea en `g_pose_ok`.

## Cambio único

- Se cambia el texto/color del overlay y el nombre del botón de visualización para que consulten `g_pose.ok`. Si la pose no es aceptada, el lienzo dirá «T3 NO alineado» con color de rechazo.
- No se tocan `MOTOR_T3_MAX_RMS_2D_PX`, `MOTOR_T3_MAX_RMS_3D_PX`, pesos, solver, modelo, g_motor, g_reticula, candidato ni estado. No se implementa todavía diagnóstico por articulación ni normalización; el usuario pidió esos pasos solo si falla la ruta principal 3D y aún no hay un caso reproducible con su imagen. No se aplica el parche de pesos con orden de joints equivocado.
- Copia de seguridad: `build/backup_etiqueta_pose_20270101/` con `screens_photo.c`, app instalada y su respaldo.

## Verificación

- **C1 PASA — tests.** Build normal RC0, `TODO OK` en [build.log](../references/motor_proporciones/t3_rgb_v2/etiqueta_pose_R1/build.log) y `build/etiqueta_pose_build.log`.
- **C2 PASA — selftest.** `selftest OK: 54 fotogramas, 1520x1000, 1520.0 dp`; `MOTOR_T3_PASS` y `MOTOR_REGISTRO_RETICULA_PASS` incluidos. `motor_t3.c` y `motor_t3.h` conservan sus hashes `02887db1…` y `67448393…`.
- **C3 PASA — 3D aceptada.** Con la foto de prueba, la ruta principal muestra en el lienzo «T3 alineado (3D): error medio 13,19 px · máximo 34,64 px». Captura [pose_3d_aceptada.png](../references/motor_proporciones/t3_rgb_v2/etiqueta_pose_R1/pose_3d_aceptada.png).
- **C4 PASA — 2D rechazada.** Tras pulsar «Alinear T3 en 2D (sin profundidad)», el lienzo muestra «T3 NO alineado (2D): error medio 52,32 px · máximo 120,91 px» y el toast `Pose C rechazada: RMS 2D alto (52.3 px)`. No aparece «T3 alineado» en la captura del rechazo. [pose_2d_rechazada.png](../references/motor_proporciones/t3_rgb_v2/etiqueta_pose_R1/pose_2d_rechazada.png).
- **C5 PASA — color y no alteración de umbrales.** La malla rechazada se pinta en rojo de rechazo (`C_BAD`); se retiró «alineado» del texto del botón de visualización («Mostrar/Ocultar T3»). `MOTOR_T3_MAX_RMS_2D_PX` sigue en 28, `MOTOR_T3_MAX_RMS_3D_PX` en 18 y `MOTOR_T3_MIN_TORSO_PX` en 24; no se tocaron pesos, solver ni `g_pose_ok`.
- **C6 PENDIENTE — clic real.** La etiqueta se probó con clics simulados en el harness headless; no se usó CUA ni se pulsó la ventana instalada. La app estaba abierta durante la compilación; se instaló el nuevo binario por renombrado, sin cerrarla.
- **Caso 60,0 px.** No se encontró `RMS 2D alto (60.0` en los logs actuales revisados. El caso reproducible aquí es 52,32 px en la ruta 2D y 13,19 px en la 3D. No se añadió diagnóstico por articulación porque no hay todavía un caso de fallo de la ruta principal 3D que registrar; no se relajó ningún umbral.
- **App instalada.** [AvatarTrainingSuite.exe](../dist/AvatarTrainingSuite.exe) SHA `5ee2bd0033935c33ff674604b9dfd34078375b9f534960366ddb436e5a47b44d` (1.046.034 B); anterior `936dd86d…` en `AvatarTrainingSuite.exe.viejo55-20270101`. Candidato `39f2dbf0…`, estado `35d29a8a…`, `.bin` `75a0b29e…` intactos.
- Resumen local: [RESUMEN_ETIQUETA_POSE.json](../references/motor_proporciones/t3_rgb_v2/etiqueta_pose_R1/RESUMEN_ETIQUETA_POSE.json).

## Resultado y decisión

- **Aplicado:** la etiqueta del lienzo y el color del overlay usan `g_pose.ok`; una pose rechazada ya no se presenta como alineada y el botón dejó de usar «alineado». No se tocaron umbrales, pesos, solver ni estado.
- **Porcentaje de éxito medido:** **5/6 = 83,3 %**; C6 (clic nativo) queda pendiente, sin fallo crítico en lo compilado. El umbral era 6/6, así que no se declara completo el criterio de producto.
- **Decisión:** corrección de UI integrada y verificada en harness; no se cambia la puerta de pose. La siguiente acción es conseguir la foto, los 15 puntos y el log del caso exacto de 60,0 px; si se confirma fallo de la ruta 3D, instrumentar por articulación y solo después estudiar normalización. No usar el array de pesos propuesto con el orden de joints incorrecto.
- `docs/ESTADO_ACTUAL.md` actualizado: sí.

## Registro de alcance

- Capa PRODUCTO: corrección local de veracidad visual; no cambia la interpretación de pose ni la validación anatómica. `measurement_fit=false`, R1–R6 no validados, R7 0/368233, T3 NO APROBADO.
- Activo reutilizable o capacidad de usuario: la pantalla ya no afirma que una pose rechazada está alineada.
- ¿Se abandonó alguna parte necesaria del flujo? No.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
