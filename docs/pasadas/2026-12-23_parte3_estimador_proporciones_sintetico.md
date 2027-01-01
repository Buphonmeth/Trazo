# Reporte de pasada — 2026-12-23 — Parte 3: estimador de proporciones sobre verdad sintética

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — Estimador de proporciones por síntesis: ajuste de morphs existentes de T3 observando solo 2D, validado en vistas retenidas contra la verdad sintética. No se abre todavía T3 (vídeo real) ni T4 (app nativa).
- **Fase del PLAN_PRODUCTO:** `0` — núcleo sintético verificable del motor de proporciones bajo el plan aprobado el 2026-12-23.
- **Historia de usuario / objetivo:** «Como responsable del motor quiero que, dadas únicamente las máscaras 2D de varias vistas de entrenamiento y las cámaras conocidas, el sistema estime los valores de un conjunto declarado de morphs de T3 y genere una variante 3D cuya silueta coincida con vistas no usadas y cuya geometría se aproxime a la verdad sintética; no debe ver los parámetros verdaderos durante el ajuste.»
- **Entrega verificable:** `tools/blender_proportion_morph_basis.py` (base de efectos de morphs lineales verificada contra Blender), `tools/trazo_proportion_estimate.py` (estimador por síntesis que solo lee máscaras fit y cámaras), `tools/blender_proportion_validate_estimate.py` (evalúa la geometría estimada real en Blender), resultados en `docs/references/motor_proporciones/estimador_v01/`, incluyendo parámetros estimados, error geométrico, IoU holdout, comparación con base y documentación de progreso de módulos/app. También se incorporan a `trazo/docs/` las pruebas independientes de la Parte 1 que se mostraron al usuario.
- **Prueba de aceptación (matriz y umbrales definidos ANTES de ejecutar el estimador):**
  - **6 casos**, uno por estado verdadero del banco (S00_base, S01_cintura_ancha, S02_caderas_llenas, S03_piernas_llenas, S04_torso_superior_reducido, S05_global_compacto).
  - Para cada caso, el estimador ve **solo** las 6 máscaras GT de las vistas `fit` (az 0,60,120,180,240,300), las cámaras correspondientes, el modelo base T3 y la lista declarada de 12 morphs permitidos con su valor base original. No ve overrides, verdad geométrica, métricas de benchmark ni las 6 máscaras holdout.
  - Se considera éxito de un caso si, evaluando la geometría 3D real de los parámetros estimados en Blender: (a) **las 6 vistas holdout** (az 30,90,150,210,270,330) tienen **IoU ≥0,995 cada una** frente a la máscara GT observada; y (b) el error máximo por vértice frente a la geometría 3D verdadera del estado es **≤3,0 mm**. Todos los parámetros estimados deben quedar dentro de [0,1]. Diagnósticos no gate: IoU de la base sin ajuste, error medio/RMS/p95, error por parámetro, bandas de silueta.
  - **Denominador:** 6 casos. Umbral alto ≥90 % y sin fallo crítico ⇒ se exige **6/6 = 100 %**, 0 fallos críticos. No se modifica después de ver resultados. Si no llega o el pulido no avanza, se documenta la brecha y se detiene; no se abren tres métodos alternativos.
  - **Controles:** S00_base debe quedar igual o mejor que su base; en los otros cinco, la línea base sin ajustar no debe contar como éxito si incumple los umbrales. La evaluación holdout y geométrica se hace en Blender real, no solo con el surrogate de optimización.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** No aplica todavía. T2 se valida como núcleo CLI/Blender; no se declara capacidad de usuario en app. La prueba de clic real corresponde a T4/Parte 5.
