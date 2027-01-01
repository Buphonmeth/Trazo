# Reporte — 2026-12-30 — T3-RGB: banco sintético de pose con verdad conocida

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — construir verdad sintética de pose/cámara para medir y después mejorar la suficiencia del solver en C; no se declara aprobado el T2 ni CP2.
- **Fase del PLAN_PRODUCTO:** `4` — pose, export y comprobación externa.
- **Historia de usuario:** «pues ve construyendo eso» tras acordar banco sintético de pose, refinamiento con retícula y puerta calibrada.
- **Entrega verificable:** módulo C de banco sintético de pose que genera desde el T3 actual casos con cámara 3D, rotaciones de huesos, 15 articulaciones observadas, ruido, máscara alfa de verdad y holdout; evalúa los solvers 2D/3D actuales, renderiza siluetas con z-buffer y escribe CSV/JSON reproducible. No se cambian umbrales ni dosis.
- **Prueba de aceptación:** 48 casos generados con split train/holdout y casos limpios/corruptos; máscaras de verdad no vacías; 2D y 3D ejecutados en todos los casos; métricas finitas; CSV/JSON escritos; selftest de la app con el banco llamado dentro. Se define 6/6 comprobaciones de integridad, no de precisión de pose.
- **Prueba en la app nativa (obligatoria si PRODUCTO):** el banco se ejecuta desde el selftest de `AvatarTrainingSuite.exe`; no hay botón ni persistencia de usuario. No se afirma prueba de clic real.
- **Método de medición de precisión:** verdad sintética generada desde el mismo T3 de desarrollo: cámara ortográfica 3D conocida, rotaciones 3D de huesos, 15 articulaciones y máscara/z-buffer del propio motor. Es verdad geométrica sintética, no recuperación real ni validación anatómica. Se medirán RMS, error 3D de articulaciones, error de cámara, escala, IoU y cobertura; los umbrales de aceptación quedan para la siguiente pasada.
- **Medidas de la base (obligatoria si PRODUCTO):** T3 sigue NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; ninguna base aprobada; MVP no aprobado. No se tocan candidato ni estado canónicos.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6 casos que deben pasar / 6 definidos (100 %, sin fallo crítico): (1) 48 casos generados, (2) verdad de máscara no vacía, (3) splits train/holdout poblados, (4) casos limpios/corruptos poblados, (5) solvers 2D/3D ejecutados en todos, (6) CSV/JSON escritos y selftest nativo RC0. El denominador se fija antes de ver resultados.
- **Herramientas existentes que reutilizo:** `motor_t3.c/.h`, modelo `assets/models/motor/t3_modelo_motor_v1.bin`, build_win y selftest; como antecedente se revisan `SYNTHETIC_CALIBRATION_REGISTRY.json`, `blender_synthetic_pose_truth.py` y `POSE_BANK_R1E_B_MANIFEST.json`, sin modificar sus datos.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No aplica: pasada PRODUCTO de validación de pose sobre el T3 de desarrollo.
- **Integración en el generador (obligatoria si BASE_ANATOMICA):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si BASE_ANATOMICA):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO`

## Pedido literal del usuario

> pues ve construyendo eso

## Qué herramienta/producto mejora esta pasada

- Capacidades que faltan: no existe un banco de pose con verdad de cámara/huesos/máscara para el solver C actual; el banco previo de 800 poses solo guarda 12 cabezas de huesos y no tiene cámara ni render, y el caso de verdad aislado no cubre el binario actual.
- Opciones: (a) seguir ajustando umbrales con una sola foto, (b) reutilizar sin más el banco de 12 puntos (no sirve para máscara/cámara), (c) construir un banco nuevo desde el T3 actual y evaluar el solver. Se elige (c), que es la base necesaria para calibrar después.
- Esta pasada no implementa todavía refinamiento con retícula ni cambia la puerta de calidad; deja la verdad y las métricas para hacerlo sin adivinar.

## Punto de partida

- Fase 4; se añadirá un módulo C de banco y una función de render de silueta del T3; se integrará en `build_win.py` y `main_win32.c`.
- Modelo: `assets/models/motor/t3_modelo_motor_v1.bin`; no se modifica.
- Estado: pose 2D/3D y calidad provisional integradas; app `41226ec9…`.
- Bloqueo anterior: el análisis de calidad se basaba en un sintético aislado y una foto real; no había holdout ni verdad de silueta.

## Cambio único

- Se añade generación de casos sintéticos reproducibles y evaluación observacional; no se modifica el solver, la puerta de calidad ni la inferencia.
- Qué no se toca: candidato, estado canónico, binario del modelo, dosis, pose de producción ni app de usuario fuera del selftest.
- Parámetros: 48 casos, **36 train/12 holdout**, 32 limpios/16 corruptos, cámara y huesos con rotaciones 3D, ruido y corrupción deterministas; resolución de trabajo 384×576. El reparto real quedó 36/12 (holdout = id % 4 == 3); se corrige aquí respecto al borrador inicial 32/16.
- Copia de seguridad/rollback: se conservan los binarios y fuentes previos; el banco escribe en un directorio nuevo `pose_bench_R1`.

## Verificación

### Si PRODUCTO
- [x] Elegir foto/manual: casos sintéticos generados desde el T3; no aplica foto real en esta pasada.
- [x] Editar la propiedad objetivo: ejecutar el banco y medir 2D/3D; no se edita pose de producción.
- [ ] Guardar, cerrar y reabrir: no aplica; el banco escribe evidencia reproducible, no estado de personaje.
- [ ] Exportar/comprobar fuera si aplica: no aplica.
- [x] No se ha perdido otra propiedad del personaje: T3 base y binario del modelo sin cambios.
- [x] Pruebas automáticas ejecutadas: banco aislado, selftest nativo y comprobaciones de integridad; resultados abajo.

### Si BASE_ANATOMICA
- No aplica.

Capturas, rutas y valores medidos (no solo impresiones):

- Antes: sin banco de pose con verdad de cámara/huesos/máscara para el solver actual.
- Después: 48/48 casos, 48/48 máscaras de verdad, 48/48 ejecuciones 2D, 48/48 ejecuciones 3D, 48/48 máscaras ajustadas y 48 casos con split/clase válidos. `MOTOR_POSE_BENCH_PASS`.
- Regresión o fallo residual: la puerta anterior no se tocó en esta pasada; el banco muestra que acepta 7/12 corruptos en train 3D y 4/4 en holdout 3D. La foto real sigue rechazada. El banco no mide recuperación real ni valida CP2.

## Resultados

- **Código:** `motor_t3.c` `6e239b93…` (54.477 bytes) y `.h` `cd7e4b79…` (9.478) añaden `motor_t3_render_silhouette` con z-buffer general 2D/3D. `motor_pose_bench.c` `fb6e545c…` (22.358) y `.h` `d6334690…` (990); `tools/build_win.py` `06b81aa6…`; `main_win32.c` `c2c7bb0d…`. App final `90ea736d…` (914.333 bytes; incluye la puerta de silueta de la pasada siguiente); anterior `41226ec9…` en `.viejo24-20261230`.
- **Generación:** 48 casos deterministas, 36 train/12 holdout, 32 limpios/16 corruptos; 384×576; cámara 3D con rotaciones fuera de plano, huesos con rotaciones X/Y/Z, ruido 0–1,5 px y corrupción de extremidades en 16 casos. La verdad es pose/cámara/máscara del mismo T3 actual, no una recuperación real.
- **Integridad:** `MOTOR_POSE_BENCH_CASES n=48 train=36 holdout=12 clean=32 corrupt=16 truth_masks=48 solve2=48 solve3=48 fit3_masks=48`; `MOTOR_POSE_BENCH_PASS`. El banco aislado tardó ~2,2 s; el selftest nativo completo pasa.
- **Train limpio (n=24):** aceptados 2D/3D 24/24; RMS3 medio 0,403 px; error 3D medio de articulaciones 19,333 mm; IoU2/IoU3 0,9612/0,9649; calidad media 0,999.
- **Train corrupto (n=12):** aceptados 2D/3D 11/12 y 7/12; RMS3 13,326 px; error 3D 56,469 mm; IoU2/IoU3 0,7651/0,7640; calidad 0,609. Es la evidencia de que la puerta anterior no basta.
- **Holdout limpio (n=8):** aceptados 2D/3D 8/8 y 7/8; RMS3 1,043 px; error 3D 31,299 mm; IoU2/IoU3 0,9291/0,9317; calidad 0,928.
- **Holdout corrupto (n=4):** aceptados 2D/3D 4/4 y 4/4; RMS3 8,730 px; error 3D 31,849 mm; IoU 0,8449/0,8446; calidad 0,925. La puerta de silueta siguiente rechaza estos casos.
- **Límites:** el error 3D de pose sigue siendo alto incluso con silueta buena (ambigüedad monocular); la máscara de verdad es geométrica y no una máscara fotográfica; falta perspectiva, oclusión real, calibración con fotos reales y refinamiento. T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; candidato `68704706…` y estado `35d29a8a…` intactos.

## Resultado y decisión

- Qué queda realmente aplicado y qué queda pendiente: banco C reproducible, render de silueta T3 con z-buffer, 48 casos con verdad y holdout, CSV/JSON y dos pares de máscaras PGM. Queda pendiente usar estos datos para refinar la pose con silueta y validar con fotos reales positivas.
- **Porcentaje de éxito medido:** 6 casos aprobados / 6 definidos = 100 % de integridad; 0 fallos críticos. No mide precisión anatómica ni valida CP2.
- **Decisión de pulido o avance:** el banco está listo y se pasa a la puerta de silueta; no se toca el solver en esta pasada.
- ¿Avanza la fase? No se cierra la fase 4: el banco es instrumento, no validación real.
- Siguiente paso del PLAN_PRODUCTO: calibrar el IoU de silueta sobre train y comprobarlo en holdout; después refinar pose con el contorno.
- ¿Necesita revisión/aprobación del usuario? Sí para fijar el contrato de error final; el corte provisional de IoU es 0,91.
- `docs/ESTADO_ACTUAL.md` actualizado: sí.

## Registro de alcance

- Capa PRODUCTO: instrumento de validación del motor que usa la app; no es desviación.
- Capacidad disponible: verdad sintética reproducible para medir pose/cámara; sin validación real aprobada.
- No se abandona ninguna parte del flujo; no se añaden referencias ni se cambia la base.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
