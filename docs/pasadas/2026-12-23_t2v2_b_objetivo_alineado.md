# Reporte de pasada — 2026-12-23 — T2 v2 B: objetivo alineado con la evaluación fina ×8

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — T2 v2 paso activo B del [`PLAN_ACCION_T2V2.md`](../PLAN_ACCION_T2V2.md): reemplazar como objetivo de ajuste el IoU binario raster ×4 de v1 por una función fina ×8 con cobertura suave, sin entrenar todavía una arquitectura nueva.
- **Fase del PLAN_PRODUCTO:** `0`.
- **Historia de usuario / objetivo:** «Necesito una función objetivo para T2 v2 que mida la cobertura de la malla a resolución fina ×8 contra el alfa suave real y que favorezca la verdad sobre los estimados v1; el objetivo grueso×4 no debe seguir marcando el rumbo del ajuste.»
- **Entrega verificable:** `tools/trazo_objective_v2.py` (clase/funciones reutilizables y CLI `verify-all`); `docs/references/motor_proporciones/objetivo_v2/` con `OBJECTIVE_V2_PROOF.json`, `TABLA_OBJETIVO_V2.csv`, manifiesto y verificación. Actualización de plan de acción/estado/progreso. El módulo v1 queda como legado intacto; el nuevo objetivo es el que usarán las siguientes pasadas.
- **Prueba de aceptación (definida antes de ejecutar; B1–B6, se exige6/6):**
  - B1: el objetivo usa cobertura a ×8 y alfa suave del render; `loss = 1 - mean(soft_dice)`; el evaluador devuelve también IoU binario fino×8 con umbral0,5 vs alfa>127. No usa raster×4 ni máscara binaria como objetivo principal.
  - B2: en los6 estados, sobre las6 vistas fit, la verdad sintética supera estrictamente al estimado v1 en `soft_dice` medio; en los5 estados no base también supera a la línea base. Para S00, base=verdad y ambos superan a v1. Es decir, verdad (o verdad/base empatados en S00) es el máximo y v1 nunca gana.
  - B3: la misma propiedad se cumple en el `hard_iou8` medio: verdad>v1 en los6; verdad>base en los5 estados no base; en S00 base=verdad y ambos>v1. No se exige que la base supere a v1 en los estados donde v1 sí mejora la línea base. No hay inversión grueso/fino en la métrica alineada.
  - B4: el `hard_iou8` calculado por el nuevo objetivo para la verdad coincide con el IoU fino ya auditado de las máscaras proyectadas del banco: diferencia absoluta máxima≤1e-4 por estado medio.
  - B5: el módulo no lee parámetros verdaderos al evaluar candidatos normales; el manifiesto registra que la verdad solo se usa en el CLI de auditoría B2/B3. Resultado determinista y reproducible; el objetivo v1 no se modifica.
  - B6: hashes/integridad de T3, banco, observaciones, app y v1; documentación de control actualizada.
  Se exige **6/6 B1–B6**. Se mide que el objetivo alinee con la evaluación fina; no demuestra aún capacidad de un estimador v2 ni autoriza abrir C/D/E.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** No aplica: módulo de objetivo del núcleo en CLI, sin UI ni capacidad de usuario.
