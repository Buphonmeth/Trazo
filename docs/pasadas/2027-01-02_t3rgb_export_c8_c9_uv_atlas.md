# Reporte de pasada — 2027-01-02 — Exportador C8/C9: atlas UV por triángulo y mapa de grupos de Mujer_Base_MPFB

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama T3-RGB; preparación de C8/C9 para R7.
- **Fase del PLAN_PRODUCTO:** `4` — pose, edición y comprobación externa.
- **Historia de usuario / objetivo:** el usuario aportó un exportador Blender + DLL C que debe volcar, en orden 1:1 con `MotorT3::tris`, el atlas UV por loop (`ti`, tres UV) y el grupo semántico dominante por vértice de `Mujer_Base_MPFB`, con binario y manifiesto verificable que incluya tabla de grupos, límites UV y SHA-256.
- **Entrega verificable:** `tools/trazo_uv_export_bridge.c` → `build/trazo_uv_export_bridge.dll`; `tools/trazo_export_c8_c9_wrapper.py`; `build/c8c9_test/trazo_uv_atlas_t3.bin`; `build/c8c9_test/trazo_uv_atlas_meta.json`; verificación C de alineación contra `m->tris`.
- **Prueba de aceptación (definida antes de probar):** (1) DLL compila con GCC; (2) el wrapper extrae 36.972 triángulos y 13.380 kept desde el `.blend` del candidato; (3) el orden de triángulos coincide con `m->tris` del bin T3 (verificado por hash); (4) las 26.756 caras del cuerpo tienen UV finitas, no colapsadas y en [0,1]; (5) el binario mide 24 + 36.972 × 28 = 1.035.240 B y su SHA-256 coincide con el manifiesto; (6) el manifiesto tiene la tabla de 142 grupos, C8/C9 estructurales y declara C10/R7 pendientes; (7) no cambian modelo, bin, manifiesto ni candidato. **7/7.**
- **Prueba en la app nativa:** no aplica en esta pasada; el exportador vive en Blender + DLL y se probó con Blender 5.3 headless sobre el candidato. La app no se recompiló (sigue `5D211EF5…`).
- **Método:** GCC directo para la DLL y el verificador C; Blender 5.3 headless para el wrapper. Todo el Python ejecutado corrió dentro de Blender (wrapper); no se usó Python externo para análisis, edición ni compilación.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 históricos retirados; R7 **0/368233**; ninguna base aprobada. Esta pasada **no hornéa marcas** ni declara C10/R7.
- **Herramientas existentes que reutilizo:** `assets/models/motor/t3_modelo_motor_v1.bin`, `T3_MODELO_MOTOR_V1.json`, `assets/models/candidates/t3_inferencia_R2/trazo_t3_inferencia_R2.blend`, `build/relieve_test/trazo_relieve_foto_kept.bin` (lista kept→original generada desde `body_index`).
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No.
- **Integración en el generador:** el atlas permite al futuro baker UV (C10) mapear un impacto `(ti, w0, w1, w2)` a `(u,v) = Σ w·uv`; y el mapa de grupos permite auditar por grupo.
- **Marcas 2D — prioridad y estado:** no se aplican en esta pasada; R7 0/368233.
- **Resultado de la puerta:** `PASA` por revisión manual. No se ejecutó `tools/check_scope.py` por la prohibición de Python externo.

## Estado en una línea

`ENTREGABLE_PARCIAL_NO_APROBADO` — exportador C8/C9 estructural integrado, alineado con `m->tris` y con SHA-256; C10/R7 siguen pendientes.

## Pedido literal del usuario

> Here's the exact, two-part exporter (Blender wrapper + native C DLL) to export the UV atlas (C9) and semantic group map (C8) of Mujer_Base_MPFB in strict index alignment with your MotorT3 binary (m->tris and m->kept_to_orig). … [formato de triángulo-loop, DLL C y wrapper Blender; manifiesto con C8/C9/R7].

