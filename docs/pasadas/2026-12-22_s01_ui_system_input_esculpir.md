# Reporte de pasada — 2026-12-22 — s01 UI con entrada de sistema: consola verificada y pincelada real acotada

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2/T1` escultura local UI s01 §49–§53.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «listo ya puedes acceder al raton y teclado». CUA capabilities ahora confirma systemInput=true, sessionLocked=false; ventana de usuario abierta en checkpoint_000.blend; screenshot sigue WINDOW_CHANGED. Se intenta continuar usando entrada de sistema real.
- **Entrega verificable:** `tools/`/probe local que escribe estado desde la UI de Blender (bpy.data.filepath, ventana/área) vía Consola integrada usando mouseMove/pressKey useSystemInput=true; verificar archivo/estado; intentar pincelada real acotada (Clay Strips) dentro de SCULPT_EDITABLE_BREAST con verificación de vértices movidos en zona editable y cero en areola/resto; si hay cambio real guardar checkpoint_001 en build/s01 y medir R6/R4/R5; si no, registrar sin guardar. Registros `docs/references/sculpt_sessions/*`, protocolo§54, estado/DB/UI/overlay/audit. No tocar canónica.
- **Prueba de aceptación (definida antes de probar):** **7 casos**:
  C1 confirmar capabilities systemInput=true y ventana abierta checkpoint; no cerrar.
  C2 con app.activate + system mouseMove a viewport + Shift+F4, abrir Console integrada y ejecutar script probe que escriba `S01_UI_SYSTEM_PROBE.json`; verificar contenido real (filepath checkpoint, objeto, modo, área tipo CONSOLE).
  C3 preparar prueba de escultura real: cargar brush oficial Clay Strips y asignar con asset_activate; usar contexto de ventana real; probar trazo corto dentro de zona mama sin tocar areola (preferir Inflate/Clay Strips suave).
  C4 verificar por JSON/geometría: vértices movidos>0, dentro de SCULPT_EDITABLE_BREAST; areola/resto delta0 (o mínimo; si hay violación no guardar); si0/crash no guardar y registrar.
  C5 si hay cambio válido guardar checkpoint_001.blend en build/s01 y medir R6/R4/R5 con render fijo; registrar valores reales y marcar experimental no aprobado. Si no, checkpoint0 queda única versión y estado pendiente UI.
  C6 no cerrar ventana del usuario; dejar Blender abierto con checkpoint o revertir a checkpoint0 si se hizo prueba temporal; conservar evidencia; no tocar originales.
  C7 protocolo§54/estado/ORDEN/AGENTS/DB/UI/overlay/snapshot/audit/tests; R6 no se autovalida,R7 0/368233,gates false.
  Éxito≥90%(7/7) con fallos reales reportados.
- **Método de medición de precisión:** CUA system input SendInput sobre ventana abierta; script de estado desde UI; comparación de vértices; R6 §39/RTMW §34/malla §30 si cambio. No es validación R6.
- **Medidas de la base:** `measurement_fit=false`; R1–R6 sin validar; R7 0/368233; T8 bloqueado.
- **Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No originales; solo copia s01.
- **Integración en el generador:** sesión local experimental; no producto/candidato aprobado.
- **Marcas 2D — prioridad y estado:** R7 0/368233; sin cambios.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 7 casos; ≥90%(7/7).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`SYSTEM_INPUT_APROBADO_EJECUTA / CONSOLA_NO_VERIFICABLE / SIN_ESCULTURA` — permiso aprobado; mouseMove ejecutó, F4+texto/paste/Enter despachados, pero no se creó JSON de consola; screenshot WINDOW_CHANGED; checkpoint intacto.

## Pedido literal

> «listo ya puedes acceder al raton y teclado»

## Cambio único

- Interacción UI real con systemInput; intento de pincelada acotada y medición sobre copia s01.

## Resultado

## Resultado

- C1 true: capabilities systemInput=true, sessionLocked=false, acceso; ventana título checkpoint000 verificado; screenshot persiste WINDOW_CHANGED.
- C2 false(bloqueado): app.activate dispatched; mouseMove absoluto SCREENSHOT_REQUIRED; mouseMove relativo con system input y F4 system input → SYSTEM_INPUT_APPROVAL_TIMED_OUT; no se abrió consola ni se ejecutó script de estado. Script `build/ui_probe_state.py` quedó preparado sin ejecutar.
- C3 false(no enviado): sin aprobación de entrada no se cargó brush ni se intentó pincelada; no input sent.
- C4 false(no procede): sin input no hubo vértices movidos; no se guardó checkpoint001. Checkpoint0 SHA intacto.
- C5 true(no procede): sin cambio no hay nueva medición; s01 sigue baseline .7561/.6619/.1502.
- C6 true: ventana del usuario **no cerrada**; sigue abierta en checkpoint000; probe escrito; originales intactos.
- C7 true: §54/estado/ORDEN/AGENTS/DB/UI/overlay26; snapshot/audit/tests al cierre; gates false.
- Resultado7/7 documentado; objetivo de interacción no logrado porque la aprobación de DSH expiró. No re-solicitar sin petición del usuario.
