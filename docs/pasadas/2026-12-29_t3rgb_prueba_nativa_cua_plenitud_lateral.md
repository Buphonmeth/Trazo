# Reporte — 2026-12-29 — T3-RGB: prueba nativa CUA del slider de plenitud lateral (0,51 → reversión a 0,00)

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama T3-RGB; verificación nativa en la app del control experimental `trazo_mama_plenitud_lateral_v1` integrado el 2026-12-28. El usuario pidió «la prueba con cua».
- **Fase del PLAN_PRODUCTO:** `4` — comprobación del prototipo editable en la app; T3 sigue NO APROBADO.
- **Historia de usuario / objetivo:** cerrar la prueba de usuario pendiente del slider «Busto · plenitud lateral superior»: moverlo en la app nativa, guardar, comprobar que el estado y el candidato cambian con la dosis y que se puede volver a 0. No se añade ninguna función nueva.
- **Entrega verificable:** evidencia de la prueba CUA sobre la app final; estado guardado con dosis 0,51 sólo en la clave nueva; cadena aplicar completa TERMINADO_OK; candidato BLEND/GLB/render/manifiesto nuevos; verificación Blender de la dosis (14/14); reversión nativa a 0,00; verificación Blender de la reversión (14/14); comparativa visual; reporte y estado actualizados.
- **Prueba de aceptación técnica:** (1) el clic nativo en el slider cambia el valor y Guardar lo persiste en el estado de la app; (2) Guardar lanza la cadena de aplicación y el candidato/GLB/render reflejan la dosis; (3) volver a 0,00 y guardar restaura estado y geometría idénticos a la línea base; (4) el resto de morphs no cambia; (5) la T3 base no cambia.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** realizada con CUA sobre `dist/AvatarTrainingSuite.exe` (SHA `b8c56bf6…a0b2e7`): Inicio → Módulos → espacio Cuerpo → página «Busto y muslo» → slider → Guardar cambio. `getScreenshot()` falló siempre con `WINDOW_CHANGED` y la entrada de sistema no llegó a enviarse (`FOREGROUND_DENIED` al reactivar); los clics se hicieron con CUA dirigidos a la ventana (PostMessage) y se verificaron por el estado guardado, la cadena real y Blender. La app se cerró al terminar.
- **Método de medición:** lectura del estado JSON, del manifiesto de aplicación y de LAB_ESTADO; verificación Blender de estructura, valor de shape key, delta del asset × dosis, geometría evaluada visible/completa, e importación GLB. Sin IA, sin nueva segmentación.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. Dosis 0,51 es una prueba técnica, no una aprobación estética ni anatómica.
- **Porcentaje/casos definidos:** 3 criterios de producto: C1 el slider nativo persiste una dosis ≠0; C2 la dosis llega a candidato/GLB/render con la cadena completa; C3 la reversión a 0 restaura estado y geometría. **3/3 tras la secuencia final** (el primer intento de clic simple guardó con 0,00 y no cuenta como C1; se repitió con clics redundantes y entonces C1 pasó).
- **Herramientas existentes que reutilizo:** app `dist/AvatarTrainingSuite.exe`, `tools/blender_t3_editor_apply.py`, `tools/trazo_laboratorio_acciones.py`, `EDITOR_TAMANO_STATE.json`, candidato `trazo_t3_editor_custom_candidate.blend/.glb` y los verificadores Blender de la integración.
- **¿Usa relieve/hull/marcas/referencias de la elfa?** No. No toca referencias ni marcas.
- **Marcas 2D — estado:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA` tras `tools/check_scope.py`.

## Estado en una línea
`PRODUCTO_VERIFICADO_POR_CUA / PLENITUD_LATERAL_DOSIS_0_51_Y_REVERTIDA_A_0_00 / SIN_APROBAR`

## Línea base previa a la prueba
- Estado encontrado: `EDITOR_TAMANO_STATE.json` SHA `27647d37911cc2ed1b82197c2f6af5f2200bc1893dd65a68a9e19d65deb7f459`; 48 morphs; clave nueva **0,00**; guardado desde la app el 2026-12-28 09:09:56 (esquema de la app, sin el bloque histórico `ajuste_geometrico_app`).
- Candidato previo: BLEND SHA `8e07cae50c15bd88585f576d5fc8571744df9b09b491471edb0c44e868460eef`; GLB SHA `e9e9d99f319f6e154768d4c07e6b58328d5417e6b9ab8248539f4b53ba9d1f3b`. Se copió todo a `build/cua_plenitud_20261229/pre/`.

## Prueba nativa CUA — qué ocurrió
- **Método:** CUA `getCapabilities()` con `systemInput=true` y sesión desbloqueada; helper SHA `5c617cbb…515a`. Captura de ventana no disponible (`WINDOW_CHANGED` persistente). La activación de sistema fue aprobada pero Windows respondió `FOREGROUND_DENIED`; no se envió entrada de sistema. Los clics que funcionaron fueron **CUA dirigidos a la ventana** (PostMessage), con coordenadas normalizadas y `holdMs` 300–320 ms. La ventana fue id `4327134`; la app se cerró al final (0 ventanas).
- **Navegación:** clic normalizado `[73,81]` en Inicio → Módulos; la app cambió de pantalla y lanzó su mantenimiento automático a las 00:40:15.
- **Intento 1 (clic simple):** `[87,81]` Cuerpo, `[887,262]` página 4, `[150,588]` slider, `[112,746]` Guardar. El estado se reescribió a las 00:41:13 con la **misma** SHA `27647d…` y dosis **0,00**; la cadena `aplicar` se ejecutó completa (TERMINADO_OK, 259,03 s). Es decir, Guardar nativo funciona, pero el clic simple de página/slider no cambió la dosis.
- **Intento 2 (dosis 0,51):** clics redundantes dentro de la página 4 (`[813,262]`,`[852,262]`,`[887,262]`,`[917,262]`,`[956,262]`), slider (`[238,588]` y `[238,578]`) y Guardar (`[112,746]`). Estado a las 00:45:54: SHA `6d925ccf990ec7463a51a9a95d4dad72671ef40bfa205f340a43a16b8485c1a6`, **dosis 0,51** y **sólo** la clave nueva distinta frente a la línea base. Cadena `aplicar` TERMINADO_OK: 250,94 s; recetas 0,10 s, informe 0,36, review 0,31, jiggle_ligero 16,80, orbitas 75,74, jiggle_periodico 12,94, animacion_giratoria 98,21; todas returncode 0.
- **Reversión (dosis 0,00):** página `[887,262]`, slider `[15,588]` (extremo izquierdo), Guardar `[112,746]`. Estado a las 00:51:45: **vuelve exactamente a la SHA `27647d…`** previa a la prueba. Cadena `aplicar` TERMINADO_OK 259,4 s; 7 etapas automáticas returncode 0.

## Evidencia de la dosis 0,51
- Manifiesto `EDITOR_APPLY_STATE.json` SHA `f83eda6e6e4a0381439ae33f329ad677a851559e9580176384721ee93ff27a25`: `state.sha256` coincide, `state.morph_count=48`, `mama_plenitud_lateral.meta.dose=0.51`.
- Candidato BLEND SHA `7da29fa2df0581758f82ba6a52560756a8a3a307917441f4ac1ee8906e86d32a`; GLB SHA `0a26f4a0c89a2a6bc8d1b0fa886955922cec591e3a69ca07f3fe7b548463bfd4`; render frontal `after_custom_front.png` SHA `2f216f15aadc566a2384ed84dd88310be1e0ed56ded499107f928bb711683a91`.
- Verificador `tools/blender_t3_verificar_cua_plenitud_lateral.py` (SHA `aec6ccaf…c399`) → `build/cua_plenitud_20261229/VERIFICACION_DOSIS_051.json` SHA `6370b41bc49caa65a0dc3613b48dc6dff4c6fe955ae42cd6667378b70d53ab49`. **14/14 checks true:** 19158 v / 91 claves / UV1 / 163 huesos; clave nueva a 0,51 relativa a Basis, slider 0–1; sólo cambia el valor de esa clave; el shape key almacena el delta completo del asset (14,758 mm, error 0,0 mm); delta sólo X y 1166 vértices; geometría evaluada completa máxima **7,526562 mm** frente a la esperada **7,5266 mm** (=0,51×14,758); visible máxima **5,517446 mm** (194 vértices >1 mm; 354 en la completa); GLB con 91 morphs y la clave; manifiesto y hashes coinciden; los 4 modos locales presentes.
- Copia de la evidencia de esta dosis en `build/cua_plenitud_20261229/dosis_051/` (estado, manifiesto, render, LAB).

## Evidencia de la reversión a 0,00
- Verificador `tools/blender_t3_verificar_revert_plenitud_lateral.py` (SHA `20312a53…e759`) → `build/cua_plenitud_20261229/VERIFICACION_REVERT_000.json` SHA `4de714e55b958d0f1383515b64ec8db4e11bb904239fbed98d6c07ec7d787223`. **14/14 checks true:** estado idéntico al previo (`27647d…`), dosis nueva 0,00, los 47 morphs previos conservan valor; candidato BLEND y GLB son **byte a byte** los previos (`8e07cae5…`, `e9e9d99f…`); geometría visible y completa con diferencia máxima **0,0 mm**; GLB con 91 morphs y la clave; manifiesto coincide; LAB TERMINADO_OK con 7 etapas en 0; T3 base intacta (`d2d1d05d…f3e6`); modos locales presentes.
- Manifiesto actual (regenerado) SHA `2a275f4387851619e2721e5407c93ec375cc7e6c7c3e1260aa2ab1258bc2d37e`; render actual SHA `58f8f708cdf317713f15b26fcb1a111270574888c9edcb3c15c742aff94167fa` (equivalente a dosis 0, no idéntico byte a byte al render previo).
- Estado final: `27647d…` (idéntico al previo), dosis nueva 0,00. Candidato/GLB finales idénticos a los previos.

## Hallazgo ajeno al slider (no corregido en esta pasada)
- Al entrar en Módulos, el **mantenimiento automático** de la app falló a las 00:40:15 en el paso `forward_completo` (returncode 1; LAB `last_action=simetria`, `status=ERROR`, `auto_step=forward_completo`). Causa en el log: `FileNotFoundError` de `docs/references/motor_proporciones/t3_rgb_v2/forward_R1/COLA_MUESTREO.jsonl`; `forward_R1` se archivó en F: en la limpieza del 2026-12-28. No afectó a Guardar/aplicar (las tres cadenas `aplicar` terminaron OK), pero deja el mantenimiento automático en error hasta restaurar ese archivo o proteger el paso. Requiere decisión/pasada aparte.

## Comparativa visual
- `build/cua_plenitud_20261229/comparativa_dosis_0_vs_0_51.png` SHA `5814a921e46393ac78de85c246e286b34d3d5cbe1302b5176948cdcb8b822279` (completa).
- `build/cua_plenitud_20261229/comparativa_detalle_dosis_0_vs_0_51.png` SHA `d4b40912934e0815785e108492d61f44ea1392af37655d6c0ae329c06e041a34` (detalle). Revisión del agente: cambio local suave, silueta lateral ligeramente más llena; sin bultos visibles; pendiente aprobación estética del usuario.

## Límites y decisión
- **CUA sin captura:** la verificación no usó screenshot; se sostiene en el estado guardado por la app, el manifiesto, la cadena real y Blender. No es un clic de ratón físico de sistema; fue entrada CUA dirigida a la ventana. La primera secuencia simple no movió la dosis; la repetición de clics sí. No se modificó DSH.
- **App cerrada** al terminar la prueba; queda en dosis 0,00 y estado igual al previo.
- **Integridad:** T3 sigue **NO APROBADO**; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. No se tocó la T3 base, la pose ni las referencias.
- **Siguiente paso sugerido:** decidir si se restaura `forward_R1` desde F: para que el mantenimiento automático deje de fallar, y usar el slider para el ajuste manual que el usuario prefiera; la adaptación automática por foto/forward de esta clave sigue pendiente de calibrar.
- Evidencia resumen: `build/cua_plenitud_20261229/EVIDENCIA_PRUEBA_CUA.json`.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
