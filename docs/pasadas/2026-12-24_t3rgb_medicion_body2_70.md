# Reporte de pasada — 2026-12-24 — T3-RGB: medir las 70 muestras con BODY2 real

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — rama B T3-RGB, forward de medidas; medir las 70 muestras con la definición BODY2 real tras rechazar el proxy Feret 3D.
- **Fase del PLAN_PRODUCTO:** `3` — estimador de proporciones sobre verdad sintética (apoyo técnico de la rama T3-RGB).
- **Historia de usuario / objetivo anatómico:** «Mide las muestras» con la salida BODY2 que el veredicto anterior identificó como definición correcta.
- **Entrega verificable:** `tools/trazo_forward_t3_medir_body2_lote.py` y `forward_R1/medicion_BODY2_R1/` con 70 JSON individuales de medición BODY2, mapa Sapiens2, landmarks RTMW y `MEDICION_BODY2_INDICE.json`.
- **Prueba de aceptación (MB70-1–MB70-6):**
  - MB70-1: leer la cola completa de 70 muestras y verificar hashes de renders/cola/fuente.
  - MB70-2: reutilizar sin recalcular las 19 segmentaciones y los 19 RTMW ya producidos en `equivalencia_BODY2_R1`, verificando el SHA del render; procesar las 51 restantes con Sapiens2 0.4B seg CPU y RTMW local.
  - MB70-3: obtener 70 mapas de 1200×900 con torso presente y 70 RTMW con 23 puntos; registrar faltantes sin inventar valores.
  - MB70-4: escribir 70 JSON individuales con el algoritmo BODY2 (lado, DT≥0.6·max, salto al núcleo, ancho perpendicular, sqrt(área torso)); cada falta = null + motivo, nunca cero.
  - MB70-5: el índice final resume cobertura válida por sección y valores por muestra; no se declara equivalencia ni jacobiana.
  - MB70-6: T3, renders y resultados del proxy previo conservan SHA; no se modifica la app ni los gates.
  Se exige 6/6 de ejecución/reporte; la cobertura de medición se informa como resultado, no se fuerza.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** no aplica; lote CLI de medición.
