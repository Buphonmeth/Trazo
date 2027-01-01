# Reporte de pasada — 2026-12-23 — T2 v2 A1: landmarks semánticos RTMW con score

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — T2 v2 paso activo A1 del [`PLAN_ACCION_T2V2.md`](../PLAN_ACCION_T2V2.md): añadir landmarks semánticos locales a las72 vistas del banco, reutilizando el detector RTMW de `trazo_fit.py`.
- **Fase del PLAN_PRODUCTO:** `0`.
- **Historia de usuario / objetivo:** «Quiero que el futuro estimador vea landmarks corporales semánticos con score e in_frame además de la silueta/contorno, usando el detector local existente sin Internet, y llevar registro de cobertura y trazabilidad.»
- **Entrega verificable:** `tools/trazo_add_semantic_landmarks_rtmw.py`; carpeta nueva `docs/references/motor_proporciones/observaciones_v2/semantic_landmarks/` con resultados por las72 vistas, salida cruda RTMW por vista, manifiesto semántico enlazado al manifiesto padre, validación S1–S6 y demo visual. Actualización de `PLAN_ACCION_T2V2.md`, estado/progreso.
- **Prueba de aceptación (definida antes de ejecutar; S1–S6):**
  - S1: se carga RTMW Wholebody local **una sola vez** en el proceso; `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, backend onnxruntime CPU; sin red.
  - S2: las72 vistas se procesan; por cada vista disponible hay23 registros `index,x_px,y_px,score,in_frame`; si una vista no tiene detección se guarda motivo y no se rellenan puntos.
  - S3: se guarda salida cruda de la primera persona (133 puntos y scores) por vista, hashes, recuentos de válidos por score≥0,3/0,5 y disponibilidad; sin NaN en puntos disponibles.
  - S4: manifiesto semántico nuevo enlaza al `OBSERVATION_MANIFEST.json` padre y su SHA sin modificar el manifiesto/validación de observaciones ya cerrados6/6.
  - S5: la extracción solo consume imagen 2D render compuesta; no lee parámetros verdaderos de morph ni geometría3D verdadera.
  - S6: T3, banco, app, observaciones previas y estimador v1 intactos.
  Se exige **6/6 S1–S6**. El éxito de A1 es cobertura/trazabilidad de la observación semántica, no precisión anatómica ni capacidad del estimador.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** No aplica: observación de núcleo en CLI; no hay UI nueva ni capacidad de producto.
- **Método de medición de precisión (obligatorio si `BASE_ANATOMICA`):** No aplica. Se reportan cobertura, score e `in_frame` del detector; no se usan como verdad anatómica.
- **Medidas de la base (obligatoria si `PRODUCTO`):** T3 es activo de desarrollo NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:**6/6=100 %, fallo crítico0.
- **Herramientas existentes que reutilizo:** `trazo_fit.detect_landmarks`/RTMW Wholebody local, `observaciones_v2` (renders RGBA y manifiesto padre), revisión de módulos que aprobó la prueba de humo3/3.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No; solo vistas sintéticas T3 de desarrollo. Línea anatómica congelada.
- **Integración en el generador (obligatoria si `BASE_ANATOMICA`):** No aplica todavía; será entrada del estimador v2.
- **Marcas 2D — prioridad y estado (obligatorio si `BASE_ANATOMICA`):** No aplica. R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO` — T2 v2 paso A1: incorporando landmarks semánticos RTMW a observaciones_v2.

## Pedido literal del usuario

> hazlo pero antes de que empiezes necesito que este plan de accion lo anotes para llevar un control

## Qué herramienta/producto mejora esta pasada

- **Capacidad que se prepara:** señal semántica con score e in_frame en las observaciones; cubre la parte semántica de C1 que faltaba.
- **Opciones presentadas:** plan de acción registrado antes de iniciar; solo se ejecuta A1 (primer paso activo). No se abre aún A2/B/C ni app.

## Punto de partida

- **Fase, capa y archivos afectados:** nuevo script, carpeta semántica nueva dentro de `observaciones_v2`, documentación de control. No se modifica banco, T3 ni estimador v1.
- **Archivo base:** T3 SHA-256 `d2d1d05d…`; banco manifiesto SHA-256 `64eca90b…`; manifiesto observaciones v2 SHA-256 `9e074ca8…`; validación observaciones6/6.
- **Estado en `docs/ESTADO_ACTUAL.md`:** pasos0–1 y revisión completados; siguiente A1; T2 v1 cerrado.
- **Bloqueo o intento anterior conocido que se evita:** no inventar landmarks en vistas sin detección; no usar score como verdad; no recargar el modelo por imagen.

