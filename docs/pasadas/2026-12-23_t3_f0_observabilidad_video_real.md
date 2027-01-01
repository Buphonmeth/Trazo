# Reporte de pasada — 2026-12-23 — T3/F0: auditoría de observabilidad en vídeo real

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3` — F de [`PLAN_ACCION_T2V2.md`](../PLAN_ACCION_T2V2.md) / Parte 4: iniciar la aplicación a vídeo real mediante **F0: auditoría de observabilidad y contrato de entrada**, antes de estimar proporciones o fabricar una salida `.blend/.glb`.
- **Fase del PLAN_PRODUCTO:** `4` (Parte 4 / T3 vídeo real).
- **Historia de usuario / objetivo:** «Quiero continuar hacia vídeo real, pero sin forzar resultados: comprobar si el estimador sintético ya validado puede observar lo que necesita en el vídeo real local, qué limitan pose/cámara/movimiento y si es posible producir una malla ajustada con evidencia.»
- **Entrega verificable:** `tools/trazo_audit_f0_real_video.py`; `docs/references/motor_proporciones/video_real_f0/AUDITORIA_F0_OBSERVABILIDAD.json` con metadatos reales del vídeo, hashes, disponibilidad de pose/movimiento y contraste del contrato de entrada de C; reporte/estado/progreso. Si la evidencia no alcanza, estado **INSUFICIENTE motivado**, sin `.blend/.glb` ajustado ni cambios de T3/app.
- **Prueba de aceptación (F0-1–F0-6; es una auditoría de evidencia, no suficiencia de estimación):**
  - F0-1: abrir el vídeo local y verificar 192 fotogramas legibles,24 fps,1280×720,8 s, SHA-256 registrado.
  - F0-2: documentar el contrato de entrada de C: por estado necesita≥4 vistas fit (diseño usa6) con aristas internas visibles etiquetadas (`internal_visible_edge_indices`) y posiciones2D observadas;≥1000 aristas/vista; la inversión es multi-vista estática con cámara/pose conocidas. Se cumple si el contrato queda explícito con fuentes.
  - F0-3: verificar los activos reales disponibles: pose RTMW histórica192 frames, cobertura de landmarks con score≥0.30 (media16.385, mín10,máx23), pares hombros/cadera/rodillas192/192,tobillos160; estado `POSE_CAPTURA_MEJORADA / FASE_NO_VALIDADA`, `phase_validated=false`, `used_for_geometry_fit=false`.
  - F0-4: verificar auditoría de movimiento existente: `INVALIDADO_POR_MOVIMIENTO_NO_MODELADO`; flujo medio piernas lateral2.6226 px, frente0.4893; tríptico generado con paneles no necesariamente simultáneos; no es pose estática ni holdout temporal válido.
  - F0-5: comprobar ausencia de observaciones reales equivalentes a la retícula interna visible etiquetada de A2/E y de pose/cámara3D por fotograma con residual validado. Se busca en los artefactos reales; los únicos `internal_visible_edge_indices` pertenecen a los bancos sintéticos T3. La falta de esta correspondencia es la brecha que decide.
  - F0-6: decisión honesta: si no se cumple el contrato de C en vídeo real, registrar `F0_INSUFICIENTE_POR_OBSERVACION_REAL_NO_DISPONIBLE`, no inventar retícula/pose/profundidad, no crear `.blend/.glb`, no tocar T3/app/v1; presentar opciones concretas de siguiente decisión. PASS como auditoría si la conclusión y los límites se sostienen en los datos.
  Se exige **6/6 F0** documentales. **Esto no convierte T3/Parte4 en suficiente**; el veredicto de capacidad real puede ser INSUFICIENTE.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** No aplica aún; no hay pantalla ni flujo de vídeo en la app. T4/Parte5 sigue pendiente.
- **Método de medición de precisión (obligatorio si `BASE_ANATOMICA`):** No aplica; F0 mide observabilidad técnica del vídeo/artefactos, no precisión anatómica.
- **Medidas de la base (obligatoria si `PRODUCTO`):** T3 activo de desarrollo NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:**6/6 F0 de auditoría. **No** se fija éxito de estimación real porque primero se comprueba el contrato de observación; si falta, el resultado real es INSUFICIENTE motivado.
- **Herramientas existentes que reutilizo:** `docs/references/imagenes/referencia_video_giro.mp4`, `tools/trazo_video_motion_audit.py` y sus resultados `video_motion_audit/MOTION_AUDIT.json`, `pose_gait_metrics/POSE_GAIT_INDEX.json` y `pose_landmarks_improved_wholebody_full_0_30.npz`, contrato C (`trazo_reticle_inverse_estimator.py`) y observaciones A1/A2/E.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No; vídeo local ya autorizado como referencia de forma/volumen; no se toca línea anatómica congelada ni se presenta anatomía del vídeo como verdad.
- **Integración en el generador (obligatoria si `BASE_ANATOMICA`):** No aplica; F0 es núcleo de auditoría.
- **Marcas 2D — prioridad y estado (obligatorio si `BASE_ANATOMICA`):** No aplica. R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO` — F/T3 vídeo real: F0 auditoría de observabilidad; no se afirma estimación real.

