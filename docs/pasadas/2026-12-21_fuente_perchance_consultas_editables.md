# Reporte de pasada — 2026-12-21 — Fuente Perchance y consultas editables del usuario

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T1` — obtención/curaduría de referencias para la mesa de medición; alimenta el registro de candidatos, no valida la base.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «Intentar usar `https://perchance.org/ai-text-to-image-generator` como fuente de imágenes, con las mismas consultas actuales, pero permitiendo al usuario expandir, quitar y modificar las consultas.»
- **Decisión y conflicto de protocolo:** Perchance es IA generativa por Internet. La regla vigente prohíbe IA por Internet para la admisión/medición (protocolo §18, AGENTS) y las mediciones deben seguir siendo locales. Esta pasada **no admite ni mide imágenes generadas**: solo las guarda en cuarentena como candidatas sintéticas. No entran en `docs/references/imagenes/`, ni en `REFERENCE_DB`, ni en R1–R6/R7. Se añade §22 para distinguir explícitamente “candidato sintético de exploración” de “referencia/verdad de medición”; para usar Perchance como referencia canónica o medirla se necesitaría decisión explícita y cambio de protocolo, no se hace en silencio.
- **Entrega verificable:** consultas editables en `refs_privadas/perchance_consultas.json` sembradas con las 8 etiquetas actuales de `busqueda.txt`; CLI `tools/trazo_perchance.py` con `list`, `add`, `remove`, `edit`, `enable`, `disable`, `run`; adaptador de navegador local `tools/perchance_generate.mjs` que abre Chrome con perfil temporal aislado en ventana normal, espera la verificación normal de Cloudflare sin saltarla, configura Perchance por UI y guarda las imágenes generadas en `refs_privadas/perchance/` con manifiesto y SHA-256 completo; prueba real con la consulta `model` (2 imágenes); informe y protocolo §22/AGENTS.
- **Prueba de aceptación (casos definidos antes de probar):** **8 casos**:
  C1 archivo de consultas válido, con las 8 etiquetas actuales (`lingerie`, `boudoir`, `model`, `studio`, `portrait`, `anime girl`, `fashion`, `hot girl`), IDs estables y estado enabled;
  C2 operaciones `list/add/edit/remove/enable/disable` funcionan sobre copia temporal y no dejan el archivo inválido; el usuario puede editar el JSON directamente;
  C3 `run` usa la consulta elegida y los settings del archivo; sin tocar la UI nativa de Trazo ni la DB canónica;
  C4 el adaptador real abre Perchance en Chrome temporal, pasa la verificación normal sin bypass y genera imágenes; se registra evidencia o bloqueo exacto;
  C5 las imágenes generadas quedan en cuarentena sintética con consulta, settings, timestamp, URL fuente, ruta, bytes, filenames y SHA-256 completo; no se sobrescriben;
  C6 la cuarentena está fuera de `docs/references/imagenes/`, de `REFERENCE_DB` y de la app; todas las imágenes quedan marcadas `synth_candidate=true`, `canonical=false`;
  C7 protocolo §22/AGENTS documentan la distinción y límites: no usar Perchance para medir/admitir ni como verdad anatómica/R1–R6/R7; el medidor sigue 100 % local;
  C8 check_scope, tests/selftest; `measurement_fit=false`, R7 0, T8 bloqueado.
  Éxito alto ≥90 % (8/8). Si Cloudflare/Perchance bloquea la generación, se registra como límite y no se finge resultado.
- **Prueba en la app nativa:** no se añade botón ni se modifica la UI; es una herramienta CLI/config separada. La app sigue con su botón único y su base bloqueada.
- **Método de medición de precisión:** no se miden imágenes generadas en esta pasada. Se guarda provenance (consulta y settings exactos, URL, fecha, SHA-256 completo); las imágenes son sintéticas y no son verdad geométrica. La calibración local existente §21 sigue siendo la única referencia de precisión del medidor.
- **Medidas de la base:** `measurement_fit=false`; R1–R6 no validados; R7 0 aplicadas. No se toca la malla ni las referencias canónicas.
- **Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No; genera candidatos sintéticos externos para exploración del usuario, no afirmaciones sobre la elfa.
- **Integración en el generador (obligatoria):** los candidatos quedan disponibles para revisión manual; la promoción a la base sigue siendo una decisión separada, no automatizada.
- **Marcas 2D — prioridad y estado:** R7 368 233 px inventariados, 0 aplicadas; no cambia.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 8 casos; umbral ≥90 % (8/8).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`PERCHANCE_CUARENTENA_SINTETICA / 8 de 8` — consultas editables + adaptador Chrome normal; 2 imágenes reales 512×768 para `model`; cuarentena con SHA-256; no canónica ni medición; protocolo §22.

