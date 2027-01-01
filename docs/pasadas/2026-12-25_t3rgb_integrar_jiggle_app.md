# Reporte de pasada — 2026-12-25 — Integrar el jiggle ligero al flujo de la aplicación

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — edición/animación ligera del cuerpo T3 en la app nativa.
- **Fase del PLAN_PRODUCTO:** `3` — cuerpo editable.
- **Historia de usuario / objetivo anatómico:** tras revisar la integración, el usuario pide «entonces conecta la alternativa jiggle a la aplicación».
- **Entrega verificable:** el aplicador de sliders regenera automáticamente el jiggle derivado del candidato recién aplicado; el generador valida contra el manifiesto vigente y no contra un hash congelado; la app muestra estado sincronizado/desincronizado y acciones nativas para ver las muestras y exportar el GLB animado; el despachador registra el paso automático y la UI lee los campos nuevos.
- **Prueba de aceptación (JI-1–JI-8):**
  - JI-1: `blender_t3_jiggle_rig.py` deja de exigir SHA fijo del estático; valida contra `EDITOR_APPLY_STATE.json` vigente (candidato y hash) y registra hashes de estado/estático/jiggle en su manifiesto. Sigue protegida la T3 fuente.
  - JI-2: `trazo_laboratorio_acciones.py` añade la acción `jiggle_ligero` y la encadena automáticamente al final de `aplicar`, sin impedir recetas/informe/review existentes. Si el jiggle falla, el encadenado debe reflejarlo.
  - JI-3: `trazo_ui_status.py` publica estado del jiggle (`ACTUALIZADO`, `DESINCRONIZADO`, `SIN_GENERAR`, `ERROR`), hashes, cuadros, acción y huesos; la app muestra esa línea en Resultado y la lee de UI_MODULES_STATUS.
  - JI-4: barra de menús de Módulos añade acciones nativas: ver muestra frontal, ver muestra trasera, exportar GLB animado. Abren los GIF/archivo o lanzan el exportador local; no se presentan como soft body.
  - JI-5: nuevo `trazo_exportar_jiggle.py` sólo exporta si el jiggle está actualizado respecto al estático vigente; copia GLB animado y GIF a `exports/jiggle_ligero/` con manifiesto y hashes. No sobrescribe el export estático.
  - JI-6: prueba real: aplicar desde el despachador con el hook automático; el jiggle regenerado debe apuntar al nuevo hash estático/estado. Verificar autoencadenado y UI status final. Se permite que el candidato sea determinista y conserve hashes; la prueba plena se hará tras actualizar el generador.
  - JI-7: compilar app nativa y selftest; previews de estado y menús con datos reales. CUA real de clic sigue inoperativo: se declara pendiente y no se afirma producto nativo validado por interacción; sí se verifica el código y los flujos CLI/persistencia.
  - JI-8: docs/ESTADO_ACTUAL actualizados; T3 NO APROBADO, measurement_fit=false, R1–R6 no validados, R7 0/368233. Jiggle es cinemática secundaria horneada de demostración, no simulación física; su export es experimental.
- **Prueba en la app nativa:** estado y acciones se compilan y se revisan por previews; despacho y export se prueban por CLI. Si CUA no responde, se declara `PROTOTIPO_CONECTADO_POR_HERRAMIENTAS / INTERACCION_NATIVA_PENDIENTE`, no validación plena de producto.
- **Método de medición de precisión:** comprobación de hashes/manifiestos, ejecución real del despachador y del exportador, selftest; sin mediciones anatómicas nuevas.
- **Medidas de la base:** T3 NO APROBADO; measurement_fit=false; R1–R6 no validados; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 8/8 técnicos; fallo crítico: jiggle no se regenera/stale, exporta datos equivocados o se rompe el flujo de sliders existente.
- **Herramientas existentes que reutilizo:** `blender_t3_jiggle_rig.py`, `trazo_laboratorio_acciones.py`, `trazo_ui_status.py`, `screens_modules.c`, `menu_modules.c`, `trazo_exportar_resultado.py`.
- **¿Usa relieve/hull/marcas/referencias de la elfa?** No.
- **Integración en el generador:** conexión de activo derivado y acciones de la app; no modifica la fuente T3.
- **Marcas 2D — prioridad y estado:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`JIGGLE_LIGERO_INTEGRADO_POR_HERRAMIENTAS_INTERACCION_CUA_PENDIENTE`

## Plan

1. Parametrizar validación del jiggle contra manifiesto vigente.
2. Añadir acción al despachador y encadenarla tras aplicar; exportador específico con validación de sincronización.
3. Publicar estado en UI status y mostrarlo en Resultado.
4. Añadir acciones al menú nativo.
5. Compilar, selftest, previews; ejecutar flujo real y export; documentar límites.

## Verificación

