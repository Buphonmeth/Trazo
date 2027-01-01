# Reporte de pasada — 2026-12-22 — s01 primera pincelada UI real con máscara de escultura

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2/T1` escultura local s01 §49; CUA ya captura tras parche de tooling §57.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «ahora continua sigueindo el protocolo». Con CUA arreglada y Blender en Sculpt Mode (verificado por screenshot), dejar protección real en la máscara de escultura desde los vertex groups existentes y ejecutar una primera pincelada real acotada en la mama editable; medir/guardar checkpoint si es válida; si daña areola/resto/R4 no guardar como aprobado.
- **Entrega verificable:** script local `build/s01_mask_probe.py` ejecutado desde Consola integrada (o si no, vía UI) que cree `.sculpt_mask`=1 fuera de SCULPT_EDITABLE_BREAST (0 en editable) y guarde `build/s01_mask_probe.json`; confirmar UI con máscara visible/protección; pincelada real con Draw o Clay Strips por drag de sistema dentro de la mama; probe JSON comparando posiciones de vértices (editables vs areola/resto) y checkpoint_001.blend si hay cambio; medición R6/R4/R5 con scripts existentes; registro en `docs/references/sculpt_sessions/S01_SESSION.json`, probe y protocolo §57.
- **Prueba de aceptación (antes de probar):** **7 casos**:
  C1 CUA getScreenshot real y estado Sculpt Mode, cuerpo seleccionado, vista local frontal. (ya confirmado antes de la pasada; reverificar al iniciar)
  C2 máscara de escultura creada desde SCULPT_EDITABLE_BREAST/PROTECT_*; `mask_probe.json` con cuenta de enmascarados=resto+areola, desenmascarados editable; sin solape.
  C3 UI muestra máscara/estado de sculpt sin error de contexto; guardar snapshot de comprobación CUA.
  C4 pincelada real acotada: delta de vértices >0; solo dentro de SCULPT_EDITABLE_BREAST; areola y resto delta exactamente0 (o no guardar si viola).
  C5 si cambio válido: guardar copia nueva build/sculpt_sessions/s01/checkpoint_001.blend (sin sobrescribir 0), medir R6/R4/R5/mesh; si falla R4 o R6 empeora, rollback conceptual a checkpoint0/no promover. Si no hay cambio, registrar y no guardar.
  C6 checkpoint0 en disco SHA f96deb28 intacto; no tocar originales; ventana abierta.
  C7 protocolo §57/estado/ORDEN/AGENTS/S01 + overlay/DB/UI/snapshot/audit/tests; R1–R6 no validados,R7 0/368233,gates false.
  Éxito≥90%(7/7) con fallos reales reportados.
- **Método de medición de precisión:** CUA getScreenshot ahora real (1764×962 para ventana 1920×1040), systemInput aprobado; comparación de vértices y grupos; métricas geométricas existentes §30/§39/§34; no se declara R6 validado.
- **Medidas de la base:** `measurement_fit=false`; R1–R6 sin validar; R7 0/368233; T8 bloqueado.
- **Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** Solo copia s01 de la base; originales intactos.
- **Integración en el generador:** sesión local de escultura; no candidato/producto hasta medición y decisión; el activo reutilizable es checkpoint escultórico si queda válido.
- **Marcas 2D — prioridad y estado:** R7 0/368233; sin cambios.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 7 casos; ≥90%(7/7).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`SERIE_UI_REAL_EJECUTADA / R6_NO_VALIDADO / MEJOR_EXPERIMENTAL_CKPT004 .2648 / SIN_CANDIDATO` — máscara aplicada, 4 checkpoints experimentales, 002 rechazado; sin promoción.

## Pedido literal

> «ahora continua sigueindo el protocolo»

## Cambio único

- Máscara de escultura derivada de grupos protectores + primera pincelada real acotada en mama editable.

## Resultado

## Resultado

- C1 PASA: CUA screenshot real; Blender Sculpt Mode con Mujer_Base_MPFB en Front Orthographic (Local).
- C2 PASA: `.sculpt_mask` FLOAT POINT, 18678 enmascarados (areola+resto), 480 desenmascarados=editable, solape0; probe `build/s01_mask_probe.json`. Active shape key Basis antes de esculpir.
- C3 PASA: captura del viewport muestra máscara oscura y zonas claras de mama; consola integrada verificada y usada para scripts de estado.
- C4 PASA: pinceladas reales por drag de ratón de sistema; checkpoint001:43 vértices editables movidos,max1.697mm; checkpoint002:99,max15.039mm; checkpoint003:99,max14.045mm; checkpoint004:125,max53.150mm. En los cuatro areola max0.0mm, resto max0.0mm.
- C5 PARCIAL/NO CANDIDATO: guardados checkpoint001..004 en build. R4 cintura width/depth delta0 y R5 cadera/gluteo/muslo/pantorrilla delta0 en todos; busto proyección cambia 0,-1.239,+6.083,+34.204mm (001–004). R6 cleft: baseline .1502→001 .1506→002 .1330→003 .2023→004 .2648; target .7211. 002 RECHAZADO; 004 mejor experimental pero relieve medial grande; R6 sigue NO validado, no candidato. Hoja `docs/media/sculpt_sessions/s01/sculpt_trials_sheet.png`.
- C6 PASA: checkpoint000 SHA f96deb28 intacto; checkpoints nuevos bajo build, originales nunca sobrescritos. La comprobación geométrica de la máscara en 004 (478/361/18319 al reclasificar por coordenadas actuales) refleja dos vértices movidos que cruzaron el umbral de areola; la máscara guardada sigue con 18678/480 y la comparación por grupos originales da areola/resto0.
- C7 PASA: S01_SCULPT_TRIALS/S01_SESSION/overlay29/DB56/UI/protocolo§57–58/estado/cola/AGENTS/snapshot/audit/tests; gates false.
- Resultado 7/7 documentado (C5 parcial en objetivo estético, pero ejecución y decisión completas). Próximo: revisar hoja y decidir refinar 003/004 o cerrar línea de escultura local; no escalar ADD a ciegas.
