# Reporte de pasada — 2026-12-23 — T3/F1: revisión de todos los vídeos candidatos a calibración

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3` — continuación de F0: revisar **todos** los vídeos del espacio de trabajo de Trazo y decidir cuáles pueden usarse para calibrar el motor real, sin confundir referencia visual con verdad de parámetros.
- **Fase del PLAN_PRODUCTO:** `4` (Parte 4/T3 vídeo real; auditoría previa a estimar).
- **Historia de usuario / objetivo:** «Revisa si entre las referencias del espacio de trabajo hay más vídeos que podamos usar para calibrar, además del vídeo de giro ya examinado.»
- **Entrega verificable:** `tools/trazo_inventory_video_candidates_f1.py`; `docs/references/motor_proporciones/video_real_f0/INVENTARIO_VIDEOS_CANDIDATOS.json` + `.md`; dictamen por vídeo frente al contrato C; actualización de hallazgos F0/estado/progreso. No se modifica ningún vídeo, estimador, app, T3 ni banco.
- **Prueba de aceptación (F1-1–F1-5, se exige5/5):**
  - F1-1: inventariar todos los archivos con extensiones de vídeo dentro de Trazo (sin build/dist/cache); si son3, verificar sus hashes SHA-256 contra el índice canónico y tamaños.
  - F1-2: abrir y decodificar cada vídeo con OpenCV, contar frames reales leídos, fps, resolución y duración; registrar si hay frames vacíos.
  - F1-3: verificar contenido con evidencia de frames/muestra: el vídeo de giro es el ya auditado con movimiento invalida estática; el de rig Gemini contiene tramo de **wireframe cian visible**; el de Raphael es figura estilizada/animada con vestido, sin retícula interna metricable. Para el de Gemini contar por frame píxeles cian y localizar transición vestido→wireframe; no interpretar malla generada como topología T3.
  - F1-4: aplicar matriz de aptitud al contrato C: identidad de aristas de la MISMA malla T3, posiciones2D etiquetadas de extremos, cámara/pose conocida y proporciones verdaderas. Declarar para cada vídeo si cumple CALIBRACIÓN DIRECTA C, CALIBRACIÓN CUALITATIVA/EXTRACTOR FUTURO o NO ÚTIL. Se exige justificar con evidencia factual, no solo por nombre.
  - F1-5: conclusión honesta y siguiente decisión: si ningún candidato cumple el contrato, decir «no hay más vídeo directamente calibrable para C congelado»; explicar qué añade cada uno y qué no; no inventar correspondencias ni crear malla. PASS como revisión si la matriz y conclusión son coherentes.
  Se exige **5/5 F1**. F1 es inventario/viabilidad; no valida proporciones reales ni convierte T3 real en suficiente.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** No aplica: revisión de activos de referencia en CLI; T4/Parte5 no iniciado.
- **Método de medición de precisión (obligatorio si `BASE_ANATOMICA`):** No aplica; se miden metadatos/lectura de frames y detección de color cian para caracterizar contenido, no precisión anatómica.
- **Medidas de la base (obligatoria si `PRODUCTO`):** T3 activo de desarrollo NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:**5/5 F1 de revisión; **cero** vídeos nuevos calibrables directamente para C es un resultado negativo válido y honesto.
- **Herramientas existentes que reutilizo:** índice `docs/references/INDICE_REFERENCIAS.md`, los tres MP4 canónicos, frames/contactos existentes en `docs/media/3d/{rig_ref_gemini,raphael_ref_video}`, auditorías `video_motion_audit/MOTION_AUDIT.json`, `rig_video_wireframe_measurements.json`, `raphael_video_measurements.json`, contrato C/D/E.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No se aplican referencias a la malla; solo se revisan vídeos como fuentes de observación del motor. Línea congelada intacta.
- **Integración en el generador (obligatoria si `BASE_ANATOMICA`):** No aplica; no se modifica malla ni app.
- **Marcas 2D — prioridad y estado (obligatorio si `BASE_ANATOMICA`):** No aplica. R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO` — T3/F1: inventario y aptitud de los vídeos candidatos a calibración; F0 sigue bloqueado por retícula real.

