# Reporte — 2026-12-30 — T3-RGB: retícula de triángulos reales sobre el modelo actual de la app

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama T3-RGB — anotación/visualización de la malla triangular real del candidato.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario:** «¿nunca hiciste la retícula con triángulos en el modelo 3D?». Existían anotaciones de triángulos del antiguo checkpoint 008 y de `clean_front`, pero **ninguna sobre el candidato actual de la app** ni botón en la app para verlas.
- **Entrega verificable:** `tools/blender_t3_triangle_annotations_actual.py` que anota la malla evaluada real del candidato actual (13.380 vértices visibles, 26.756 triángulos) y proyecta sus triángulos a la cámara de las vistas orbitales (0°, 45°, 90°, 135°, 180°); CSV de vértices y triángulos, NPZ, JSON por ángulo y resumen; overlays `t3_triangles_overlay_*.png` sobre los renders reales; botón en la pestana Resultado T3 que abre la carpeta de las 5 vistas; app reconstruida e instalada.
- **Prueba de aceptación:** (1) las anotaciones y overlays se generan sobre el candidato actual sin modificar el blend fuente; (2) la proyección coincide con el render en frontal y perfil; (3) los 5 ángulos existen con conteos de vértices/triángulos y frentes visibles; (4) la app compila y el selftest pasa; (5) el botón abre la carpeta de la retícula.
- **Prueba en la app nativa:** no se hace clic con CUA; se verifica por compilación/selftest y por la carpeta de imágenes accesible desde el botón.
- **Método de medición:** Blender 5.3, malla evaluada del candidato (shape keys + armadura + MASK de helpers), cámara ortográfica del candidato en las posiciones de las órbitas, `world_to_camera_view`; overlay PIL con triángulos front-facing e in-frame. El blend fuente se abre en solo lectura (hash antes/después).
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. La retícula es la malla real del candidato, no una correspondencia con la foto ni validación anatómica.
- **Herramientas existentes reutilizadas:** `tools/blender_t3_triangle_annotations.py` (checkpoint_008), `tools/trazo_triangle_overlay.py`, renders orbitales `docs/media/3d/candidates/t3_editor_state/orbit/turn_*.png`, candidato `assets/models/candidates/t3_editor_state/trazo_t3_editor_custom_candidate.blend`, `app/src/main/c/screens_modules.c`, `tools/build_win.py`.
- **¿Usa relieve/hull/marcas de la elfa?** No. **Marcas 2D:** no se tocan.
- **Resultado de la puerta:** `PASA` tras `tools/check_scope.py`.

## Estado en una línea
`RETICULA_TRIANGULOS_REAL_SOBRE_CANDIDATO_ACTUAL / 5_VISTAS / BOTON_EN_APP`

## Diagnóstico
- Las anotaciones de triángulos existentes eran del checkpoint 008 antiguo (`docs/references/t3_triangle_annotations/checkpoint_008_front/`) y de la base `clean_front`; el candidato actual de la app (`trazo_t3_editor_custom_candidate.blend`) no tenía ni anotaciones ni overlay ni acceso en la UI.
- El candidato tiene 19.158 vértices en la malla completa; con el MASK de helpers aplicado (lo que se renderiza) quedan 13.380 vértices visibles y 26.756 triángulos.

## Ejecución y resultados
- **Anotación actual:** `tools/blender_t3_triangle_annotations_actual.py` SHA `6a128762…19c27e` (nuevo) ejecutado con Blender 5.3 sobre el candidato (`671c1615…74ee0`, intacto: `source_unchanged=true`). Ángulos 0°, 45°, 90°, 135°, 180°: 13.380 vértices TV… y 26.756 triángulos TT… anotados por ángulo, con `front_facing`, `in_frame`, área, perímetro, profundidad y mundo; CSV de vértices y triángulos, NPZ y resumen `T3_TRIANGLES_ACTUAL.json` SHA `ee656252…61e93d` en `docs/references/t3_triangle_annotations/actual_candidate/`. Caras frontales en encuadre (sin degeneradas): 16.158 / 15.126 / 13.188 / 11.557 / 10.481 para 0°/45°/90°/135°/180°.
- **Overlays:** `tools/trazo_triangle_overlay.py` SHA `6361947b…3edbd9a` ampliado con `--label` y alfa de línea; generados `t3_triangles_overlay_000.png` (13.973 triángulos dibujados; SHA `6f6b2370…07967532`), `_045` (13.267), `_090` (11.584; SHA `928e4904…f50711c`), `_135` (10.288), `_180` (9.262). Revisión visual: la malla triangular cae sobre el cuerpo real en frontal y perfil (incluye la corrección de la curva del pecho); no hay desplazamiento respecto al render.
- **App:** `screens_modules.c` añade en la pestaña Resultado T3 el botón «Retícula de triángulos 3D · malla real del candidato (5 vistas)», que abre la carpeta de overlays. Compilado RC0 y selftest OK; instalado en `dist/AvatarTrainingSuite.exe` SHA **`03e8cef962f666b49ffc958d1e3769302db90766603b72ed4ded12ae7dbd7900`** (el anterior queda `.viejo4-20261230`). La app estaba abierta al instalar (el proceso sigue con el binario anterior): hay que cerrarla y abrirla una vez para ver el botón. La ruta usa `open_folder` relativa a la raíz del proyecto.
- **Límites:** la retícula es la malla real del candidato actual y su proyección 2D; no crea correspondencias con fotos, no es validación anatómica ni estética; T3 sigue **NO APROBADO**; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
