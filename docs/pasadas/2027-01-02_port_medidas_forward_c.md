# Reporte de pasada — 2027-01-02 — Port a C de medidas: etapa 1, forward `J_COMPLETO_R2`

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3` (app nativa / motor de medidas). Es el inicio del port de lógica Python a C pedido por el usuario.
- **Fase del PLAN_PRODUCTO:** `4` — comprobación externa.
- **Historia de usuario / objetivo:** el usuario corrigió que no quería Python asíncrono ni mantenimiento cambiado, sino **pasar a C las partes que siguen en Python**. Se revirtieron los cambios asíncronos no deseados y se empieza el port por el traductor de medidas: [trazo_medidas_a_modelo.py](<../tools/trazo_medidas_a_modelo.py>).
- **Entrega verificable (etapa 1):** parser JSON propio en C (`trazo_json.h/.c`), carga y predicción del forward de medidas (`trazo_medidas_forward.h/.c`) y prueba GCC contra las predicciones ya guardadas del traductor Python. **No sustituye todavía a la app.**
- **Prueba de aceptación (definida antes de probar):** (1) compila con GCC sin errores ni warnings en los archivos nuevos; (2) el parser lee los JSON reales del forward, J_SENOS, apoyo y la propuesta existente; (3) carga 14 controles y 8 salidas de `J_COMPLETO_R2`; (4) añade `bust_width` desde `J_SENOS` (9 salidas totales); (5) usa `J_exploratorio` de apoyo para `lower_arm:right`; (6) predice las 9 salidas antes y después con error máximo < 1e-9 frente a las guardadas por el Python; (7) no se modifica la app ni se ejecuta Python en la prueba. **Cumplido.**
- **Prueba en la app nativa:** no aplica todavía; no se modificó la app instalada (`D29FFB6A…`). El módulo aún no está incluido en `CORE_FILES` ni llamado por ninguna pantalla.
- **Método:** GCC directo, sin Python. Prueba `build/test_forward_c.c` contra `docs/references/motor_proporciones/t3_rgb_v2/medidas_R1/TRADUCCION_MEDIDAS.json` como referencia de salida del traductor existente.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 históricos retirados; R7 0/368233.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No.
- **Integración en el generador:** pendiente. Esta etapa deja la base C; el traductor Python sigue siendo el que usa la app.
- **Marcas 2D — prioridad y estado:** no se horneó ref04; R7 0/368233.
- **Resultado de la puerta:** etapa técnica de port **PASA** en lo medido (parser, carga y forward). No se declara terminado el port ni cambiada la app; el objetivo mayor (sustituir el traductor Python en la app) sigue abierto. No se ejecutó `tools/check_scope.py` por la prohibición de Python externo.

## Estado en una línea

`PORT A C — ETAPA 1/…` — parser JSON y forward `J_COMPLETO_R2`/`J_SENOS`/apoyo portados y verificados contra Python (error máximo 5,55×10⁻¹⁷ en 9 salidas); el traductor Python sigue en uso; app instalada `D29FFB6A…` sin cambios.

## Nota de corrección de rumbo

Antes de esta pasada se probó a hacer asíncrono el refresco de estado, sacar el mantenimiento automático de Módulos y lanzar en segundo plano la exportación de jiggle. El usuario aclaró que no había pedido eso, sino **pasar el Python a C**. Esos cambios se revirtieron con `git checkout` (`screens_modules.c`, `menu_modules.c`) y la app instalada se restauró desde `dist/AvatarTrainingSuite.exe.viejo72-20270102` a `D29FFB6A1469E765870865B053C7E10D57FF2C5699EFC8C8AFF5CCC1BA40E42B`. No quedó nada de aquel cambio en el código ni en la app.

## Cambio único (port, etapa 1)

- **`app/src/main/c/trazo_json.h` / `.c`**: parser JSON mínimo, sin dependencias externas, con objetos, arreglos, cadenas (escapes y `\uXXXX` BMP), números, booleanos, null, lectura desde archivo, acceso por clave/índice y liberación recursiva.
- **`app/src/main/c/trazo_medidas_forward.h` / `.c`**:
  - `trazo_mf_load(root, &model, err, cap)` carga `forward_R2/forward_completo_R2/J_COMPLETO_R2.json`: 14 predictores, dosis baseline y salidas con `baseline_observado`, `sesgo_medio_ofat`, `confianza_modelo` y `J` por control.
  - Si existe `forward_senos/J_SENOS.json`, añade la salida `bust_width` con su baseline, sesgo, confianza y `J` propios; total 9 salidas.
  - Si existe `APOYO_EXPLORATORIO_FORWARD_R2.json`, aplica `J_exploratorio` sólo a salidas cuyo `J` principal es todo cero y cuyo apoyo tenga exactamente el conjunto de 14 controles; en el caso real es `lower_arm:right`.
  - `trazo_mf_predict()` calcula `baseline_observado + sesgo + Σ J[c]·(x[c]−baseline[c])`.
  - No incluye todavía simetría bilateral, pesos, solver, salida de propuesta, perfil 2D ni aplicación.
- **No se toca:** app instalada, `screens_*.c`, menús, `tools/build_win.py`, scripts Python ni datos del modelo. El módulo todavía no está compilado en la app; sólo en la sonda.

## Verificación

- **Compilación GCC directa (`-std=c11 -O2 -Wall -Wextra`):** RC0; sin warnings en los archivos nuevos (`build/build_forward_c.log`).
- **Carga:** `TMF_LOAD_OK controls=14 outputs=9 bust=1 alt_support=1`; `lower_arm:right use_alt=1`; las demás salidas con `use_alt=0`.
- **Comparación contra `TRADUCCION_MEDIDAS.json`:** 9/9 salidas comparadas en «antes» y «después»; `TMF_COMPARE compared=9 max_after=5.551e-17 max_before=0.000e+00`; `TMF_FORWARD_PASS`. Log `build/run_forward_c.log`.
  - Las predicciones «después» se comparan con `optimizador.perfil_completo.forward_fijo` cuando existe, que es el vector con el que el traductor Python calculó esas predicciones antes de que el perfil completo protegiera/algunos controles finales. Con `dosis_propuesta` final la prueba no coincidía; se corrigió la fuente de la prueba, no el modelo C.
- **Prueba de valor:** sin ejecutar Python en el test; la referencia es el JSON ya generado por el traductor existente.
- **App:** sin cambios; sigue `D29FFB6A…`; R7 0/368233; `measurement_fit=false`; T3 NO APROBADO.

## Límites y lo que falta para cerrar el port

- **No está integrado aún**: la app sigue llamando a `trazo_medidas_a_modelo.py` (y al resto de scripts). Esta etapa no elimina ninguna llamada Python de la app.
- Falta portar, como mínimo:
  1. lectura de medidas (`widths_by_key`/`medidas`, `valid_by_key`, `measurement_state_by_key`, `measurement_reliability_by_key`, aliases) y procedencia/fiabilidad;
  2. `trazo_politica_bilateral.py` (media geométrica, espejado y fiabilidad .35, guardia de simetría);
  3. pesos por confianza y piso exploratorio .05;
  4. solver con cajas [0,1] equivalente al `least_squares` trust-region reflective de SciPy (o solver C documentado);
  5. construcción del JSON/MD de propuesta, borrador de estado y aplicación (`cmd_traducir`/`cmd_aplicar`);
  6. `trazo_foto_perfil_completo.py` (perfil 2D y controles no-forward);
  7. orquestación `trazo_aplicar_medicion_c.py` y lo que quede de `trazo_trabajador_foto_manual.py`;
  8. estado (`trazo_ui_status.py`) y exportaciones (`trazo_exportar_resultado.py`, `trazo_exportar_jiggle.py`);
  9. sustituir las llamadas en menús/módulos y añadir los C nuevos a `CORE_FILES`.
- Blender, ONNX y Perchance siguen siendo herramientas externas; no se reimplementan en C en esta etapa.
- No se ha verificado con clic real de la app; no cambia el veredicto `measurement_fit=false` ni R7 0/368233.

## Evidencia

- `app/src/main/c/trazo_json.c` SHA-256 `93FB57AAE85201099681D5DBFF90CE7BA9B997D575B27839DCE67919D1853340`.
- `app/src/main/c/trazo_json.h` SHA-256 `D5D2DDB71EF3160B35BDC850F6DEB9A54EBE8C5C3BE3C050267BE08364456648`.
- `app/src/main/c/trazo_medidas_forward.c` SHA-256 `F7A58B319DA4D0264978BAF80F8F788275CA2D02A697106303A4CEB5229C3C58`.
- `app/src/main/c/trazo_medidas_forward.h` SHA-256 `95586A6F86F38DC5F29C32C1741884AAB67A12896FBFA106FF213E624F4941F1`.
- Sonda: `build/test_forward_c.c`; ejecutable `build/test_forward_c.exe` SHA-256 `3F73D28FC9DA9F2E1A6011C138EE1DE739C14A2807EA9BF8EBE3C61DC2C346CC`; logs `build/build_forward_c.log`, `build/run_forward_c.log`.

## Registro de alcance

- Capa PRODUCTO: base C del traductor de medidas (parser JSON y forward).
- Activo reutilizable: `trazo_json_*` y `trazo_mf_load/predict/control_index`.
- ¿Se abandonó alguna parte necesaria del flujo? No; el port sigue incompleto y la app permanece con el traductor Python hasta completar e integrar el resto.
