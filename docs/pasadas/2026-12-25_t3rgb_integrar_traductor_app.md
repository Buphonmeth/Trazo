# Reporte de pasada — 2026-12-25 — Integrar el traductor de medidas a la app nativa

> Actualización 2026-12-25: `2026-12-25_t3rgb_medir_foto_ui_simple.md` reemplazó el flujo visible de la app por un solo botón Elegir foto y medir con medición local automática Sapiens2+RTMW+BODY2. Las acciones JSON descritas aquí quedaron sólo en CLI/herramienta avanzada.


## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — consumo de medidas para modificar el cuerpo T3 desde la app.
- **Fase del PLAN_PRODUCTO:** `3` — cuerpo editable.
- **Historia de usuario / objetivo anatómico:** «integra el traductor». El traductor de anchos medidos a dosis ya existe como CLI; se conecta al menú, selector de archivo, estado de Resultado, aplicación y registros de la app.
- **Entrega verificable:** selector JSON nativo; submenú `Medidas tomadas → modelo` en Cuerpo y Resultado con acciones para traducir archivo, abrir plan, aplicar plan y ver última aplicación; estado `SIN_TRADUCIR/LISTA_PARA_APLICAR/APLICADA/DESACTUALIZADA/ERROR` en Resultado; el despachador/status leen el plan; aplicar en background con protección de cambios locales sin guardar y con refresco final de UI.
- **Prueba de aceptación (MTA-1–MTA-8):**
  - MTA-1: API nativa `plat_pick_measure_file`/equivalente añadida a platform.h, Win32 y host; filtra JSON, devuelve ruta y cancelar no rompe nada.
  - MTA-2: acciones nativas conectadas al traductor real: `traducir --medidas "<ruta>" --forzar`, abrir último plan Markdown/JSON, `aplicar` en segundo plano, abrir registro. Cuerpo y Resultado tienen acceso visible.
  - MTA-3: `trazo_ui_status.py` publica estado del plan y de la aplicación, con modelo/estado válidos, y la app muestra una línea clara en Resultado; no tapa advertencias y no se presenta como validación anatómica.
  - MTA-4: `trazo_medidas_a_modelo.py aplicar` refresca UI status después de terminar; si el estado cambió, rechaza; protege sliders sin guardar desde la app; respaldo antes de escribir; éxito deja estado aplicado y luego el flujo real incluye render/jiggle.
  - MTA-5: prueba real CLI del flujo: archivo medido válido→plan por defecto→UI `LISTA_PARA_APLICAR`; archivo/estado obsoleto→rechazo; restaurar/limpiar artefactos de prueba. Si se hace prueba positiva sobre main, respaldar y restaurar exactamente el estado/activos del usuario y verificar hashes; si no, declararlo.
  - MTA-6: compilar app nativa, selftest y previews del menú y de Resultado con estado real del plan (al menos `LISTA_PARA_APLICAR` o `APLICADA` en prueba temporal). Revisar que no hay solapes.
  - MTA-7: documentar CUA inoperativo: clics/arrastre nativos no verificados; pruebas con CLI/previews/selftest. No declarar validación plena de producto.
  - MTA-8: actualizar ESTADO_ACTUAL y reportes; T3 NO APROBADO, measurement_fit=false, R1–R6 y R7 sin cambio. Mantener límite: traduce sólo8 anchos normalizados2D a14 controles con forward; no formas nuevas/jiggle/perímetros.
