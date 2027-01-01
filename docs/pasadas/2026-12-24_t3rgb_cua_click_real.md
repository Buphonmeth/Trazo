# Reporte de pasada — 2026-12-24 — T3-RGB: clic real CUA en la app nativa

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — rama B T3-RGB; verificación de interfaz nativa, no cambio de modelo.
- **Fase del PLAN_PRODUCTO:** `3` — apoyo técnico de la rama T3-RGB.
- **Historia de usuario / objetivo:** «continúa con el clic real CUA».
- **Entrega verificable:** clic real CUA sobre Laboratorio→Propuesta forma y T3-RGB→ línea Forma E2E; evidencia de estado y capturas de la ventana nativa.
- **Prueba de aceptación (CUA-1–CUA-4):**
  - CUA-1: abrir la app nativa con CUA y llevar la ventana a la pantalla Módulos→Laboratorio mediante clic real CUA.
  - CUA-2: pulsar el botón «Propuesta forma» con clic real CUA y observar en la app el estado de la última acción.
  - CUA-3: verificar en artefactos que LAB_ESTADO cambió de `simetria` a `propuesta_forma`, `status=TERMINADO_OK`, `returncode=0`, y que la propuesta se regeneró.
  - CUA-4: abrir T3-RGB mediante clic real y comprobar la línea E2E con los contadores nuevos; guardar captura y actualizar reporte/estado. Cerrar la instancia abierta al terminar.
  Se exige4/4; un fallo de captura CUA no invalida el clic si se verifica por estado + captura de pantalla real.
- **Prueba en la app nativa:** entrada de mouse CUA window-directed con `holdMs`; la captura directa WGC falló con `WINDOW_CHANGED`, por lo que se usó captura de escritorio real para constatar la pantalla; el clic lo envió CUA.
- **Método de medición de precisión:** no aplica; es prueba funcional de interfaz.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 4/4; no se usa `useSystemInput` tras el tiempo de aprobación agotado.
- **Herramientas existentes que reutilizo:** app compilada `dist/AvatarTrainingSuite.exe` SHA `4e5e9316995744a0b783b0835ffbed77964a70e72aa0cfbde75cd8c76f41d246`, `LAB_ESTADO.json`, `PROPUESTA_DOSIS_COMPLETA.json`.
- **¿Usa relieve/hull/marcas/referencias de la elfa?** No.
- **Integración en el generador:** no se modifica el código; se valida el botón ya conectado.
- **Marcas 2D — prioridad y estado:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_BASE_ANATOMICA`

## Pedido literal del usuario

> continua con el click real cua

## Verificación

- [x] CUA-1: instancia nativa abierta con CUA; una instancia duplicada creada durante la apertura se cerró y quedó una sola ventana `1967622`. Se navegó con clic real: menú Módulos → «Centro de módulos» → pestaña Laboratorio. La ruta fue visible en las capturas de pantalla.
- [x] CUA-2: clic real CUA en el botón «Propuesta forma» (coordenada relativa `[846,521]` de la ventana, `holdMs=260`). Captura de escritorio posterior: `build/cua_click_propuesta_forma.png`; la app muestra «Última acción: propuesta_forma · estado TERMINADO OK · código 0 · 2026-12-25T01:20:58+00:00».
- [x] CUA-3: antes `LAB_ESTADO.json` tenía `last_action=simetria`, mtime `1798161111746669000`, SHA `84832fae…bc1c9f`; después `last_action=propuesta_forma`, `status=TERMINADO_OK`, `returncode=0`, `started_at_utc=2026-12-25T01:20:57+00:00`, `finished_at_utc=2026-12-25T01:20:58+00:00`, mtime `1798161658443680200`, SHA `7380efe9…697ad5`. `PROPUESTA_DOSIS_COMPLETA.json` cambió su SHA de `07306056…645e` a `94a436af…c180` con `generated_at_utc=2026-12-25T01:20:58+00:00`, estado `PROPUESTA_EXPLORATORIA_COMPLETA_NO_APLICADA`.
- [x] CUA-4: clic real en la pestaña T3-RGB (relativa `[635,231]`, `holdMs=220`); la ventana nativa muestra «Forma E2E: 64/64 objetivos con forward · 56 con peso efectivo (47 directos + 9 inferidos) · 8 con confianza cero (1 inferido) · pérdida −27.7%» y «Último aviso laboratorio_accion OK 2026-12-25T01:20:58». Captura de ventana real: `docs/media/ui/20261224_t3rgb_cua_real.png`; también se guardó el escritorio `build/cua_click_t3rgb_real.png`. Evidencia estructurada: `docs/references/motor_proporciones/t3_rgb_v2/laboratorio_R1/CUA_CLICK_REAL_PRUEBA.json`.

## Resultado y decisión

- **Porcentaje de éxito medido:** 4/4 técnicos =100%.
- El botón nativo ya fue probado con clic real y regeneró la propuesta por el script completo; no se aplicó ninguna dosis ni se modificó T3. La prueba de interfaz no valida la precisión del forward ni la forma3D.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
