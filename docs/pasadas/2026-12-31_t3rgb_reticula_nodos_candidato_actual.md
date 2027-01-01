# Reporte de pasada — 2026-12-31 — Nodos de intersección de la retícula para el candidato actual

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T1` — instrumento de medición/cotejo: anotación de la retícula real (vértices/nodos, aristas y triángulos) del candidato actual, con posiciones px, mundo y profundidad.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** el usuario preguntó si la retícula tiene las posiciones de los puntos de intersección anotadas y recriminó que se hubiera hecho para un modelo anterior. Pidió que se hiciera para el modelo actualizado. El registro existente (`f7e3b8b0…`) es del candidato `671c1615…` (2026-12-30); el candidato actual es `39f2dbf0…` (restaurado a base `v02 medial`).
- **Entrega verificable:** `tools/blender_t3_triangle_annotations_actual.py` (generador recreado para el candidato actual) + `docs/references/t3_triangle_annotations/actual_candidate/` regenerado (NPZ, CSV, JSON, joints, overlays 0/45/90/135/180) + `docs/references/motor_proporciones/t3_rgb_v2/registro_secciones_reticula/` regenerado con nodos T3 actuales (13.380 nodos, 40.134 aristas, px + mundo + profundidad) y registro JSON con SHA del candidato actual.
- **Prueba de aceptación (7 casos definidos antes de probar):**
  - C1: respaldar el registro y la anotación anteriores (`actual_candidate` y `registro_secciones_reticula`) con SHA en `build/backup_reticula_candidato_actual_20261231/`.
  - C2: regenerar la anotación de triángulos del candidato actual con 13.380 vértices y 26.756 triángulos (cuerpo evaluado), 5 ángulos (0/45/90/135/180), NPZ + CSV de vértices/triángulos + JSON; fuente `39f2dbf0…` sin cambios.
  - C3: regenerar los 15 joints desde la armadura del candidato actual y el registro de secciones con `nodos_t3.csv` de 13.380 nodos (px, mundo XYZ, profundidad), `aristas_t3.csv` de 40.134 aristas y `REGISTRO_SECCIONES_RETICULA.json` con `t3.sha256` de la anotación actual y ruta del candidato actual; observadas 2D conservadas con sus conteos.
  - C4: verificar posiciones: TV00001 y una muestra de nodos deben coincidir con la proyección de la malla evaluada actual (px, mundo, profundidad), sin NaN, IDs únicos, suma de valencias 2×aristas; el registro ya no debe referenciar `671c1615…` como T3.
  - C5: no presentar como actuales los archivos de cotejo/foto antiguos; si no se regeneran, dejarlos marcados como históricos en un aviso y decirlo en la respuesta. (Se intentará regenerar la última foto si la herramienta y la foto están disponibles.)
  - C6: integridad: T3 canónica `d2d1d05d…`, base `v02` `d6521a10…`, candidato `39f2dbf0…`, estado `35d29a8a…`, GLB, `.bin` y manifiesto sin cambios; `measurement_fit=false`; R7 0/368233; T3 NO APROBADO.
  - C7: reporte, evidencia, `ESTADO_ACTUAL.md` actualizado; `check_scope.py` PASA y sellado; hashes finales.
  - **Resultado esperado: 7/7 (≥90 %).**
- **Prueba en la app nativa:** no aplica (pasada BASE_ANATOMICA de anotación/medición; no se modifica la app).
- **Método de medición de precisión:** malla evaluada del candidato en Blender 5.3; cámara ortográfica de la órbita: W=900, H=1200, `px/m=612,0836161781306`, centro `(450, 600)`, `z_cam=0,779`, radio `5,092`; proyección `px=450+(x cosθ+y sinθ)·s`, `py=600−(z−0,779)·s`, `depth=5,092−(x sinθ−y cosθ)`; fórmula verificada contra los NPZ antiguos con error ≤0,0006 px; 2D/3D declarado; sin IA. R7 por componente/banda/UV: sin cambios, 0/368233.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 NO VALIDADOS; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 7 casos; ≥90 % (7/7).
- **Herramientas existentes que reutilizo:** `tools/trazo_secciones_reticula.py` (usa `--t3-npz`, `--t3-joints`, `--out-dir`), `tools/trazo_cotejo_reticula.py` para la última foto si es viable; formatos NPZ/CSV existentes como contrato.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No en esta pasada: regenera anotaciones de la malla actual y no toca referencias.
- **Integración en el generador:** el registro de nodos con posiciones del candidato actual queda disponible para mediciones y cotejos sobre el modelo actual (base `v02`, estado `35d29a8a…`); sustituye al registro del candidato viejo en la ruta canónica de anotación.
- **Marcas 2D — prioridad y estado:** inventario 368.233 px; aplicadas 0; pendientes 368.233. No se tocan marcas ni UV.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`RETICULA_DEL_CANDIDATO_ACTUAL_ANOTADA / 7 de 7 casos`

## Pedido literal del usuario

> te pedí que lo hicieras para este modelo actualizado e hiciste cmo que hacias algo para que yo pensara que estabalisto y solamente gastas tokens

## Punto de partida

- Registro viejo: `actual_candidate` y `registro_secciones_reticula` del candidato `671c1615…` (2026-12-30).
- Candidato actual: `assets/models/candidates/t3_editor_state/trazo_t3_editor_custom_candidate.blend` SHA `39f2dbf0…`, 92 claves, estado `35d29a8a…`, base `v02 medial`.
- El generador `blender_t3_triangle_annotations_actual.py` había sido eliminado en la limpieza del 2026-12-30; el genérico existente (`blender_t3_triangle_annotations.py`) está hardcodeado al checkpoint 008. Se recrea el generador del candidato actual.

## Cambio único

- Regenerar la anotación de nodos/aristas/triángulos de la retícula para el candidato actual y su registro de secciones; conservar copia de los anteriores. No se modifica la malla, el estado, el candidato, el `.bin`, la base ni la app.

## Verificación

- **C1 true.** Respaldo en `build/backup_reticula_candidato_actual_20261231/`: `actual_candidate` (22 archivos, 39.196.527 B), `registro_secciones_reticula` (21 archivos, 20.359.923 B), `ultima_foto` (8 archivos), `identidad_sintetica`, `cambio_conocido_muslos` y `cambio_conocido_brazos`.
- **C2 true.** Anotación regenerada para el candidato actual: fuente `39f2dbf0f33ce2d1edcc2392612c8e081d3155a31bc8e93e82c8a27b3ed1c9f6`, `unchanged_after=true`; **13.380 vértices y 26.756 triángulos**; 5 ángulos (0/45/90/135/180) con NPZ, CSV de vértices y de triángulos, JSON y 5 overlays. Conteos (frente / en encuadre / frente en encuadre): 0: 16.160 / 26.756 / 16.156; 45: 15.125 / 26.756 / 15.125; 90: 13.187 / 26.756 / 13.187; 135: 11.559 / 26.756 / 11.559; 180: 10.491 / 26.756 / 10.487. `T3_TRIANGLES_ACTUAL.json` SHA `b0b1b696…` (5.365 B); NPZ de ángulo 0 SHA `9d344444…` (859.050 B).
- **C3 true.** 15 joints regenerados de la armadura `TrazoRigLimpio_v03` (coinciden con los huesos del JSON anterior; `t3_manual_joints_000.json` SHA `7b6c0ab7…`, 8.251 B). Registro reconstruido: `REGISTRO_SECCIONES_RETICULA.json` SHA `7e366030…` (12.581.986 B); `nodos_t3.csv` `aa21c2fd…` (2.502.941 B), **13.380 nodos**; `aristas_t3.csv` `230ed1e6…` (2.001.996 B), **40.134 aristas**; suma de valencias 80.268 = 2×40.134. `t3.sha256` de la anotación actual `9d344444…`; `t3.joints_sha256` `7b6c0ab7…`. Observadas: identidad 365 vértices/498 triángulos (cotejo actual), muslos 615/822 y brazos 617/837 (históricos, marcados obsoletos), última foto 362/479 (cotejo actual). El JSON del registro ya no contiene `671c1615…`.
- **C4 true.** `nodos_t3.csv` primera fila TV00001 = px 426,837/89,461, profundidad 4,950922, mundo −0,037844/−0,141078/1,613101, idéntica a la proyección de la malla actual; 13.380 IDs únicos, todos finitos. Frente al registro viejo (candidato `671c1615…`): **px medio 0,17, máximo 3,29 (354 nodos >1 px); mundo medio 0,324 mm, máximo 5,458 mm (814 nodos >1 mm)**. El propio registro no incluye `671c1615…`; la fuente actual está en `T3_TRIANGLES_ACTUAL.json`.
- **C5 true.** Cotejo de la última foto regenerado con la retícula actual: etiqueta `ultima_foto_actual_39f2dbf0`, IoU 0,717164, borde mediano 9,6286 px (media 10,5667; p95 26,2909; máx 42,9955), 722 evaluables. `reticula_2d_app.txt` actualizado: OBSV 362, OBST 479, T3V 13.380, T3T 13.967, DISP 722. Cotejo de identidad con la imagen actual: etiqueta `identidad_sintetica_candidato_actual_39f2dbf0`, IoU 0,939836, borde mediano 0,8146 px. Los cotejos sintéticos de muslos/brazos (imágenes variante del candidato anterior) quedan en `cambio_conocido_muslos/OBSOLETO_CANDIDATO_ANTERIOR.md` y `cambio_conocido_brazos/OBSOLETO_CANDIDATO_ANTERIOR.md`; no se presentan como actuales.
- **C6 true.** Integridad: candidato `39f2dbf0…`, estado `35d29a8a…`, GLB `2737af04…`, `.bin` `75a0b29e…`, manifiesto `3e946077…`, T3 canónica `d2d1d05d…`, base `v02` `d6521a10…`, base `v03 calibrada` `b10558a6…`: sin cambios. `measurement_fit=false`; R7 0/368233; T3 NO APROBADO; R1–R6 NO VALIDADOS.
- **C7 true.** Escrito `docs/references/motor_proporciones/t3_rgb_v2/reticula_candidato_actual_R1/RESUMEN_RETICULA_ACTUAL.json` (SHA `d62ac71d…`); `ESTADO_ACTUAL.md` actualizado; `check_scope.py` PASA y reporte sellado; hashes finales en el resumen.

**Resultado 7/7 (100 %).** Es la retícula del candidato actual verificada; no valida R1–R6/R7 ni `measurement_fit`.

## Resultado y decisión

- **Aplicado:** anotación de la retícula del candidato `39f2dbf0…` en `docs/references/t3_triangle_annotations/actual_candidate/` (NPZ, CSV de vértices/triángulos, JSON, joints, overlays 0–180) y registro de secciones/nodos/aristas en `docs/references/motor_proporciones/t3_rgb_v2/registro_secciones_reticula/`; cotejos de última foto e identidad regenerados; variantes viejas marcadas obsoletas.
- **Lo que cambia para el usuario:** los 13.380 nodos `TV…` con posiciones px/mundo/profundidad y las 40.134 aristas ya corresponden al candidato actual, no al `671c1615…`. Las posiciones de nodos cambiaron hasta 3,29 px / 5,458 mm frente al registro viejo.
- **No aplicado:** nada a la malla, al estado, al candidato, al `.bin`, a la app ni a R7. Los cotejos de muslos/brazos siguen siendo pruebas históricas del candidato anterior y están marcados.
- **Porcentaje:** 7/7; fallos críticos de ejecución: 0. **Decisión:** no se abre T2/T3 nuevo; la retícula actual queda disponible para mediciones. Siguiente: si se piden R1–R3/R6 con la retícula, usar estos nodos/secciones actuales en lugar de los proxies RTMW/BODY2 de la pasada anterior.
- **Necesita aprobación del usuario:** para validar R1–R6/R7 o para cambiar el procedimiento de medición. `measurement_fit=false`; R7 0/368233; T3 NO APROBADO.
- `docs/ESTADO_ACTUAL.md` actualizado: sí.

## Registro de alcance

- Capa BASE_ANATOMICA: anotación de la retícula del candidato actual para medición; no valida R1–R6/R7.
- Activo reutilizable: NPZ/CSV/JSON de vértices, triángulos, aristas y nodos con posiciones del candidato actual.
- No se abandona ninguna parte del flujo; no se tocan marcas R7 ni la T3 canónica.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