## Pedido literal del usuario

> revisa si entre las referencias en el espacio de trabajo de trazo hay mas videos que puedas usar para calibrar

## Qué herramienta/producto mejora esta pasada

- **Capacidad que se prepara:** localizar una fuente real de observación que permita avanzar T3 sin inventar; si no existe, dejar mapa completo y qué rol podría tener cada referencia.
- **Opciones presentadas:** A/B/C/D de F0 siguen abiertas; F1 comprueba si algún vídeo ya presente habilita A (fuente con retícula real) o parte de B/C. No se inicia rediseño ni adquisición.

## Punto de partida

- **Fase, capa y archivos afectados:** nuevo JSON+inventario Markdown y script de lectura; actualización de estado/progreso/F0. No se modifican originales de vídeo.
- **Estado en `docs/ESTADO_ACTUAL.md`:** T2 v2 confirmado18 estados sintéticos; F0 auditoría PASA, T3 real INSUFICIENTE por observación no disponible; tres MP4 en el espacio de trabajo; T3 NO APROBADO.
- **Bloqueo que se evita:** no asumir que «hay un vídeo de wireframe» equivale a correspondencias con T3. La malla del vídeo Gemini es una referencia generada distinta, sin topología T3 ni verdad de parámetros; el vídeo Raphael es estilizado con vestido.

## Cambio único

- **Qué se cambia:** se amplía la auditoría F0 con inventario completo de vídeos y matriz de aptitud; no se añade método de estimación.
- **Qué no se toca y por qué:** todos los originales de vídeo, frames derivados, T3, banco, estimador C/D/E, app, v1 y línea congelada. Solo lectura/metadatos; los hallazgos se escriben aparte.
- **Parámetros/valores concretos:** extensiones de vídeo inventariadas; SHA-256 y dimensiones contra índice; decodificación OpenCV de todos los frames; para Gemini umbral cian BGR (B≥140,G≥140,R≤140 y B-R≥40) por frame para localizar tramo wireframe y contar píxeles; revisión visual de frames clave ya guardados. La matriz de aptitud usa contrato C de F0 (≥4 vistas multi-vista con≥1000 aristas internas etiquetadas de la misma malla, cámara/pose). No se valida humanamente identidad ni contenido sensible; solo estructura técnica.
- **Copia de seguridad/rollback:** solo nuevos JSON/Markdown; ningún original se sobrescribe. Si la afirmación no se sostiene en metadata, se corrige antes de cerrar.

## Verificación

- [x] **F1-1 — inventario/hashes:** hay **exactamente3 vídeos** en el espacio de trabajo (fuera de build/dist/cache); los3 coinciden en bytes y SHA-256 con el índice canónico. PASS.
- [x] **F1-2 — decodificación real:** los3 abren y todos sus frames se leen y son no vacíos: giro192, Gemini192, Raphael107; los3 a24 fps. PASS.
- [x] **F1-3 — contenido:** giro ya auditado con movimiento invalidado; Gemini: umbral de color cian≥5000 px desde el frame **60** (132 frames lo mantienen; la clasificación visual previa fija transición en61/131; diferencia de un frame por umbral/transición), es **wireframe cian visible**; Raphael:0 frames con≥5000 px cian, figura estilizada/vestida, sin retícula métrica. Revisión visual de frames clave confirma apariencia. PASS.
- [x] **F1-4 — matriz de aptitud:** los3 carecen de la misma identidad de malla T3, correspondencias etiquetadas, cámara/pose calibrada y verdad de morphs/proporciones. Sólo Gemini tiene líneas internas visibles, pero es una malla generada distinta y sin ground truth. **0/3 calibración directa C**. PASS.
- [x] **F1-5 — conclusión motivada:** hay2 vídeos adicionales al de giro, pero **ninguno más permite calibrar directamente C congelado**. Gemini sirve a lo sumo como prueba cualitativa/futura extracción de líneas; Raphael como referencia estilizada de silueta vestida; giro sigue insuficiente F0. PASS.

### Inventario

