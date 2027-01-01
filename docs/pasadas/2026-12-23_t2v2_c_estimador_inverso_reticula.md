# Reporte de pasada — 2026-12-23 — T2 v2 C: arquitectura inversa regularizada anclada en retícula

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — T2 v2 paso activo C del [`PLAN_ACCION_T2V2.md`](../PLAN_ACCION_T2V2.md): nueva arquitectura estimadora que use las observaciones enriquecidas y el objetivo B, con identificación regularizada y sin volver a Powell×4.
- **Fase del PLAN_PRODUCTO:** `0` (núcleo del motor; Parte 3 se valida en sintético antes de T3 vídeo real/T4 app).
- **Historia de usuario / objetivo:** «Necesito un estimador de proporciones demostrablemente mejor: que use la retícula interna visible como observación2D, resuelva los morphs de forma regularizada y supere los fallos S02/S03 sin bajar el estándar de validación real en Blender ni reabrir el Powell v1.»
- **Entrega verificable:** `tools/trazo_reticle_inverse_estimator.py` (arquitectura C), `docs/references/motor_proporciones/estimador_v02/{ESTIMACIONES.json,DISENO_IDENTIFICACION.json}`; evaluación real en Blender reutilizando `blender_proportion_validate_estimate.py` y `trazo_proportion_grade_estimate.py`; auditoría C (`tools/trazo_audit_estimator_c.py`, `estimador_v02/AUDITORIA_C.json`); overlays/hoja si aplica; actualización de plan/estado/progreso.
- **Prueba de aceptación (definida antes de la corrida final; C1–C6, se exige6/6):**
  - C1 **Arquitectura y procedencia:** el estimador nuevo usa solo las6 vistas fit por estado; sus ecuaciones son desplazamientos de puntos medios de aristas internas visibles de A2 + posiciones2D observadas de los vértices proyectados; modelo lineal de morphs de la base verificada. No lee `RAW_INDEX`, parámetros verdaderos, `truth_geometry.npz` ni vistas/máscaras holdout. A1 RTMW se audita como sensibilidad y no se usa como término de forma si no aporta; se documenta.
  - C2 **Identificación regularizada:** diseño de rango numérico completo12 registrado (condición esperada>1e6: pares incr/decr casi opuestos); se resuelve ridge con restricciones de caja[0,1] por `lsq_linear`, λ elegido por principio de discrepancia solo con residuo de entrenamiento (tolerancia≤1,5e-4px, suelo de error de la base0,000110px); en los6 el solver termina con éxito, residuo cuadrático medio≤1,5e-4px y estimados dentro[0,1]. Se guardan λ, nit, residuos, valores, Δ y rango singular/condición.
  - C3 **Geometría real Blender:** en los6 estados, el error máximo por vértice de la malla real evaluada con los estimados frente a la verdad sintética es≤3,0 mm. Es el criterio geométrico original de T2, no se rebaja.
  - C4 **Holdout real Blender:** en los6 estados y las6 vistas holdout por estado (36 vistas), el IoU de la proyección real de la malla estimada frente al alfa GT es≥0,995 en todas. Criterio original de T2, no se rebaja.
  - C5 **Objetivo B alineado:** el estimado evaluado con `ObjectiveV2` en las6 vistas fit tiene `hard_iou8_mean`≥0,995 en cada estado y no empeora `soft_dice_mean` frente a la base; la verdad sigue siendo la referencia superior. Se reportan huecos verdad−estimado y comparación con v1.
  - C6 **Integridad, determinismo y evidencia:** los archivos/hash de T3, banco, observaciones, app y v1 no cambian; ejecutar dos veces el estimador reproduce bit a bit `ESTIMACIONES.json` (salvo timestamp fuera; se compara la sección cases/valores); `RESULTADO_ESTIMADOR.json` del grader original se conserva con su veredicto. No se declara aprobación de base ni producto.
  Se exige **6/6 C1–C6**. Si pasa, C queda como prototipo sintético v2 en los6 estados originales; **E (corpus fresco) sigue obligatorio** para generalización. Si falla C3/C4, se registra NO SUFICIENTE sin cambiar umbrales.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** No aplica en este paso de núcleo: no hay pantalla/flujo de usuario nuevos; la puerta T4/Parte5 sigue pendiente. Un CLI que pasa no se declara producto nativo.
