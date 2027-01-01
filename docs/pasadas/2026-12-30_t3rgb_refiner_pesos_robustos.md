# Reporte — 2026-12-30 — T3-RGB: port selectivo de pesos robustos al refinador

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — mejorar las correspondencias y la ponderación del refinador de pose con retícula, sin cambiar su API ni la puerta actual.
- **Fase del PLAN_PRODUCTO:** `4` — pose, export y comprobación externa.
- **Historia de usuario:** «estoy deacuerdo con portar selectivamente» tras revisar `nuevo5.txt`.
- **Entrega verificable:** `motor_refina_pose.c` actualizado con MAD/Huber-Tukey, ecualización por densidad espacial, pesos separados contorno/superficie y normalización de masa; se conservan `motor_refina_pose_reticula`, `motor_refina_pose_autotest`, el botón de la app, la puerta de pose/cobertura/IoU y el uso de `cur` (no `pose_in`). Seis rondas como máximo y ganancia mínima de 0,0015.
- **Prueba de aceptación:** compilación RC0; el autotest sintético actual sigue pasando; la foto real sigue haciendo rollback; no se aceptan poses con pose/retícula por debajo de la puerta; banco y resto de selftests sin regresión. 6/6 comprobaciones definidas antes de probar.
- **Prueba en la app nativa (obligatoria si PRODUCTO):** selftest de `AvatarTrainingSuite.exe`; se conserva el botón «Refinar pose con retícula (C)». No habrá clic real.
- **Método de medición de precisión:** verdad sintética del autotest (imagen T3, cámara 3D, articulaciones corrompidas y silueta conocida), IoU, cobertura, RMS y pose.ok; foto real 512×768 como control negativo; banco `pose_bench_R1` sin cambios. No es validación anatómica ni CP2.
- **Medidas de la base (obligatoria si PRODUCTO):** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; candidato y estado canónicos intactos.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6/6: (1) compila y autotest del refiner pasa, (2) caso sintético mantiene `kept=1` y mejora, (3) foto real mantiene rollback, (4) no se debilita la puerta, (5) banco/pose/inferencia sin regresión, (6) app compila y selftest RC0. Sin fallo crítico.
- **Herramientas existentes que reutilizo:** refiner actual, `motor_t3_pose_refina_3d`, retícula, banco, build/selftest.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No aplica: PRODUCTO.
- **Integración en el generador (obligatoria si BASE_ANATOMICA):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si BASE_ANATOMICA):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO`

## Pedido literal del usuario

> estoy deacuerdo con portar selectivamente

## Qué herramienta/producto mejora esta pasada

- Capacidades que faltan: los pesos de correspondencia usan sigma fija 25 px, no corrigen densidad espacial y tratan igual contorno y superficie. El caso real y las corrupciones muestran que el contorno puede mejorar sin que la cobertura pase.
- Opciones: (a) aplicar `nuevo5` completo (no compila por API alternativa y pierde la puerta actual), (b) portar selectivamente las ideas de ponderación, (c) no tocar nada. Se elige (b) por decisión del usuario.
- No se porta `pose_in` en lugar de `cur`, ni el retorno 0/1 de la API nueva, ni la ausencia de puerta.

## Punto de partida

- Fase 4; `motor_refina_pose.c` actual con 4 rondas, peso 16 y tipo 1/4 con sigma 25. Caso sintético pasa; foto real revierte por pose rechazada; barrido de corrupciones deja cobertura 72–74,4 % en varios casos.
- App `dist/AvatarTrainingSuite.exe` `2e8c90d4…`; no estaba abierta.
- Bloqueo anterior: la ponderación de correspondencias no penaliza outliers ni densidad y el umbral de cobertura 75 sigue siendo cuello de botella.

## Cambio único

- Se actualiza la extracción de correspondencias del refiner: MAD para sigma, Huber/Tukey, densidad por celdas de 16 px, peso base tipo 1=1 y tipo 4=8/18, normalización de masa y muestreo uniforme si hay más de 6000 pares; se permiten 6 rondas y ganancia mínima 0,0015.
- No se toca la puerta `pose.ok`/cobertura/IoU, ni la API, ni el solver, ni la app, ni el candidato/estado.
- Parámetros: sigma robusto acotado 1,25–12 px, Huber 2σ, Tukey 5,5σ con peso 0,02, celdas de 16 px, 6 rondas, ganancia 0,0015.
- Copia de seguridad/rollback: se conserva copia de las fuentes y del binario; se probará primero en copia temporal; no se sobrescribe el estado del personaje.

## Verificación

### Si PRODUCTO
- [x] Banco/pose/refiner sintético sin regresión: `MOTOR_T3_PASS`, `MOTOR_POSE_BENCH_PASS`, `MOTOR_REFINA_POSE_PASS`.
- [x] Foto real con rollback: `kept=0`, `best_iou=0.6150`, `rollback_pose_rechazada`.
- [ ] Guardar, cerrar y reabrir: no aplica; no se persiste estado.
- [ ] Exportar/comprobar fuera: no aplica.
- [x] No se ha perdido otra propiedad: T3 base y binario del modelo intactos.
- [x] App compilada y selftest: RC0, `selftest OK: 54 fotogramas`.

### Si BASE_ANATOMICA
- No aplica.

Capturas, rutas y valores medidos (no solo impresiones):

- Antes: peso de contorno 16, 4 rondas, sigma fija 25 px; caso sintético IoU 0,8402→0,9341, cobertura 0,6100→0,7566, RMS 1,104→3,751.
- Después: peso 18, 6 rondas y ponderación robusta; caso sintético IoU 0,8402→0,9468, cobertura 0,6100→0,7718, RMS 1,104→3,609, `kept=1`, `rounds=6`, `corr=2594`. Cuatro corrupciones vecinas también pasan: IoU final 0,9417–0,9472 y cobertura 75,76–77,04 %.
- Regresión o fallo residual: la foto real 512×768 sigue en `kept=0`, `best_iou=0,6150`, `rollback_pose_rechazada`; no se fuerza una pose mala. La máscara real sigue siendo clásica y no hay positivo real. La mejora se probó en cinco variantes sintéticas del mismo caso base, no en holdout real.

## Resultados

- **Código:** `motor_refina_pose.c` `d8ac3669…` (18.644 bytes) y `.h` `3a067ab7…` (2.197); `screens_photo.c` `080ad608…` (63.063) pasa 6 rondas. App final `33abccc2…` (934.091 bytes), anterior `2e8c90d4…` en `.viejo26-20261230`.
- **Casos sintéticos:** control `before_iou=0,8402 best_iou=0,9470 after_iou=0,9468 before_cov=0,6100 after_cov=0,7718 before_rms=1,104 after_rms=3,609 kept=1 rounds=6 corr=2594`. Las corrupciones vecinas dieron: c2 IoU 0,8415→0,9443 y cobertura 0,6150→0,7576 (5 rondas); c4 0,8122→0,9472 y 0,6030→0,7635 (6); c5 0,8692→0,9451 y 0,6091→0,7610 (5); c6 0,8135→0,9417 y 0,6044→0,7704 (6). Todas con `kept=1`.
- **Foto real 512×768:** `kept=0`, `best_iou=0,6150`, cobertura 0,8334, RMS 11,997, `rollback_pose_rechazada`; se conserva la pose original.
- **App/selftest:** `MOTOR_T3_PASS`, `MOTOR_POSE_BENCH_PASS`, `MOTOR_REFINA_POSE_PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_MEDIDA_TRIANGULOS_PASS`, `MOTOR_INFERENCIA_MORFOS_PASS`, `MOTOR_INFERENCIA_GATE`; `selftest OK: 54 fotogramas, 1520x1000, 1520.0 dp`, RC0, sin advertencias en archivos modificados.
- **Límites:** los pesos se probaron en cinco variantes del mismo caso sintético, no en holdout real; la foto real no cruza la puerta; la máscara real no es GrabCut y la oclusión fotográfica no está validada. El umbral de cobertura 75 ya no bloquea estas cinco variantes, pero no se ha recalibrado globalmente. No hubo clic real.
- **Estado:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; candidato `68704706…` y estado `35d29a8a…` intactos.

## Resultado y decisión

- Qué queda aplicado y pendiente: extracción robusta por MAD/Huber-Tukey, densidad por celdas de 16 px, contorno/superficie separados, masa normalizada, muestreo uniforme si hay más de 6000 pares, 6 rondas y ganancia 0,0015. Se mantienen la API actual, la puerta de pose/cobertura/IoU, el autotest, el botón y `cur` como base de cada ronda. Queda pendiente validar en holdout y en fotos reales positivas, y resolver el control real de máscara/oclusión.
- **Porcentaje de éxito medido:** 6 casos aprobados / 6 definidos = 100 % de comprobaciones de integridad; 0 fallos críticos. En la prueba funcional sintética, 5/5 variantes (control + cuatro corrupciones) cruzan la puerta; no es validación de pose real.
- **Decisión de pulido o avance:** el port selectivo mejora el resultado y no rompe la puerta; se conserva. No se declara suficiente ni se abre T3 real hasta tener holdout y fotos reales positivas.
- ¿Avanza la fase? No se cierra T2 v2 ni CP2; se reduce la brecha de cobertura en sintético, pero la validación real sigue pendiente.
- Siguiente paso: repetir sobre holdout y una foto real positiva; revisar si el umbral de cobertura 75 debe recalibrarse con datos, sin relajarlo a ciegas.
- ¿Necesita revisión/aprobación del usuario? Sí para fijar el contrato final de error y cobertura.
- `docs/ESTADO_ACTUAL.md` actualizado: sí.

## Registro de alcance

- Capa PRODUCTO: mejora directa del refiner de pose que usa la app; no es desviación.
- Capacidad disponible: ponderación robusta de correspondencias; sin validación real aprobada.
- No se abandona ninguna parte del flujo; no se añaden referencias ni se cambia la base.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
