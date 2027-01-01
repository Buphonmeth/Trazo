# Reporte de pasada — 2026-12-21 — Wireframe topológico triangulado según referencias

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T1` — Mesa de Base 3D / medición estandarizada de referencias.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «Quiero un wireframe real como las referencias que aporté: la retícula envolvente y el video triangulado. Debe seguir todos los contornos y curvas con muchos puntos de medición/topología, no un barrido horizontal ralo o una máscara disfrazada. El proceso debe estar en el protocolo y no hacerse a ciegas.»
- **Observación de referencias (revisión directa):**
  - `referencia_reticula_tresvistas_gemini_585025.png`: malla de cuadriláteros curvos que envuelve front/side/back; las líneas horizontales siguen busto/cintura/caderas y las longitudinales siguen brazos, torso y piernas; una malla densa recorre también pliegues de vestido/pelo.
  - `docs/media/3d/rig_ref_gemini/key_096_frontal.png` y frames 61–191 del video: topología **triangulada** de superficie; celdas alrededor de cabeza, cuello, pecho, abdomen, caderas, brazos y piernas; no es un barrido de filas ni solo un borde.
  - Mi salida v2 (401 filas horizontales + 9 columnas interpoladas) no tenía caras, vecinos, ni topología triangular; era insuficiente como wireframe. Se conserva solo como tabla densa de anchos/contornos.
- **Entrega verificable:** plan v3 `docs/references/WIREFRAME_MESH_PLAN.json`; `tools/trazo_wireframe_mesh.py` que construye por panel una malla triangular 2D dentro de la máscara usando vértices de todos los contornos, retícula densa de flujo, puntos de landmarks y medial/skeleton; verifica caras/aristas/vecinos, elimina triángulos fuera de la máscara y guarda NPZ (vertices/triangles/edges/boundary/valence) + JSON resumen + PNG overlay; `--all` para 16 paneles; integración automática tras TrazoWireDense en el botón único; TrazoReview con sección de malla topológica; protocolo §20.5/AGENTS.
- **Prueba de aceptación (casos definidos antes de probar):** **8 casos**:
  C1 plan v3 fija fuentes de vértices (contornos cada 2 px, grid denso v2, landmarks RTMW válidos, medial axis), reglas de triangulación/eliminación de caras fuera/filtros de aristas y definiciones de topología;
  C2 generador v3 produce en azul una malla con miles de vértices y caras trianguladas, aristas únicas, valencia y componentes; overlay visible;
  C3 verificación: todos los vértices/triángulos dentro de la máscara; no hay triángulos fuera; cada arista ≤2 caras; sin caras duplicadas; Euler/valencias reportados;
  C4 `--all` procesa 16/16 paneles; guarda NPZ/JSON/PNG; 0 errores o motivo;
  C5 integrado en el botón único (worker) con DB/estado/review; sin UI nueva;
  C6 TrazoReview muestra malla topológica y tablas de conteo; 
  C7 protocolo §20.5 reconoce v2 insuficiente y define v3 como wireframe real; límites: triangulación 2D de silueta observada, no anatomía interna ni malla 3D/R1–R6/R7, no reemplaza R7;
  C8 check_scope, tests/selftest; measurement_fit false, R7 0, T8 bloqueado.
  Éxito alto ≥90 % (8/8).
- **Prueba en la app nativa:** botón único existente dispara worker; verificación worker/estado/review y previews; ratón real sigue pendiente por CUA.
- **Método de medición de precisión:** por panel, máscara elegida (TrazoIntake adaptativo local) y escala fija del informe v1. Vértices: contornos remuestreados cada 2 px + grid denso v2 (401 filas×9 columnas/tramo) + landmarks RTMW válidos + puntos de medial axis; deduplicación fija; triangulación Delaunay local; se eliminan triángulos con centroide/midpoints fuera de la máscara y aristas mayores a umbral fijo. Sin red; RTMW caché local.
- **Medidas de la base:** base bloqueada por `measurement_fit=false`; R1–R6 no validados; R7 0 aplicadas. Esta pasada no valida la malla.
- **Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** Procesa los paneles de todas las referencias locales ya admitidas (incluidas poses de la elfa), no modifica la malla ni R7.
- **Integración en el generador (obligatoria):** malla topológica 2D de referencia en `docs/references/wireframe_mesh/`, enlazada a la DB y review para corregir la base.
- **Marcas 2D — prioridad y estado:** R7 sin cambios: 368 233 px inventariados, 0 aplicadas; la malla no sustituye R7.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 8 casos; umbral ≥90 % (8/8).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`MALLA_TOPOLOGICA_TRIANGULADA / 8 de 8` — 16/16 paneles, 114 944 vértices, 177 642 triángulos, 294 140 aristas; checks topológicos PASS; integrada al botón único; 2D, no validación R1–R6/R7.

## Pedido literal

> «no, otra vez no revisaste las referencias de los wireframes que te di e hiciste otra basura sin seguir el protocolo por hacer lo menos posible»

## Cambio único

- Wireframe topológico triangulado v3 desde contornos+flujo+landmarks, con caras/aristas/vecinos, integrado al botón único. v2 queda como capa de anchos/barrido; v1 como landmarks. No se modifica la malla ni se desbloquea la base.

## Resultado

## Resultado

- **C1** true: `docs/references/WIREFRAME_MESH_PLAN.json` v3.0, SHA-256 `570eba79…`: fuentes (contornos cada 2 px, grid v2, landmarks RTMW válidos, eje medial), dedupe 0.5 px, Delaunay 2D, filtros área≥0.5 px², centro/midpoints dentro de máscara, arista ≤8 % diagonal, dedupe triangles, chequeos de incidencia ≤2/no-manifold/valencia, ejes y límites explícitos.
- **C2** true: azul v3: **5 179 vértices, 8 341 triángulos, 13 606 aristas, 2 189 aristas de borde, 0 no-manifold**, 12 componentes, valencia media 5.254 (min2,max27). Todos los checks PASS; overlay con malla triangular y contornos resaltados. El NPZ se leyó con NumPy por defecto: se corrigió el guardado de rechazos para no usar arrays object.
- **C3** true: comprobaciones del azul: todos los vértices dentro de la máscara, todas las caras conservadas dentro (centro/midpoints filtrados), sin triángulos duplicados, aristas ≤2 caras, sin no-manifold, valencia mínima no nula. Se registran rechazos por motivo (área 1151, centroid outside 1001, midpoint outside 191, resto 0). `all_vertices_inside_mask` y `topology_checks_all_pass` true.
- **C4** true: `--all` procesó **16/16 paneles, 0 errores**: **114 944 vértices, 177 642 triángulos, 294 140 aristas, 55 354 aristas de borde**, checks topológicos PASS en todos; 16 NPZ + 16 PNG + 16 JSON + agregado `docs/references/wireframe_mesh/WIREFRAME_MESH_MEASUREMENTS.json`.
- **C5** true: `trazo_reference_db.py` ejecuta `trazo_wireframe_mesh.py --all` tras TrazoWireDense y antes de TrazoReview. `REFERENCE_DB.json` incluye `wireframe_mesh` con plan v3.0, panel_count 16, valid 16, vertices 114944, triangles 177642, edges 294140, topology_checks_all_pass true. Estado final: “Base lista: 12/12 referencias admitidas; wireframes: 16/16; malla densa: 16/16; malla topológica: 16/16”. Sin UI nueva.
- **C6** true: TrazoReview (9 557 481 bytes) añade sección `malla-topologica`: plan v3/SHA, totales, tabla por panel (vértices, triángulos, aristas, borde, no-manifold, componentes, checks) y 2 overlays embebidos; enlaces al plan y agregado. La capa v3 es la principal; v2/v1 quedan como auxiliares.
- **C7** true: protocolo §20.5 y AGENTS reconocen que v1 ralo y v2 de barrido no eran un wireframe topológico; definen v3 como triangulación 2D contorno-conforme obligatoria, con proceso, filtros, verificaciones y límites: silueta observada (ropa/pelo/pose), no anatomía interna/3D ni validación R1–R6/R7. No se afirma que las caras sigan pliegues internos que la máscara no ve.
- **C8** true: worker exit 0; scripts `trazo_wireframe_mesh.py`, worker y review compilan; 0 errores en DB; no se modificaron mallas/GLB/R7; evaluación final sigue bloqueada por `r7_marks`+`measurement_fit`; R7 0 aplicadas; T8 bloqueado. La app (sin cambio C necesario) ejecuta el worker actualizado. Ratón real pendiente por CUA.
- **Resultado 8/8 = 100 %** de la pasada. Se creó la capa topológica real (caras/aristas/vecinos/valencias/componentes) para 16 paneles; es un wireframe 2D de silueta para medir y corregir la base, no una malla 3D ni validación automática.
