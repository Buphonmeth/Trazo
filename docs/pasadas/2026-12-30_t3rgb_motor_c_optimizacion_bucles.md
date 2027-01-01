# Reporte — 2026-12-30 — revisión de la optimización de `motor_t3_eval` (bucles de shape keys)

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — motor en C; optimización de la evaluación de shape keys y skinning.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario:** «@C:\Users\Jesus\Desktop\optimizacion.txt revisa esta optimizacion del codigo». El archivo propone invertir los bucles de shape keys (k fuera, v dentro) y multiplicar por el inverso del peso en vez de dividir.
- **Entrega verificable:** revisión de correctitud y rendimiento; si procede, aplicar la optimización a `app/src/main/c/motor_t3.c`, recompilar y comparar contra la implementación anterior con el mismo binario del modelo y el selftest de la app.
- **Prueba de aceptación:** (1) `MOTOR_T3_PASS` y errores del selftest equivalentes a la versión anterior; (2) comparación A/B de la función antigua y la optimizada sobre los mismos datos (diferencia numérica máxima y tiempo); (3) el binario de la app compila.
- **Herramientas que reutiliza:** `motor_t3.c/.h`, `t3_modelo_motor_v1.bin`, `motor_t3_autotest`.
- **Resultado de la puerta:** PASA.
- **Prueba en la app nativa:** el selftest de la app ejecuta `motor_t3_autotest` con la función optimizada. Sin cambios de UI.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. Candidato actual `68704706…`; estado `35d29a8a…`; esta pasada no los modifica.

## Resultados

- **Revisión de correctitud:** la optimización es correcta. Invierte los bucles de shape keys (k fuera, v dentro), inicializa `out` con `rest`, cachea la matriz `mesh_mw`, usa `restrict` y sustituye 3 divisiones por 1 recíproco y 3 multiplicaciones. La suma por vértice conserva el orden k=1..n-1; el resultado numérico solo cambia por redondeo de coma flotante (máx. 1,192e-7 en la comparación A/B). Los pesos y la máscara se comportan igual.
- **Condición de `restrict`:** `out` no debe solapar `m->rest`, `m->key_deltas` ni los demás buffers del modelo. Los llamadores actuales (`motor_t3_eval_kept` con buffer temporal y el autotest) lo cumplen; si en el futuro se pasa `out == rest` sería comportamiento indefinido. El fragmento no incluía `motor_t3.h`; se añadió `<stddef.h>` y se mantuvo la cabecera.
- **Aplicada a `app/src/main/c/motor_t3.c` SHA `7d9c17bf…`.** Compilación RC0 y selftest de la app: `MOTOR_T3_OK verts=19158 tris=36972 keys=92 bones=163 kept=13380 skin_k=8 skin_norm=1`; `MOTOR_T3_VERIFY actual_m=4.768e-07 dose_m=4.768e-07 proj_px=0.000183 proj_py=0.000832`; `MOTOR_T3_DOSE key=57 name=measure-thigh-circ-incr old=0.226291 new=0.476291`; `MOTOR_T3_PASS`; `selftest OK: 54 fotogramas`.
- **Benchmark A/B** (`build/bench_motor_t3.c`, gcc `-O2`, misma máquina, 300 iteraciones, estado actual del modelo, función antigua copiada antes de cambiar): 7,10 ms → 2,25 ms (**3,16×**) y segunda pasada 7,02 ms → 2,28 ms (**3,08×**). Diferencia máxima de salida 1,192e-7. El tiempo del evaluador baja de ~7 ms a ~2,3 ms; el resto del motor (carga del binario, etc.) no cambia.
- **App:** compilada e instalada `dist/AvatarTrainingSuite.exe` `169b44cf1824af57c7ca55e406305d51059dab15f14f7deea6994f0a05210f18` (anterior `d4502867…` en `.viejo9-20261230`); no estaba abierta al instalar. Sin cambios de UI.
- **No se tocó** el candidato `68704706…` ni el estado `35d29a8a…`.
- **Optimizaciones que quedan (no aplicadas):** evaluar solo los 13.380 vértices de `body` compactando arrays (≈30 % menos trabajo), evitar la división por `wsum` cuando el exportador ya normaliza (`flags&1`), y usar `memcpy` para inicializar `out` (el compilador probablemente ya lo hace). SIMD queda a cargo del autovectorizador de GCC con `-O2`.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