## Cambio único

- **Qué se cambia:** se añade la observación semántica RTMW a las72 vistas y su manifiesto nuevo; se actualiza el control. No se cambia el objetivo ni la arquitectura del estimador en este paso.
- **Qué no se toca y por qué:** T3, banco, app, estimador v1 y manifiestos validados previamente; la capa semántica se guarda aparte y enlaza al padre por hash.
- **Parámetros/valores concretos:** Wholebody local `to_openpose=False, mode=balanced, backend=onnxruntime, device=cpu`; entrada RGBA del render compuesta sobre fondo RGB(125,128,132); primeros23 puntos (índices0–22) con `x_px,y_px,score,in_frame`; de la primera persona cruda se guardan sus133 keypoints y scores. Umbrales de reporte0,3/0,5. Sin umbralizar los puntos.
- **Copia de seguridad/rollback:** carpeta semántica nueva; original intacto. Si falla se conserva como no suficiente y no se promueve.

## Verificación

- [x] **S1 — modelo local una sola carga:** `model_instantiations=1`; `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, `HF_DATASETS_OFFLINE=1`; backend onnxruntime CPU. PASS.
- [x] **S2 — cobertura y estructura:** **72/72 vistas procesadas y disponibles**; cada una con **23/23 registros** `index,x,y,score,in_frame` finitos. Cero vistas no disponibles. PASS.
- [x] **S3 — salida cruda y trazabilidad:** 72 NPZ crudos (133 keypoints y133 scores por vista), hashes verificados; **1656/1656 puntos** con score≥0,5 e in_frame. Score mínimo **0,56771**, máximo **1,03167** (el score crudo del modelo no está limitado a1; no se recorta). PASS.
- [x] **S4 — enlace al padre sin modificar:** `OBSERVATION_MANIFEST.json` padre conserva SHA-256 `9e074ca8…`; `VALIDACION_OBSERVACIONES.json` sigue existiendo y enlazado; `SEMANTIC_MANIFEST.json` referencia padre+hash. PASS.
- [x] **S5 — sin verdad en extracción:** entradas = renders RGBA compuestos; código de extracción no abre parámetros verdaderos ni geometría3D verdadera. PASS.
- [x] **S6 — integridad:** T3 SHA `d2d1d05d…`, banco `64eca90b…`, manifiesto observaciones `9e074ca8…`, sin modificar app, v1, mallas. PASS.
- **Incidencia de validación corregida:** el primer cierre dio5/6 porque S5 detectaba la cadena `RAW_INDEX` dentro de sus propios comentarios; no era fuga de datos. Se cambió el chequeo a comprobar las entradas reales y nombres prohibidos sin comentario literal; se repitió la corrida completa (39,8 s) y quedó **6/6**. No cambió ningún dato de observación ni umbral.

## Resultado y decisión

- **Qué queda realmente aplicado y qué queda pendiente:** aplicada la capa semántica RTMW local a las72 vistas: 23 puntos por vista con score/in_frame y salida cruda133; documento `SEMANTIC_MANIFEST.json`, `VALIDACION_SEMANTICA.json`, 72 NPZ y demo visual. **C1 semántico cubierto como observación**, no como verdad. Queda pendiente A2 retícula interna visible, luego objetivo/arquitectura. El estimador v2 no existe aún.
- **Porcentaje de éxito medido:** **6/6 S1–S6 =100 %**; fallos críticos0. Este resultado mide cobertura/trazabilidad de landmarks, no su precisión anatómica.
- **Decisión:** A1 se marca CERRADO en `PLAN_ACCION_T2V2.md`. No se declara al estimador v2 ni se reabre v1. Los scores y landmarks no se usan como etiquetas duras sin validación.
- **Siguiente paso:** A2 — construir la retícula interna visible del T3 rigado actual, separando caras/aristas frontales con profundidad, y validar cobertura/valor informativo.
- **`docs/ESTADO_ACTUAL.md` actualizado:** sí.

## Registro de alcance

- **Capa usada y por qué no es una desviación:** `PRODUCTO`, T2 v2 A1, Fase0: observación semántica del motor.
- **Activo reutilizable o capacidad de usuario que queda disponible:** observación semántica local reutilizable por el futuro estimador: `observaciones_v2/semantic_landmarks/`; detector existente validado ahora en72/72 vistas, con salida cruda y hashes. No es capacidad de usuario final.
- **¿Se abandonó alguna parte necesaria del flujo?** No; se completa la señal semántica manteniendo estándar actual.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
