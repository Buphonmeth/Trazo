# Reporte — 2026-12-30 — T3-RGB: primera pieza del motor en C (modelo T3, morphs, skinning, proyección)

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — base del motor de proporciones; primera pieza en C dentro de la app.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario:** «pues construye eso y me muestras el codigo porque si se programar en C». Primera pieza: cargar en C el T3 (malla, shape keys, rig), evaluar una dosis de morph y proyectar con una cámara, sin Python en el camino de medición.
- **Entrega verificable:** `tools/blender_motor_t3_export.py` genera desde Blender un binario `assets/models/motor/t3_modelo_motor_v1.bin` (malla 19.158 vértices, 36.972 triángulos, 92 shape keys, 163 huesos, pesos de piel top-8, 13.380 vértices del grupo `body`, referencias evaluadas actual/dosis y de proyección). `app/src/main/c/motor_t3.c/.h` los carga en C, evalúa shape keys + skinning lineal + máscara y proyecta en ortográfica; el selftest de la app lo ejecuta y verifica contra Blender. Sin Python en tiempo de ejecución de medición.
- **Prueba de aceptación:** (1) conteos C = Blender (19.158 / 36.972 / 92 / 163 / 13.380); (2) geometría evaluada en C = Blender en estado actual (error ~0); (3) geometría con una dosis de shape key conocida en C = Blender (error ~0); (4) proyección C = anotación de la órbita 0 (error ~0 px); (5) `MOTOR_T3_OK` en el selftest de la app.
- **Prueba en la app nativa:** el binario de la app compila con `motor_t3.c`; el selftest sin ventana carga el modelo y ejecuta las verificaciones. Sin cambios de UI.
- **Resultado de la puerta:** PASA.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; no se toca estado ni blend.

## Método

- Exportación en Blender de solo lectura: Basis y deltas de las 92 shape keys; triángulos completos; pesos por vértice de los grupos de huesos (máximo 8, se comprueba si Blender normaliza); matrices de deformación de los 163 huesos en la pose guardada; máscara del modificador `Hide helpers` (grupo `body`, 13.380 vértices); cámara ortográfica de la órbita 0 y referencias.
- En C: `p = Basis + Σ valor_k · delta_k`; luego skinning lineal con las matrices de hueso; después máscara `body`; proyección ortográfica con ejes derecha/arriba.
- Verificación: comparar con el vector evaluado por Blender (actual y con una dosis) y con las anotaciones `angle_000` de px.

## Resultados

- **Candidato exportado:** `trazo_t3_editor_custom_candidate.blend` SHA **`68704706d99a647f42c0322636ee77d20639ec6dec29b2bdbe0a5f11dd77fb06`** (mtime 07:19:07; cambió después de las anotaciones `angle_000` de 06:25, que eran del candidato `671c1615…`; el cambio vino de una medición de foto aplicada desde la app a las 07:19, no de esta pasada). Estado actual `EDITOR_TAMANO_STATE.json` `35d29a8a…`. La exportación no escribió el blend.
- **Binario del modelo:** `assets/models/motor/t3_modelo_motor_v1.bin` SHA `ee135d3d26af4ccfdfdc6ac7f10226be36d3ffed5aac30e338deca5c33fb9b2d`, 23.207.810 bytes; manifiesto `T3_MODELO_MOTOR_V1.json` `6e254543…`; exportador `tools/blender_motor_t3_export.py` `727ce68e…`.
- **Conteos exportados:** 19.158 vértices, 36.972 triángulos de la malla completa, 92 shape keys (Basis + 91 deltas), 163 huesos, máximo 8 influencias de hueso por vértice, 13.380 vértices del grupo `body` (modificador `Hide helpers`, `VERTEX_GROUP body invert=False`).
- **Skinning:** con pesos sin normalizar el error contra Blender es 3,213e-4 m; normalizados 7,83e-7 m. Blender normaliza; se exportan normalizados (`flags=1`). Modificador Armature: grupos de vértice, sin envolventes, sin preservar volumen (lineal).
- **Dosis conocida:** shape key 57 `measure-thigh-circ-incr`, de 0,2262905985 a 0,4762905985; desplazamiento máximo en Blender 5,30 mm. Restaurar el valor deja el error en 0.
- **Proyección:** referencia recalculada con `world_to_camera_view` de Blender sobre la malla evaluada actual (la anotación vieja `angle_000` no se usa como verdad: es de otro estado del candidato). Fórmula analítica vs Blender: 0,000545 px. Cámara ortográfica órbita 0: posición (0, -5,092, 0,779), derecha (1,0,0), arriba (0,0,1), 900×1200, 612,0836 px/m.
- **Motor C:** `app/src/main/c/motor_t3.c` SHA `3eaf3089…` (10.011 bytes), `motor_t3.h` `bfad9a20…`. Carga el binario, evalúa shape keys + skinning lineal + máscara `keep` + proyección ortográfica; sin llamadas a Python. Añadido a `CORE_FILES` en `tools/build_win.py` (`3e9658b2…`). `main_win32.c` (`fb834e6d…`) lo ejecuta en modo selftest.
- **Salida real del selftest de la app (C):**
  - `MOTOR_T3_OK verts=19158 tris=36972 keys=92 bones=163 kept=13380 skin_k=8 skin_norm=1`
  - `MOTOR_T3_VERIFY actual_m=4.768e-07 dose_m=4.768e-07 proj_px=0.000183 proj_py=0.000771`
  - `MOTOR_T3_DOSE key=57 name=measure-thigh-circ-incr old=0.226291 new=0.476291`
  - `MOTOR_T3_PASS`
  - `selftest OK: 54 fotogramas, 1520x1000, 1520.0 dp`
- **App:** compilada RC0 con `motor_t3.c`; instalada `dist/AvatarTrainingSuite.exe` SHA `d450286781e63e3f62af8328bd76ec5fe79a9efe0ac33f27b7a95b5801e314d9`; anterior `170e3f5f…` en `.viejo8-20261230`. No estaba abierta al instalar.
- **Lo que es y lo que no:** es la base del motor en C: malla, morphs, rig, evaluación y proyección verificadas contra Blender. Todavía no hay cámara/pose estimada, correspondencias, dosis desde la retícula, rerender ni rollback; la UI aún no llama a `motor_t3`. Python solo se usa en el exportador de datos (dentro de Blender), no en la medición. T3 NO APROBADO; measurement_fit=false; R1–R6 no validados; R7 0/368233.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