| Vídeo | Frames | fps | Resolución | Duración | Bytes | SHA canónico |
|---|---:|---:|---|---:|---:|---|
| rig/wireframe Gemini | 192 | 24 | 1280×720 | 8,0 s |4 367 695 | sí |
| giro | 192 | 24 | 1280×720 | 8,0 s |3 277 555 | sí |
| Raphael tres posiciones | 107 | 24 | 640×640 |4,4583 s |849 415 | sí |

### Matriz de aptitud

| Vídeo | ¿Líneas internas visibles? | ¿Misma malla T3? | ¿Correspondencias etiquetadas a T3? | ¿Cámara/pose calibrada? | ¿Verdad de morphs? | ¿Calibra C directo? |
|---|---|---|---|---|---|---|
| Gemini rig/wireframe | **sí** | no | no | no | no | **no** |
| giro | no | no | no | no | no | no |
| Raphael | no | no | no | no | no | no |

**Nota técnica:** Gemini muestra líneas de una malla femenina generada/animada con piernas cortadas a media pierna, sin huesos de rig. No tiene relación de identidad/topología con T3 ni con sus12 controles; no hay parámetros verdaderos. Por tanto no sirve para cuantificar acierto del estimador; sí podría ayudar a construir/probar un futuro extractor de líneas de wireframe (B), sin usarlo como ground truth.

### Addendum — prueba real de ONNX local sobre vídeos adicionales

Se ejecutaron los modelos ONNX locales ya disponibles (RTMW Wholebody XL/YOLOX en caché `rtmlib`, onnxruntime CPU; BiRefNet general-lite en `dist/measure` para TrazoMeasure) sobre frames clave de los vídeos adicionales. Resultado de humo con RTMW:

- Gemini frontal96:23/23 landmarks a score≥0,3,17/23 a≥0,5.
- Gemini perfil152:23/23≥0,3,17/23≥0,5.
- Gemini espalda184:22/23≥0,3,17/23≥0,5.
- Raphael frames48,68,88:23/23≥0,3 y23/23≥0,5 en cada uno.

**Sí sirve** para observar pose/silueta local y podría alimentar una nueva arquitectura B. **No resuelve la calibración de C**: ONNX no entrega verdad de morphs T3, correspondencias de aristas/vértices de retícula T3, cámara/pose3D calibrada ni fase validada. Detectar23 landmarks en un wireframe generado no convierte ese vídeo en verdad de T3. Evidencia: `video_real_f0/ONNX_SMOKE_VIDEOS_F1.json`.

## Resultado y decisión

- **Qué queda realmente aplicado y qué queda pendiente:** aplicado inventario F1 en `video_real_f0/{INVENTARIO_VIDEOS_CANDIDATOS.json,INVENTARIO_VIDEOS_CANDIDATOS.md}`. Queda pendiente obtener una fuente calibrable real o autorizar rediseño; no se modifica estimador/T3/app.
- **Porcentaje de éxito medido:** **F1 5/5**; vídeos adicionales encontrados2; **calibrables directamente para C:0**. Es un resultado negativo útil y honesto.
- **Decisión:** F/T3 real sigue **INSUFICIENTE/BLOQUEADO**; la existencia de un vídeo con wireframe de una malla distinta **no satisface** el contrato de correspondencias con T3. Gemini no se usa como ground truth; Raphael no calibra forma; giro sigue igual.
- **Siguiente paso:** decisión del usuario: **B — rediseñar estimador para RGB real usando silueta/RTMW/pose-cámara** (con Gemini sólo como prueba cualitativa de extracción de líneas, no verdad) o **A — obtener registro con la misma malla/rig o correspondencias auditables**; C/D siguen posibles. No abrir arquitectura sin autorización.
- **`docs/ESTADO_ACTUAL.md` actualizado:** sí.

## Registro de alcance

- **Capa usada y por qué no es una desviación:** `PRODUCTO`, T3/F1, Fase4: revisión de observaciones reales para el motor.
- **Activo reutilizable o capacidad de usuario que queda disponible:** inventario y matriz de aptitud de los3 vídeos; no es capacidad de producto ni verdad calibrada.
- **¿Se abandonó alguna parte necesaria del flujo?** No; se verifica la fuente antes de abrir una nueva arquitectura.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
