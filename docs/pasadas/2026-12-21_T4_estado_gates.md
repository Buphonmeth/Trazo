# Reporte de pasada — 2026-12-21 — T4 Estado del personaje, manifiesto y puertas entre herramientas

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T4` — Estado del personaje y visor 3D, primera versión del núcleo de estado + manifold de validaciones que integra T1–T3.
- **Fase del PLAN_PRODUCTO:** `2` — base editable e integrada en el generador.
- **Historia de usuario / objetivo anatómico:** «Como usuario, quiero que el personaje sea un estado versionado que guarde la base y sus morphs, que al guardar/reabrir conserve todo y que las puertas de T1/T2/T3 bloqueen un candidato incoherente antes de promocionarlo.»
- **Entrega verificable:** `tools/trazo_character.py`: esquema `trazo.character/1`, `new`, `set-morphs`, `gates`, `roundtrip`; manifiesto con recibos reales y hashes de T1/T2/T3; spec de personaje en `assets/characters/`; preview del GLB (si procede); JSON de resultados.
- **Prueba de aceptación:** casos definidos: C1 esquema versionado; C2 ≥6 morphs nombrados guardados; C3 guardar/reabrir roundtrip exacto; C4 el motor de puertas rechaza un candidato con puerta requerida fallida; C5 acepta solo cuando todas las puertas requeridas pasan (prueba unitaria); C6 manifiesto incluye recibos/hash reales de T1,T2,T3; C7 vista previa renderizada desde el spec; C8 integración UI nativa dentro de la app. Los motivos de fallo se registran; no se declara aprobado.
- **Herramientas existentes que reutilizo:** T1 `t1_calibration_more.json`, T2 `t2_mark_audit.json`, T3 `t3_body_integrator.json` y GLB `assets/models/base_t3/trazo_base_t3_v01.glb`, `CharSpec`/persistencia 2D, flujo glTF, Blender para preview.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** Las puertas T1/T2 sí; el candidato técnico T3 es MPFB y no las sustituye. Las recibos se conservan aunque fallen; R7 sigue sin aplicar a la base real.
- **Integración en el generador (obligatoria):** el estado `CharacterSpec3D` y el gate engine quedan como base para el visor/editor/app; la UI nativa es T4/C8 y se mide como pendiente si no se implementa.
- **Marcas 2D — prioridad y estado:** capa R7 preparada 368 233 px; T2 reporta 98,94 % solo en render TEST_ONLY y C5 real base falso. Este T4 no aplica marcas; arrastra el recibo y bloquea promoción por esa puerta.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** **8 casos** (C1–C8). Éxito alto ≥90 % (≥8/8 exactos; 7/8=87,5 no alto). Si C8 queda falso, T4 v0.1 no suficiente → siguiente T5; si algún caso del núcleo falla, se registra.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`T4 v0.1 INSUFICIENTE` — núcleo de estado + gate engine + preview funcionan; 7/8 = 87,5 %; falta UI nativa; siguiente T5.

## Pedido literal

> «continuamos como tu recomiendas»

## Punto de partida y cambio único

- T3 GLB validado: 5 mallas, 1 rig, 4 materiales/imágenes, 82 morphs. T1/T2 existence: T1 5/6 83,3 % (C5 falso), T2 4/5 80 % (C5 falso).
- Se crea el esquema y el motor de puertas; no se modifica la base GLB ni el hull.

## Resultado

## Resultado

- Implementado `tools/trazo_character.py`: schema `trazo.character/1`, `build-gates`, `new`, `set-morphs`, `roundtrip`, `evaluate`. Estado en `assets/characters/t4_mpfb_base/character.json`; manifiesto `gates.json`; evaluación `docs/references/t4_state_results.json`.
- **C1** schema/version true. **C2** 6 morphs guardados y modificables (`$md-$as-$fe-$ch` … `$md-$af-$fe-$yn` con 0,02…0,12) true. **C3** guardar/reabrir JSON roundtrip exacto true. **C4** motor de puertas: candidato real **no apto**, `blocked_by=["r7_marks"]`; recibo `r7_marks` T2 false; `portable_base` T3 true; T1 false no requerido para base MPFB técnica; true. **C5** prueba sintética con todas las puertas requeridas aprobadas → eligible true; true. **C6** manifiesto con recibos reales y hashes SHA-256 de T1/T2/T3/TrazoCompare; coinciden; true. **C7** preview `tools/trazo_character_preview.py` importa el GLB del spec, aplica los 6 morphs y renderiza `assets/characters/t4_mpfb_base/preview_front.png` y `_threequarter.png`; true. **C8** integración UI nativa (pantalla/visor dentro de la app) **false**, no implementada en esta v0.1.
- **7/8 = 87,5 % <90** → `AVANZA_T5`. T4 v0.1 no es suficiente para cerrar el objetivo de producto; deja el motor de estado/gates reutilizable, bloquea correctamente la base real sin R7 y deja portada la siguiente herramienta T5 (Estudio de Apariencia modular). No se tocó malla/GLB/hull; sin aprobación del usuario.
- La base real queda bloqueada por `r7_marks`; no se presenta la preview como personaje aprobado. La **UI nativa** y el **armarlo en app** quedan pendientes; por ahora es un CLI/Blender core, no una pantalla de la app.


## Nota de corrección 2026-12-21

El GLB/spec/gates se actualizaron tras corregir ojos en el cuello (T3); previews regeneradas. El defecto no afectaba el resultado de casos T4, pero los hashes anteriores quedaron reemplazados por los del activo corregido.


> **CORRECCIÓN DE PRODUCTO 2026-12-21:** T4 v0.1 es un núcleo CLI/Blender; C8 UI nativa falsa. No cuenta como producto suficiente pese al 7/8 core. Se vuelve a T4 para integrar estado/visor en la app, no se avanza a T8.
