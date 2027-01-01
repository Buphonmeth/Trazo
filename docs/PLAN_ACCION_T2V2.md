# Plan de acción T2 v2 — registro de control

**Fecha de apertura:** 2026-12-23. **Solicitud del usuario:** «hazlo pero antes
de que empiezes necesito que este plan de accion lo anotes para llevar un
control».

**Estado general:** ABIERTO. Este documento es el registro de control de los
reemplazos de T2 v2. El detalle técnico de requisitos está en
[`ESTIMADOR_PROPORCIONES_REQUISITOS_V2.md`](ESTIMADOR_PROPORCIONES_REQUISITOS_V2.md)
y el estado general en [`ESTADO_ACTUAL.md`](ESTADO_ACTUAL.md) y
[`PROGRESO_MODULOS_APP.md`](PROGRESO_MODULOS_APP.md).

## Reglas de control

1. **Un solo paso activo a la vez.** No se inicia el siguiente sin registrar
   entrega y verificación del actual.
2. **No se cambian umbrales después de ver resultados.** Los de capacidad de T2
   v1 (holdout IoU≥0,995, error geométrico máximo≤3 mm, 6/6) no se rebajan; los
   pasos nuevos fijan su denominador antes de probar.
3. **Verdad fuera del ajuste.** La verdad sintética se usa para evaluar y
   auditar; el estimador solo ve observaciones y parámetros base declarados.
4. **Estándar de producto intacto.** T3 sigue NO APROBADO, `measurement_fit=false`,
   R7 0/368233. La app solo se declara capaz tras clic real, persistencia y
   exportación; el motor CLI/Blender no es producto suficiente.
5. **Si un paso falla:** se registra el fallo, se conserva lo válido y se
   detiene; no se abren varias alternativas a la vez.
6. **Evidencia obligatoria:** todo cierre deja archivo/script, validación,
   hashes y actualización de este registro, del estado y del panel de progreso.

## Estado de pasos

| ID | Paso | Estado | Entregable / verificación | Depende de |
|---|---|---|---|---|
| P0 | Gobernanza, diagnóstico v1, observaciones enriquecidas y revisión de módulos | **CERRADO** | Partes 0–2 T1 banco/cotejador; diagnóstico T2 v1; observaciones_v2 6/6; revisión módulos 6/6. Ver progreso. | — |
| A1 | **Landmarks semánticos RTMW con score en las72 vistas** | **CERRADO — PASA6/6** | `observaciones_v2/semantic_landmarks/`: 72/72 vistas disponibles,1656/1656 puntos score≥0,5 e in_frame,72 NPZ crudos133, modelo cargado1 vez, hashes y enlace al padre. [Reporte A1](pasadas/2026-12-23_t2v2_a1_landmarks_semanticos_rtmw.md). | Revisión módulos |
| A2 | **Retícula interna visible del T3 rigado actual** | **CERRADO — PASA6/6** | `observaciones_v2/internal_reticle/`:72 NPZ; z-buffer ids2×, triángulos frontales/visibles, aristas visibles e internas; min internas3636/vista; cubre silueta con recall≥0,9984;0 px fuera de GT+1; [Reporte A2](pasadas/2026-12-23_t2v2_a2_reticula_interna_visible.md). | A1 |
| B | **Objetivo alineado con la evaluación fina ×8** | **CERRADO — PASA6/6** | `tools/trazo_objective_v2.py`; pérdida `1-mean soft Dice` con cobertura×8/alfa suave + IoU×8. Verdad>v1 en soft y hard en los6; verdad>base en5; B4 diff0,0 vs evaluación auditada. [Reporte B](pasadas/2026-12-23_t2v2_b_objetivo_alineado.md). | A1/A2 |
| C | **Nueva arquitectura estimadora** | **CERRADO — PASA6/6; T2 6/6 estados** | `tools/trazo_reticle_inverse_estimator.py`; inverso lineal regularizado en caja anclado en aristas internas visibles A2; evalúa B; error geom real máx0,004257 mm; holdout36/36≥0,995 (mín0,996499); v1→v2 4/6→6/6. [Reporte C](pasadas/2026-12-23_t2v2_c_estimador_inverso_reticula.md). | A1/A2+B |
| D | **Incertidumbre, calidad y abstención** | **CERRADO — PASA6/6; estrés7/7** | Cobertura+SVD+SE observable+LOVO;6 originales `CONFIANZA_ALTA`; LOVO geom max0,002720 mm, pred max0,002484 px; se abstiene con0/2/3 vistas y con ruido/outliers/vista desplazada; control4 vistas `CONFIANZA_MEDIA`. [Reporte D](pasadas/2026-12-23_t2v2_d_incertidumbre_abstencion.md). | C |
| E | **Corpus sintético fresco de confirmación** | **CERRADO — PASA E1–E7; 12/12 nuevos** | E01:12 estados nuevos×12 vistas=144; retícula fresca144/144; C congelado12/12; geom real máx0,00438687 mm; holdout72/72≥0,995, mín0,99593377; D12/12 alta,0 falsas confianzas; determinista. [Reporte E](pasadas/2026-12-23_t2v2_e_corpus_fresco_generalizacion.md). | C+D |
| F | **Vídeo real (T3/Parte4)** | **BIFURCADO — C congelado bloqueado; usuario eligió rama B RGB con ONNX** | F0 PASA6/6/F1 PASA5/5: C de retícula no puede alimentarse con RGB real. Usuario eligió B: nuevo [`PLAN_ACCION_T3_RGB.md`](PLAN_ACCION_T3_RGB.md); R0 observador ONNX **CERRADO5/5** (491 frames,100 %cobertura,887 detecciones); R1 pose/cámara pendiente. | rama B R0 cerrada |
| G | **Integración nativa (T4/Parte5)** | PENDIENTE tras motor suficiente | Pantalla local, aplicar, guardar/reabrir/exportar y clic real. | E/F |

