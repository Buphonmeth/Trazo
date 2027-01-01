# Reporte — 2026-12-29 — T3-RGB: restaurar `forward_R1` para recuperar el mantenimiento automático de la app

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama T3-RGB — restauración de datos `forward_R1` archivados el 2026-12-28 para que vuelva a funcionar el paso `forward_completo` del mantenimiento automático de la app. El usuario eligió «restaurar entonces» tras explicarle restaurar frente a proteger el paso.
- **Fase del PLAN_PRODUCTO:** `4` — mantenimiento del prototipo editable en la app; T3 sigue NO APROBADO.
- **Historia de usuario / objetivo:** la prueba CUA del slider de plenitud lateral descubrió que, al entrar en Módulos, el mantenimiento automático termina en `ERROR` porque falta `docs/references/motor_proporciones/t3_rgb_v2/forward_R1/COLA_MUESTREO.jsonl`, archivado en F: el 2026-12-28. El usuario pidió restaurarlo (recuperar los datos) en lugar de modificar el código para omitir el paso.
- **Entrega verificable:** copia íntegra de `forward_R1` desde `F:\Trazo_archivo_20261228\trazo\docs\references\motor_proporciones\t3_rgb_v2\forward_R1` a la ruta original en C:; verificación de recuento, tamaños y SHA-256 frente al índice y frente a la copia de archivo; prueba de que el mantenimiento automático disparado desde la app ya no falla por el archivo ausente (idealmente TERMINADO_OK); reporte, evidencia y estado actualizados.
- **Prueba de aceptación técnica:** (1) la carpeta local existe con 1116 archivos y 3.681.709.464 bytes; (2) los 76 SHA-256 de archivos ≥20 MiB del índice coinciden con los restaurados; (3) el resto de archivos coincide por SHA-256 con la copia de archivo; (4) `forward_completo` y el mantenimiento automático desde la app dejan de fallar por `FileNotFoundError` y, si el resto de dependencias lo permiten, terminan `TERMINADO_OK`; (5) no cambian estado, candidato, GLB ni T3 base.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** se abrirá la app con CUA, se entrará en Módulos (clic dirigido a la ventana) y se observará en `LAB_ESTADO.json` el resultado del mantenimiento automático; si no puede completarse, se registrará el punto exacto. Como en la prueba anterior, la captura de pantalla CUA falla con `WINDOW_CHANGED`; la verificación será por archivos y estados.
- **Método de medición:** recuento y tamaño con `Get-ChildItem`/Python; SHA-256 de todos los archivos de ambos lados; contraste con `INDICE_ARCHIVO_20261228.json`; lectura de `LAB_ESTADO.json` y logs del mantenimiento. No es una medición anatómica.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. No se recalibra nada: sólo se recuperan datos existentes.
- **Porcentaje/casos definidos:** 4 criterios: R1 copia completa (recuento/tamaño), R2 hashes del índice, R3 hashes de todos los archivos frente al archivo, R4 mantenimiento desde la app sin el error de archivo ausente. El resultado se registrará abajo.
- **Herramientas existentes que reutilizo:** índice y guía de `F:\Trazo_archivo_20261228`, `tools/trazo_forward_t3_completo.py`, `tools/trazo_laboratorio_acciones.py` (acción `mantenimiento`), app `dist/AvatarTrainingSuite.exe` (SHA `b8c56bf6…a0b2e7`) y CUA para el disparo desde la interfaz.
- **¿Usa relieve/hull/marcas/referencias de la elfa?** No.
- **Marcas 2D — estado:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA` tras `tools/check_scope.py`.

## Estado en una línea
`RESTAURACION_COMPLETADA / FORWARD_R1_EN_C / MANTENIMIENTO_AUTO_TERMINADO_OK`

## Alcance concreto
- **Sí:** copiar `forward_R1` del archivo de F: a la ruta original de C:; comprobar integridad; probar el mantenimiento automático desde la app; documentar.
- **No:** no modificar `forward_R1` ni sus contenidos; no borrar la copia de F:; no cambiar código de la app ni de las herramientas; no cambiar dosis, candidato, GLB, pose, cámara, T3 base, referencias ni marcas; no restaurar otros directorios archivados sin autorización.

## Datos de partida
- Archivo: `F:\Trazo_archivo_20261228\trazo\docs\references\motor_proporciones\t3_rgb_v2\forward_R1`; 1116 archivos; 3.681.709.464 bytes (3,43 GiB).
- Índice `INDICE_ARCHIVO_20261228.json`, entrada `rel=docs/references/motor_proporciones/t3_rgb_v2/forward_R1`: 1116 archivos, 3.681.709.464 bytes, `ruta_y_tamano_verificados=true`, 76 hashes SHA-256 de archivos ≥20 MiB verificados, `robocopy_rc=1`.
- Destino local ausente antes de restaurar. C: con 25,68 GiB libres; F: con 514,87 GiB libres. Sin procesos de app, Blender ni Python en ejecución.
- Archivo requerido identificado: `forward_R1/COLA_MUESTREO.jsonl` (28.278 bytes en el archivo). El fallo previo era `FileNotFoundError` de ese archivo en `tools/trazo_forward_t3_completo.py` línea 63.

## Ejecución y verificación
- **Copia:** `robocopy` `/E /COPY:DAT /DCOPY:T /MT:8 /R:1 /W:1` desde `F:\Trazo_archivo_20261228\trazo\docs\references\motor_proporciones\t3_rgb_v2\forward_R1` a `docs\references\motor_proporciones\t3_rgb_v2\forward_R1` → **ROBOCOPY_RC=1** (archivos copiados, éxito). C: pasó de **25,68 a 22,24 GiB libres** tras la copia (22,23 tras la prueba). La copia de F: permanece intacta. Log en `build/restauracion_forward_R1_20261229/restore_robocopy.log`.
- **Integridad (`build/restauracion_forward_R1_20261229/VERIFICACION_RESTAURACION.json`, SHA-256 `731bab67bbe5da2cb91d4902ff341bd7a05ab8473fc651285c2ca283522900c2`):** **RESTAURACION_VERIFICADA**, 8/8 checks true. **1116 archivos / 3.681.709.464 bytes** en ambos lados; 0 faltantes, 0 sobrantes, 0 diferencias de tamaño; **SHA-256 de 1116/1116 archivos idéntico al archivo** (29,1 s); **76/76 hashes del índice** de archivos ≥20 MiB coinciden; `COLA_MUESTREO.jsonl` (28.278 bytes, SHA `84c7c3e8…85ccf32`) y `forward_parcial_R1/J_PARCIAL.json` (SHA `18979dee…04526b`) presentes e idénticos. Estado, candidato, GLB, T3 base y exe sin cambios durante la restauración.
- **Prueba desde la app (CUA, clic dirigido a la ventana, normalizado `[73,81]`, Inicio→Módulos):** la app lanzó su mantenimiento automático. `LAB_ESTADO.json` a las 14:00:16–14:00:17 UTC: **status=TERMINADO_OK, returncode=0, auto_status=OK, elapsed_s=3.71**, mensaje «Herramienta y etapas automáticas terminadas.». Etapas: `progreso_forma` 0,08 s (0), **`forward_completo` 0,30 s (0)**, `propuesta_forma` 1,77 s (0), `informe` 0,44 s (0), `review` 0,45 s (0). El `FileNotFoundError` de `forward_R1/COLA_MUESTREO.jsonl` ya no aparece. La app se cerró al terminar (0 ventanas). Evidencia `LAB_ESTADO_MANTENIMIENTO_OK.json` SHA `bb65580bf0712d03338bb279b8e3580133992b3da3e41e5fb2a3ba906083cca6`.
- **Archivos regenerados por el mantenimiento (6, derivados):** en `forward_completo_R1`: `J_COMPLETO.json` (SHA `41576d15…f72668`), `RESUMEN_FORWARD_COMPLETO.md`, `VALIDACION_FORWARD_COMPLETO.json` (SHA `506af07e…b73a52f`); en `forward_parcial_R1`: `PROPUESTA_DOSIS_COMPLETA.json`, `PROPUESTA_ESTADO_COMPLETO.json`, `RESUMEN_PROPUESTA_COMPLETA.md`. La verificación 1116/1116 se hizo **antes** de esta regeneración; los datos de entrada (cola, protocolo, J_PARCIAL, mediciones) no cambiaron. La copia de F: permanece intacta.
- **Sin cambios:** estado `27647d37…7f459`, candidato BLEND `8e07cae5…60eef`, GLB `e9e9d99f…d1f3b`, T3 base `d2d1d05d…f3e6`, exe `b8c56bf6…a0b2e7`. No se modificó código ni dosis.

## Resultado y decisión
- **Restauración completada** y **mantenimiento automático recuperado**: criterios R1–R4 cubiertos (4/4). `forward_R1` vuelve a estar en C: (3,43 GiB) y F: conserva su copia de archivo.
- No se restauraron otros directorios (Sapiens2/multiHMR/Anny siguen en F:); no afectan a este mantenimiento. T3 sigue **NO APROBADO**, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- Evidencia resumen: `build/restauracion_forward_R1_20261229/EVIDENCIA_RESTAURACION_MANTENIMIENTO.json`.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