## Punto de partida y adaptación crítica

- El bin T3 actual tiene **36.972 triángulos**, **19.158 vértices**, **13.380 kept** (manifiesto `T3_MODELO_MOTOR_V1.json`).
- `MotorT3` no expone un campo llamado `kept_to_orig`; tiene `body_index` (original→kept). La lista kept→original usada es la inversa, ya generada desde `body_index` en la pasada de relieve (`build/relieve_test/trazo_relieve_foto_kept.bin`). El wrapper valida además que esa lista coincida con el grupo de vértices `body` de la malla.
- **Corrección de alineación:** el wrapper aportado triangulaba con `bmesh.ops.triangulate`. El exportador oficial `tools/blender_motor_t3_export.py` usa `mesh.calc_loop_triangles()` y `mesh.loop_triangles` (líneas 118–122). Se sustituyó bmesh por `mesh.loop_triangles` en el wrapper para garantizar el mismo orden y las mismas diagonales que `m->tris`. La coincidencia se verificó con un hash FNV-1a 64 del array de índices de triángulo.

## Cambio único

- **`tools/trazo_uv_export_bridge.c`** (DLL `build/trazo_uv_export_bridge.dll`):
  - Mantiene el formato pedido: cabecera de 24 B (`magic TZUV`, versión 1, `n_tris`, `n_kept_verts`, `valid_uv_tris`, `out_of_bounds_uvs`) y registros de 28 B (`uv[6]`, `sem_group_id`, `flags`).
  - Calcula grupo de triángulo por mayoría de los tres vértices; marca `is_body` si los tres son kept; exige UV finitas, dentro de `[-1e-4, 1+1e-4]` y área UV no nula para contar una cara como válida.
  - Calcula `tri_order_fnv1a64` del array `tri_verts`, SHA-256 del binario (BCrypt) y escribe manifiesto JSON con conteos, límites UV, hash, tabla de 142 grupos y banderas.
  - La firma añade `group_names`/`n_groups` para volcar la tabla de grupos que exige el manifiesto.
  - Devuelve 0 si C8 y C9 estructurales están bien, 1 si se exportó con alguna bandera falsa y negativo si hay error de entrada/escritura.
- **`tools/trazo_export_c8_c9_wrapper.py`:**
  - Carga la lista kept, construye `vert_is_kept`, grupo dominante por vértice y nombres de grupos (blob NUL), extrae `uv[6]` por loop con `mesh.loop_triangles` y llama a la DLL. Sin bmesh.
  - Valida que `kept_bin` tenga el tamaño correcto, sin duplicados ni índices fuera de rango, y que coincida con el grupo `body`. Valida también que ningún vértice kept tenga grupo 0.
  - CLI: `blender -b <blend> --python tools/trazo_export_c8_c9_wrapper.py -- --kept <kept.bin> --out-bin <bin> --out-json <json>`.
- **`build/verify_uv_atlas.c`:** verificador C que carga el bin T3, calcula FNV-1a 64 sobre `m->tris`, lee la cabecera del atlas y comprueba conteos, tamaño y hash de orden.
- **No se modifica** `tools/trazo_marks_v2.py` en esta pasada: su C9 actual exige una imagen de marcas ya transferida y cobertura ≥98 %; el atlas estructural que aquí se exporta **no sustituye** esa prueba. El manifiesto deja `C10_real_base3d_coverage_ge_98=false` y `R7_marks_applied=false`.

## Verificación

