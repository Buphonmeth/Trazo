# Reporte de pasada — 2026-12-22 — auditoría de toda la medición reciente

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo:** T1–T2 verificación de mediciones y correspondencias.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «audita toda la medición y busca errores». Revisar fórmulas de área, reproyección, unicidad de IDs y resúmenes guardados; registrar hallazgos con evidencia sin presentar auditoría documental como aprobación anatómica.
- **Entrega verificable:** `tools/trazo_measurement_audit.py`; `docs/references/measurement_audit/AUDIT_MEDICION_20261222.json` y informe `.md`; errores confirmados con archivo/línea,impacto,severidad y conclusión; verificación de hashes y T3 intacto.
- **Prueba de aceptación (7 casos):** C1 gate; C2 auditar área TPS alineamiento y recuperar ratio en mismo espacio; C3 audit área del piloto regularizado; C4 auditar reproyección de vóxeles con huecos; C5 auditar unicidad de IDs del conjunto de medición; C6 verificar resúmenes y T3; C7 registrar protocolo/estado/AGENTS,audit y tests.
- **Método de medición de precisión:** contraste de código y datos guardados; recálculo de áreas sobre `t3_vertices_ref_tps` vs `t3_vertices_ref_affine` en píxeles de referencia; recuento de IDs duplicados; comprobación de hashes SHA256. Es auditoría de medición, no precisión anatómica; R6/R7 no validados; `measurement_fit=false`.
- **Medidas de la base:** R6/R7 no validados; R7 0/368233; `measurement_fit=false`; T8 bloqueado.
- **Integración en el generador:** corrige la confianza en métricas de pasadas previas; no cambia la malla ni activa producto.
- **Usa relieve/hull/marcas de las referencias o no:** usa salidas de referencia/T3 ya registradas; no texturas ni marcas. R7 0/368233.
- **Marcas 2D:** sin cambios; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 7 casos,≥90%; se publican errores reales.
- **Resultado de la puerta:** `PASA`.

## Resultado

## Resultado de auditoría

`tools/trazo_measurement_audit.py` ejecutó exit0; registro `docs/references/measurement_audit/AUDIT_MEDICION_20261222.json` + informe MD. **5 hallazgos:3 ALTOS,2 MEDIOS.**

- **MED-01 ALTA:** `trazo_t3_reference_alignment.py` compara `areas(orig)` en T3 fuente contra `areas(war)` en referencia. El `area_ratio` .595 del TPS inicial es de espacios mezclados. Recalculado con `t3_vertices_ref_tps` vs `t3_vertices_ref_affine` en referencia: mediana**1.7110**,p95**4.3326**,13 flips siguen. El detalle de área anterior no es válido; la hipótesis inicial sigue rechazada por IoU.6171/13flips.
- **MED-02 ALTA:** mismo defecto en `trazo_regularized_pilot.py`; criterio/valores de área §67.10 no comparables. El reintento §71 en espacio correcto tampoco encontró λ válido; se mantiene RECHAZADO.
- **MED-03 ALTA:** `trazo_carve_normalized.py` y `trazo_carve_sync_frames.py` dibujan solo posiciones de vóxeles con paso4,dejando huecos que falseaban IoU(.4908/.5001/.4440 y .2208/.2489/.2011). Corregidos: baseline calibr.9340,mejor.9426,sync.8985. El resumen viejo `normalized_voxel_summary.json` aún muestra el IoU falso; no debe usarse. La base sigue no aprobada.
- **MED-04 MEDIA:** 989 candidatos interiores tenían colisiones de IDs con semillas(7 T3/13 ref). Filtro deja919 filas:0 T3 duplicados,1 ref duplicado preexistente(RTMW_SEED/contour enV05960). El generador de interiores aún produce el CSV combinado con colisiones; usar `landmarks_measurement_set.csv`.
- **MED-05 MEDIA:** umbrales de área del solver restringido salen de métrica incomparable; su fallo por56 flips no cambia. Recalibrar umbrales antes de usarlos.

STATE_AUDIT documental no detecta estas fórmulas; no sustituye auditoría métrica. `STATE_AUDIT PASS 25/25`,test_core65 OK,T3SHA intacto;R6/R7 no validados,measurement_fit=false.

## Correcciones aplicadas y reauditoría

Copia de seguridad de resúmenes previos en `build/measurement_audit_pre_fix/`.

- **MED-01:** `trazo_t3_reference_alignment.py` usa como línea base `aff_xy[tris_keep]` en espacio referencia para área, lados, ángulos y centroides; ya no mezcla con T3 fuente. Reejecutado: IoU afín.419508/TPS.617091,13 flips,área mediana corregida1.710912. El detalle de área antiguo es reemplazado.
- **MED-02:** `trazo_regularized_pilot.py` compara área warped contra `areas(base[tk])` (afín en referencia). Reejecutado: sigue RECHAZADO;ningún λ cumple;área mediana~1.20–1.91,p99~1.55–8.36 y flips6–759.
- **MED-03:** ambos carving (`trazo_carve_normalized.py`, `trazo_carve_sync_frames.py`) rellenan ahora el intervalo ocupado por fila. Reejecutados: normalizado IoU**.967830/.981036/.879439**,media.942768; sincronizado**.9007/.9672/.8275**,media.8985. Los resúmenes canónicos ya tienen los valores corregidos.
- **MED-04:** `trazo_dense_interior_landmarks.py` reserva y escribe el mismo vecino T3 frontal y de referencia de las semillas. Reejecutado: **970 interiores nuevos**(antes989);filtro deja**654 interiores válidos**,**medición918 filas**. Duplicados T3:0. Duplicados ref:1,`V05960`,entre `RTMW_SEED L00022` y `CONTOUR CL00145` previos por mapeo aproximado;no es interior nuevo y no se borró. `collisions_excluded=0`. TPS con918:mejor λ.0001,IoU.656927,651 flips;tampoco pasa.
- **MED-05:** `trazo_constrained_deform.py` ya no usa los umbrales de área no calibrados en la decisión; paso queda `flips==0 y IoU>=.6171`. Reejecutado:101 iter,56 flips→NO PASA.

Reauditoría `trazo_measurement_audit_postfix.py`: **6/6 comprobaciones de código verdaderas**;`AUDIT_MEDICION_20261222_POSTFIX.json/.md`. T3 SHA intacto. No valida R1–R7 ni convierte la base en aprobada.
