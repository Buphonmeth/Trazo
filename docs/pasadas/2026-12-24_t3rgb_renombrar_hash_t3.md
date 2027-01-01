# Reporte de pasada — 2026-12-24 — T3-RGB: aclarar «T3 OK» como hash de integridad

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — rama B T3-RGB; claridad de la evidencia mostrada en la app nativa.
- **Fase del PLAN_PRODUCTO:** `3` — apoyo técnico de la rama T3-RGB.
- **Historia de usuario / objetivo:** «cámbialo», tras detectar que «T3 OK» podía leerse como aprobación del activo.
- **Entrega verificable:** el campo de estado pasa de `t3rgb_report_t3_ok` a `t3rgb_report_t3_hash_ok`; T3-RGB muestra «hash T3 OK/REVISAR» en lugar de «T3 OK/REVISAR».
- **Prueba de aceptación (HASHUI-1–HASHUI-4):**
  - HASHUI-1: mantener el significado de integridad (hash del informe coincide con T3) y no tocar `measurement_fit=false` ni el veredicto NO APROBADO.
  - HASHUI-2: no dejar consumidores del campo anterior; `trazo_ui_status.py` publica `t3rgb_report_t3_hash_ok`; C sólo lee el nuevo campo.
  - HASHUI-3: regenerar estado, recompilar app y selftest.
  - HASHUI-4: revisar preview T3-RGB y documentar/actualizar estado. T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.
  Se exige4/4; no hay cambio de modelo ni de aprobación.
- **Prueba en la app nativa:** preview T3-RGB y selftest; no se cambia la interacción.
- **Método de medición de precisión:** revisión de etiquetas y campo publicado; no aplica validación anatómica.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 4/4; fallo crítico: seguir mostrando «T3 OK» ambiguo.
- **Herramientas existentes que reutilizo:** `trazo_ui_status.py`, `screens_modules.c`, `build_win.py`.
- **¿Usa relieve/hull/marcas/referencias de la elfa?** No.
- **Integración en el generador:** etiqueta y contrato de estado más precisos; sin cambio de datos ni de malla.
- **Marcas 2D — prioridad y estado:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_BASE_ANATOMICA`

## Pedido literal del usuario

> cámbialo

## Verificación

- [x] HASHUI-1: no se tocó el informe ni la aprobación. `measurement_fit=False` permanece; T3 sigue NO APROBADO, R1–R6 no validados, R7 0/368233. El indicador sigue significando únicamente coincidencia del hash del informe con T3.
- [x] HASHUI-2: `trazo_ui_status.py` sustituyó `t3rgb_report_t3_ok` por `t3rgb_report_t3_hash_ok=1`. Estado regenerado con434 campos: antiguo campo ausente; nuevo campo presente. `screens_modules.c` ya lee el campo nuevo y muestra «Informe local: 44 etapas · hashes OK · consistencia OK · **hash T3 OK**». No quedan consumidores de código del campo antiguo.
- [x] HASHUI-3: app recompilada, `dist/AvatarTrainingSuite.exe` SHA `aa23273d1f3e80794795d3e7295a3c291b09d86ae39c7d31ee31675ea3b231a9`; backup `build/AvatarTrainingSuite_pre_hash_etiqueta_20261224.exe`; selftest **OK, 54 fotogramas**.
- [x] HASHUI-4: preview final revisado: `docs/media/ui/20261224_t3rgb_hash_t3.png` SHA `0f0fd4bbb…3780`; la línea muestra «hash T3 OK» y la tarjeta sigue diciendo «no producto aprobado». Estado actualizado.

## Resultado y decisión

- **Porcentaje de éxito medido:**4/4 técnicos =100%.
- **Lectura:** «T3 OK» era una comprobación de integridad y ahora se muestra como «hash T3 OK»; no cambia la aprobación ni la calidad del activo.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