Estados permitidos: `PENDIENTE`, `EN CURSO`, `CERRADO`, `NO SUFICIENTE`,
`BLOQUEADO`.

## Criterios de aceptación del paso activo A1

- **S1. Modelo local:** se ejecuta RTMW local una sola carga de modelo; sin red.
- **S2. Cobertura:** las72 vistas procesadas; cada una con23 registros
  `index,x_px,y_px,score,in_frame` o motivo explícito si el detector no
  devuelve resultado. Los puntos fuera de cuadro no se reinterpretan como
  válidos.
- **S3. Trazabilidad:** se guarda salida cruda por vista, manifiesto con hashes,
  recuento de válidos por umbral de score0,3/0,5 y estados de disponibilidad.
- **S4. Integración a observación:** el archivo semántico se enlaza desde el
  manifiesto v2 sin modificar ni invalidar las observaciones ya validadas6/6.
- **S5. Sin verdad en la extracción:** el detector solo consume imagen render y
  configuración; no lee overrides de morph ni geometría verdadera.
- **S6. Integridad:** T3, banco y app intactos; no se modifica el estimador v1.

Se fija un plan de **6/6** de estos controles. Si algún frame falla la detección,
se registra como no disponible, no se rellena. El éxito de A1 mide completitud y
trazabilidad de la observación semántica, no acierto anatómico ni capacidad del
estimador.

## Bitácora de control