- **Método de medición de precisión (obligatorio si `BASE_ANATOMICA`):** No aplica a esta pasada de motor sintético; se reportan error geométrico real en mm e IoU fino×8 holdout, no se presenta como validación anatómica R1–R6/R7.
- **Medidas de la base (obligatoria si `PRODUCTO`):** T3 activo de desarrollo NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:**6/6 C1–C6; en la capacidad heredada de T2 se exige6/6 estados con holdout todas≥0,995 y geom≤3 mm.
- **Herramientas existentes que reutilizo:** base de morphs v1 (`morph_basis.npz`, `BASIS_MANIFEST.json`), observación A2 `internal_reticle/data` (aristas internas visibles), proyecciones2D fit del banco, `trazo_objective_v2.ObjectiveV2`, validador real `blender_proportion_validate_estimate.py`, grader original `trazo_proportion_grade_estimate.py` y sus umbrales. A1 `semantic_landmarks` se audita, no se fuerza.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No; solo banco sintético T3 de desarrollo; línea congelada intacta.
- **Integración en el generador (obligatoria si `BASE_ANATOMICA`):** No aplica aún; la arquitectura queda como módulo del núcleo y no entra a la app hasta T4 con prueba nativa.
- **Marcas 2D — prioridad y estado (obligatorio si `BASE_ANATOMICA`):** No aplica. R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO` — T2 v2 C: estimador inverso regularizado anclado en retícula; A1, A2 y B cerrados; E aún pendiente.

## Pedido literal del usuario

> continua con el siguiente objetivo

## Qué herramienta/producto mejora esta pasada

- **Capacidad que se prepara:** estimar los12 morphs de proporciones desde correspondencias2D de la retícula interna visible, resolviendo por inversión lineal regularizada en vez de Powell×4; debe demostrar mejora real en malla Blender y holdout.
- **Opciones presentadas:** no se abren ramas nuevas: se implementa una sola arquitectura C, la inversa regularizada anclada en retícula. A1 landmarks RTMW no se usa si no aporta señal de forma; A2+B se usan como observación y objetivo de auditoría. No se toca la app.

## Punto de partida

- **Fase, capa y archivos afectados:** nuevo estimador y carpeta `estimador_v02/`; nuevos scripts de auditoría; documentación de control. No se modifica `estimador_v01` ni sus umbrales.
- **Estado en `docs/ESTADO_ACTUAL.md`:** A1/A2/B cerrados; C pendiente; T2 v1 NO SUFICIENTE4/6; T3 NO APROBADO.
- **Bloqueo o intento anterior que se evita:** v1 hacía Powell sobre silueta binaria×4 y agotaba presupuesto; C no usa ese objetivo ni ese optimizador. Los pares incr/decr casi opuestos son no identificables en su suma; se regulariza en caja para escoger una solución válida, no se afirma unicidad de parámetros.

## Cambio único

- **Qué se cambia:** se añade arquitectura C de inversión regularizada sobre retícula interna visible y su evaluación real; no se cambia objetivo B, umbrales, base, banco, app ni v1.
- **Qué no se toca y por qué:** observaciones A1/A2/B, morfos T3, banco, app y estimador v1 se conservan intactos. No se crea aún una nueva malla candidata ni se integra nada al producto.
- **Parámetros/valores concretos:** para cada estado y vista fit, cada arista interna visible aporta su punto medio2D observado; ecuación `A δ ≈ d` (dos filas por arista y vista); diseño apilado de las6 vistas; `min ||Aδ-d||² + λ||δ||²` con `x=base+δ∈[0,1]^12`; rejilla λ y regla de discrepancia en `C2`. Se registran condicionamiento y grados no identificables. No se leen parámetros/geometría verdadera en el estimador; la verdad solo se usa después para el veredicto C3/C4/C5.
- **Copia de seguridad/rollback:** carpeta nueva `estimador_v02/`; v1 intacto. Si no pasa criterios, queda NO SUFICIENTE y no se promueve ni se toca la app.

## Verificación

- [x] **C1 — arquitectura y procedencia:** estimador nuevo `trazo_reticle_inverse_estimator.py`; por estado usa las6 vistas fit (0,60,…,300), A2 `internal_visible_edge_indices` y las posiciones2D observadas de sus extremos proyectados. No lee `RAW_INDEX`, parámetros verdaderos, `truth_geometry`, profundidad, máscaras holdout ni verdad en el solver. No usa Powell ni×4. PASS.
- [x] **C2 — identificación regularizada:** 6 estados con matriz de diseño de rango numérico12 y condición≈**1 266 754–1 286 582** (pares incr/decr casi opuestos). `lsq_linear` con caja[0,1] terminó con éxito en los6; λ elegido por discrepancia (mayor λ de la rejilla con residuo≤1,5e-4 px): S00=10, S01=1, S02=10, S03=1, S04=10, S05=0,1. Residuo RMS máximo **9,587e-5 px**; estimados dentro[0,1]. PASS. No se afirma unicidad de parámetros.
- [x] **C3 — geometría real Blender:** error máximo por vértice: S00 **0,0 mm**, S01 **0,000477 mm**, S02 **0,004232 mm**, S03 **0,001276 mm**, S04 **0,001678 mm**, S05 **0,0042565 mm**. Todos≤3 mm; fuente T3 intacta. PASS.
- [x] **C4 — holdout real Blender:** **6/6 estados PASA; 36/36 vistas holdout≥0,995.** Mínimos por estado: S00 **0,99665929**, S01 **0,99669057**, S02 **0,99676563**, S03 **0,99654497**, S04 **0,99649884**, S05 **0,99657031**. El grader original conserva su veredicto6/6. PASS.
- [x] **C5 — objetivo B en fit:** estimado hard IoU×8≥0,995 en los6 y soft Dice≥base en los6; verdad y estimado coinciden hasta el redondeo subpíxel en cinco estados. **Matiz S02:** el soft Dice del estimado supera a la verdad por **3,38e-7** (empate numérico sub-ulp de la rasterización×8), mientras la verdad sigue mejor en hard IoU×8 por **8,48e-6**; la geometría real manda y el estimado tiene error0,004232 mm. No se oculta el empate. PASS según los umbrales predefinidos; `truth_strictly_better_soft_all=false` registrado.
- [x] **C6 — integridad y determinismo:** segunda corrida independiente reproduce `cases` y digest SHA `dceabf5f…`; T3 `d2d1d05d…`, banco `64eca90b…`, observaciones `9e074ca8…`, v1 `c273b277…` y app sin cambios. `RESULTADO_ESTIMADOR.json` original existe con `pass=true`. PASS.

Resultado comparado con v1 (mismo banco, mismos umbrales reales):

| Estado | v1 resultado | C/v2 geom máx mm | C/v2 holdout IoU mín | C/v2 resultado |
|---|---|---:|---:|---|
| S00_base | PASA | 0,000000 | 0,996659 | PASA |
| S01_cintura_ancha | PASA | 0,000477 | 0,996691 | PASA |
| S02_caderas_llenas | NO PASA (geom18,84 mm/holdout0,979021) | **0,004232** | **0,996766** | **PASA** |
| S03_piernas_llenas | NO PASA (holdout0,994204) | **0,001276** | **0,996545** | **PASA** |
| S04_torso_superior_reducido | PASA | 0,001678 | 0,996499 | PASA |
| S05_global_compacto | PASA | 0,004257 | 0,996570 | PASA |

**Mejora:** de **4/6 (66,67 %)** en v1 a **6/6 (100 %)** en C/v2 sobre los estados originales, con error geométrico máximo global **0,004257 mm** y peor holdout global **0,99649884**.

**Hallazgo de A1:** el desplazamiento medio de los23 RTMW entre estados es ~1,5–2,3 px (p95≈4,4–5,7 px), en gran parte jitter de articulaciones; no se fuerza como término de forma del inverso. Se conserva como observación semántica para pose/calidad/verificación futura. Por eso C usa la señal informativa A2+B, no todas por igual.

## Resultado y decisión

- **Qué queda realmente aplicado y qué queda pendiente:** aplicado un prototipo estimador v2 completo: `tools/trazo_reticle_inverse_estimator.py`, `estimador_v02/ESTIMACIONES.json`, `DISENO_IDENTIFICACION.json`, validación real Blender/holdout y `RESULTADO_ESTIMADOR.json` original. **PASA6/6 C1–C6 y6/6 estados en los umbrales originales.** Queda pendiente D incertidumbre/abstención y E corpus sintético fresco no visto; no es producto nativo.
- **Porcentaje de éxito medido:** **C1–C6=6/6; estados T2=6/6 (100 %), 0 fallos críticos**. En capacidad heredada: holdout36/36≥0,995 y geom6/6≤3 mm. Es sobre los6 estados originales del banco, no sobre estados nuevos.
- **Decisión:** C se marca **CERRADO**; el prototipo v2 pasa los umbrales originales donde v1 fallaba S02/S03. No se declara generalización nueva ni app. **No se modifica ni se reabre v1**. El siguiente paso de control es **D — incertidumbre y abstención**; después E (corpus fresco). No se abre vídeo real.
- **Siguiente paso:** D — cuantificar calidad/incertidumbre por parámetro/geometría, cobertura y abstención; después E — probar estados nuevos no usados en diseño. F/T3 real y G/app siguen bloqueados hasta corresponder.
- **`docs/ESTADO_ACTUAL.md` actualizado:** sí.

## Registro de alcance

- **Capa usada y por qué no es una desviación:** `PRODUCTO`, T2 v2 C, Fase0: nueva arquitectura del estimador del núcleo.
- **Activo reutilizable o capacidad de usuario que queda disponible:** módulo/prototipo T2 v2 de estimación inversa regularizada sobre retícula interna, con validación real y6/6 en banco original. No es capacidad de usuario nativa hasta T4. Limitación obligatoria: usa correspondencias2D de la retícula sintética A2 con identidad de aristas; la extracción/asociación desde vídeo real no está resuelta.
- **¿Se abandonó alguna parte necesaria del flujo?** No; se conserva el estándar de malla real/holdout y se pospone E hasta cerrar C.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
