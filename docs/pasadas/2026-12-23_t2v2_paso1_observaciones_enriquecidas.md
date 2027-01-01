# Reporte de pasada — 2026-12-23 — T2 v2 Paso 1: observaciones de contorno enriquecidas

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — T2 v2 Paso 1: reemplazar la observación de «solo máscara binaria» por una representación de contorno más rica y verificable, sin implementar aún la arquitectura estimadora final.
- **Fase del PLAN_PRODUCTO:** `0` — diagnóstico/construcción de observaciones del núcleo del motor, plan aprobado el 2026-12-23.
- **Historia de usuario / objetivo:** «Quiero que el futuro estimador disponga de observaciones 2D más informativas que una silueta binaria: cobertura suave real del render, contornos ordenados, landmarks anónimos de frontera y barrido completo por intervalos, con calidad y procedencia verificables.»
- **Entrega verificable:** `tools/trazo_build_observations_v2.py`; nueva carpeta `docs/references/motor_proporciones/observaciones_v2/` con 72 observaciones (6 estados×12 vistas), contornos ordenados, 256 landmarks anónimos de frontera por vista, intervalos por barrido, cobertura suave de referencia, visual de comprobación, `OBSERVATION_MANIFEST.json` y `VALIDACION_OBSERVACIONES.json`. Informe y actualización de progreso/estado.
- **Prueba de aceptación (casos definidos antes de ejecutar):**
  - O1: las 72 vistas RGBA fuente existen, son 512×768, tienen silueta no vacía y hash registrado; T3/banco originales sin cambios.
  - O2: el contorno externo cerrado reconstruye la máscara binaria al rellenarlo, IoU≥0,999 en las 72 vistas.
  - O3: cada contorno tiene un orden cíclico y sus 256 landmarks anónimos equidistan en longitud de arco; los puntos caen a ≤1,5 px de la frontera de la máscara.
  - O4: la cobertura suave conserva valores intermedios 1..254 en las 72 vistas; no se sustituye por la máscara binaria.
  - O5: los intervalos por barrido reconstruyen exactamente la máscara binaria en las 72 vistas.
  - O6: manifiesto completo con hashes de las 72 entradas y sus derivados; sin NaN, dimensiones correctas y sin modificar el estimador v1, banco ni app.
  Se exige **6/6 O1–O6**. No se cambian los umbrales de aceptación de T2 v1 ni se declara todavía un estimador v2 funcional.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** No aplica: es capa de observaciones del núcleo en archivos/CLI, sin UI nueva.
