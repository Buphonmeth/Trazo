# Reporte — 2026-12-30 — optimización en C: cuerpo compacto (13.380 vértices) y sin normalización redundante

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — motor en C; evaluación compacta de shape keys y skinning.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario:** «optimizalo» (tras la lista de optimizaciones opcionales: compactar a los 13.380 vértices de body, omitir normalización si los pesos ya vienen normalizados y usar `memcpy` para `rest`).
- **Entrega verificable:** `motor_t3.c/.h` refactorizados: núcleo `eval_stream` único para malla completa y cuerpo compacto; al cargar se construyen `body_rest`, `body_key_deltas`, `body_skin_idx`, `body_skin_w` de los 13.380 vértices; `motor_t3_eval_kept` evalúa directo sobre ellos sin buffer temporal ni copia de máscara; se usa `memcpy` para inicializar `out`; los pesos normalizados (`flags&1`) se usan tal cual sin dividir por `wsum`.
- **Prueba de aceptación:** (1) `MOTOR_T3_PASS` en el selftest de la app; (2) error frente a Blender igual o menor; (3) benchmark frente a la optimización anterior (full + máscara) y frente a la versión original; (4) binario de la app compilado.
- **Herramientas que reutiliza:** `motor_t3.c/.h`, `t3_modelo_motor_v1.bin`, `motor_t3_autotest`, `build/bench_motor_t3_v2.c`.
- **Resultado de la puerta:** PASA.
- **Prueba en la app nativa:** selftest de la app (sin ventana) ejecuta `motor_t3_autotest` con la evaluación compacta; sin cambios de UI.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; candidato `68704706…` y estado `35d29a8a…` sin tocar.

## Resultados

- **Código:** `app/src/main/c/motor_t3.c` SHA `0cd75a89…`; `motor_t3.h` `b16a9b18…`.
- **Evaluación:** `eval_stream` contiene el bucle de shape keys invertido (k fuera, v dentro) y el skinning; `motor_t3_eval` lo llama con la malla completa y `motor_t3_eval_kept` con los arrays compactos del cuerpo (13.380 vértices). El layout del binario no cambia; la compactación se hace una vez al cargar. Memoria adicional de los arrays compactos: ~14,7 MB; el binario del modelo sigue en 23.207.810 bytes.
- **Normalización:** el exportador ya normaliza los pesos (error 7,83e-7 m frente a 3,21e-4 m sin normalizar) y pone `flags&1`. El C ya no acumula `wsum` ni divide: usa los pesos tal cual. `any` distingue vértices con al menos un peso válido. La comparación con Blender en el selftest da **3,576e-7 m** (antes 4,768e-7 m).
- **Selftest C de la app:** `MOTOR_T3_OK verts=19158 tris=36972 keys=92 bones=163 kept=13380 skin_k=8 skin_norm=1`; `MOTOR_T3_VERIFY actual_m=3.576e-07 dose_m=3.576e-07 proj_px=0.000183 proj_py=0.000748`; `MOTOR_T3_DOSE key=57 name=measure-thigh-circ-incr old=0.226291 new=0.476291`; `MOTOR_T3_PASS`; `selftest OK: 54 fotogramas`.
- **Benchmark V2** (`build/bench_motor_t3_v2.c`, gcc `-O2`, 300 iteraciones, mismo binario del modelo; anterior = optimización de bucles completa + copia de máscara; nuevo = cuerpo compacto):
  - 2,5226 ms → 1,6422 ms (**1,536×**)
  - segunda pasada: 2,5578 ms → 1,6135 ms (**1,585×**)
  - diferencia máxima frente a la versión anterior: **3,576e-7 m** (solo por no dividir por la suma de pesos ya normalizados).
  - Frente a la función original de la primera pieza (7,10/7,02 ms medidos antes): 7,10 → 1,64 ms y 7,02 → 1,61 ms (≈4,3×), combinando ambas optimizaciones.
- **App:** compilada RC0 e instalada `dist/AvatarTrainingSuite.exe` SHA `d2a6a811cc28fdc6130aefbd816b91fdc15117f4f5d32821445cb3c8a6077bc0` (anterior `169b44cf…` en `.viejo10-20261230`); no estaba abierta al instalar. Sin cambios de UI.
- **Lo que sigue igual:** es la primera pieza (evaluación del modelo en C). No hay pose/cámara estimada, correspondencias, dosis desde la retícula, rerender ni rollback; la UI aún no usa `motor_t3`. T3 NO APROBADO; measurement_fit=false; R1–R6 no validados; R7 0/368233.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
