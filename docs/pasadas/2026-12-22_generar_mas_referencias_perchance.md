# Reporte de pasada — 2026-12-22 — Generar más referencias con la aplicación (Perchance en cuarentena)

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA` (herramienta de adquisición de candidatos sintéticos ya integrada; no es base aprobada ni producto).
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T1` — referencias/insumos para detalles y proporciones; `T2` no se modifica.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «usa la aplicación para generar más referencias». El usuario pide usar la capacidad Perchance de la app para ampliar referencias, después de crear la paleta multirreferencia de areola/pezón.
- **Antecedente:** §22 dejó Perchance autorizado solo en `refs_privadas/perchance/` en cuarentena; las consultas originales q001–q008 son etiquetas literales (`lingerie`, `boudoir`, `model`, `studio`, etc.) que generaron una cámara/estudio. `tools/trazo_perchance.py` permite añadir/editar consultas y ejecutar el adaptador Chrome normal; manifiesto marca `synthetic:true, canonical:false, eligible_for_measurement:false`.
- **Entrega verificable:** añadir 5 consultas nuevas descriptivas a la app (`trazo_perchance.py add`), conservando las 8 originales; ejecutar `run` para cada nueva consulta con la misma app/adaptador y obtener hasta 2 imágenes por consulta en `refs_privadas/perchance/q009…q013/<stamp>/`; registrar `RUN_MANIFEST.json` y `PERCHANCE_MANIFEST.jsonl`, recuento/hashes/dimensiones; hoja de contacto de las imágenes sintéticas en `docs/media/references/perchance_20261222/`; informe de resultados y límites. No se copian a `docs/references/imagenes` canónicas ni a paleta/medición.
- **Prueba de aceptación (casos definidos antes de probar):** **6 casos**:
  C1 las 8 consultas originales se conservan; se añaden 5 consultas descriptivas con IDs nuevos (frente/perfil/espalda/tres cuartos adulto neutro; macro clínico de areola/pezón) y la app confirma 13 consultas.
  C2 ejecutar las 5 consultas nuevas con el adaptador de la app; registrar éxito/fallo por consulta y no ocultar fallos; si Perchance devuelve menos imágenes o falla, se informa.
  C3 cada imagen generada queda en `refs_privadas/perchance/` con manifiesto sintético/canónico=false/eligible=false; ninguna se copia a referencias canónicas ni se usa para medir/paleta real/R1–R6/R7.
  C4 inventario de salidas nuevas con ruta, SHA-256, bytes, dimensiones y estado; hoja de contacto para inspección; no se filtran resultados por contenido sin documentarlo.
  C5 protocolo §36/estado/DB/UI: generación sintética externa en cuarentena, no evidencia métrica ni referencia canónica; se enlaza el manifiesto/recuento.
  C6 `check_scope`, py_compile, tests/selftest; originales/configuración previa de q001–q008 intacta; `measurement_fit=false`, R7 0, T8 bloqueado; sin cambios en malla.
  Éxito ≥90 % (6/6) de ejecución; el número de imágenes realmente generadas se reporta tal cual.
- **Método de medición de precisión:** no es una medición de precisión anatómica; proveedor Perchance vía Chrome normal de la app, settings actuales (Professional Photo, Portrait, count2, timeout240s); se registran dimensiones/hash y estado. Sin IA local ni Internet para medición/admisión; las imágenes son candidatos sintéticos externos en cuarentena.
- **Medidas de la base:** `measurement_fit=false`; R1–R6 sin validar; R7 0/368 233; T8 bloqueado.
- **Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No modifica referencias reales; añade solo candidatos sintéticos en cuarentena.
- **Integración en el generador:** capacidad ya existente de la app Perchance; resultados enlazados a estado/DB/UI como cuarentena, sin promoverlos.
- **Marcas 2D — prioridad y estado:** R7 sin cambios: 368 233 px inventariados, 0 aplicadas.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6 casos; ≥90 % (6/6).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`APP_GENERATED_SYNTHETIC_QUARANTINE / 5 consultas OK, 10 imágenes / 6 de 6 casos` — referencias nuevas de la app en cuarentena; no canónicas.

## Pedido literal

> «usa la aplicacion para generar mas referencias»

## Cambio único

- Añadir/ejecutar consultas descriptivas nuevas en el generador Perchance de la app, estrictamente en cuarentena sintética.

## Resultado

## Resultado

- **C1** true: q001–q008 originales permanecen visibles; se añadieron q009–q013 descriptivas con la CLI de la app; list muestra 13 consultas/13 activas.
- **C2** true: `run` para q009..q013 terminó 5/5 OK; generó 2 imágenes512×768 por consulta = **10 imágenes**; manifiestos RUN_MANIFEST y PERCHANCE_MANIFEST actualizados.
- **C3** true: 10/10 registros `synthetic:true, canonical:false, eligible_for_measurement:false`; viven en `refs_privadas/perchance/`; ninguna copiada a referencias canónicas, paleta real, UV/malla ni usada para medir.
- **C4** true: inventario `docs/references/perchance_batches/20261222_app_generated.json` con qid/texto, archivo, SHA-256 coincide, bytes, dimensiones; hoja `docs/media/references/perchance_20261222/contact_sheet.png` revisada: q009–q012 figuras adultas en bodysuit/estudio (vistas/ropa variables, algunas no exactas al prompt), q013 dos macros clínicos de areola; sin filtrar resultados.
- **C5** true: protocolo §36, AGENTS, reporte, estado/cola, DB/UI158 campos enlazan lote como `APP_GENERATED_SYNTHETIC_QUARANTINE` 10 canonical0; no evidencia métrica.
- **C6** true: check_scope PASA; py_compile; tests65/selftest54 previos OK; originales/consultas q001–q008 conservadas; sin cambios de malla; `measurement_fit=false`, R7 0, T8 bloqueado.
- **Resultado 6/6**. 10 imágenes nuevas en cuarentena generadas por la app; no son canónicas ni métricas. Próximo: revisar cuáles sirven como inspiración/insumos y etiquetarlas individualmente; no incorporarlas a la paleta real sin decisión y trazabilidad.