- **Método de medición de precisión (obligatorio si `BASE_ANATOMICA`):** No aplica como validación anatómica. Se comparan máscaras sintéticas (IoU) y coordenadas 3D de la malla evaluada (error euclídeo mm). No es R1–R6/R7 ni `measurement_fit`.
- **Medidas de la base (obligatoria si `PRODUCTO`):** T3 rigado es activo de desarrollo **NO APROBADO**; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6/6 = 100 %; fallo crítico permitido 0. Criterio por caso: 6/6 holdout IoU≥0,995, error máximo geométrico≤3,0 mm, parámetros en rango. Cualquier incumplimiento de un caso es fallo de ese caso.
- **Herramientas existentes que reutilizo:** banco `docs/references/motor_proporciones/benchmark_v01/` (máscaras GT, cámaras, topología, geometría verdadera y T3 rigado), Python con numpy/cv2/Pillow/SciPy, Blender 5.3 en modo lectura para evaluar mallas reales, cotejador de la Parte 2 como método de máscara/IoU.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No. Solo T3 de desarrollo y banco sintético; línea congelada intacta.
- **Integración en el generador (obligatoria si `BASE_ANATOMICA`):** No aplica. El estimador produce parámetros/morphs que en T3 (vídeo real) se usarán para el modelo final; aún no hay UI.
- **Marcas 2D — prioridad y estado (obligatorio si `BASE_ANATOMICA`):** No aplica. R7 sigue 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO` — Parte 3/T2 estimador de proporciones sobre verdad sintética; activo de desarrollo T3 NO APROBADO; sin vídeo real ni integración nativa todavía.

## Pedido literal del usuario

> apruebo pero manten documentado todo lo que me mostraste y ve dandole seguimiento a el progreso de nuestrosmodulos y aplicacion

(Aprobación de iniciar la Parte 3 y de mantener documentado lo mostrado y el seguimiento de módulos y app.)

## Qué herramienta/producto mejora esta pasada

- **Capacidad que se prepara:** T2 estimador de proporciones por síntesis. Convierte el cotejador T1 ya validado en un ajuste real de morphs, primero sobre verdad sintética y con holdout.
- **Opciones presentadas:** ruta aprobada T1→T10. No se agrega otra herramienta ni UI; se documenta el progreso en `docs/PROGRESO_MODULOS_APP.md` y se archivan las pruebas independientes en `docs/references/motor_proporciones/pruebas_parte1/`.

## Punto de partida

- **Fase, capa y archivos afectados:** nuevas herramientas de base de morphs, estimación y validación; resultados nuevos `estimador_v01/`; documentación de progreso y pruebas archivadas. No se toca la app, ni los assets, ni el banco ya validado.
- **Escena/archivo base y versión:** T3 rigado SHA-256 `d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6`; banco manifiesto SHA-256 `64eca90bf0a95a4913b03542bb9c8b82ea03b32e06f39cd5eea3dc2d6c9ba4ae`.
- **Estado en `docs/ESTADO_ACTUAL.md`:** Partes 0–2 ejecutadas; T1 cotejador suficiente; Parte 3 aprobada por el usuario y pendiente de ejecutar.
- **Bloqueo o intento anterior conocido que se evita:** no se vuelve a esculpir ni a acumular dosis; se ajustan solo parámetros declarados de un modelo paramétrico. No se confunde IoU de entrenamiento con recuperación: holdout + error geométrico real en Blender. No se usan los parámetros verdaderos como entrada del ajuste.

## Cambio único

- **Qué se cambia:** se añade el pipeline de estimación T2 y su validación; se documentan los resultados y el progreso de módulos/app. No se modifica la malla base ni el código de la app.
- **Qué no se toca y por qué:** ningún `.blend` fuente, benchmark, app, tests nativos ni línea congelada. El ajuste ocurre en memoria sobre una base de efectos exportada y la comprobación final re-evalúa T3 desde el `.blend` original.
- **Parámetros/controles declarados (12 claves dentro de [0,1]):** `measure-waist-circ-incr`, `measure-waist-circ-decr`, `measure-hips-circ-incr`, `hip-scale-horiz-incr`, `hip-scale-depth-incr`, `buttocks-volume-incr`, `measure-thigh-circ-incr`, `measure-thigh-circ-decr`, `measure-calf-circ-incr`, `measure-calf-circ-decr`, `measure-bust-circ-incr`, `measure-shoulder-dist-decr`. Las demás claves quedan fijas al vector base original de T3.
- **Estrategia inicial acotada:** análisis por síntesis con un surrogate lineal de los 12 efectos de shape key, verificado contra evaluciones reales de Blender; optimización determinista con presupuesto acotado sobre la silueta fit. Los parámetros verdaderos solo se leen al final para auditoría, nunca dentro de la función objetivo.
- **Copia de seguridad/rollback:** activos y banco originales intactos; todos los resultados en carpetas nuevas; si el estimador no pasa, se registra el fallo sin modificar mallas ni salidas de partes previas.

## Verificación

### Si `PRODUCTO`

- [x] Crear/elegir personaje: no aplica; sin UI.
- [x] Editar la propiedad objetivo: el estimador propone 12 valores de morphs por estado, pero **no se guarda ni aplica** a ningún activo. Es un prototipo de núcleo.
- [x] Guardar, cerrar y reabrir: no aplica; evaluación en memoria, T3 intacto.
- [x] Exportar/comprobar fuera: no aplica todavía.
- [x] No se ha perdido otra propiedad del personaje: no; T3 original y banco intactos.
- [x] Pruebas automáticas ejecutadas: base de morphs en Blender, estimador Powell sobre máscaras fit, evaluación geométrica real en Blender y calificación holdout independiente. Resultado **NO SUFICIENTE 4/6**.

### Si `BASE_ANATOMICA`

No aplica.

Capturas, rutas y valores medidos:

- **Antes:** T1 cotejador suficiente; banco sintético de 6 estados con 36 vistas fit y 36 holdout; sin estimador de proporciones.
- **Después:** `docs/references/motor_proporciones/estimador_v01/` con `BASIS_MANIFEST.json`, `morph_basis.npz`, `ESTIMACIONES.json`, `VALIDACION_GEOMETRICA.json`, `PREDICCIONES_HOLDOUT.npz`, `pred_world_*.npy` y `RESULTADO_ESTIMADOR.json`. El optimizador solo leyó las 6 máscaras fit y las cámaras; nunca overrides, verdad geométrica ni holdout.
- **Validez del surrogate lineal:** 3 pruebas aleatorias dentro de [0,1]; error máximo en mundo **0,000162 mm**, error máximo proyectado en las 6 vistas fit **0,000110 px**, por debajo de 0,05 mm / 0,01 px. La base T3 no se guardó ni cambió.
- **Matriz de resultados (holdout = 6 vistas no usadas; IoU umbral≥0,995; error máximo geométrico≤3 mm):**

| Estado | Holdout IoU medio | Holdout IoU mínimo | Error máx. real mm | Base sin ajustar: IoU medio | Resultado |
|---|---:|---:|---:|---:|---|
| S00_base | 0,996032 | 0,995569 | 1,24312 | 0,996830 | PASA |
| S01_cintura_ancha | 0,996551 | 0,996462 | 0,72955 | 0,985434 | PASA |
| S02_caderas_llenas | 0,987155 | 0,979021 | **18,84336** | 0,959048 | **NO_PASA** |
| S03_piernas_llenas | 0,994483 | **0,994204** | 2,15574 | 0,968833 | **NO_PASA** |
| S04_torso_superior_reducido | 0,995774 | 0,995075 | 1,49824 | 0,970621 | PASA |
| S05_global_compacto | 0,995953 | 0,995055 | 1,44893 | 0,963162 | PASA |

- **Diagnóstico de los fallos:** S02 caderas/glúteos es el fallo grande: el ajuste no recuperó la geometría de esa zona (error máximo real 18,84 mm) y su silueta holdout baja hasta 0,979; además el parámetro `measure-hips-circ-incr` terminó en 0,9996 frente a 0,92 verdadero. S03 piernas queda cerca: el error geométrico máximo 2,16 mm sí pasa, pero varias vistas holdout no llegan a 0,995 (mínimo 0,994204). No se rebajó el umbral ni se cambió el denominador.
- **Presupuesto de optimización:** Powell con rasterizado ×4 y presupuesto acotado; 170 evaluaciones para los cinco últimos estados y 420 para S01 (piloto más costoso). Varios terminaron con `PRESUPUESTO_AGOTADO`; no hubo reajuste post-hoc. El error geométrico se midió sobre la malla real evaluada en Blender; la comparación holdout se hizo con rasterizado ×8 frente al alfa render GT.
- **Evidencia de estado:** `RESULTADO_ESTIMADOR.json`: T3 sin cambios, 4/6 casos pasan, 2 fallan, tasa0,66666667; `source_unchanged=true`. El contraste muestra mejora clara en los cinco estados no base frente a no ajustar (p. ej. S04 0,9706→0,9958 holdout), pero el criterio predefinido exige6/6 y no se cumple.
- **Regresión o fallo residual:** T2 **NO SUFICIENTE** como estimador general sintético: 4/6=66,7 % <90 % y sin margen para llamar alto el resultado. No se abre T3 (vídeo real) ni se presenta el estimador como validado. `measurement_fit=false`, R1–R6/R7 sin cambios. No se modificó app ni mallas; T3 y banco conservan sus hashes.

## Resultado y decisión

- **Qué queda realmente aplicado y qué queda pendiente:** aplicados base lineal de morphs verificada y un estimador sintético acotado que funciona en 4 de 6 estados. **El usuario eligió la opción A («yo digo que A»): acepta T2 como parcial NO SUFICIENTE y no se invierte más en el estimador sintético.** No se abrirá una segunda hipótesis T2 ni se pasa a vídeo real por esta ruta; la próxima prioridad queda sin definir. No se aplicó ningún morph a T3 ni se guardó modelo estimado; no hay capacidad de usuario ni vídeo real.
- **Porcentaje de éxito medido:** **4 / 6 = 66,67 %** de los casos definidos antes de probar; **2 fallos** (S02 y S03); 0 aprobaciones declaradas por el agente.
- **Decisión de pulido o avance:** **NO SUFICIENTE_T2 / PARADA_POR_UMBRAL**. El resultado queda por debajo del umbral alto ≥90 %; según el plan, se documenta la brecha y se detiene. No se hace tuning post-hoc, no se cambian umbrales ni se abren métodos alternativos sin decisión del usuario. Se conserva la base de morphs y los resultados como activos parciales.
- **¿Avanza la fase?** no en producto: T2 no queda aprobada. El instrumento T1 y el banco siguen válidos.
- **Siguiente paso del PLAN_PRODUCTO:** **ninguno automático.** T2 queda cerrada por opción A; no se autoriza B (segunda hipótesis) ni C (T3 real). El usuario debe indicar una nueva prioridad si quiere continuar.
- **¿Necesita revisión/aprobación del usuario?** esta decisión ya fue tomada; sí se requiere instrucción para cualquier línea nueva.
- **`docs/ESTADO_ACTUAL.md` actualizado:** sí.

### Precisión posterior del usuario

Después de elegir A para este prototipo, el usuario precisó: «hay que tomar en
cuenta que necesitamos un estimador con mejores capacidades». Por tanto este
reporte cierra **T2 v1** y su Powell; no cierra la necesidad de estimar
proporciones. La continuación es **T2 v2**, documentada en
[`ESTIMADOR_PROPORCIONES_REQUISITOS_V2.md`](../ESTIMADOR_PROPORCIONES_REQUISITOS_V2.md),
con diagnóstico de observabilidad, corpus nuevo separado y una arquitectura
nueva; no es pulir este v1 ni cambiar sus umbrales.

## Registro de alcance

- **Capa usada y por qué no es una desviación:** `PRODUCTO`, T2, Fase 0 del plan aprobado: estimación de proporciones sobre verdad sintética.
- **Activo reutilizable o capacidad de usuario que queda disponible:** base lineal de efectos de 12 morphs verificada, herramienta de estimación con trazabilidad y evaluación real en Blender; activo parcial de investigación, no candidato aprobado ni capacidad final. El resultado 4/6 no se presenta como éxito.
- **¿Se abandonó alguna parte necesaria del flujo?** No; holdout y verdad geométrica acompañan al estimador para que un buen número de entrenamiento no sustituya la comprobación de recuperación.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