- **Método de medición de precisión (obligatorio si `BASE_ANATOMICA`):** No aplica como validación anatómica. Se miden Dice suave e IoU binario de cobertura sintética; no R1–R6/R7.
- **Medidas de la base (obligatoria si `PRODUCTO`):** T3 sigue activo de desarrollo NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:**6/6 B1–B6.
- **Herramientas existentes que reutilizo:** base lineal de morphs verificada, proyecciones y topologías por estado del banco, renders RGBA/alpha, estimados v1 y sus resultados graduados, diagnóstico v1 que detectó la inversión×4/×8, `Problem.projected_xy`/concepto de raster subpixel×8 del validador de banco.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No; solo T3 de desarrollo y banco sintético. Línea congelada intacta.
- **Integración en el generador (obligatoria si `BASE_ANATOMICA`):** No aplica todavía; el objetivo será consumido por la arquitectura C.
- **Marcas 2D — prioridad y estado (obligatorio si `BASE_ANATOMICA`):** No aplica. R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO` — T2 v2 B: objetivo fino×8 con cobertura suave; A1/A2 cerrados; C aún no iniciado.

## Pedido literal del usuario

> continua

## Qué herramienta/producto mejora esta pasada

- **Capacidad que se prepara:** objetivo alineado con la evaluación fina para que el futuro estimador no persiga una métrica gruesa sesgada. Es un componente del núcleo, no una UI.
- **Opciones presentadas:** se ejecuta B según plan de control; no se abre C ni se toca la app.

## Punto de partida

- **Fase, capa y archivos afectados:** nuevo script/módulo `trazo_objective_v2.py`, carpeta nueva `objetivo_v2/`, documentación. No se modifica estimador v1, banco, T3 ni app.
- **Estado en `docs/ESTADO_ACTUAL.md`:** C1 observacional cubierto; A1 y A2 cerrados; B pendiente; T2 v1 cerrado 4/6.
- **Bloqueo que se evita:** no reutilizar el `Problem(raster_scale=4)` de v1 como objetivo; no volver a aceptar un estimado que gane en×4 y pierda en×8.

## Cambio único

- **Qué se cambia:** se añade la función objetivo v2 y su prueba de alineación contra verdad/v1/base. No se optimiza ni se propone aún arquitectura nueva; v1 intacto como legado.
- **Qué no se toca:** T3, banco, observaciones, app, estimador v1, umbrales de capacidad. Solo se leen renders/alpha del banco fit y base de morphs; la verdad solo se consulta en el CLI de auditoría para verificar orden.
- **Parámetros/valores concretos:** raster×8 con `cv2.INTER_AREA` → cobertura continua `cov∈[0,1]`; objetivo `mean soft Dice = mean_v 2Σ(cov·alpha)/ (Σcov²+Σalpha²)` sobre las6 vistas fit; `loss=1-mean`; métrica binaria fina `IoU(cov>0.5, alpha>127)`. Se evalúan `base`, `truth` y `est_v1` por estado, con topología evaluada del estado correspondiente. El objetivo base no ve verdad; el `verify-all` usa verdad solo para comprobar ranking B2–B4.
- **Copia de seguridad/rollback:** todo nuevo en `objetivo_v2/`; v1 y anteriores intactos. Si B falla no se usa el objetivo ni se abre C.

## Verificación

- [x] **B1 — objetivo fino y suave:** `ObjectiveV2` rasteriza la malla proyectada a **×8**, downsamplea con `INTER_AREA` a cobertura continua en[0,1] y usa `loss = 1 - mean soft Dice` contra el alfa suave del render; devuelve además IoU fino×8 como métrica binaria. No usa×4 ni máscara binaria como pérdida principal. PASS.
- [x] **B2 — ranking soft Dice:** verdad>v1 en los6; verdad≥base en los6; verdad>base en los5 estados no base (S00 base=verdad). PASS.
- [x] **B3 — ranking hard IoU×8:** verdad>v1 en los6; verdad≥base en los6; verdad>base en los5 estados no base. PASS.
- [x] **B4 — coincide con la evaluación auditada:** `hard_iou8` del objetivo en la verdad coincide con el IoU real de las máscaras proyectadas del banco; **diferencia máxima 0,0** ≤1e-4. PASS.
- [x] **B5 — sin verdad en el objetivo normal:** `ObjectiveV2.evaluate/loss/coverage` no leen verdad ni parámetros verdaderos; el CLI `verify-all` lee la verdad únicamente para auditar el ranking. Sin aleatoriedad. PASS.
- [x] **B6 — integridad:** T3 SHA `d2d1d05d…`, banco `64eca90b…`, estimaciones v1 `c273b277…`, `trazo_proportion_estimate.py` intacto y v1 marcado como objetivo legado. PASS.

Tabla de evidencia (medias sobre6 vistas fit):

| Estado | soft base | soft verdad | soft v1 | hard×8 base | hard×8 verdad | hard×8 v1 |
|---|---:|---:|---:|---:|---:|---:|
| S00_base | 0,99966005 | 0,99966005 | 0,99961685 | 0,99681986 | 0,99681986 | 0,99619354 |
| S01_cintura_ancha | 0,99672848 | **0,99966550** | 0,99964004 | 0,99014765 | **0,99686667** | 0,99638157 |
| S02_caderas_llenas | 0,98257131 | **0,99967530** | 0,99741341 | 0,96157856 | **0,99685657** | 0,99114400 |
| S03_piernas_llenas | 0,98797281 | **0,99966955** | 0,99932162 | 0,97070503 | **0,99687567** | 0,99514332 |
| S04_torso_superior_reducido | 0,99331441 | **0,99964622** | 0,99959479 | 0,98105993 | **0,99673277** | 0,99603827 |
| S05_global_compacto | 0,98897192 | **0,99966773** | 0,99961187 | 0,97154806 | **0,99671841** | 0,99603470 |

En todos los estados la verdad es el máximo o empata con la base (S00); **v1 queda por debajo en las dos métricas finas**. Las diferencias soft en estados casi resueltos son pequeñas (p. ej. S01 +0,00002546); por eso se reporta también el IoU×8 y no se usa el soft Dice aislado como validación de producto.

## Resultado y decisión

- **Qué queda realmente aplicado y qué queda pendiente:** aplicado el módulo `tools/trazo_objective_v2.py` con evaluación fina×8/cobertura suave y prueba de ranking. Es el objetivo que deberá consumir la nueva arquitectura C. **No se implementa ni se entrena todavía C**; el estimador v1 no se reabre. La verdad sigue fuera de `ObjectiveV2.evaluate/loss`.
- **Porcentaje de éxito medido:** **6/6 B1–B6=100 %**, 0 fallos críticos. Es alineación del objetivo, no capacidad del estimador.
- **Decisión:** B se marca **CERRADO** en `PLAN_ACCION_T2V2.md`; queda disponible para C. No se abre C automáticamente en esta pasada; el plan es un solo paso activo cada vez.
- **Siguiente paso:** C — nueva arquitectura estimadora que use A1/A2+B, con identificación regularizada, sin volver a Powell×4.
- **`docs/ESTADO_ACTUAL.md` actualizado:** sí.

## Registro de alcance

- **Capa usada y por qué no es una desviación:** `PRODUCTO`, T2 v2 B, Fase0: objetivo del estimador del generador.
- **Activo reutilizable o capacidad de usuario que queda disponible:** módulo de objetivo v2 reutilizable por el futuro estimador y evidencia de ranking; no es capacidad de usuario.
- **¿Se abandonó alguna parte necesaria del flujo?** No; se corrige la métrica de ajuste que causó la inversión documentada.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