| Fecha | ID | Movimiento | Evidencia |
|---|---|---|---|
| 2026-12-23 | Apertura | Plan de acción registrado antes de iniciar A1. | Este documento |
| 2026-12-23 | A1 | Inicio autorizado por el usuario («hazlo»). | — |
| 2026-12-23 | A1 | **CERRADO.** RTMW local cargado una vez; 72/72 vistas con23/23 puntos score≥0,5 e in_frame (score mínimo0,56771, máximo1,03167); 72 NPZ crudos133; S1–S6 PASA. | [Reporte A1](pasadas/2026-12-23_t2v2_a1_landmarks_semanticos_rtmw.md) · [Validación](references/motor_proporciones/observaciones_v2/semantic_landmarks/VALIDACION_SEMANTICA.json) · [Demo](references/motor_proporciones/observaciones_v2/semantic_landmarks/DEMO_LANDMARKS_SEMANTICOS.png) |
| 2026-12-23 | A2 | **CERRADO.** Retícula interna visible reconstruida para72/72 vistas; mínimo3636 aristas internas visibles; z-buffer vs GT recall≥0,99841, IoU≥0,98308;0 px internos fuera de GT+1; R1–R6 PASA. | [Reporte A2](pasadas/2026-12-23_t2v2_a2_reticula_interna_visible.md) · [Validación](references/motor_proporciones/observaciones_v2/internal_reticle/VALIDACION_RETICULA.json) · [Demo](references/motor_proporciones/observaciones_v2/internal_reticle/DEMO_RETICULA_INTERNA.png) |
| 2026-12-23 | B | **CERRADO.** Objetivo fino×8 con cobertura suave: soft Dice verdad>v1 en6/6, hard IoU8 verdad>v1 en6/6; B4 diferencia0,0; B1–B6 PASA. | [Reporte B](pasadas/2026-12-23_t2v2_b_objetivo_alineado.md) · [Validación](references/motor_proporciones/objetivo_v2/VALIDACION_OBJETIVO_V2.json) · [Tabla](references/motor_proporciones/objetivo_v2/TABLA_OBJETIVO_V2.csv) |
| 2026-12-23 | C | **CERRADO.** Arquitectura inversa de retícula:6/6 estados en Blender real; geom máxima0,004257 mm; holdout36/36≥0,995; error S02 de18,84 mm→0,004232 mm; determinista; C1–C6 PASA. | [Reporte C](pasadas/2026-12-23_t2v2_c_estimador_inverso_reticula.md) · [Auditoría C](references/motor_proporciones/estimador_v02/AUDITORIA_C.json) · [Resultado real](references/motor_proporciones/estimador_v02/RESULTADO_ESTIMADOR.json) |
| 2026-12-23 | D | **CERRADO.** Incertidumbre/abstención:6/6 originales confianza alta; cobertura/SE/SVD/LOVO;7/7 controles de estrés correctos, incluida abstención con ruido/outliers/vista desplazada y control4vistas en tier B; D1–D6 PASA. | [Reporte D](pasadas/2026-12-23_t2v2_d_incertidumbre_abstencion.md) · [Auditoría D](references/motor_proporciones/estimador_v02/AUDITORIA_D.json) · [Estrés](references/motor_proporciones/estimador_v02/ESTRES_ABSTENCION_D.json) |
| 2026-12-23 | E | **CERRADO.** Corpus fresco12 estados nuevos,144 vistas; C congelado12/12; geom real máx0,00438687 mm; holdout72/72≥0,995 (mín0,99593377); D alta12/12,0 falsas confianzas; E1–E7 PASA; determinista. | [Reporte E](pasadas/2026-12-23_t2v2_e_corpus_fresco_generalizacion.md) · [Auditoría E](references/motor_proporciones/estimador_v02_fresco_E01/AUDITORIA_E.json) · [Resultado real](references/motor_proporciones/estimador_v02_fresco_E01/RESULTADO_ESTIMADOR.json) |
| 2026-12-23 | F0 | **INSUFICIENTE real; auditoría F0 PASA6/6.** Vídeo192 frames leído; pose2D cobertura16.385media/10–23, fase no validada; movimiento invalidado;0 retícula real etiquetada en67 NPZ reales. No se aplica C al vídeo, no hay .blend/.glb ni cambios de app. Decide usuario A/B/C/D. | [Reporte F0](pasadas/2026-12-23_t3_f0_observabilidad_video_real.md) · [Auditoría F0](references/motor_proporciones/video_real_f0/AUDITORIA_F0_OBSERVABILIDAD.json) |
| 2026-12-23 | F1 | **Revisión vídeos PASA5/5;0 directo calibrables.**3 vídeos verificados por SHA/decodificación: giro, rig/wireframe Gemini, Raphael. Gemini es único con líneas internas visibles pero malla generada distinta y sin ground truth; Raphael estilizado vestido sin retícula. No cambia bloqueo T3 real. | [Reporte F1](pasadas/2026-12-23_t3_f1_revision_videos_candidatos.md) · [Inventario](references/motor_proporciones/video_real_f0/INVENTARIO_VIDEOS_CANDIDATOS.md) · [JSON](references/motor_proporciones/video_real_f0/INVENTARIO_VIDEOS_CANDIDATOS.json) |