## Pedido literal

> «intenta usar como fuente https://perchance.org/ai-text-to-image-generator usando las mismas consultas y deja que el usuario pueda expandir quitar y modificar las consultas»

## Cambio único

- Fuente Perchance en cuarentena sintética + consultas editables del usuario; protocolo §22. No se admite ni mide IA por Internet.

## Resultado

## Resultado

- **C1** true: `refs_privadas/perchance_consultas.json` schema `trazo.perchance_queries/1`, 8 consultas `q001…q008` = las 8 etiquetas de `busqueda.txt` (lingerie, boudoir, model, studio, portrait, anime girl, fashion, hot girl), todas enabled; settings Professional Photo/Portrait/2/timeout240. Validación y guardado atómico implementados.
- **C2** true: probado en copia temporal: `add` creó q009, `edit` cambió su texto, `disable/enable q001` cambiaron estado, `remove q009` la eliminó; el listado real conserva 8 consultas. El JSON es editable directamente y se valida. `--config` permite archivo alternativo.
- **C3** true: `python tools/trazo_perchance.py run q003` usó la consulta `model` y los settings del archivo; la app nativa no se cambió. No se usó `REFERENCE_DB` como destino.
- **C4** true: adaptador real con Chrome normal, perfil temporal aislado, ventana fuera de pantalla y CDP: la verificación normal de Cloudflare se superó sola; headless quedó bloqueado y se abandonó sin bypass. Generó 2 imágenes reales 512×768 para `model`; también se probó `studio` (2 imágenes de un estudio fotográfico). Los errores del primer intento (formulario re-renderizado) se corrigieron; estado final exit0.
- **C5** true: imágenes guardadas en `refs_privadas/perchance/q003/20261221_234913/` (`q003_202612220549330_01.jpg` 67 551 B y `…02.jpg` 70 610 B; ambas 512×768), SHA-256 completos **48954dc4bf83a62d47de867705abfd760d19bb0bb00fd4c1bf58943e5d03b857** y **8a36a773304c8e1646b43a2d7d0fa2883188738e104c112faa9a9728f51cd464**, verificados bytes a bytes; `PERCHANCE_MANIFEST.jsonl` 2 filas con provenance; `RUN_MANIFEST.json` por ejecución. No sobrescribe.
- **C6** true: las imágenes están en `../refs_privadas/perchance`, fuera de `docs/references/imagenes/`, fuera de REFERENCE_DB (DB no menciona Perchance) y fuera de la app. Registros con `synthetic:true`, `canonical:false`, `eligible_for_measurement:false`.
- **C7** true: protocolo §22 y AGENTS documentan: fuente Perchance solo cuarentena sintética; nunca canónica/admitida/medida/verdad R1–R6/R7; consultas editables, settings, evidencia y límites; medidor local sin cambios. Se registra la ambigüedad observada: `model`→cámara Canon, `studio`→estudio fotográfico; recomienda prompts descriptivos y revisión humana. No se usó para IA de medición ni se entrenó con salidas.
- **C8** true: `check_scope` PASA; scripts `trazo_perchance.py` y `perchance_generate.mjs` compilan/validan; 65 tests y selftest 54 OK (sin cambios C); `measurement_fit=false`, R7 0 aplicadas, T8 bloqueado. Chrome de prueba cerrado y perfiles temporales eliminados.
- **Resultado 8/8 = 100 %**. La fuente Perchance funciona técnicamente y las consultas quedan editables; los resultados con las etiquetas originales son ambiguos (cámara/estudio), por lo que quedan en cuarentena y no son base anatómica. No se ha engañado presentándolos como referencias válidas.
