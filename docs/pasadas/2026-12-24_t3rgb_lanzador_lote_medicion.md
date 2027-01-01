# Reporte de pasada — 2026-12-24 — T3-RGB: lanzador del lote de medición

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — rama B T3-RGB, forward de medidas; lanzador de la segunda cola (medir las 70 muestras ya generadas con el operador verificado).
- **Fase del PLAN_PRODUCTO:** `3` — estimador de proporciones sobre verdad sintética (apoyo técnico de la rama T3-RGB).
- **Historia de usuario / objetivo anatómico:** «Crea el lanzador que mida las 70 muestras con el operador actual, guarde un resultado individual por muestra y deje un índice auditable.»
- **Entrega verificable:** `tools/trazo_forward_t3_medir_lote.py`; por muestra, JSON individual con identidad de cola, anchos y validación; log por muestra; índice global al final. Si la prueba pasa, ejecución completa en `forward_R1/medicion_R1/`.
- **Prueba de aceptación:**
  - L1: `--help` y `--dry-run` leen las 70 entradas de la cola y validan los hashes de cola/protocolo.
  - L2: una ejecución real aislada sobre `base_000` termina con código 0 y tres archivos: JSON individual, log e índice.
  - L3: el JSON individual conserva 8 anchos finitos/positivos, 9 grupos con IDs válidos, estructura 19158/82/163/1 y la identidad de muestra/morph/dosis.
  - L4: la muestra de entrada y la T3 fuente no cambian de SHA; reejecutar sin `--force` reutiliza el resultado válido.
  - L5: la ejecución completa sobre la cola produce 70/70 resultados individuales válidos y 0 fallos.
  - L6: el índice global declara 70 procesadas, 70 OK, hashes de cola/protocolo/operador y estado provisional (proxy, no BODY2).
  Se exige 6/6; se registra el resultado real de cada caso.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** no aplica; es un lanzador CLI de medición, no una entrega de interfaz ni de producto.
