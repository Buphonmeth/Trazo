# Reporte de pasada — 2026-12-24 — T3-RGB: prueba de equivalencia del proxy con BODY2

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — rama B T3-RGB, forward de medidas; puerta de definición con BODY2 antes de construir la jacobiana.
- **Fase del PLAN_PRODUCTO:** `3` — estimador de proporciones sobre verdad sintética (apoyo técnico de la rama T3-RGB).
- **Historia de usuario / objetivo anatómico:** «Haz la prueba de equivalencia con el launcher y sin vigilar cada prueba; quiero saber si el proxy medido puede sustituir la definición BODY2.»
- **Entrega verificable:** `tools/trazo_forward_t3_equivalencia_body2.py` (lote automático); `forward_R1/equivalencia_BODY2_R1/` con segmentación Sapiens2, landmarks RTMW, anchos BODY2 por muestra, comparación contra los 70 JSON del proxy e índice/decisión final.
- **Prueba de aceptación (BEQ-1–BEQ-7):**
  - BEQ-1: selección predeclarada de 19 muestras: `base_000`, dosis 0.0 y 1.0 de los cuatro morphs directos de muslo/pantorrilla, y la dosis extrema superior disponible de los otros diez morphs (1.0; para `measure-bust-circ-incr`, que ya está en baseline 1.0, se usa 0.75); sin mirar resultados.
  - BEQ-2: Sapiens2 seg procesa los 19 renders y produce mapas de las dimensiones del render con torso/clases corporales.
  - BEQ-3: RTMW local produce 23 landmarks y scores por muestra; se preservan npz/SHA.
  - BEQ-4: el medidor replica el algoritmo BODY2 (clase de parte, lado, DT≥0.6·max, salto al núcleo, ancho perpendicular, normalización por sqrt(área torso)); faltantes null con motivo.
  - BEQ-5: se emparejan los ocho anchos BODY2 con los ocho del proxy por muestra/sección y se reportan pares válidos, correlaciones de Pearson/Spearman, acierto de signos y error relativo absoluto mediano.
  - BEQ-6: el veredicto se calcula con el criterio predeclarado: para cada sección, ≥12 pares válidos y Pearson≥0.90 y Spearman≥0.90 y signos 100 % y error relativo absoluto mediano≤0.15. Si pasa las ocho: `PROXY_COMPATIBLE_EN_CRIBA_PRELIMINAR`; si sólo pasa correlación/signos: `PROXY_CORRELACIONADO_PERO_NO_EQUIVALENTE`; si no: `PROXY_RECHAZADO_COMO_SUSTITUTO_BODY2`. La prueba parcial no valida las 70.
  - BEQ-7: integridad: hashes de los 19 renders, los 19 JSON proxy del lote, los 70 originales y la T3 fuente no cambian; no se modifica ninguna muestra ni la app.
  Se exige 7/7 de ejecución/reporte; el veredicto puede ser negativo.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** no aplica; prueba técnica de medición por lotes.