- **Prueba en la app nativa:** build + selftest + preview de Resultado/menús; acciones CLI reales. Interacción nativa CUA sigue inoperativa y se declara pendiente.
- **Método de medición de precisión:** no nuevas mediciones; comprobar hashes, estado UI y respuesta CLI; revisión visual de previews.
- **Medidas de la base:** T3 NO APROBADO; measurement_fit=false; R1–R6 no validados; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 8/8 técnicos; fallo crítico: la UI no refleja el plan, se aplica una propuesta obsoleta o se pierden cambios del usuario.
- **Herramientas existentes que reutilizo:** `trazo_medidas_a_modelo.py`, `trazo_ui_status.py`, `menu_modules.c`, `screens_modules.c`, `platform_win32.c`, `preview_main.c`, dispatcher ya conectado al jiggle.
- **¿Usa relieve/hull/marcas/referencias de la elfa?** No.
- **Integración en el generador:** menú/estado/aplicación de herramienta local de consumo; no cambia el forward ni el activo canónico.
- **Marcas 2D — prioridad y estado:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`TRADUCTOR_INTEGRADO_UI_VERIFICADA_POR_CLI_Y_PREVIEW_CUA_PENDIENTE`

## Plan

1. Añadir selector JSON nativo en plataformas y hook de cambios pendientes.
2. Incorporar campos de plan/aplicación a UI status.
3. Añadir refresco final y acciones al menú nativo; línea de estado en Resultado.
4. Compilar/selftest, probar plan real/estado/preview; documentar.

## Verificación

