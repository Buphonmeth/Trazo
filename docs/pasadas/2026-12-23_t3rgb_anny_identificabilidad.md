# Reporte de pasada — 2026-12-23 — T3-RGB: identificabilidad de Anny desde silueta controlada

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; línea Anny abierta tras ANNY-PASA5/5: antes de ajustar a vídeo real, medir si sus parámetros fenotípicos son identificables desde una silueta controlada.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Sigue la recomendación: intenta ajustar parámetros de Anny a observaciones. Empieza con verdad sintética controlada del propio Anny para saber si proportions y weight pueden recuperarse de una silueta y si hay ambigüedad antes de gastar cómputo en vídeo real.»
- **Entrega verificable:** `tools/trazo_anny_identifiability.py`; `t3_rgb_v2/anny_fit_R1/ANNY_IDENTIFICABILIDAD.json`,validación y curvas/grid. Usa instalación Anny aislada ya existente; no T3/app.
- **Prueba de aceptación (ANNYF-1–ANNYF-5):**
  - ANNYF-1: cargar Anny vendor rig makehuman CPU,caché caliente;pose identidad;generar silueta binaria a partir de vértices/caras proyectadas ortográficamente (x horizontal,z vertical) con renderizador local; sin usar silueta como entrada del modelo.
  - ANNYF-2: objetivo sintético conocido con resto de fenotipos fijos; comparar firma de101 anchuras exteriores normalizadas por altura y/o IoU de silueta tras normalizar por altura. Reportar error en el valor verdadero.
  - ANNYF-3: barrido1D de `proportions` fijando `weight` verdadero; recuperar mínimo,error y margen frente a segundo mínimo separado. Criterio de recuperación: |p_hat−p_true|≤0,05 y error normalizado en verdad≤0,01.
  - ANNYF-4: mapa2D `weight×proportions` con paso grueso fijo; listar mejores candidatos y diferencia de coste con el verdadero. Si varios candidatos lejanos empatan (coste a≤0,005 del mínimo), declarar NO IDENTIFICABLE EN UNA VISTA; no elegir arbitrariamente.
  - ANNYF-5: límites/integridad: silueta sintética sin ropa/perspectiva/ruido; resultado no es ajuste a vídeo real ni a T3 ni estimación de medidas reales; no se promedian tamaños; T3/app/R3 intactos.
  Se exige5/5 de ejecución. El dictamen de identificabilidad se reporta sin forzarlo: `PROPORTIONS_RECUPERABLE_1D`, `NO_IDENTIFICABLE_EN_UNA_VISTA`, etc.
- **Prueba en la app nativa:** no aplica; prueba local de modelo de investigación.
- **Método de medición de precisión:** error de firma de anchura sintética y ambigüedad de coste; no anatomía real.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**5/5 de ejecución; identificabilidad condicional. **Reutiliza:** Anny vendor0.6.2,pose raíz,render local numpy/PIL. **Referencias de la elfa:** no.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] ANNYF-1: Anny vendor CPU, rig makehuman163,pose identidad; renderizador ortográfico local de27 420 triángulos a máscara binaria. PASS.
- [x] ANNYF-2: objetivo sintético conocido (weight0,65,proportions0,75,resto fijo,gender1,0),firma de101 anchuras normalizadas por altura; coste en verdad0,0. PASS.
- [x] ANNYF-3: barrido1D de proportions0,05–0,95 recupera exactamente **0,75** (RMS0,0);vecino0,70 da RMS0,00172. PASS.
- [x] ANNYF-4: grid190 candidatos weight×proportions; verdad coste0, pero **97 candidatos** quedan a≤0,005 del mínimo,con distancia L1 hasta0,75 del verdadero; p.ej.(0,55;0,75) RMS0,00179,(0,75;0,75) RMS0,00211. PASS como reporte.
- [x] ANNYF-5: silueta sintética sin ropa/perspectiva;no ajuste real/T3/morphs; T3/app/R3 intactos. PASS.

**Dictamen:** `PROPORTIONS_RECUPERABLE_1D / WEIGHT_PROPORTIONS_NO_IDENTIFICABLES_EN_UNA_VISTA`. Si se conoce/fija weight, proportions se recupera casi exactamente de una silueta frontal limpia. Si weight y proportions son ambos desconocidos, una sola silueta no los separa: distintos pares (weight0,55/0,65/0,75 con proportions0,75) dan casi el mismo contorno. No se elige el candidato más cercano a la verdad; se reporta la ambigüedad.

## Resultado
- **ANNYF PASA5/5 de ejecución; identificabilidad parcial.** Evidencia `anny_fit_R1/{ANNY_IDENTIFICABILIDAD.json,VALIDACION_ANNYF.json,anny_profiles.npz}`; fuente SHA `d83ab8c8…`,≈46 s. Demuestra que el optimizador/firma local puede recuperar `proportions` en condiciones controladas cuando se fija `weight`,pero **weight y proportions no son identificables conjuntamente desde una vista**. No es aún un ajuste a vídeo real ni una transferencia a T3.
- **Consecuencia:** antes de ajustar a vídeo hay que romper la ambigüedad con más información (vista lateral/profundidad,circunferencias,parámetros fijados por conocidos o regularización con datos reales) y validar con retención. R3 sigue bloqueado; no se promedian tamaños.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