- **Método de medición de precisión (obligatorio si `BASE_ANATOMICA`):** anchos 2D BODY2 sobre render frontal T3 existente (`_after.png`), segmentación Sapiens2 0.4B seg CPU, RTMW Wholebody local y normalización sqrt(área de la clase torso en píxeles). Es una prueba controlada de definición, no verdad anatómica.
- **Medidas de la base (obligatoria si `PRODUCTO`):** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. No cambia ningún gate.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 7/7 de ejecución y reporte; el criterio de compatibilidad puede dar positivo o negativo. Fallo crítico: perder hashes, escribir valores faltantes como cero o declarar equivalencia sin datos.
- **Herramientas existentes que reutilizo:** `tools/blender_forward_t3_medir.py` y `trazo_forward_t3_medir_lote.py` (salidas proxy), `tools/trazo_body_thickness_calibrated.py` (algoritmo BODY2 de referencia), Sapiens2 0.4B seg y RTMW local.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No; se usan renders T3 de desarrollo y modelos locales.
- **Integración en el generador (obligatoria si `BASE_ANATOMICA`):** el dictamen decide si la jacobiana puede construirse con el proxy ya medido o si hay que sustituir el operador por el pipeline BODY2/proyectado; no convierte T3 en base aprobada.
- **Marcas 2D — prioridad y estado (obligatorio si `BASE_ANATOMICA`):** no se tocan marcas 2D; R7 sigue 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_BASE_ANATOMICA`

Solo el usuario puede marcar `APROBADO_POR_USUARIO`. No usar «terminado/completo»
si el flujo de usuario o el activo de base no está probado.

## Pedido literal del usuario

> has la prueba con el launcher y no la tienes que monitorear

## Qué herramienta/producto mejora esta pasada

- Capacidades que faltan: comparar el proxy con una medición BODY2 efectiva sobre las muestras T3 y decidir si sirve para el forward.
- Opciones presentadas al usuario (beneficio/coste/riesgo/recomendación) y su decisión: el usuario pidió ejecutar la prueba; se usa el lote sin supervisión manual y se lee sólo el índice final.

## Punto de partida

- Fase, capa y archivos afectados: forward de medidas; nuevo lote `equivalencia_BODY2_R1/`.
- Escena/archivo base y versión: T3 SHA `d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6`; 70 medidas proxy en `forward_R1/medicion_R1/`.
- Estado en `docs/ESTADO_ACTUAL.md`: lote de 70 medidas proxy completado; equivalencia BODY2 pendiente.
- Bloqueo o intento anterior conocido que se evita: no usar las métricas legacy mm ni los pilotos antiguos; no asumir que el proxy es BODY2 por compartir nombre de normalización.

## Cambio único

- Qué se cambia: se añade un lanzador/prueba de lote que ejecuta Sapiens2 seg sobre renders T3, obtiene RTMW, aplica la medición BODY2 y compara con el proxy; escribe un índice final. Se ejecuta una sola vez en segundo plano.
- Qué **no** se toca y por qué: T3, muestras, renders, proxy JSON, app nativa, protocolo de muestreo y gates.
- Parámetros o valores concretos: 19 muestras predeclaradas; Sapiens2 0.4B seg CPU; RTMW Wholebody modo balanced CPU; criterio BEQ-6.
- Copia de seguridad/rollback: todo en `forward_R1/equivalencia_BODY2_R1/`; rollback: borrar ese directorio. Los insumos son de sólo lectura.

## Verificación

### Si `BASE_ANATOMICA`
- [x] Activo que deja esta pasada (malla/textura/marcas/morphs/base): resultados de equivalencia y decisión; no modifica mallas.
- [x] Prueba de forma/calidad y comparación con referencias aplicables: comparación numérica proxy↔BODY2 bajo el criterio predeclarado.
- [x] Todas las marcas pedidas localizadas y aplicadas a la malla (R7 si aplica): no aplica; R7 sigue 0/368233.
- [x] Inventario de marcas 2D actualizado: sin cambios; no se tocan marcas.
- [x] Cómo se integra en el generador y qué falta para que sea base editable/vestible: la prueba rechaza el proxy como sustituto de BODY2; hay que medir el forward con la definición proyectada y repetir antes de la jacobiana. Pose sigue pendiente.
- [x] Limitaciones o fallos residuales: cribado de 19 muestras (no las 70); segmentación/landmarks sobre render T3; el resultado negativo no es fallo de forma de T3 sino incompatibilidad del proxy con BODY2.

Capturas, rutas y valores medidos (no solo impresiones):

- Antes: no había prueba BODY2 sobre las muestras T3.
- Después: `tools/trazo_forward_t3_equivalencia_body2.py` creado y ejecutado como lote único no atendido (`run_id equivalencia_BODY2_20261224T112626Z`, 533,933 s). Sapiens2 procesó 19 renders en 517,324 s; RTMW procesó 19. Resultados en `forward_R1/equivalencia_BODY2_R1/`: `EQUIVALENCIA_INDICE.json`, `EQUIVALENCIA_BODY2.json`, 19 mapas, 19 npz RTMW y logs. Índice SHA `3324923037015aef44c19d7c0b22ee5664882ff8b90a3d2a1d3fb1109b6e3ef2`; detalle SHA `559bc0494ec115c939555c7992c3f8a3b42257be8b76b5e2da7dcf7b6009ac23`.
- Veredicto: **`PROXY_RECHAZADO_COMO_SUSTITUTO_BODY2`**. Las 8 secciones tienen 19/19 pares válidos; ninguna cumple el criterio completo. Pearson r: −0,140 a 0,743; Spearman: −0,087 a 0,825; coincidencia de signos 2–9 de 18; error relativo absoluto mediano 0,042–2,172; razón mediana proxy/BODY2 0,958–3,172. Por tanto los 70 resultados proxy no se usan como jacobiana BODY2 final.
- Comprobaciones BEQ-1–BEQ-7: las siete verdaderas (`all_checks_pass=true`), incluidas integridad de renders, proxy y T3. La validez de ejecución no es un veredicto positivo de equivalencia.
- Regresión o fallo residual: no se modificaron insumos; el proxy actual queda conservado como resultado experimental NO equivalente, no como forward validado.

| Sección | Pares | Pearson | Spearman | Signos | Error rel. abs. mediano |
|---|---:|---:|---:|---:|---:|
| `upper_arm:left` | 19 | −0,056 | −0,009 | 2/18 | 0,906 |
| `upper_arm:right` | 19 | 0,406 | 0,132 | 2/18 | 0,042 |
| `lower_arm:left` | 19 | 0,073 | 0,113 | 4/18 | 2,172 |
| `lower_arm:right` | 19 | −0,140 | −0,087 | 2/18 | 1,449 |
| `upper_leg:left` | 19 | 0,743 | 0,825 | 9/18 | 0,501 |
| `upper_leg:right` | 19 | 0,395 | 0,607 | 8/18 | 0,429 |
| `lower_leg:left` | 19 | 0,479 | 0,433 | 6/18 | 1,774 |
| `lower_leg:right` | 19 | 0,570 | 0,530 | 7/18 | 1,811 |

## Resultado y decisión

- Qué queda **realmente** aplicado y qué queda pendiente: aplicada la prueba BODY2 y registrado veredicto negativo documentado con integridad 7/7. Queda pendiente sustituir el operador proxy por una medición proyectada BODY2-equivalente y repetir el lote; después jacobiana, pose y optimizador.
- **Porcentaje de éxito medido:** 7/7 casos de ejecución/reporte = 100 %; compatibilidad del proxy 0/8 secciones; fallos críticos: 0.
- **Decisión de pulido o avance:** no construir `J` final con este proxy ni invertir dosis con él; conservar los 70 JSON como evidencia del proxy rechazado.
- ¿Avanza la fase? sí: la puerta de definición se resolvió negativamente y bloquea el uso del proxy; no valida ninguna medida BODY2 para morphs.
- Siguiente paso del PLAN_PRODUCTO: crear el operador de medición proyectada con la definición BODY2 (no el Feret 3D), medir las muestras y repetir la prueba; la pose/cámara de los objetivos reales sigue pendiente.
- ¿Necesita revisión/aprobación del usuario? El resultado es técnico; activo sigue NO APROBADO.
- `docs/ESTADO_ACTUAL.md` actualizado: pendiente.

## Registro de alcance

- Capa usada (BASE_ANATOMICA/PRODUCTO) y por qué no es una desviación: `BASE_ANATOMICA`; medición comparativa sobre T3 de desarrollo.
- Activo reutilizable o capacidad de usuario que queda disponible: evidencia para decidir la definición del forward.
- ¿Se abandonó alguna parte necesaria del flujo (relieve/hull/marcas, integración, ropa, entrada del usuario)? No; no se toca ninguna y se preservan R7 y gates.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