- [x] JI-1: `tools/blender_t3_jiggle_rig.py` SHA `fe0c56d6…fcc7`. Ya no contiene un SHA estático congelado: lee `EDITOR_APPLY_STATE.json`, exige que el `.blend` de entrada y `EDITOR_TAMANO_STATE.json` coincidan con los hashes registrados y guarda en el manifiesto `manifest_sha256`, `manifest_generated_at_utc`, `state_sha256`, `sha256_before/after` y el contrato de validación. T3 fuente conserva su SHA esperado.
- [x] JI-2: `tools/trazo_laboratorio_acciones.py` SHA `a1305261…d0fd`: nueva acción `jiggle_ligero` con `--python-exit-code 1`; `deps["aplicar"]` ahora es `recetas → informe → review → jiggle_ligero`. El paso nuevo va al final para no bloquear los existentes si falla. El estado del laboratorio recoge el resultado del encadenado.
- [x] JI-3: `tools/trazo_ui_status.py` SHA `7bd6ae17…c38b`: publica 15 campos nuevos (448→**463**): `t3rgb_jiggle_sync`, existencia, acción, frames, fps, huesos, shape keys, fecha, GIF, exportación y `is_physical_softbody=0`. Clasifica `SIN_GENERAR`, `DESINCRONIZADO`, `ERROR_HASH`, `ACTUALIZADO`. La línea verde de Resultado se compila y aparece en preview real: «Jiggle ligero: ACTUALIZADO · 84 cuadros · 169 huesos · cinemática de resorte, no física. · GLB animado exportado.». Captura `docs/media/ui/20261225_integracion_jiggle_resultado.png` SHA `fa3a2454…e1a`.
- [x] JI-4: `app/src/main/c/menu_modules.c` SHA `625a4d34…754a` añade el submenú `Jiggle ligero · ver / exportar` en Archivo, Resultado y Ver: Ver muestra frontal (GIF), Ver muestra trasera (GIF), Exportar GLB animado, Abrir carpeta exportada de jiggle. Abre las muestras con el visor del sistema o ejecuta el exportador; no hay reproductor interno de animación. Preview del menú abierto `docs/media/ui/20261225_integracion_jiggle_menu.png` SHA `d1027750…7a3`. `screens.h` expone `scr_modules_refresh_status` para refrescar el estado tras exportar.
- [x] JI-5: nuevo `tools/trazo_exportar_jiggle.py` SHA `f63cc44a…acce`. Valida estado, manifiesto estático, hash del `.blend` y `.glb` del jiggle, sincronía y GIF antes de copiar. Exportó a `exports/jiggle_ligero/`: `trazo_jiggle_ligero_ANIMADO_NO_APROBADO.glb` SHA `c399ef1f…cb61` (idéntico al candidato animado), `jiggle_ligero_frente.gif` SHA `688d633c…55d5`, `jiggle_ligero_espalda.gif` SHA `3a70b9e0…c3e3` y `EXPORT_JIGGLE_LIGERO.json` SHA `99722b03…cf83`, export05:23:06Z. No sobrescribe `exports/resultado_t3` estático.
- [x] JI-6: ejecutado REAL `python tools	razo_laboratorio_acciones.py aplicar`, salida0 en45,1 s, estado final `TERMINADO_OK`. `AUTO_ENCADENADO.json` SHA `a060c823…0550`: recetas rc0/0,08s, informe rc0/0,15s, review rc0/0,23s, **jiggle_ligero rc0/13,58s**, ok=true. Aplicación05:22:45Z, jiggle regenerado05:22:59Z con etiqueta `auto_jiggle_tras_aplicar`; su `static_input.sha256_before` coincide con el estático recién aplicado `9725ecb5…f63e` y `state_sha256` con el estado `851f2b58…a01` y el manifiesto estático actual `e2c71ad1…8e27`. El `.blend`/`.glb` del jiggle conservan sus hashes `cda83ea7…144c` / `c399ef1f…cb61`. Prueba negativa: se alteró temporalmente sólo el manifiesto jiggle (backup restaurado byte-exacto); UI mostró `t3rgb_jiggle_sync=DESINCRONIZADO`, `exported=0`, y el exportador salió código3 con «jiggle desincronizado… vuelve a aplicar», sin modificar el archivo exportado. Tras restaurar, estado otra vez `ACTUALIZADO`, `exported=1`.
- [x] JI-7: app recompilada `dist/AvatarTrainingSuite.exe` SHA `2cf02a9cfe912b4c843a5c2bac4840236c559fd3cdc254d9bf641db06045e592`,774627 bytes; backup `build/AvatarTrainingSuite_pre_jiggle_integrado_20261225.exe` SHA `c95a522e…af6f3`. Selftest **OK,54 fotogramas**. Previews revisados sin solapes. CUA real sigue inoperativo: no se ejecutó clic/arrastre en la ventana; los flujos se probaron por preview + CLI. Estado: `CONECTADO_POR_HERRAMIENTAS / INTERACCION_NATIVA_CUA_PENDIENTE`, no producto nativo plenamente validado.
- [x] JI-8: `docs/ESTADO_ACTUAL.md` actualizado. T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. El jiggle es cinemática secundaria ligera horneada para la demostración de balanceo, no soft body físico; el export animado es muestra experimental. No se tocó la fuente ni el resultado estático/estado del usuario; la regeneración es determinista y conserva los mismos hashes de modelo.

## Resultado y decisión

- **Porcentaje técnico verificado:**8/8 (100%) en código, persistencia, autoencadenado, estado y export. **Validación de interacción nativa:** pendiente por CUA; no se autoproclama producto final.
- **Entregado:** jiggle ligero conectado al flujo de `aplicar`; estado actualizado visible en Resultado; submenús nativos para muestras/export; exportador validado con manifiesto; regeneración automática probada y rechazo de datos obsoletos probado.
- **Límites que permanecen:** la app abre GIF en visor externo y exporta el GLB animado, no reproduce animación dentro de su ventana; el movimiento es una acción horneada de demostración y no reacciona a una animación arbitraria del usuario. No es soft body físico.

## Registro de alcance

- `PRODUCTO`: conexión operativa del jiggle experimental; no lo convierte en soft body físico ni en validación anatómica.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