## Pedido literal del usuario

> continua

## Qué herramienta/producto mejora esta pasada

- **Capacidad que se prepara:** decidir con evidencia si el estimador sintético puede transferirse al vídeo real y cuál es la brecha exacta antes de gastar en una salida falsa. Es una puerta técnica del motor, no una UI.
- **Opciones presentadas:** no se abre automáticamente un estimador real alternativo; F0 verifica el contrato. Si falla, se presentan opciones de obtener observación real o rediseñar; decisión del usuario.

## Punto de partida

- **Fase, capa y archivos afectados:** nuevo script/JSON en `docs/references/motor_proporciones/video_real_f0/` y documentación de control. No se modifica el vídeo, banco sintético, T3, app ni v1.
- **Estado en `docs/ESTADO_ACTUAL.md`:** A1–E cerrados; T2 v2 confirmado en18 estados sintéticos; F/T3 real pendiente; T3 NO APROBADO.
- **Bloqueo o intento anterior que se evita:** no reutilizar números de forma sintética como si fueran verdad del vídeo; no usar el trío de paneles como holdout temporal; no llamar retícula a la silueta; no presentar una estimación sin correspondencias reales.

## Cambio único

- **Qué se cambia:** se añade auditoría F0 del contrato de observación real. **No se implementa estimador real ni se ajusta malla** en esta pasada; si F0 muestra incompatibilidad, se para con estado insuficiente y opciones.
- **Qué no se toca:** T3, banco sintético, observaciones sintéticas, C/D/E, app, v1, línea congelada. El vídeo original se abre en lectura.
- **Parámetros/valores concretos:** lectura CV de192 frames; SHA de vídeo/pose/motion/C; verificación de cobertura de landmarks con score mínimo del NPZ; búsqueda de `internal_visible_edge_indices`/retícula real en los directorios reales; contraste con el contrato C (6 fit/≥4,≥1000 aristas, correspondencias etiquetadas). No se usan umbrales nuevos de capacidad ni se modifica `measurement_fit`.
- **Copia de seguridad/rollback:** solo nuevo JSON/documentación; no hay geometría ni salida de personaje que promocionar. Estado insuficiente es resultado válido.

## Verificación

- [x] **F0-1 — vídeo real legible:** se abrió `referencia_video_giro.mp4` con OpenCV y se leyeron realmente **192/192 fotogramas no vacíos**,24 fps,1280×720,8 s. SHA registrado en la auditoría. PASS.
- [x] **F0-2 — contrato C explicitado:** los6 casos de diseño usan6 vistas fit por estado; observación = `internal_visible_edge_indices` (identidad de arista) + posiciones2D observadas; umbral D de cobertura≥4 vistas y≥1000 aristas internas/vista. La inversión es multi-vista con cámara/pose conocidas; no usa silueta sola ni RTMW como término de forma. PASS.
- [x] **F0-3 — pose real disponible y limitada:** `pose_gait_metrics`192 frames RTMW2D23 puntos; score≥0,30 → media **16,385417**, mediana16,mín10,máx23 válidos/frame. Estado `POSE_CAPTURA_MEJORADA / FASE_NO_VALIDADA`, `phase_validated=false`, `used_for_geometry_fit=false`. PASS.
- [x] **F0-4 — movimiento real confirmado:** `INVALIDADO_POR_MOVIMIENTO_NO_MODELADO`; flujo medio piernas lateral **2,6226 px**, frente0,4893; caída de coherencia multi-frame0→25=0,0571. El generador indica tríptico generado con paneles no necesariamente simultáneos: no es pose estática ni holdout temporal válido. PASS.
- [x] **F0-5 — brecha de observación:** se inspeccionaron67 archivos NPZ fuera de `motor_proporciones`; **0** tienen `internal_visible_edge_indices`/retícula etiquetada real. En `motor_proporciones` hay **216** NPZ con esa retícula etiquetada, todos de bancos sintéticos (72 diseño+144 frescos), generados desde geometría verdadera, no extraídos de píxeles reales. No se encontró pose/cámara3D por fotograma con residual validado. PASS.
- [x] **F0-6 — decisión honesta:** **`T3/F0 auditoría PASA6/6` pero `T3_REAL = INSUFICIENTE_POR_OBSERVACION_REAL_NO_DISPONIBLE`.** No se fabricaron correspondencias/pose/datos; no hay `.blend/.glb` ajustado, no se aplicó C al vídeo, T3/app/v1/banco intactos. PASS.