- **Método de medición de precisión (obligatorio si `BASE_ANATOMICA`):** malla T3 evaluada de cada muestra; anchos Feret centrales por sección de hueso normalizados por sqrt(área XZ del torso). Es el proxy ya verificado; no tiene aún la definición de silueta 2D BODY2 y no valida anatomía. El lanzador etiqueta el resultado como provisional.
- **Medidas de la base (obligatoria si `PRODUCTO`):** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. No cambia ningún gate.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6/6 (L1–L6). Fallo crítico: pérdida de muestra, corrupción de la fuente o índice que afirme éxito sin los 70 JSON.
- **Herramientas existentes que reutilizo:** `tools/blender_forward_t3_medir.py`, `COLA_MUESTREO.jsonl`, `COLA_MUESTREO_MANIFEST.json`, `PROTOCOLO_MUESTREO.json`, las 70 muestras ya generadas y Blender 5.3.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No; sólo T3 de desarrollo y sus muestras.
- **Integración en el generador (obligatoria si `BASE_ANATOMICA`):** el índice y los 70 JSON dan la matriz de respuestas del forward (8 secciones × cambios OFAT) para construir y auditar la jacobiana; no convierten la medida en BODY2 ni a T3 en base aprobada.
- **Marcas 2D — prioridad y estado (obligatorio si `BASE_ANATOMICA`):** no se tocan marcas 2D; R7 sigue 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_BASE_ANATOMICA`

Solo el usuario puede marcar `APROBADO_POR_USUARIO`. No usar «terminado/completo»
si el flujo de usuario o el activo de base no está probado.

## Pedido literal del usuario

> crea el lanzador

## Qué herramienta/producto mejora esta pasada

- Capacidades que faltan: lanzar la medición de toda la cola de forma reproducible y auditable, sin vigilar logs intermedios.
- Opciones presentadas al usuario (beneficio/coste/riesgo/recomendación) y su decisión: el usuario pidió crear el lanzador tras la revisión; no se amplía el alcance a equivalencia BODY2, jacobiana ni optimizador.

## Punto de partida

- Fase, capa y archivos afectados: forward de medidas T3-RGB; nuevo lanzador CLI; resultados bajo `forward_R1/medicion_R1/`.
- Escena/archivo base y versión: `assets/models/base_t3/trazo_base_t3_v01_rigged.blend`, SHA `d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6`; 70 muestras en `forward_R1/samples/`.
- Estado en `docs/ESTADO_ACTUAL.md`: T3 NO APROBADO; `measurement_fit=false`; grupos y copia de medición verificados.
- Bloqueo o intento anterior conocido que se evita: sólo existían dos pilotos antiguos y una medición limpia nueva; no había lote ni índice.

## Cambio único

- Qué se cambia: se añade un lanzador que valida cola/protocolo/muestras, ejecuta el operador por muestra, escribe JSON y log individuales de forma atómica, permite reanudar y escribe un índice sólo al final. Se ejecuta una prueba aislada y, si pasa, el lote completo.
- Qué **no** se toca y por qué: la T3 fuente, las 70 muestras, el operador, la app nativa y los gates. El lanzador no pide `--blend-out` en las muestras: no crea 70 copias `.blend` innecesarias.
- Parámetros o valores concretos: directorio por defecto `forward_R1/medicion_R1/`; índice `MEDICION_INDICE.json`; timeout por muestra 300 s; reejecución secuencial; salida individual `<sample_id>.json`.
- Copia de seguridad/rollback: salidas nuevas en directorio propio. Rollback: borrar `medicion_R1/`; no se sobrescribe ningún piloto ni muestra.

## Verificación

### Si `BASE_ANATOMICA`
- [x] Activo que deja esta pasada (malla/textura/marcas/morphs/base): JSON de medición por muestra e índice; no se cambia la malla.
- [x] Prueba de forma/calidad y comparación con referencias aplicables: integridad de anchos y consistencia de IDs/grupos; no es validación anatómica.
- [x] Todas las marcas pedidas localizadas y aplicadas a la malla (R7 si aplica): no aplica; R7 sigue 0/368233.
- [x] Inventario de marcas 2D actualizado: sin cambios; no se tocan marcas.
- [x] Cómo se integra en el generador y qué falta para que sea base editable/vestible: matriz de respuestas de muestras para la jacobiana; siguen pendientes equivalencia BODY2, jacobiana y optimizador.
- [x] Limitaciones o fallos residuales: el lote mide el proxy Feret 3D en reposo, no la definición 2D BODY2; no es pose real ni jacobiana. No se declara validada la medición.

Capturas, rutas y valores medidos (no solo impresiones):

- Antes: sin lanzador ni lote; sólo pilotos antiguos.
- Después: `tools/trazo_forward_t3_medir_lote.py` creado (22 856 bytes, SHA `f9e4ef6e177b6d4664d5dc6fb60de9a5669bffc2ab69ebcb5bf4331fe704e085`). Prueba aislada en `build/forward_medicion_prueba/`: `base_000` OK en 5,227 s, las seis comprobaciones individuales verdaderas; la reejecución sin `--force` marcó `reutilizadas=1` y no repitió Blender.
- Lote completo ejecutado: `run_id=forward_medicion_R1_20261224`, 70/70 mediciones OK en 285,767 s, 0 fallidas. Directorio `forward_R1/medicion_R1/`: 70 JSON individuales, 70 logs e `MEDICION_INDICE.json` (SHA `99e34f31d25a859425578972bc4bce4f4b22714ae38195a1022465ac376e909d`).
- Índice: estado `MEDICION_PROXY_COMPLETADA_NO_EQUIVALENTE_BODY2`; `n_cola=70`, `n_seleccionadas=70`, `procesadas=70`, `ok=70`, `fallidas=0`; las seis comprobaciones individuales son verdaderas en las 70. Rango de anchos normalizados 0,1205880858–0,6069393931.
- Repetibilidad base: `medicion_R1/base_000.json` coincide con `T3_LIMPIO_MEDICION.operador.json` en los ocho anchos normalizados y en el ancla (diferencia máxima 0,0; ancla 0,5405384587 m). La muestra base y las 70 muestras comparadas con sus manifiestos conservan SHA; T3 fuente conserva `d2d1d05d…f3e6`.
- Regresión o fallo residual: ninguna en el lote. Límite abierto: los 70 resultados son proxy geométrico en reposo, **no equivalen a BODY2**; no hay jacobiana ni candidato.

## Resultado y decisión

- Qué queda **realmente** aplicado y qué queda pendiente: lanzador creado y probado; lote de 70 mediciones ejecutado, con un JSON por muestra, logs e índice. Siguen pendientes equivalencia BODY2, transformación pose-dependiente, jacobiana y optimizador.
- **Porcentaje de éxito medido:** 6/6 casos = 100 %; fallos críticos: 0.
- **Decisión de pulido o avance:** la herramienta de lanzamiento/lote queda suficiente para su alcance técnico (medición proxy). No se declara que la medición sea la definición BODY2 ni se invierte todavía en morphs.
- ¿Avanza la fase? sí, como instrumentación del forward; T3 y los gates no cambian.
- Siguiente paso del PLAN_PRODUCTO: prueba de equivalencia BODY2 y definición del forward objetivo; después jacobiana y validación en holdout.
- ¿Necesita revisión/aprobación del usuario? No para esta pasada técnica; activo sigue NO APROBADO.
- `docs/ESTADO_ACTUAL.md` actualizado: sí.

## Registro de alcance

- Capa usada (BASE_ANATOMICA/PRODUCTO) y por qué no es una desviación: `BASE_ANATOMICA`; instrumentación de medición del activo T3 de desarrollo.
- Activo reutilizable o capacidad de usuario que queda disponible: lote de mediciones individuales auditables y su índice.
- ¿Se abandonó alguna parte necesaria del flujo (relieve/hull/marcas, integración, ropa, entrada del usuario)? No; no se toca ninguna y se preservan R7 y gates.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