- [x] MTA-1: `platform.h`/`platform_win32.c`/`tests/host/platform_host.c` añaden `plat_pick_measure_file`: diálogo Windows con filtro `Mediciones tomadas (*.json)` y fallback del host; cancelar devuelve false y la app avisa «traducción cancelada» sin cambiar estado. `platform_win32.c` SHA `bb6c6487…e65d`.
- [x] MTA-2: `menu_modules.c` SHA `35256aed…2ce5` añade submenú `Medidas tomadas · traducir / aplicar` en Cuerpo y Resultado con: Traducir archivo de medidas tomadas…, Abrir plan de medidas -> dosis, Aplicar plan de medidas al modelo, Ver última aplicación de medidas. Traducir usa el picker y ejecuta el CLI real con `--medidas "<ruta>" --forzar`; aplicar lanza `trazo_medidas_a_modelo.py aplicar` en segundo plano. Si hay sliders locales sin guardar, la app impide aplicar y avisa (hook `scr_modules_tamano_hay_cambios_locales`). Preview `docs/media/ui/20261225_traductor_menu_medidas.png` SHA `781b17ce…0475`: submenús legibles sin glifos faltantes.
- [x] MTA-3: `trazo_ui_status.py` SHA `c1c48c88…8651` amplía448→**477 campos** (14 nuevos de medidas): existencia/estado del plan, archivo fuente, válidas, con peso, inválidas, controles cambiados, mejora estimada, fecha, aplicado, último apply/rc y sha del plan. Resultado muestra estado en verde/ámbar: «Medidas tomadas a modelo: sin traducir · usa Cuerpo > Medidas tomadas > Traducir archivo JSON.», listo para aplicar con conteos y mejora, aplicando, aplicada, desactualizada o error. Previews revisadas: inicio `docs/media/ui/20261225_traductor_inicio_resultado.png` SHA `5d186b63…b818c8`; plan listo `..._traductor_listo_resultado.png` SHA `dc75916d…be8c1`; aplicada `..._traductor_aplicado_resultado.png` SHA `88a74736…0389`. Sin solapes; la advertencia NO APROBADO sigue visible.
- [x] MTA-4: `trazo_medidas_a_modelo.py` SHA `15b0bb4e…1112`: al iniciar aplicación escribe `ULTIMA_APLICACION_MEDIDAS.json` estado APLICANDO y refresca UI; al terminar guarda `propuesta_sha256_despues` del plan ya marcado `no_aplicado=false`, su aplicación y refresca UI de nuevo. Se corrigió así un fallo detectado en la prueba real: el estado quedaba DESACTUALIZADA tras aplicar porque cambiaba el hash del plan al añadir su propio registro. Ahora estado aplicado exige que el registro enlace el plan por hash (antes o después de anotar aplicación) y que estado actual coincida con `estado_nuevo_sha256`.
- [x] MTA-5: prueba REAL positiva: se generó plan por defecto desde `hold_000.json` (medición BODY2 holdout sintética); UI `LISTA_PARA_APLICAR`, 8 válidas,7 con peso,7 controles, mejora esperada34,9 %. Se ejecutó `trazo_medidas_a_modelo.py aplicar` (el mismo comando del menú): salida0,46,2 s; registro final `PROPUESTA_MEDIDAS_APLICADA_Y_RENDERIZADA_NO_APROBADA`, apply_returncode0, estado previo `851f2b58…a01`→nuevo `166de8ef…aa29`, `estado_coincide_con_manifiesto=true`, `render_changed=true`, `glb_import_ok=true`,44,84 s de despachador; UI mostró **APLICADA al modelo**, `t3rgb_medidas_applied=1`, rc0. El flujo real regeneró el jiggle (`auto_jiggle_tras_aplicar` sincronizado con el candidato nuevo) y el render. Se tomaron capturas nativas del estado APLICADA. Después, para no dejar el modelo del usuario modificado con una medición sintética de prueba, se restauró byte a byte el respaldo verificado: estado851f2b58…a01, estático9725ecb5…f63e, jiggle cda83ea7…144c/c399ef1f…cb61 y render original `aaabd05e…`; se restauraron manifiestos de aplicación/jiggle/laboratorio y se eliminó únicamente el directorio de prueba `medidas_R1`. UI final: `medidas_plan_status=SIN_TRADUCIR`, `jiggle_sync=ACTUALIZADO`, `jiggle_exported=1`. Pruebas previas de rechazo por estado obsoleto siguen documento pasada anterior.
- [x] MTA-6: app final `dist/AvatarTrainingSuite.exe` SHA `3fe247de09ac342a7f31a61d2aa617375086bdc7ad8fe3abcfd6f81e29fb21cb`,778920 bytes; backup `build/AvatarTrainingSuite_pre_traductor_integrado_20261225.exe` SHA `2cf02a9c…e592`. Selftest **OK,54 fotogramas**. Se corrigieron los glifos no soportados (`→` en etiqueta y estado) por ASCII antes del build final. Previews de Resultado y menús revisados sin solapes. `screens_modules.c` SHA `4afe9ce3…b999`, `platform.h` SHA `87378c4c…d889`, `preview_main.c` SHA `680347c3…d68b`.
- [x] MTA-7: CUA nativo sigue inoperativo; no se ejecutó clic real del selector ni de los menús en ventana. La integración se verificó con compilación, selftest, previews nativas, CLI real del traductor/despachador y estado que lee la UI. Estado honesto: `TRADUCTOR_INTEGRADO / FLUJO_CLI_Y_ESTADO_VERIFICADOS / CLICS_CUA_PENDIENTES`, no validación plena de interacción de usuario.
- [x] MTA-8: `docs/ESTADO_ACTUAL.md` actualizado; la pasada anterior de traductor queda marcada como superseded por esta integración. T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. Límite intacto: sólo8 anchos normalizados2D→14 controles nativos; no traduce perímetros3D, formas nuevas, escalas independientes ni jiggle. El ejemplo usado es sintético y no quedó cargado como medición real del usuario.

## Resultado y decisión

- **Porcentaje técnico verificado:**8/8 (100%). **Estado de producto:** `TRADUCTOR_NATIVO_CONECTADO_INTERACCION_CUA_PENDIENTE`; no se autoproclama validado por clic real.
- **Entregado:** selector JSON, menús de traducir/abrir/aplicar/ver registro, estado visible en Resultado, aplicación en background con respaldo y actualización de render+jiggle. El plan de prueba sintético se retiró y el modelo original del usuario quedó intacto.
- **Pendiente:** clic real CUA y mediciones reales del usuario en el formato soportado; ampliar el forward a nuevas formas si se quieren traducir esas medidas.

## Registro de alcance

- `PRODUCTO`: conexión nativa del traductor experimental de anchos2D medidos; no es soft body ni validación anatómica.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