- **Método de medición de precisión (obligatorio si `BASE_ANATOMICA`):** No aplica como validación anatómica. Las medidas son geometría de silueta sintética: reconstrucción, distancia a frontera, espaciamiento y cobertura; no R1–R6/R7.
- **Medidas de la base (obligatoria si `PRODUCTO`):** T3 sigue siendo activo de desarrollo **NO APROBADO**; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6/6=100 %, sin fallo crítico.
- **Herramientas existentes que reutilizo:** `benchmark_v01` (renders RGBA, máscaras, manifiesto), cotejador T1 como referencia de evaluación de máscara, `trazo_diagnose_t2_v1` para trazabilidad; Python con numpy/cv2/Pillow.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No; solo banco sintético T3 de desarrollo.
- **Integración en el generador (obligatoria si `BASE_ANATOMICA`):** No aplica todavía. Las observaciones son la entrada que consumirá el estimador v2 y, más tarde, la integración nativa.
- **Marcas 2D — prioridad y estado (obligatorio si `BASE_ANATOMICA`):** No aplica. R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO` — T2 v2 Paso 1: construyendo observaciones enriquecidas; T2 v1 cerrado como prototipo insuficiente.

## Pedido literal del usuario

> perfecto, entonces hay que ir paso a paso remplazando todo lo que no cumple

## Qué herramienta/producto mejora esta pasada

- **Capacidad que se prepara:** capa de observación 2D real del render (cobertura suave, contornos ordenados, landmarks anónimos de frontera y barrido completo) para sustituir la máscara binaria única de v1. Es un paso acotado; no se declara aún C1 completo porque faltan landmarks semánticos y retícula interna visible.
- **Opciones presentadas:** hoja de ruta ya registrada en `ESTIMADOR_PROPORCIONES_REQUISITOS_V2.md`; esta pasada implementa solo el primer reemplazo de observación, sin abrir tres arquitecturas ni tocar app.

## Punto de partida

- **Fase, capa y archivos afectados:** nuevo script de observaciones, resultados nuevos `observaciones_v2/`, reporte, estado/progreso. No se modifica `trazo_proportion_estimate.py`, banco, T3 ni app.
- **Archivo base:** T3 SHA-256 `d2d1d05d…`; banco `BENCHMARK_MANIFEST.json` SHA-256 `64eca90b…`.
- **Estado en `docs/ESTADO_ACTUAL.md`:** diagnóstico T2 v1 completado; T2 v2 sigue diseño/implementación.
- **Bloqueo o intento anterior conocido que se evita:** no se reoptimiza Powell v1 ni se reabren sus resultados; se ataca primero la observación insuficiente señalada por la auditoría (NO CUMPLE C1).

## Cambio único

- **Qué se cambia:** se añade una representación de observación 2D enriquecida y reproducible derivada de los renders GT del banco v1; se validan sus propiedades geométricas. No se cambia todavía el estimador, la función objetivo ni la app.
- **Qué no se toca y por qué:** ni T3, ni `benchmark_v01`, ni `estimador_v01`, ni app; la nueva capa es derivada y aditiva, auditable por SHA.
- **Parámetros/valores concretos:** para cada una de las 72 vistas: cobertura alpha 8 bits original sin binarizar; contornos externos/internos ordenados `findContours(CHAIN_APPROX_NONE)` sobre máscara nearest ×4 para reconstrucción subpíxel, guardados en coordenadas de imagen original; 256 landmarks anónimos por contorno externo principal equiespaciados por longitud de arco; barrido a 101 alturas del bbox con todos los intervalos `[x0,x1]` de foreground y, además, intervalos de todas las 768 filas para reconstrucción exacta; distancias/validaciones. Sin etiquetas semánticas inventadas.
- **Copia de seguridad/rollback:** todo es derivado en carpeta nueva; fuentes originales y benchmark intactos. Si una validación falla no se promueve el resultado.

## Verificación

- [x] **O1 — fuentes y tamaño:** 72/72 vistas 512×768, foreground no vacío, hashes de render verificados; T3 SHA `d2d1d05d…` y manifiesto del banco `64eca90b…` intactos. PASS.
- [x] **O2 — contorno reconstruye máscara:** IoU mínimo **0,99997254**, medio **0,99999731**, máximo 1,0; umbral 0,999, 72/72. PASS.
- [x] **O3 — landmarks anónimos de frontera:** 256/256 por vista, 18 432 en total; orden cíclico y espaciado por arco comprobados; distancia máxima de un landmark a la frontera **1,4 px** ≤1,5. PASS.
- [x] **O4 — cobertura suave:** 72/72 vistas conservan píxeles con alpha intermedio 1..254; mínimo 2 716, máximo 4 499 por vista. PASS.
- [x] **O5 — intervalos por barrido:** 72/72 reconstruyen exactamente la máscara binaria con todos los intervalos de fila; las101 alturas son una firma adicional y coinciden exactamente en las filas muestreadas. PASS.
- [x] **O6 — manifiesto y hashes:** 72 observaciones NPZ y sus hashes coinciden; formas correctas; manifiesto `OBSERVATION_MANIFEST.json` completo. PASS.
- **Incidencia corregida durante la construcción:** los contornos directos a 1× sobre pixeles dejaban fuera una fina capa de la frontera (peor IoU 0,99337 <0,999). Se mantuvo el umbral y se corrigió la representación a contorno ×4 nearest con reconstrucción por downsampling de área; se regeneró todo y la corrida final pasó 6/6. No se relajó el criterio.

## Resultado y decisión

- **Qué queda realmente aplicado y qué queda pendiente:** aplicada la capa `observaciones_v2` derivada y validada: cobertura suave, contornos densos ×4, 256 landmarks anónimos de frontera por vista y barrido de intervalos. Queda pendiente incorporar landmarks semánticos con score y retícula interna visible (C1 aún parcial), y después reemplazar objetivo, arquitectura, incertidumbre y corpus nuevo. No se ha reentrenado ni modificado el estimador.
- **Porcentaje de éxito medido:** **6/6 O1–O6 = 100 %** de los casos definidos antes de construir; fallos críticos0. Este éxito mide la capa de observaciones, no la capacidad de estimar proporciones.
- **Decisión:** se conserva la capa enriquecida como base de entrada del futuro estimador; no se reabre v1. Los umbrales de capacidad siguen intactos.
- **Siguiente paso del PLAN_PRODUCTO:** T2 v2 — completar las señales que faltan para C1 si se confirman necesarias y construir el objetivo alineado a la evaluación fina ×8; después arquitectura nueva, incertidumbre y confirmación sintética fresca. Avanzar por partes, sin mezclar varios reemplazos en una sola cifra de éxito.
- **`docs/ESTADO_ACTUAL.md` actualizado:** sí.

## Registro de alcance

- **Capa usada y por qué no es una desviación:** `PRODUCTO`, T2 v2 Paso 1, Fase 0: observación del motor de proporciones.
- **Activo reutilizable o capacidad de usuario que queda disponible:** capa de observaciones 2D enriquecidas verificada (`docs/references/motor_proporciones/observaciones_v2/`, demo `DEMO_CONTORNO_LANDMARKS.png`), generador reproducible y manifiesto con hashes. Es insumo de investigación, aún no capacidad de usuario final.
- **¿Se abandonó alguna parte necesaria del flujo?** No; se reemplaza una pieza concreta que no cumplía, manteniendo las demás.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