- **Compilación de la DLL:** GCC directo con `-lbcrypt`; RC0. `build/trazo_uv_export_bridge.dll`, 53.276 B, SHA `716862A0…`.
- **Exportación en Blender 5.3 headless** sobre `assets/models/candidates/t3_inferencia_R2/trazo_t3_inferencia_R2.blend`:
  - `TRAZO_C8_C9_EXPORT_RC 0`.
  - `n_tris_total=36972`, `n_tris_body=26756`, `n_verts=19158`, `n_kept_verts=13380`.
  - `valid_uv_tris=26756`, `out_of_bounds_uvs=0`.
  - `uv_bounds`: `min_u=0.00920800`, `max_u=0.99351501`, `min_v=0.00960700`, `max_v=0.97385597` (todo en [0,1]).
  - `body_verts_with_group0=0`; tabla de **142** grupos de vértice.
  - Binario `trazo_uv_atlas_t3.bin`: 1.035.240 B; SHA-256 `699889C4906972F798628AB4B79248A386E99D3B80FDAC030D348921AC8CA516`, idéntico al manifiesto.
- **Alineación exacta con `m->tris`:** `VERIFY_UV model_tris=36972 model_kept=13380 model_fnv=0x60ed6595373f5501 expected=0x60ed6595373f5501 atlas_tris=36972 atlas_kept=13380 valid_body_uv=26756 oob=0 atlas_bytes=1035240 result=PASS`. Log: `build/c8c9_test/verify.log`.
- **Manifiesto:** `C8_semantic_group_map_available=true`, `C9_uv_atlas_verified=true` (estructural; `C9_scope` aclara que no implica marcas R7), `C10_real_base3d_coverage_ge_98=false`, `R7_marks_applied=false`. SHA del binario verificado por PowerShell contra `bin_sha256`: `SHA_MATCH=True`.
- **Activos protegidos:** bin `9BA9C4E4…`, manifiesto `77883319…`, registro `44802A0A…`, candidato `B299A498…` sin cambios.
- **App:** no modificada; sigue `5D211EF5…`.

**Cumplimiento:** 7/7 de los casos definidos. No se horneó ninguna marca; R7 sigue 0/368233.

## Límites y siguiente paso

- El mapa de grupos exportado son los **vertex groups de MPFB/Trazo** (142: body, helpers, huesos), no los 6 grupos visuales de la capa R7. C8=true significa que el mapa por vértice/triángulo está disponible; la cobertura por los grupos visuales de R7 sigue siendo una comprobación distinta.
- El atlas UV es **geometría/UV estructural**, no un atlas de marcas. Para C10 hay que hornear los 368.233 píxeles de ref04 (y las partes ocultas que correspondan) en una textura UV de la malla real y verificar cobertura ≥98 %/100 % de inventario. Después hay que adaptar/ejecutar el auditor R7 para consumir este atlas; esa pieza no se hizo aquí.
- La tabla de grupos no convierte C8/C9 en aprobación anatómica ni en R7 cumplida. `measurement_fit=false`; T3 NO APROBADO.
- El binario y la DLL están en `build/` (ignorados por git); las fuentes versionadas son las que se citan.

## Evidencia

- DLL fuente: `tools/trazo_uv_export_bridge.c` SHA-256 `45E90490…`.
- Wrapper: `tools/trazo_export_c8_c9_wrapper.py` SHA-256 `0DC181D8…`.
- DLL: `build/trazo_uv_export_bridge.dll` SHA-256 `716862A0…`.
- Bin atlas: `build/c8c9_test/trazo_uv_atlas_t3.bin` SHA-256 `699889C4…`.
- Manifiesto: `build/c8c9_test/trazo_uv_atlas_meta.json`.
- Logs: `build/c8c9_test/blender_export.log`, `build/c8c9_test/verify.log`, `build/c8c9_test/build_verify.log`.
- Verificador C: `build/verify_uv_atlas.c`.

## Registro de alcance

- Capa PRODUCTO: preparación del atlas UV y mapa de grupos para R7/C10.
- Activo reutilizable: formato binario UV por triángulo-loop + manifiesto con SHA/FNV y tabla de grupos; límites UV; validación de alineación con `m->tris`.
- ¿Se abandonó alguna parte necesaria del flujo? No; C10/R7 y la integración del auditor quedan pendientes.
