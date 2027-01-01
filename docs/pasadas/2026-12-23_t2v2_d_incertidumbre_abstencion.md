# Reporte de pasada — 2026-12-23 — T2 v2 D: incertidumbre, calidad y abstención

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — T2 v2 paso activo D del [`PLAN_ACCION_T2V2.md`](../PLAN_ACCION_T2V2.md): cuantificar incertidumbre/calidad del estimado C y abstenerse cuando la evidencia no baste.
- **Fase del PLAN_PRODUCTO:** `0` (núcleo sintético; no es T3 vídeo real ni T4 app).
- **Historia de usuario / objetivo:** «No quiero un estimador que siempre devuelva números: necesito saber cuánto confiar en cada estimado, qué parámetros son débiles, qué cobertura de observación lo sostiene y que se abstenga ante datos insuficientes o inconsistentes.»
- **Entrega verificable:** `tools/trazo_uncertainty_d.py`; `docs/references/motor_proporciones/estimador_v02/INCERTIDUMBRE_D.json` y `ESTRES_ABSTENCION_D.json`; reporte/estado/progreso. La evaluación C real en Blender y sus resultados originales no se modifican.
- **Prueba de aceptación (D1–D6, se exige6/6; se fija antes de correr la auditoría):**
  - D1 **Completitud:** para los6 estados estimados hay por parámetro: valor, delta, dirección débil/no identificable, proxy de error observable e intervalo/etiqueta; por estado: cobertura por vista, aristas usadas, residuo, λ, incertidumbre geométrica por LOVO (dejar una vista fit fuera y reajustar con las otras5), predicción en vista dejada fuera, calidad y decisión. Nada se rellena si no hay observaciones.
  - D2 **Confianza de los casos válidos:** los6 originales quedan `ESTIMADO_CONFIANZA_ALTA` (no se abstienen); residuo≤1,5e-4 px; LOVO de geometría con desviación máxima≤1,0 mm; cada LOVO predice la vista excluida con error máximo≤0,10 px; cobertura mínima por vista≥1000 aristas internas.
  - D3 **Abstención por falta de evidencia:** en los controles degradados predefinidos sin observación, con solo2 vistas o con solo3 vistas, el sistema devuelve `ABSTENER_INSUFICIENTE_COBERTURA` y no promueve un estimado a confianza.
  - D4 **Abstención por inconsistencia:** en los controles con ruido gaussianoσ=2 px en todos los puntos medios, con5 % de outliers ±20 px, o con una vista desplazada10 px, el sistema devuelve `ABSTENER_INCONSISTENCIA_RESIDUAL` (residuo>tolerancia) o `ABSTENER_INESTABLE`; 3/3 detectados, ninguno queda confianza.
  - D5 **Separación de niveles:** un control con4 vistas válidas queda `ESTIMADO_CONFIANZA_MEDIA` (tier B) sin abstenerse; los6 originales son tier A; los controles D3/D4 son totalmente rechazados/no confiables. Se prueban los tres niveles.
  - D6 **Integridad/determinismo:** hashes de T3/banco/observaciones/app/v1 intactos; dos ejecuciones reproducen digest de incertidumbre y de controles; C y sus artefactos no se reescriben.
  Se exige **6/6**. La incertidumbre es condicional al banco sintético y al sensor de retícula A2; no es una probabilidad calibrada ni demuestra generalización a estados nuevos (E pendiente).
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** No aplica aún: capa de decisión del núcleo; T4 nativa pendiente.
- **Método de medición de precisión (obligatorio si `BASE_ANATOMICA`):** No aplica; se reportan residuos px, desviaciones geométricas mm LOVO y tasas de abstención; no R1–R6/R7.
- **Medidas de la base (obligatoria si `PRODUCTO`):** T3 activo de desarrollo NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:**6/6 D1–D6; dentro de D3:3/3 controles; D4:3/3.
- **Herramientas existentes que reutilizo:** estimador C y su `ESTIMACIONES.json`/`DISENO_IDENTIFICACION.json`, base de morphs, A2 retícula interna visible, `trazo_objective_v2`, validación real C (no se repite Blender porque D no cambia la estimación original). C code se importa/reutiliza conceptualmente sin modificarlo.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No; banco sintético T3 desarrollo.
- **Integración en el generador (obligatoria si `BASE_ANATOMICA`):** No aplica; capa analítica CLI.
- **Marcas 2D — prioridad y estado (obligatorio si `BASE_ANATOMICA`):** No aplica. R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO` — T2 v2 D: incertidumbre, calidad y abstención del estimador inverso C.

## Pedido literal del usuario

> dime un porcentage aproximado de progreso y continua

## Qué herramienta/producto mejora esta pasada

- **Capacidad que se prepara:** política de confianza y abstención que impide presentar como fiables estimados con observación insuficiente, mal condicionados o inconsistentes; salud del motor para E/T3.
- **Opciones presentadas:** se ejecuta D del plan, sin abrir E ni vídeo real/app. El porcentaje orientativo se dará separando motor sintético de producto final.

## Punto de partida

- **Fase, capa y archivos afectados:** nuevo script `trazo_uncertainty_d.py`; dos JSON nuevos en `estimador_v02/`; documentación. No se toca el estimador C validado.
- **Estado en `docs/ESTADO_ACTUAL.md`:** C CERRADO, T2 v2 6/6 originales, error geom máx0,004257 mm, holdout36/36; D pendiente; E obligatorio.
- **Bloqueo/intento anterior que se evita:** no usar el error estándar ingenuo de ridge como confianza (el shrinkage ocultaría direcciones no identificables); no declarar probabilidad calibrada; no abstenerse siempre ni devolver números ante basura.

## Cambio único

- **Qué se cambia:** se añade una capa de decisión D con: covarianza observable en subespacio fuerte (las direcciones singulares<1 se declaran débiles/no identificables, no se les inventa confianza), cobertura observacional, incertidumbre geométrica empírica LOVO, tiers A/B y estados de abstención. Se ejecutan controles sintéticos de degradación sin modificar datos originales.
- **Qué no se toca:** C/`ESTIMACIONES.json`, `AUDITORIA_C.json`, validación real Blender, T3, banco, observaciones, app, v1.
- **Parámetros/valores concretos:** umbrales predefinidos:
  - cobertura mínima para estimar: ≥4 vistas fit con aristas internas visibles y ≥1000 aristas/vista y ≥4000 aristas totales; si no→`ABSTENER_INSUFICIENTE_COBERTURA`.
  - consistencia: residuo RMS de entrenamiento≤1,5e-4 px (misma tolerancia C); si no→`ABSTENER_INCONSISTENCIA_RESIDUAL`.
  - estabilidad LOVO en6 originales: desviación geométrica máxima≤1,0 mm y error de predicción de la vista dejada fuera≤0,10 px; si excede→`ABSTENER_INESTABLE`.
  - tierA:6 vistas, ≥1000 aristas/vista, LOVO estable≤1 mm, residuo≤tol; tierB: estimación posible con4–5 vistas válidas y consistencia/estabilidad disponibles; resto abstención. Los umbrales LOVO se aplican al original con6 vistas; con<6 el LOVO no es evaluable a6 y la falta de vistas ya baja a B.
  - controles D3: quitar todas las vistas; dejar2; dejar3 → abstención por cobertura. D4: ruido normal deterministaσ2 px; outliers5 % desplazados±20 px; una vista desplazada(+10,+10) px → no confianza. D5: dejar4 vistas sanas → B. No se usan nombres de estado ni verdad para decidir; la verdad solo se lee después para diagnóstico de error de controles. 
  - proxy de error por parámetro: usar solo direcciones observables σ>1 para `se_observable` (con σ_residuo=max(residuo,1e-6px) documentado como proxy) y `weak_energy_fraction=Σ_{σ≤1}v_ki²`; si energía débil>0,10 se marca `NO_IDENTIFICABLE_INDIVIDUALMENTE`; no se publica un intervalo gaussiano falso para esas direcciones. Se dan rangos empíricos por parámetro de las6 soluciones LOVO como medida de sensibilidad, no intervalo de confianza.
- **Copia de seguridad/rollback:** JSON nuevos; si algún control falla, D no pasa y no se promociona. No se modifica C.

## Verificación

- [x] **D1 — completitud:** `INCERTIDUMBRE_D.json` contiene los6 estados con12 parámetros cada uno, cobertura por vista, SVD, proxy observable, intervalo cuando aplica, LOVO, calidad y decisión; `ESTRES_ABSTENCION_D.json` contiene7 controles. PASS.
- [x] **D2 — confianza casos válidos:** **6/6 `ESTIMADO_CONFIANZA_ALTA`, tier `A_ALTA`**, sin abstenerse. Residuo máximo de entrenamiento **9,587e-5 px**≤1,5e-4; LOVO de geometría: desviación máxima **0,00271964 mm** (S02)≤1 mm; predicción máxima en vista dejada fuera **0,00248372 px**≤0,10 px; mínimo de aristas internas por vista **3636**≥1000. PASS.
- [x] **D3 — abstención por falta de evidencia:** **3/3** controles (`0`, `2` y `3` vistas) → `ABSTENER_INSUFICIENTE_COBERTURA`, tier `RECHAZADO`, sin promover estimado. PASS.
- [x] **D4 — abstención por inconsistencia:** **3/3** controles:
  - ruido gaussiano σ2 px → residuo **2,003734 px** → `ABSTENER_INCONSISTENCIA_RESIDUAL`;
  -5 % outliers ±20 px → residuo **4,397749 px** → `ABSTENER_INCONSISTENCIA_RESIDUAL`;
  -una vista desplazada10 px → residuo **3,625152 px** → `ABSTENER_INCONSISTENCIA_RESIDUAL`.
  Ninguno queda como confianza. PASS.
- [x] **D5 — niveles separados:** original6 tier A/confianza alta; control con4 vistas sanas → **`ESTIMADO_CONFIANZA_MEDIA`, tier `B_MEDIA`**, residuo1,5975e-5 px, no se rechaza; los6 controles de cobertura/consistencia quedan rechazados. PASS.
- [x] **D6 — integridad/determinismo:** segunda ejecución independiente en directorio temporal reproduce `cases` de incertidumbre y de estrés; hashes de T3 `d2d1d05d…`, banco `64eca90b…`, observaciones `9e074ca8…`, v1 `c273b277…`, app `48fecebb…` y auditoría C `33f5cb59…` intactos. `AUDITORIA_D.json`: **PASA6/6**. PASS.

**Parámetros débiles (no identificables individualmente por este sensor):** los seis controles emparejados `measure-waist-circ-incr/decr`, `measure-thigh-circ-incr/decr`, `measure-calf-circ-incr/decr` tienen energía en direcciones singulares<1 entre≈0,30 y0,70; se etiquetan `NO_IDENTIFICABLE_INDIVIDUALMENTE` y **no se les publica intervalo gaussiano**. Los otros seis (`hips-circ`, `hip-scale-horiz`, `hip-scale-depth`, `buttocks-volume`, `bust-circ`, `shoulder-dist-decr`) son observables estables con proxy de error lineal muy pequeño (~1e-7–9e-7 de morph a partir del residual sintético) y rango LOVO empírico estrecho. Esos SE/rangos son solo del subespacio observable y del banco sintético; **no incluyen sistemático de modelo/sensor ni son probabilidad calibrada**.

## Resultado y decisión

- **Qué queda realmente aplicado y qué queda pendiente:** aplicada capa D `trazo_uncertainty_d.py`: cobertura/calidad, SVD y etiquetas de no identificabilidad, proxy de error observable, LOVO geométrico y de predicción, tiers A/B y abstención por cobertura/inconsistencia. Evidencia `estimador_v02/{INCERTIDUMBRE_D.json,ESTRES_ABSTENCION_D.json,AUDITORIA_D.json}`. Queda pendiente E — corpus sintético fresco de estados nuevos y generalización; D no cambia los estimados C validados ni la app.
- **Porcentaje de éxito medido:** **6/6 D1–D6**, **7/7 controles de estrés** (3 cobertura+3 inconsistencias+1 control tierB). PASS.
- **Decisión:** D se marca **CERRADO**. Confianza alta solo para los6 originales con cobertura completa; el estimador **se abstiene correctamente** ante falta de observación/inconsistencia, y declara parámetros débiles. No se declara probabilidad calibrada ni generalización nueva.
- **Siguiente paso:** **E — corpus sintético fresco** con estados no usados en diseño; mantendrá los mismos umbrales reales/calidad para confirmar generalización. No se abre T3 real/app.
- **`docs/ESTADO_ACTUAL.md` actualizado:** sí.

## Registro de alcance

- **Capa usada y por qué no es una desviación:** `PRODUCTO`, T2 v2 D, Fase0: capa de confianza/abstención del motor.
- **Activo reutilizable o capacidad de usuario que queda disponible:** política/decisión D reutilizable por el motor (`INCERTIDUMBRE_D.json`, `ESTRES_ABSTENCION_D.json`, `AUDITORIA_D.json`), no UI. Tiers y abstention operan sobre el estimador sintético C.
- **¿Se abandonó alguna parte necesaria del flujo?** No; se impide sobreconfianza antes de abrir estados nuevos.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