### Brecha concreta

El estimador C que pasó sintético **no puede alimentarse con este vídeo RGB**:

1. C necesita miles de correspondencias de aristas internas con identidad y posición2D por vista; no existen en el vídeo real.
2. RTMW real entrega solo23 landmarks semánticos por frame (media16,385 válidos), no correspondencias de retícula; además el estimador C no los usa como término de forma y su sensibilidad sintética media fue1,5–2,3 px.
3. El movimiento invalida pose estática; la fase de marcha no está validada y los paneles del tríptico no son necesariamente simultáneos.
4. No hay pose/cámara3D por fotograma con residual validado para normalizar pose/proyectar el modelo en todas las vistas.

**Conclusión:** F/T3 real **no supera** la puerta de evidencia. No se crea salida de personaje ni se declara progreso de capacidad real; se conserva T2 v2 sintético confirmado en18 estados.

### Opciones siguientes (requieren decisión del usuario)

- **A — Fuente/registro real con observación que C pueda consumir:** retícula real etiquetada con correspondencias y pose/cámara estática o multi-vista sincronizada; no existe hoy en el workspace.
- **B — Rediseñar estimador para RGB real:** arquitectura nueva de ajuste con silueta densa+RTMW+pose/cámara estimada y regularización; el banco sintético sirve para generar observaciones degradadas realistas. Mayor esfuerzo/riesgo, no autorizado/implementado en F0.
- **C — Conseguir vídeo controlado con pose estática/movimiento mínimo y varias vistas:** reduce el confusor de movimiento pero no resuelve por sí solo la falta de retícula real.
- **D — Cerrar por ahora el motor en sintético:** conservar los activos validados y F0; no presentar estimación real ni producto.

**Recomendación:** si se quiere continuar sin inventar observación, **B (rediseñar para observaciones RGB realmente disponibles)** o **A (conseguir registro con retícula real anotada)**. No continuar como si C congelado pudiera leer una retícula interna desde un vídeo RGB ordinario.

## Resultado y decisión

- **Qué queda realmente aplicado y qué queda pendiente:** aplicada la auditoría F0 `video_real_f0/AUDITORIA_F0_OBSERVABILIDAD.json`. **No se aplicó el estimador a vídeo real ni se produjo malla ajustada.** Queda pendiente una decisión de alcance: obtener observación real compatible o rediseñar el estimador para RGB real.
- **Porcentaje de éxito medido:** auditoría F0 **6/6**; capacidad T3 real **no acreditada / INSUFICIENTE**; no hay denominador de estimación real porque no hay observación de entrada válida.
- **Decisión:** **F/T3 real BLOQUEADO en F0 por observación real no disponible**. T2 v2 sintético sigue confirmado18 estados; no se rebaja ni se altera. No se inventan correspondencias ni se usa RTMW como si fuera retícula.
- **Siguiente paso:** decisión del usuario entre A nueva fuente/registro con retícula real, B rediseño de estimador para RGB real, C vídeo controlado (no resuelve sola) o D cerrar en sintético. Esta pasada no abre otra arquitectura.
- **`docs/ESTADO_ACTUAL.md` actualizado:** sí.

## Registro de alcance

- **Capa usada y por qué no es una desviación:** `PRODUCTO`, T3/F0, Fase4: puerta de evidencia antes de estimar en vídeo real.
- **Activo reutilizable o capacidad de usuario que queda disponible:** auditoría F0 y contrato de observación; no capacidad de producto ni estimación real.
- **¿Se abandonó alguna parte necesaria del flujo?** No; se verifica el contrato de entrada antes de forzar una salida.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