- **Método de medición de precisión (obligatorio si `BASE_ANATOMICA`):** render frontal T3 existente (`_after.png`), Sapiens2 0.4B seg CPU, RTMW Wholebody local, misma fórmula de BODY2 que `tools/trazo_body_thickness_calibrated.py`; normalización por sqrt(área de la clase torso en píxeles). Es observación 2D local, no verdad anatómica ni circunferencia.
- **Medidas de la base (obligatoria si `PRODUCTO`):** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. No cambia ningún gate.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6/6 de ejecución y registro; fallo crítico: perder insumos, escribir cero por faltante o afirmar 70 mediciones sin 70 JSON.
- **Herramientas existentes que reutilizo:** `tools/trazo_forward_t3_equivalencia_body2.py` (funciones BODY2/RTMW/Sapiens2 y 19 resultados), `trazo_body_thickness_calibrated.py` (algoritmo de referencia), los 70 JSON proxy previos (sólo como trazabilidad, no como salida BODY2).
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No.
- **Integración en el generador (obligatoria si `BASE_ANATOMICA`):** la matriz BODY2 de 70 muestras será la salida del forward para decidir sensibilidad/estabilidad y construir la jacobiana; el proxy queda como experimental rechazado.
- **Marcas 2D — prioridad y estado (obligatorio si `BASE_ANATOMICA`):** no se tocan marcas 2D; R7 sigue 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_BASE_ANATOMICA`

Solo el usuario puede marcar `APROBADO_POR_USUARIO`. No usar «terminado/completo»
si el flujo de usuario o el activo de base no está probado.

## Pedido literal del usuario

> mide las muestras

## Qué herramienta/producto mejora esta pasada

- Capacidades que faltan: matriz de 70 respuestas BODY2 reales; antes sólo había proxy rechazado y una prueba de equivalencia de 19 muestras.
- Opciones presentadas al usuario (beneficio/coste/riesgo/recomendación) y su decisión: se ejecuta la medición BODY2 de todas las muestras, sin abrir todavía jacobiana ni inversión.

## Punto de partida

- Fase, capa y archivos afectados: forward de medidas; nuevo directorio `forward_R1/medicion_BODY2_R1/`.
- Escena/archivo base y versión: T3 SHA `d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6`; 70 muestras y renders `_after.png`.
- Estado en `docs/ESTADO_ACTUAL.md`: proxy de 70 medido y rechazado como sustituto BODY2; prueba de equivalencia 19 con 7/7 checks.
- Bloqueo o intento anterior conocido que se evita: no reutilizar el proxy como si fuera BODY2; sí reutilizar los 19 resultados Sapiens2/RTMW ya calculados.

## Cambio único

- Qué se cambia: nuevo lanzador de medición BODY2 de las 70 muestras, con reanudación y reutilización de las 19 segmentaciones/landmarks verificados; índice y JSON por muestra.
- Qué **no** se toca y por qué: T3, muestras, renders, resultados de equivalencia/proxy y app. No se calcula jacobiana ni se aplican morphs.
- Parámetros o valores concretos: 70 muestras; Sapiens2 0.4B seg CPU; RTMW Wholebody balanced CPU; `BODY2` con DT≥0.6·max y paso 0.5 px; salida `medicion_BODY2_R1/`.
- Copia de seguridad/rollback: todo en directorio nuevo; rollback: borrarlo. Los 19 insumos reutilizados se copian, no se mueven ni modifican.

## Verificación

### Si `BASE_ANATOMICA`
- [x] Activo que deja esta pasada (malla/textura/marcas/morphs/base): matriz BODY2 de 70 muestras; no se modifica malla.
- [x] Prueba de forma/calidad y comparación con referencias aplicables: cobertura de la medición BODY2; no verdad anatómica ni sensibilidad validada todavía.
- [x] Todas las marcas pedidas localizadas y aplicadas a la malla (R7 si aplica): no aplica; R7 sigue 0/368233.
- [x] Inventario de marcas 2D actualizado: sin cambios; no se tocan marcas.
- [x] Cómo se integra en el generador y qué falta para que sea base editable/vestible: salida BODY2 para jacobiana, sensibilidad y pose; nada de esto se declara resuelto aquí.
- [x] Limitaciones o fallos residuales: cobertura 70/70 no implica calidad ni sensibilidad; persiste asimetría de segmentación en brazos y falta jacobiana/pose.

Capturas, rutas y valores medidos (no solo impresiones):

- Antes: 19 mediciones BODY2 de cribado; sin lote BODY2 de 70.
- Después: `tools/trazo_forward_t3_medir_body2_lote.py` ejecutado. La primera ejecución se interrumpió por un corte de luz tras 9/51 segmentaciones nuevas; tras reanudar había 28 segmentaciones válidas y se procesaron las 42 restantes con Sapiens2 (1045,757 s), más 51 RTMW. Estado final `MEDICION_BODY2_70_COMPLETADA`, `run_id=medicion_BODY2_20261224T214238Z`, 1082,913 s, checks MB70-1–MB70-6 verdaderos.
- Resultado: 70 JSON individuales `BODY2_MEDIDO`, 70 mapas Sapiens2, 70 RTMW, 0 muestras no medidas. Cada muestra tiene las 8 secciones válidas (presente + `side_match=true` + ancho numérico). Cobertura 70/70 en `upper_arm:left/right`, `lower_arm:left/right`, `upper_leg:left/right`, `lower_leg:left/right`.
- Medianas normales BODY2: brazos superiores L/R 0,0853/0,1737; antebrazos L/R 0,0408/0,0546; muslos L/R 0,3692/0,3687; piernas inferiores L/R 0,2051/0,2066. La asimetría de brazos es una señal de alarma sobre la segmentación, no una conclusión anatómica.
- Índice `forward_R1/medicion_BODY2_R1/MEDICION_BODY2_INDICE.json`, SHA `8eb32a931a97c0d9dca610630eeac45c56db0bd250a8d350179185490099a559`. T3 fuente mantiene SHA `d2d1d05d…f3e6`; renders y resultados previos sin cambios.
- Regresión o fallo residual: cobertura completa pero aún no se demostró sensibilidad, repetibilidad ni linealidad de estas anchuras BODY2 ante los morphs; no se construye jacobiana todavía.

## Resultado y decisión

- Qué queda **realmente** aplicado y qué queda pendiente: lote BODY2 real de 70 muestras completado y persistido; quedan el análisis de sensibilidad/repetibilidad, jacobiana y pose/cámara.
- **Porcentaje de éxito medido:** 6/6 casos = 100 %; cobertura 70/70 en las ocho secciones; fallos críticos: 0.
- **Decisión de pulido o avance:** la medición BODY2 de las 70 existe y es trazable; no confundir cobertura con validez predictiva. Antes de construir `J`, comprobar respuesta reproducible a cada dosis y la asimetría de segmentación.
- ¿Avanza la fase? sí: se obtiene la matriz BODY2 completa, sin declarar todavía un forward utilizable.
- Siguiente paso del PLAN_PRODUCTO: analizar sensibilidad/repetibilidad de las anchuras BODY2 por morph; después jacobiana con secciones fiables y validación en holdout. Pose/cámara sigue pendiente.
- ¿Necesita revisión/aprobación del usuario? No para medir; activo sigue NO APROBADO.
- `docs/ESTADO_ACTUAL.md` actualizado: sí.

## Registro de alcance

- Capa usada (BASE_ANATOMICA/PRODUCTO) y por qué no es una desviación: `BASE_ANATOMICA`; medición BODY2 de las muestras T3 de desarrollo.
- Activo reutilizable o capacidad de usuario que queda disponible: matriz BODY2 completa y trazable.
- ¿Se abandonó alguna parte necesaria del flujo (relieve/hull/marcas, integración, ropa, entrada del usuario)? No; no se toca ninguna y se preservan R7 y gates.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
