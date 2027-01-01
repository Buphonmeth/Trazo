# Reporte de pasada — 2026-12-23 — T3-RGB: prueba local de Multi-HMR con checkpoint Anny sobre lámina generada

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; continuación de la línea Anny aceptada y del registro RX: probar el prior de pose+forma **Multi-HMR con checkpoint Anny** en local, usando las cinco poses generadas como banco cualitativo, no como verdad.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Continúa con el siguiente paso de la prueba Anny: instala Multi-HMR en local con su checkpoint Anny y pásalo por la lámina generada de cinco poses para ver si recupera pose/forma y si la información extraída es coherente; no tiene que funcionar en CPU/GPU antigua.»
- **Entrega verificable:** código clonado/aislado en `build/vendor/multi_hmr` (commit registrado), dependencias locales, checkpoint Anny con hash, `tools/trazo_multihmr_anny_probe.py`, salida `t3_rgb_v2/multihmr_anny_probe/{MULTIHMR_ANNY_PROBE.json,VALIDACION_MHMR.json}` y artefactos de inferencia si corre. Nada modifica T3/app/R3.
- **Prueba de aceptación (MHMR-1–MHMR-5):**
  - MHMR-1: registrar repo Multi-HMR(commit),licencia y checkpoint Anny descargado (SHA,bytes); instalación aislada. Sin IA remota:red sólo para descargar código/pesos, toda inferencia local.
  - MHMR-2: comprobar entorno CPU (torch,cuda),cargar modelo en CPU con pesos Anny y sobreponerse a la falta de CUDA;si falla por hardware/dependencia documentar error real y NO declarar éxito.
  - MHMR-3: si carga,ejecutar sobre la lámina generada1344×756 (5 personas) y/o sus5 recortes;registrar detecciones,tipo de parámetros de forma devueltos,tiempos,si existen;no usar originales.
  - MHMR-4: evaluar cualitativamente:detecta5 poses? salida incluye pose/forma? hay incoherencias/avisos? reportar cualquier fallo o no-determinismo. No inferir medidas reales de los betas sin calibración ni afirmar transferencia a T3.
  - MHMR-5: integridad/estado: T3/app intactos,results etiquetados candidato/desarrollo;no se promedian tamaños;R3 bloqueado. Si MHMR-2/3 fallan, dictamen `NO_PROBADO_POR_HARDWARE/ENTORNO`.
  Se exige5/5 de ejecución/reporte honesto; capacidad condicional. **Nota:** la máquina declara GPU GTX670/4GB con driver CUDA11.4 y torch local CPU,por lo que el riesgo de fallo es alto; se mide,no se promete.
- **Prueba en la app nativa:** no aplica;prueba de prior en CLI local.
- **Método de medición de precisión:** cobertura de detecciones/pose y salida del modelo;no anatomía real.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**5/5 de intento;corrida exitosa condicional. **Reutiliza:** Anny vendor0.6.2, lámina RX,python/torch local. **Referencias de la elfa:** no.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] MHMR-1: repo oficial `naver/multi-hmr` commit `651fb411…`,licencia **Non-Commercial NAVER**,checkpoint `multiHMR_672_L_anny.pt`1 533 402 517 bytes,SHA `9ad7497e…`;código/pesos locales. PASS.
- [x] MHMR-2: construcción CPU con DINOv2 ViT-L+Anny en≈8,7 s;carga de pesos correcta. Fue necesario un shim de compatibilidad: Anny0.6.2 no devuelvía `blendshape_coeffs` que esperaba el checkpoint; se añadió un tensor vacío en el wrapper de forward (campo no usado para la malla). Sin shim falló `KeyError`;con shim cargó/ejecutó. PASS.
- [x] MHMR-3: inferencia local CPU sobre la lámina generada de5 poses; **5/5 humanos**. Construcción+inferencia≈28 s total. Predicciones finitas (25 arrays guardados). PASS.
- [x] MHMR-4: el modelo Anny devolvió pose (`rotvec`,rotmat,j2d,j3d,v3d) y vector de forma11 dimensiones. Cada detección se asignó a su pose por x del j2d. PASS como salida; coherencia de forma limitada (abajo).
- [x] MHMR-5: límites/licencia/estado documentados;T3/app/R3 intactos,sin promedio de tamaños. PASS.

El modelo no devuelve detecciones con score individual en la lista `persons`;devuelve orden por profundidad. La asignación a cada pose se hizo por la x media de sus163 j2d proyectados,que cae en la columna correcta:

| Pose asignada | x j2d→original | weight | proportions |
|---|---:|---:|---:|
| Tres cuartos (Frente) |161,0 |0,6232 |0,9363 |
| En movimiento |421,1 |0,5162 |0,8137 |
| Sentada |655,9 |0,9123 |0,9828 |
| Tres cuartos (Espalda) |952,5 |0,6533 |0,9004 |
| Pose de gala |1174,3 |0,6713 |0,9359 |

**Hallazgo:** Multi-HMR Anny **sí ejecutó en CPU local y detectó las5 poses**,pero sus parámetros de forma no son estables entre paneles de la misma lámina generada: `weight`0,516–0,912 (rango0,396),`proportions`0,814–0,983 (rango0,169),`muscle`0,477–0,802 (rango0,325). La varianza puede venir de que los paneles generados no sean realmente el mismo cuerpo,de la ambigüedad pose/forma ya observada,de estilo fuera de dominio y de la incertidumbre del modelo. **No se deben promediar estos valores como medida del sujeto ni elegir el más conveniente.** Confirma que la lámina es útil para estrés cualitativo,no como ground truth.

## Resultado
- **MHMR PASA5/5 de ejecución; `MULTIHMR_ANNY_EJECUTO_EN_CPU`.** Evidencia `t3_rgb_v2/multihmr_anny_probe/{MULTIHMR_ANNY_PROBE.json,VALIDACION_MHMR.json,multihmr_anny_predictions.npz}`;SHA fuente `daff1f19…` (revalidado tras añadir la decisión de licencia al manifiesto; inferencia repetida correctamente). Sin red durante la inferencia; red sólo para descargar código/pesos.
- **Depuración:** el primer intento cargó el checkpoint pero falló al construir la salida por `KeyError 'blendshape_coeffs'` (API Anny0.6.2 más nueva que el checkpoint). Se añadió un campo tensorial vacío en el wrapper,necesario sólo para compatibilidad de salida; el modelo ejecutó después. Debe revisarse si una versión de Anny emparejada al checkpoint elimina el shim y si cambia el resultado numérico.
- **Dictamen de utilidad:** el prior open Anny es ejecutable en CPU y produce pose/forma; **no es aún una medida fiable ni transferible a T3**. El vector de forma varía demasiado entre las cinco poses generadas. La licencia upstream es **no comercial NAVER**, pero por instrucción del usuario (2026-12-23) **Trazo lo trata como comercialmente autorizado** (`LIC-T3RGB-MULTIHMR-COMERCIAL-001`); no es una concesión formal verificada de NAVER. T3,app,R3 intactos.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
