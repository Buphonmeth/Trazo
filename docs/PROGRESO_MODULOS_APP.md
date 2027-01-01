# Progreso de módulos y aplicación — seguimiento vivo

**Última actualización:** 2026-12-23, tras R1: diagnóstico pose2D a plantillas T3 PASA5/5 como auditoría pero capacidad NO SUFICIENTE; R2/R3 bloqueados.

**Regla de lectura:** este panel resume el estado verificable; la fuente de
detalle son los reportes de pasada y sus evidencias enlazadas. No aprueba nada
por sí solo. El usuario no ha aprobado ninguna base, personaje ni MVP final;
`measurement_fit=false`, R1–R6 no validados y R7 0/368233.

## 1. Ruta aprobada y estado por parte

| Parte | Módulo / resultado | Estado | Evidencia principal |
|---|---|---|---|
| 0 | Gobernanza: plan del motor de proporciones, base T3 de desarrollo, línea de escultura congelada | **CERRADA** | [Reporte Parte 0](pasadas/2026-12-23_parte0_reinicio_alcance_motor_proporciones.md) · [Plan rector](PLAN_INICIAL_MOTOR_PROPORCIONES.md) · [BASELINE_MANIFEST](references/motor_proporciones/BASELINE_MANIFEST.json) |
| 1 | Banco sintético 3D↔2D: 6 estados × 12 vistas = 72 pares, 36 fit / 36 holdout, verdad geométrica y hashes | **CERRADA — PASA 8/8** | [Reporte Parte 1](pasadas/2026-12-23_parte1_banco_sintetico_3d_2d.md) · [Manifiesto del banco](references/motor_proporciones/benchmark_v01/BENCHMARK_MANIFEST.json) · [Validación](references/motor_proporciones/benchmark_v01/BENCHMARK_VALIDATION.json) |
| 2 | Cotejador cuantitativo T1: IoU, borde simétrico, centroide/bbox, 5 bandas, overlay y dictamen | **CERRADA — PASA 108/108** | [Reporte Parte 2](pasadas/2026-12-23_parte2_cotejador_cuantitativo_3d_2d.md) · [Resultado suite](references/motor_proporciones/cotejador_v01/RESULTADO_COTEJADOR.json) · [CSV de casos](references/motor_proporciones/cotejador_v01/CASOS_SUITE.csv) |
| 3 | Estimador T2 sobre verdad sintética: Powell v1 sobre base lineal de 12 morphs, 6 fit / 6 holdout por estado | **T2 v1 CERRADO como prototipo NO SUFICIENTE: 4/6 (66,67 %)** | [Reporte Parte 3](pasadas/2026-12-23_parte3_estimador_proporciones_sintetico.md) · [Resultado graduado](references/motor_proporciones/estimador_v01/RESULTADO_ESTIMADOR.json) · [Estimaciones](references/motor_proporciones/estimador_v01/ESTIMACIONES.json) |
| 3-v2 | **Motor de proporciones — prototipo sintético v2** | **A1–E CERRADOS — 18 estados sintéticos confirmados; geom máx0,00438687 mm; holdout108/108; D alta12/12 frescos. F/T3 real BLOQUEADO por observación real no disponible** | [Plan de acción](PLAN_ACCION_T2V2.md) · [Auditoría E](references/motor_proporciones/estimador_v02_fresco_E01/AUDITORIA_E.json) · [Estado](ESTADO_ACTUAL.md) |
| 3-v2/A1 | **Landmarks semánticos RTMW con score** | **CERRADO — PASA6/6** | [Plan de acción](PLAN_ACCION_T2V2.md) · [Reporte A1](pasadas/2026-12-23_t2v2_a1_landmarks_semanticos_rtmw.md) · [Demo](references/motor_proporciones/observaciones_v2/semantic_landmarks/DEMO_LANDMARKS_SEMANTICOS.png) · [Validación](references/motor_proporciones/observaciones_v2/semantic_landmarks/VALIDACION_SEMANTICA.json) |
| 3-v2/A2 | **Retícula interna visible del T3 rigado actual** | **CERRADO — PASA6/6** | [Reporte A2](pasadas/2026-12-23_t2v2_a2_reticula_interna_visible.md) · [Validación](references/motor_proporciones/observaciones_v2/internal_reticle/VALIDACION_RETICULA.json) · [Demo](references/motor_proporciones/observaciones_v2/internal_reticle/DEMO_RETICULA_INTERNA.png) |
| 3-v2/B | **Objetivo alineado con evaluación fina×8/cobertura suave** | **CERRADO — PASA6/6** | [Reporte B](pasadas/2026-12-23_t2v2_b_objetivo_alineado.md) · [Validación](references/motor_proporciones/objetivo_v2/VALIDACION_OBJETIVO_V2.json) · [Tabla](references/motor_proporciones/objetivo_v2/TABLA_OBJETIVO_V2.csv) |
| 3-v2/C | **Arquitectura inversa regularizada anclada en retícula** | **CERRADO — PASA C1–C6; T2 v2 6/6 estados; geom máx0,004257 mm; holdout mín0,996499** | [Reporte C](pasadas/2026-12-23_t2v2_c_estimador_inverso_reticula.md) · [Auditoría C](references/motor_proporciones/estimador_v02/AUDITORIA_C.json) · [Resultado real](references/motor_proporciones/estimador_v02/RESULTADO_ESTIMADOR.json) |
| 3-v2/D | **Incertidumbre, calidad y abstención** | **CERRADO — PASA D1–D6; 6 originales confianza alta;7/7 controles de estrés** | [Reporte D](pasadas/2026-12-23_t2v2_d_incertidumbre_abstencion.md) · [Auditoría D](references/motor_proporciones/estimador_v02/AUDITORIA_D.json) · [Estrés](references/motor_proporciones/estimador_v02/ESTRES_ABSTENCION_D.json) |
| 3-v2/E | **Corpus fresco E01 y confirmación congelada C/D** | **CERRADO — E1–E7 PASA; 12/12 estados nuevos; holdout72/72; D alta12/12** | [Reporte E](pasadas/2026-12-23_t2v2_e_corpus_fresco_generalizacion.md) · [Auditoría E](references/motor_proporciones/estimador_v02_fresco_E01/AUDITORIA_E.json) · [Resultado real](references/motor_proporciones/estimador_v02_fresco_E01/RESULTADO_ESTIMADOR.json) |
| 3-v2/F0 | **Observabilidad vídeo real / brecha de transferencia** | **AUDITORÍA PASA6/6; T3 REAL INSUFICIENTE/BLOQUEADO** | [Reporte F0](pasadas/2026-12-23_t3_f0_observabilidad_video_real.md) · [Auditoría F0](references/motor_proporciones/video_real_f0/AUDITORIA_F0_OBSERVABILIDAD.json) |
| 3-v2/F1 | **Revisión de todos los vídeos candidatos a calibración** | **REVISIÓN PASA5/5;3 vídeos totales;0 calibrables directo para C** | [Reporte F1](pasadas/2026-12-23_t3_f1_revision_videos_candidatos.md) · [Inventario MD](references/motor_proporciones/video_real_f0/INVENTARIO_VIDEOS_CANDIDATOS.md) · [JSON](references/motor_proporciones/video_real_f0/INVENTARIO_VIDEOS_CANDIDATOS.json) |
| T3-RGB R0 | **Observador RGB con ONNX local (rama B autorizada)** | **CERRADO — 5/5;491 frames,100 %cobertura≥1 persona,887 detecciones multi-persona; sigue R1 pose/cámara** | [Plan RGB](PLAN_ACCION_T3_RGB.md) · [Reporte R0](pasadas/2026-12-23_t3rgb_r0_observador_onnx.md) · [Validación R0](references/motor_proporciones/t3_rgb_v2/observaciones_R0/VALIDACION_R0.json) |
| T3-RGB R1 | **Normalización pose/cámara2D por similitud a plantillas T3** | **NO SUFICIENTE — auditoría5/5, capacidad0/887 buenas, RMS30,77–64,65 px; R2/R3 bloqueados** | [Reporte R1](pasadas/2026-12-23_t3rgb_r1_pose_camara_diagnostico.md) · [Validación R1](references/motor_proporciones/t3_rgb_v2/pose_camara_R1/VALIDACION_R1.json) |
| T3-RGB R0b | **Descriptores geométricos y de apariencia de landmarks** | **CERRADO — PASA5/5;887 detecciones enriquecidas; parches7×7 cobertura99,73–100 %; determinista** | [Reporte R0b](pasadas/2026-12-23_t3rgb_r0b_descriptores_landmarks.md) · [Validación R0b](references/motor_proporciones/t3_rgb_v2/descriptores_R0b/VALIDACION_R0B.json) |
| 4 | T3 · Aplicación a vídeo real: auditoría por fotograma, pose/cámara y proporciones sobre un vídeo real | **EN PAUSA — depende de T2 v2 suficiente** | No se abre todavía. |
| 5 | T4 · Integración nativa «Generar desde vídeo»: botón, progreso, resultado, aplicar, guardar/reabrir/exportar | **NO INICIADA** | El motor nuevo todavía no se ha conectado a la app. |
| 6 | T5–T8 · Cuerpo editable en app, apariencia, armario 3D, pose y exportación E2E | **NO INICIADO en esta ruta** | Existen prototipos previos, pero siguen siendo parciales; no se declaran producto. |

**Siguiente paso:** decisión del usuario A/B/C/D para T3 real; C congelado no
puede alimentarse con este vídeo RGB. Recomendación B (rediseñar para
observaciones reales disponibles) o A (fuente/registro con retícula real).

## 2. Módulos nuevos de la ruta del motor

| Módulo | Archivo | Estado | Qué está probado | Limitación actual |
|---|---|---|---|---|
| Generador del banco sintético | [blender_proportion_benchmark.py](../tools/blender_proportion_benchmark.py) | **OPERATIVO** | Genera 6 estados × 12 vistas con renders RGBA, proyecciones de malla evaluada real, topología por estado, verdad geométrica y parámetros. 72 pares verificados. | Banco sintético con pose fija y cámara ortográfica; no es vídeo real. |
| Validador del banco | [trazo_proportion_benchmark_validate.py](../tools/trazo_proportion_benchmark_validate.py) | **OPERATIVO** | Reproyecta triángulos reales y compara con alfa del render: 72/72 IoU≥0,995; manifiesto de 366 artefactos con hash. | Es consistencia geométrica sintética, no validación anatómica. |
| Cotejador 3D↔2D | [trazo_proportion_compare.py](../tools/trazo_proportion_compare.py) | **SUFICIENTE T1** | Suite 108/108: 72 positivos `COINCIDE`; 30 negativos de proporción y 6 de vista `NO_COINCIDE`; 0 FP/FN. Modos `single` y `suite`. | Instrumento CLI; no tiene UI; no estima parámetros por sí solo. |
| Base de efectos de morphs | [blender_proportion_morph_basis.py](../tools/blender_proportion_morph_basis.py) | **VERIFICADA** | 12 controles permitidos dentro de [0,1]; linealidad del surrogate frente a Blender real: error máximo 0,000162 mm / 0,000110 px. | Solo cámara ortográfica y pose fija del banco. |
| Estimador T2 v1 | [trazo_proportion_estimate.py](../tools/trazo_proportion_estimate.py) | **CERRADO COMO PROTOTIPO — NO SUFICIENTE 4/6** | Optimización determinista Powell sobre máscaras fit; no leyó verdad ni holdout. Pasó S00, S01, S04, S05. | Falló S02 caderas (error 18,84 mm; holdout mínimo 0,979021) y S03 piernas (holdout mínimo 0,994204<0,995). No se pule más este optimizador. |
| Evaluación real del estimado | [blender_proportion_validate_estimate.py](../tools/blender_proportion_validate_estimate.py) · [trazo_proportion_grade_estimate.py](../tools/trazo_proportion_grade_estimate.py) | **OPERATIVA** | Aplica los parámetros estimados a T3 real en memoria, mide error 3D por vértice contra verdad y IoU en 6 vistas holdout; T3 no se guarda. | Diagnóstico sintético, no R1–R6/R7. |

## 3. Evidencia que se mostró al usuario

Las pruebas visuales e independientes de la Parte 1 quedaron archivadas dentro
del proyecto:

- [Dossier de pruebas independientes](references/motor_proporciones/pruebas_parte1/INFORME_PRUEBAS.md)
- [Estados frontales de T3](references/motor_proporciones/pruebas_parte1/01_ESTADOS_FRONTALES_2D.png)
- [Cotejo 3D↔2D: peor holdout y perfil base](references/motor_proporciones/pruebas_parte1/02_PRUEBA_COTEJO_3D_2D.png)
- [Matriz de discriminación entre estados](references/motor_proporciones/pruebas_parte1/03_DISCRIMINACION_ESTADOS.png)
- [Auditoría independiente JSON](references/motor_proporciones/pruebas_parte1/AUDITORIA_INDEPENDIENTE.json)
- [Discriminación CSV](references/motor_proporciones/pruebas_parte1/DISCRIMINACION_ESTADOS.csv)

Resumen de lo mostrado: **366/366 artefactos rehasheados sin error**; T3
SHA-256 `d2d1d05d…` intacto; variantes con desplazamientos máximos de 14,59 a
33,49 mm; 72/72 siluetas proyectadas con IoU medio 0,99682652 y mínimo
0,99647040; todos los modelos reconocen su propio render como el más parecido.

Las pruebas de la Parte 2 están enlazadas desde su resultado y sus cuatro
overlays en `references/motor_proporciones/cotejador_v01/overlays/`.

## 4. Resultado de la Parte 3/T2

| Estado verdadero | Holdout IoU mínimo | Error geométrico máx. real | Veredicto |
|---|---:|---:|---|
| S00_base | 0,995569 | 1,243 mm | PASA |
| S01_cintura_ancha | 0,996462 | 0,730 mm | PASA |
| S02_caderas_llenas | 0,979021 | 18,843 mm | **NO PASA** |
| S03_piernas_llenas | 0,994204 | 2,156 mm | **NO PASA** |
| S04_torso_superior_reducido | 0,995075 | 1,498 mm | PASA |
| S05_global_compacto | 0,995055 | 1,449 mm | PASA |

**Resultado global: 4/6 = 66,67 %, por debajo del umbral predefinido de 6/6;
fallos críticos 2. T2 NO SUFICIENTE.** No se cambian umbrales ni se presenta
como aprobado. El fallo principal es S02 (caderas/glúteos); S03 falla solo por
el mínimo holdout. La base lineal de 12 morphs y la herramienta de evaluación
sirven como activos parciales.

## 5. Estado de la aplicación nativa

- **Binario actual (2026-12-24, slider UI añadida):**
  `dist/AvatarTrainingSuite.exe`,727 467 bytes,SHA-256
  `6d2b12d59d7253e6702949eb568aadebeb59a87546a3509890a9aba43ef2d8d9`.
  Respaldo previo en `build/AvatarTrainingSuite_pre_sym_20261224.exe`.
- **Verificación de esta integración:** app y preview compilan OK;`build/test_core.exe`
  **65/65**; preview nativo `build/preview/modules_t3rgb.png` 1280×860 revisado.
  El selftest de54 fotogramas pertenece al binario anterior;el nuevo no tiene clic
  real CUA ni selftest nuevo registrado en esta pasada.
- **Estado de la UI:** Módulos tiene **8 pestañas**;T3-RGB muestra
  informe de**44 etapas**,observación unificada,fusión,solver,BODY2,pointmap y último
  aviso. Ofrece «Regenerar informe local» y abrir informe,índice y notificaciones.
- **Puente editor→T3 (2026-12-24):** `tools/blender_t3_editor_apply.py` aplicó el estado personalizado guardado a copia T3,render antes/después y export BLEND/GLB;PASA7/7. No está conectado aún a botón de la app.
- **CP1/CP2 con referencia07 (2026-12-24):** CP1 PASA5/5;CP2 **NO LOGRADO**:similitud rígida global sin articulación dio error19.72%/13.13% e IoU.3097. No se estimó ni aplicó morph real.
- **Estado de la UI (editor Tamaño):** octava pestaña **Tamaño** con escala global
  uniforme0,80–1,20 y14 sliders de morphs locales (10 corporales+4 nativos de busto/escote);guardar/base/S0b sintético.
  Persistencia JSON local probada con las funciones nativas;botones y sliders aún
  no modifican malla/GLB ni renderizan personaje actualizado. Clic real CUA pendiente.
- **Integración del motor nuevo:** **parcial**. La app audita y regenera el informe
  local y guarda intención de tamaño/forma;no integra aún el editor por etapas
  cuerpo→detalles→ropa ni aplica morphs. El personaje3D/exportación siguen bloqueados
  por `measurement_fit=false` y R7 0.
- **Próximo objetivo de app:** probar el clic real de la pestaña y sus botones;
  después convertir `SC_CHAR3D` en editor cuerpo→detalles→vestir con recetas
  reutilizables y estado guardado. No confundir la pestaña T3-RGB con un
  generador de personaje aprobado.

El detalle histórico de la app está en [ESTADO_ACTUAL.md](ESTADO_ACTUAL.md), y el
registro base de herramientas previas en [INVENTARIO_HERRAMIENTAS_GENERADAS.md](INVENTARIO_HERRAMIENTAS_GENERADAS.md).

## 6. Línea congelada y límites

- Escultura/volumen SDF 006–014, búsqueda R6, Crease, Grab, Boolean, inflates,
  ajustes geométricos y R7 siguen **congelados fuera de la ruta crítica** y
  conservados como laboratorio.
- T3 rigado es activo de desarrollo **NO APROBADO**; nada de lo anterior valida
  R1–R6/R7, no desbloquea `measurement_fit` y no constituye MVP aprobado.
- El banco y el estimador son verdad sintética con cámara conocida; no
  demuestran todavía funcionamiento en vídeo real ni en la app.

## 7. Decisión registrada y precisión posterior

El usuario respondió primero **«yo digo que A»** a las opciones A/B/C y después
precisó: **«hay que tomar en cuenta que necesitamos un estimador con mejores
capacidades»**.

- **Qué cierra A:** el prototipo **T2 v1** (Powell, silueta solo, 12 morphs,
  4/6) queda cerrado como NO SUFICIENTE. No se pule ese optimizador ni se
  cambian sus umbrales.
- **Qué NO cierra A:** el objetivo de estimar proporciones. El usuario requiere
  un estimador de mayores capacidades; se abre **T2 v2** en diagnóstico/diseño.
- **T3 real y app:** siguen en pausa. No se integra el estimador incompleto ni
  se presenta como validado.
- **Activos parciales conservados:** banco, cotejador T1, base de morphs,
  estimador v1 y evaluación real en Blender; sirven como línea base y
  contraejemplo, no como resultado final.
- **Siguiente trabajo activo:** T2 v2 según
  [`ESTIMADOR_PROPORCIONES_REQUISITOS_V2.md`](ESTIMADOR_PROPORCIONES_REQUISITOS_V2.md).

## 8. Diagnóstico T2 v1 completado (T2 v2 Paso 0)

Evidencia: [informe diagnóstico](references/motor_proporciones/diagnostico_t2_v1/INFORME_DIAGNOSTICO.md),
[JSON estructurado](references/motor_proporciones/diagnostico_t2_v1/DIAGNOSTICO_T2_V1.json),
[tabla de objetivos](references/motor_proporciones/diagnostico_t2_v1/TABLA_OBJETIVOS.csv) y
[errores por parámetro](references/motor_proporciones/diagnostico_t2_v1/ERRORES_PARAMETROS.csv).

- **Qué falló:** S02 y S03 son brechas de optimización respecto al objetivo v1.
  La verdad tiene mejor IoU fit ×4 que el estimado en ambos (S02 +0,004860,
  S03 +0,000883). Los seis Powell terminaron con presupuesto agotado.
- **Sesgo del objetivo:** en los cuatro estados aprobados, el estimado supera
  a la verdad en el objetivo grueso ×4 pero pierde en la métrica fina ×8.
- **Controles:** S02 empeoró `measure-waist-circ-incr` +0,7352; S05 aprobó con
  dos controles opuestos compensados (+0,2304/+0,2515). Los umbrales de
  silueta/geometría se cumplen en 4/6, pero no equivalen a parámetros exactos.
- **Auditoría de componentes v1:** **7 CUMPLE, 3 PARCIAL, 6 NO CUMPLE**.
  Reutilizables: banco, T1, base lineal de morphs, evaluación real en Blender,
  aislamiento de verdad, criterio predefinido e integridad. A reemplazar:
  observación solo-silueta, pérdida ×4, Powell limitado, recuperación sin
  regularización, ausencia de incertidumbre y falta de generalización.
- **Próximo trabajo:** T2 v2 con una arquitectura nueva, objetivo alineado a
  evaluación fina, observaciones múltiples, identificación regularizada e
  incertidumbre, más corpus sintético fresco de confirmación. No se pule v1.

## 9. Observaciones enriquecidas completadas (T2 v2 Paso 1)

Reporte: [T2 v2 Paso 1](pasadas/2026-12-23_t2v2_paso1_observaciones_enriquecidas.md).
Evidencia: `docs/references/motor_proporciones/observaciones_v2/`
(`OBSERVATION_MANIFEST.json`, `VALIDACION_OBSERVACIONES.json`,
`DEMO_CONTORNO_LANDMARKS.png`, 72 NPZ).

- **Resultado:** PASA **6/6** O1–O6. 72 vistas procesadas; 18 432 landmarks
  anónimos de frontera (256/vista); cobertura suave conservada en72/72;
  reconstrucción por contorno ×4 IoU mínimo **0,99997254** (umbral0,999);
  intervalos por fila reconstruyen exacto; hashes completos.
- **Reemplazo logrado:** se pasa de una máscara binaria única a observación con
  cobertura alpha sin binarizar, contornos ordenados densos, landmarks de
  frontera con espaciamiento por arco y firma completa de intervalos.
- **Límite honesto:** C1 sigue **PARCIAL**: son landmarks anónimos de contorno;
  faltan landmarks semánticos con score y retícula interna visible. No se declara
  completo el reemplazo de observaciones ni existe aún estimador v2.
- **No modificado:** estimador v1, banco, T3, app. `measurement_fit=false`.
- **Próximo reemplazo:** construir el objetivo alineado a la evaluación fina
  ×8 y la nueva arquitectura, después incertidumbre y corpus sintético fresco.

## 10. Revisión de módulos existentes para T2 v2

Informe: [REVISION_MODULOS_REUTILIZABLES_T2V2.md](references/motor_proporciones/REVISION_MODULOS_REUTILIZABLES_T2V2.md).
Reporte: [revisión de módulos](pasadas/2026-12-23_t2v2_revision_modulos_reutilizacion.md).

- **Inventario:** 186 scripts en `tools/`; se revisaron código/resultados de
  medición, estructura, pose/vídeo y correlación histórica.
- **Hallazgo útil directo:** `trazo_fit.detect_landmarks` (RTMW Wholebody local
  sin Internet) devolvió **23/23 landmarks con score≥0,5 e in_frame** en3/3
  vistas nuevas del banco T3 (frontal base, caderas llenas, perfil base).
  Debe añadirse a `observaciones_v2` para cubrir C1 semántico; no es ground
  truth por tener score.
- **Guardia reutilizable:** `trazo_coordinate_contract.py self-test` PASS3/3;
  funciones de clasificación2D/3D adoptables en manifiestos v2.
- **Método útil de corroboración:** TrazoConsensus aceptó1/13 variantes
  (height_bias_LOO); mediciones reportan spread y LOO; no cuenta `dense` como
  estimador independiente. Las auditorías detectaron5 bugs y cerraron6/6.
  El filtro de calidad de landmarks aporta tiers/exclusiones para C4.
- **No usar como verdad:** calibración multivista in-sample, resultados TPS/
  landmarks rechazados, `inverse_wireframe_check` circular, wireframes2D como
  si fueran3D, o geometría anatómica congelada. `trazo_video_motion_audit` es
  útil solo para T3 real y modifica un registro al correr; aislarlo.
- **Estándar intacto:** sin cambios en T3, banco, observaciones, app, T2 v1 ni
  umbrales. El estimador v2 no existe todavía.

## 11. Plan de acción T2 v2 y paso A1 cerrado

El usuario pidió registrar el plan de acción antes de empezar. Está en
[`PLAN_ACCION_T2V2.md`](PLAN_ACCION_T2V2.md), con pasos A1→A2→B→C→D→E→F/G y
bitácora. Solo hay un paso activo cada vez.

**A1 — landmarks semánticos RTMW: CERRADO, PASA6/6.**

- `tools/trazo_add_semantic_landmarks_rtmw.py` cargó Wholebody local **una sola
  vez**, sin red; procesó las72 vistas de `observaciones_v2`.
- **72/72 disponibles; 23/23 puntos por vista; 1656/1656 con score≥0,5 e
  in_frame.** Score mínimo0,56771, máximo1,03167 (crudo del modelo, sin recorte).
- Se guardaron72 NPZ crudos con133 keypoints/scores por vista, hashes,
  `SEMANTIC_MANIFEST.json`, `VALIDACION_SEMANTICA.json` y
  `DEMO_LANDMARKS_SEMANTICOS.png`. El manifiesto padre SHA `9e074ca8…` no se
  modificó y sigue enlazado.
- Prueba de humo previa 3/3 y corrida completa72/72 coinciden en cobertura.
  El score no es verdad anatómica; es una observación con confianza calibrable.
- **Siguiente activo:** A2 retícula interna visible.

## 12. A2 cerrado — retícula interna visible

Plan: [`PLAN_ACCION_T2V2.md`](PLAN_ACCION_T2V2.md) · reporte:
[T2 v2 A2](pasadas/2026-12-23_t2v2_a2_reticula_interna_visible.md).
Evidencia: `docs/references/motor_proporciones/observaciones_v2/internal_reticle/`
(`RETICLE_MANIFEST.json`, `VALIDACION_RETICULA.json`,72 NPZ, demo).

- **Construido desde el T3 rigado actual**, no desde checkpoint008: z-buffer de
  ids de triángulos frontales a2×, lejos→cerca; aristas muestreadas en el
  z-buffer y clasificadas visibles/internas.
- **Resultado R1–R6: PASA6/6.**72/72 vistas; z-buffer cubre GT con recall
  mínimo0,998411 e IoU mínimo0,983078;0 píxeles visibles fuera de GT+1.
  Aristas internas visibles mínimo **3636**, máximo6868, media5119,58;
  ≥99,958 % de sus píxeles dentro de GT y0 fuera de GT+1.
- **C1 observacional cubierto en el banco sintético:** ahora hay cobertura
  suave, contornos densos, landmarks anónimos de frontera, landmarks semánticos
  RTMW con score y retícula interna visible con oclusión/profundidad.
- **Límite:** todo es observación sintética del modelo verdadero; no es
  extracción directa de retícula en vídeo real ni capacidad del estimador. El
  estimador v2 aún no existe; sigue B.
- **No modificado:** T3, banco, app, v1; `measurement_fit=false`, R1–R6/R7 sin
  validar.

## 13. B cerrado — objetivo fino×8 alineado

Reporte: [T2 v2 B](pasadas/2026-12-23_t2v2_b_objetivo_alineado.md).
Evidencia: `docs/references/motor_proporciones/objetivo_v2/`
(`VALIDACION_OBJETIVO_V2.json`, `OBJECTIVE_V2_PROOF.json`, tabla CSV).

- **Nuevo módulo:** [`tools/trazo_objective_v2.py`](../tools/trazo_objective_v2.py).
  `ObjectiveV2.evaluate/loss` reciben candidatos y usan cobertura×8+alfa suave;
  **no leen parámetros verdaderos**. El CLI `verify-all` usa la verdad solo para
  auditoría de orden.
- **Objetivo principal:** `loss = 1 - mean_v softDice(coverage_v, alpha_v)`
  sobre6 vistas fit; métrica secundaria `IoU(cov>0.5, alpha>127)`.
- **Resultado B1–B6 PASA6/6.** Verdad>v1 en **soft Dice6/6** y **hard IoU×8
  6/6**; verdad>base en los5 estados no base; S00 base=verdad>v1. El `hard_iou8`
  de la verdad coincide exactamente (diff0,0) con la evaluación real ya
  auditada del banco.
- Ejemplos: S02 soft verdad0,999675 vs v10,997413 vs base0,982571; hard×8
  verdad0,996857 vs v10,991144 vs base0,961579. S03 verdad0,999670 vs v1
  0,999322. Las diferencias soft son muy pequeñas en estados ya casi
  resueltos; no se usa soft Dice aislado como validación de producto.
- **Qué reemplaza:** el objetivo×4 de v1 queda como legado archivado; las
  siguientes pasadas deben usar `ObjectiveV2`. No se borra ni modifica v1.
- **Límite:** B mide alineación del objetivo/capa de cobertura; **no es un
  estimador v2 ni capacidad de usuario**. A1/A2 aún no se usan como términos
  de una arquitectura; siguiente C.

## 14. C cerrado — arquitectura inversa regularizada anclada en retícula

Reporte: [T2 v2 C](pasadas/2026-12-23_t2v2_c_estimador_inverso_reticula.md).
Evidencia: `docs/references/motor_proporciones/estimador_v02/`:
`ESTIMACIONES.json`, `DISENO_IDENTIFICACION.json`,
`VALIDACION_GEOMETRICA.json`, `PREDICCIONES_HOLDOUT.npz`,
`RESULTADO_ESTIMADOR.json`, `AUDITORIA_C.json`.

- **Arquitectura nueva:** `tools/trazo_reticle_inverse_estimator.py`; inverso
  lineal regularizado en caja[0,1], anclado en puntos medios de aristas internas
  visibles A2 (6 vistas fit por estado); sin Powell y sin objetivo×4.
  `min ||Aδ-d||²+λ||δ||²`; λ escogido por discrepancia usando solo residuo de
  entrenamiento (residuo máx9,587e-5 px). Matriz mal condicionada
  (condición≈1,27–1,29e6): no se afirma unicidad de parámetros.
- **A1 RTMW no se usó como forma:** desplazamiento medio1,5–2,3 px entre
  estados; se conserva para pose/calidad. La señal que resuelve es A2+B.
- **Resultado real Blender:** **6/6 estados PASA**, donde v1 hacía4/6.
  Error geom máx global **0,004257 mm**; S02 de18,84 mm→**0,004232 mm**;
  S03 holdout0,994204→**0,996545**. Holdout36/36≥0,995, mínimo global
  **0,99649884**. `RESULTADO_ESTIMADOR.json` original:6/6.
- **Auditoría C1–C6: PASA6/6.** Determinismo: dos corridas con digest
  `dceabf5f…`, `cases` idénticos. V1, banco, T3, app intactos.
- **Matiz objetivo B:** S02 soft Dice del estimado > verdad por3,38e-7
  (empate numérico de rasterización); hard IoU×8 sigue mejor en la verdad por
  8,48e-6. Se registra; el veredicto es geometría real y holdout.
- **Límite crítico:** usa correspondencias2D dadas por el sensor sintético A2
  con identidad de aristas internas visibles y proyecciones del banco. Es un
  prototipo T2 v2 sobre los6 estados originales; **no está demostrado en
  estados nuevos ni extrae/asocia retícula desde vídeo real**.
- **Siguiente activo:** D incertidumbre/abstención; luego E estados nuevos.
  No es capacidad de usuario nativa; puerta T4/app pendiente.

## 15. D cerrado — incertidumbre, calidad y abstención

Reporte: [T2 v2 D](pasadas/2026-12-23_t2v2_d_incertidumbre_abstencion.md).
Evidencia: `estimador_v02/{INCERTIDUMBRE_D.json,ESTRES_ABSTENCION_D.json,AUDITORIA_D.json}`.

- **Capa nueva:** `tools/trazo_uncertainty_d.py`; no reescribe C ni sus
  estimados. Calcula cobertura, SVD, etiquetas de identificabilidad, proxy de
  SE solo en subespacio observable, LOVO geométrico/predicción, tier y decisión.
- **Originales:**6/6 `ESTIMADO_CONFIANZA_ALTA`, tierA; LOVO geom desviación
  máxima **0,00271964 mm**; error máximo prediciendo vista dejada fuera
  **0,00248372 px**; residuo≤9,587e-5 px; mínimo aristas/vista3636.
- **Débiles:** seis controles emparejados waist/thigh/calf incr/decr quedan
  `NO_IDENTIFICABLE_INDIVIDUALMENTE` (energía débil≈0,30–0,70) y **no se les
  inventa intervalo**. Los otros6 son observables estables; sus SE son proxy
  condicional sintético, no probabilidad calibrada.
- **Abstención:** 3/3 controles con0/2/3 vistas → `ABSTENER_INSUFICIENTE_COBERTURA`;
  3/3 con ruidoσ2px, outliers5 %±20px o vista desplazada10px →
  `ABSTENER_INCONSISTENCIA_RESIDUAL` (residuos2,0037/4,3977/3,6252 px);
  control4vistas sanas → `ESTIMADO_CONFIANZA_MEDIA`, tierB.
- **D1–D6 PASA6/6; estrés7/7; determinista.**
- **Siguiente activo:** E estados nuevos no usados en diseño; D no es
  generalización ni producto nativo.

## 16. E cerrado — corpus sintético fresco y generalización

Reporte: [T2 v2 E](pasadas/2026-12-23_t2v2_e_corpus_fresco_generalizacion.md).
Evidencia: `docs/references/motor_proporciones/benchmark_fresco_E01/`,
`observaciones_frescas_E01/internal_reticle/`, `estimador_v02_fresco_E01/`
(`AUDITORIA_E.json`, `RESULTADO_ESTIMADOR.json`, `VALIDACION_GEOMETRICA.json`,
`INCERTIDUMBRE_D.json`, estimaciones y diseño).

- **Corpus fresco E01:** **12 estados nuevos F01–F12 ×12 vistas=144** renders,
  proyecciones, geometrías y máscaras reales; ninguno idéntico a los6 de diseño.
  Fueron fijados en reporte antes de renderizar. Diferencia geométrica frente a
  base original7,93–58,58 mm.
- **Retícula fresca:**144/144 PASS; recall min0,99824615; IoU min0,98236422;
  fracción interna dentro GT min0,99932356;0 spill; aristas internas
  3624–6883 por vista.
- **C congelado:**12/12 estimados, residuo máx1,11632e-4 px; no entrena ni
  ajusta λ. `AUDITORIA_E`: **E1–E7 PASA7/7**. **12/12 estados nuevos PASA**
  (umbral≥11/12); error geom real máximo **0,00438687 mm**; holdout
  **72/72≥0,995**, mínimo **0,99593377**.0 fallos críticos.
- **D en nuevos:**12/12 `ESTIMADO_CONFIANZA_ALTA`, tierA,0 falsas confianzas;
  LOVO geom max0,00277296 mm; pred max0,00170649 px; seis pares débiles
  siguen marcados no identificables.
- **Determinismo E7:** dos corridas C/D frescas reproducen cases/digest;
  originales T3/banco/observaciones/C/D/v1/app hashes intactos.
- **Qué demuestra:** generalización del estimador inverso y su política D a
  combinaciones nuevas de los12 morphs declarados del **mismo T3**, con sensor
  sintético de retícula. **No demuestra** extracción/asociación de retícula
  desde imagen/vídeo real, ni otros cuerpos, ni capacidad nativa.
- **Decisión:** E CERRADO; T2 v2 confirmado en18 estados sintéticos (6 diseño+
  12 frescos). F/T3 vídeo real requiere siguiente acuerdo de alcance; no
  iniciado. T3 NO APROBADO, `measurement_fit=false`, app sin cambios.

## 17. F0 — auditoría de observabilidad en vídeo real: bloqueo honesto

Reporte: [T3/F0](pasadas/2026-12-23_t3_f0_observabilidad_video_real.md).
Evidencia: `docs/references/motor_proporciones/video_real_f0/AUDITORIA_F0_OBSERVABILIDAD.json`.

- **Auditoría F0 PASA6/6. Capacidad T3 real: INSUFICIENTE**, estado
  `INSUFICIENTE_POR_OBSERVACION_REAL_NO_DISPONIBLE`.
- Vídeo local leído:192/192 frames,24 fps,1280×720,8 s. Pose histórica: RTMW2D
  media16,385417 landmarks válidos/frame (min10,max23), pero estado
  `POSE_CAPTURA_MEJORADA / FASE_NO_VALIDADA`, `phase_validated=false`,
  `used_for_geometry_fit=false`.
- Movimiento: `INVALIDADO_POR_MOVIMIENTO_NO_MODELADO`, flujo medio piernas
  lateral2,6226 px vs frente0,4893; tríptico generado con paneles no
  necesariamente simultáneos.
- **Brecha decisiva:**0/67 NPZ reales fuera de `motor_proporciones` contienen
  retícula etiquetada `internal_visible_edge_indices`; hay216 sintéticos
  (72 diseño+144 frescos). C congelado necesita miles de correspondencias de
  aristas internas y pose/cámara multi-vista; el vídeo RGB solo aporta píxeles
  y RTMW23, no esa retícula. No se encontró pose/cámara3D por frame validada.
- **No se creó `.blend/.glb`, no se aplicó C al vídeo, no se inventaron
  correspondencias.** T3/banco/app/v1 intactos.
- **Opciones para decisión:** A conseguir fuente/registro con retícula real
  etiquetada+pose/cámara; B rediseñar estimador para RGB real usando silueta
  densa+RTMW+pose/cámara y regularización; C vídeo más controlado (no resuelve
  retícula sola); D cerrar por ahora en sintético. Recomendación: B o A.
- **Progreso:** el prototipo sintético sigue confirmado; el producto/T3 real no
  avanza de capacidad. No se declara capacidad nueva de app.

## 18. F1 — revisión de los3 vídeos del espacio de trabajo

Reporte: [T3/F1](pasadas/2026-12-23_t3_f1_revision_videos_candidatos.md).
Inventario: `video_real_f0/{INVENTARIO_VIDEOS_CANDIDATOS.md,INVENTARIO_VIDEOS_CANDIDATOS.json}`.
**F1 5/5 PASA; no cambia el bloqueo de T3 real.**

- Se encontraron **3 vídeos** en total (todos SHA canónico verificado y decodificados):
  giro192 frames,24fps1280×720; Gemini rig/wireframe192,24fps1280×720; Raphael107,24fps640×640.
- **Giro:** ya auditado F0; movimiento invalida estática, sin retícula real etiquetada.
- **Gemini rig/wireframe:** único con **wireframe cian visible**; el umbral de color
  detecta≥5000 px desde frame60/132 frames (clasificación visual previa:
  transición61/131 frames). Muestra líneas internas de una **malla generada
  distinta de T3**, sin correspondencias etiquetadas a sus aristas/vértices,
  sin cámara/pose calibrada, sin verdad de morphs y con piernas cortadas.
  Sólo podría servir como **prueba cualitativa/futura extracción de líneas**, no
  como calibración con ground truth.
- **Raphael:** figura estilizada/animada con vestido plateado/pelo/tacones;
  sin retícula interna ni métrica3D; sólo referencia cualitativa de estilo/silueta.
- **Matriz:**0/3 vídeos permiten calibración directa de C congelado. El hecho de
  “tener un vídeo de wireframe” no resuelve la falta de identidad/topología T3.
- **Siguiente decisión:** B rediseñar estimador para RGB real (Gemini sólo como
  prueba cualitativa de extracción de líneas) o A conseguir registro con misma
  malla/rig o correspondencias auditables; C/D siguen opciones. No se toca T3/app.
- **Addendum ONNX local:** RTMW/YOLOX locales disponibles en caché rtmlib; prueba
  de humo sobre frames Gemini/Raphael detectó23 puntos en todos (17–23 con
  score≥0,5;23/23 en Raphael). BiRefNet local ya segmenta silueta. Sirve para
  observación RGB/pose y para metodología B; **no es ground truth de morphs ni
  correspondencia de retícula T3**. Evidencia `video_real_f0/ONNX_SMOKE_VIDEOS_F1.json`.

## 19. Rama B autorizada — T3-RGB R0 observador ONNX local

Plan: [`PLAN_ACCION_T3_RGB.md`](PLAN_ACCION_T3_RGB.md). Reporte:
[R0](pasadas/2026-12-23_t3rgb_r0_observador_onnx.md). Evidencia:
`docs/references/motor_proporciones/t3_rgb_v2/observaciones_R0/`.

- Usuario eligió B (rediseñar estimador para RGB real usando ONNX locales).
  Se abre rama nueva; C de retícula sintética queda congelado y no se reutiliza
  como si viera retículas internas en RGB.
- **R0 CERRADO5/5:** `tools/trazo_rgb_observer_onnx.py`, Wholebody/YOLOX ONNX
  local una carga offline; **491/491 frames** de los3 vídeos; **100 %** frames
  con≥1 persona; **887 detecciones/personas** hasta3 slots con23 landmarks y
  score crudo; NPZ+manifiesto+demos.
- Giro:311 personas, hist0/1/2/3=0/132/1/59; válidos≥0,30/persona15,44.
  Gemini:255 personas,0/160/1/31; válidos≥0,30/persona17,71. Raphael:321
  personas,0/0/0/107;23pts≥0,30 por persona. Giro primer slot reproduce
  media histórica16,3854 (coherencia).
- **Es observación, no estimación.** Siguiente **R1 pose/cámara por frame y
  panel**; R2 silueta densa, R3 objetivo/estimador RGB, R4 validación real
  multi-fotograma, R5 salida/app. No hay aún `.blend/.glb` real ni producto.
- **Estándar transversal:** [`ESTANDAR_TRANSVERSAL_T3_RGB.md`](ESTANDAR_TRANSVERSAL_T3_RGB.md)
  fija por escrito que cada pieza tiene criterio predefinido y veredicto propio;
  R0 cubre observación ONNX, no estimación. R1–R5 no heredan PASS y deberán pasar
  holdout/real, incertidumbre, abstención, integridad y puerta nativa cuando
  corresponda.

### R1 — diagnóstico pose/cámara2D: auditoría ejecutada, capacidad NO SUFICIENTE

- `tools/trazo_rgb_pose_camera_r1.py` ajustó **883/887** detecciones R0 a las
  12 plantillas T3 S00_base con similitud2D Umeyama sin reflexión, usando puntos
  comunes score≥0,50 y residuales guardados. Sanity check de la similitud con
  transformación sintética: residual≈1e-13, no es fallo de código.
- Criterio previo buena alineación: ncomunes≥8,RMS≤4 px,fracción≤6px≥0,80.
  **0/887 buenas.** RMS mediano giro63,25 px (mín42,55), Gemini64,65 px
  (mín46,85), Raphael30,77 px (mín21,49); inliers medianos0,0 en los3.
- **Auditoría R1 PASA5/5 como reporte; capacidad `POSE_CAMARA_2D_NO_SUFICIENTE_PARA_R2`.**
  La plantilla T3 en pose sintética/arcilla no se alinea globalmente con el
  vídeo real (caminar/ropa/estilo). No se relaja el umbral ni se pasa a R2/R3.
- Siguiente dentro de B: rediseñar normalización de pose (modelo articulado o
  pose3D con rig/regiones estables), sin estimar todavía proporciones. T3/app
  intactos.

### R1b — subconjuntos pose-estables: tampoco alcanza el estándar

- Se probaron con el **mismo umbral R1** (RMS≤4px,inliers≤6px≥.80) cinco
  subconjuntos: all23,head_torso9,torso_hips4,torso_legs13,shoulder_hips6.
- Mejor resultado: torso_hips4 Raphael **89/321=27,7 %** buenas; Gemini
  **39/252=15,5 %**; giro **1/309=0,3 %**. head_torso9:giro0 %,Gemini4,0 %,
  Raphael0,6 %. Ninguno alcanza≥70 % en los3 vídeos.
- Tasas a16px son75–100 % para algunos subconjuntos, pero son sólo inicialización
  gruesa y **no se usan para promover R2**. R1/R1b siguen NO SUFICIENTES;
  R2/R3 bloqueados. Evidencia `t3_rgb_v2/pose_camara_R1/POSE_SUBSETS_R1B.json`.
- Próxima hipótesis: pose articulada/3D usando el rig de T3; no se implementa
  otra variante en esta pasada ni se modifica el estándar.

### R0b — landmarks enriquecidos: CERRADO5/5

- `tools/trazo_rgb_landmark_descriptors_r0b.py` añade a los887 detecciones R0:
  bbox/centro/altura, coords normalizadas por altura,16 aristas esqueléticas
  con dx/dy/longitud/ángulo, parche gris7×7 Z-score+validez/contraste.
- Geometría completa887/887; aristas válidas si ambos extremos en cuadro:
  giro3956/4976(media12,72),Gemini3558/4080(13,95),Raphael5136/5136(16).
- Cobertura de parche≥99,73 % (99,73/99,80/100); contraste≥98,83 %. Rerun
  determinista de arrays. Evidencia `t3_rgb_v2/descriptores_R0b/`.
- **Son descriptores observacionales**, no verdad de forma ni huesos del rig.
- **Siguiente punto: R2a extracción de silueta densa RGB**, luego **R1c pose
  articulada con rig T3** usando landmarks+descriptores+silueta. Estimación
  R3 sigue bloqueada; T3/app intactos.

### R2a — piloto de silueta densa: descriptor parcial válido, cobertura insuficiente

- `tools/trazo_rgb_dense_silhouette_r2a.py` procesó las76 máscaras nativas ya
  existentes (giro60, Gemini4, Raphael12)→**144 siluetas**: contorno cerrado
 2048pts normalizado, bbox/área/perímetro y101 anchuras exteriores.
- En140 contornos limpios (giro+Raphael), relleno del polígono reconstruye la
  silueta exterior rellenada con IoU mínimo **0,99906245**. Contra máscara
  cruda con huecos es0,96081222; se reporta por separado. Gemini wireframe:
  máscara con huecos; ratio relleno/foreground1,13–1,43, no validado como
  silueta corporal. Primer intento N256/raw falló4/5 (IoU0,95861238), archivado;
  se corrigió referencia a silueta exterior rellenada y densidad N2048, mismo
  umbral → **PASA5/5** como piloto de descriptor.
- **Cobertura:**68 frames únicos por vídeo sumados de491=**13,85 %**, declarado
  `COBERTURA_PARCIAL_NO_SUFICIENTE_PARA_R1C_R3`. Segmentar un panel de prueba
  con TrazoMeasure tardó≈39 s; no se lanzaron cientos de inferencias.
- **Siguiente: R2b completar máscaras faltantes** (o subconjunto representativo
  predefinido con cobertura suficiente) y después R1c pose articulada con rig
  usando R0b+R2. R3 sigue bloqueado; T3/app intactos.

### R2b — lote adicional de siluetas densas: CERRADO5/5 como lote parcial

- `tools/trazo_rgb_silhouette_batch_r2b.py` cargó BiRefNet ONNX local una vez y
  segmentó22 frames nuevos predefinidos (Gemini12 wireframe,Raphael10 full-frame
  triptych) en≈276 s. Máscaras no vacías;42 descriptores densos nuevos (12+30).
- Raphael limpio: reconstrucción exterior IoU mínimo **0,99949071**≥0,995.
  Gemini wireframe con huecos: reconstrucción0,99885–1,0, relleno/foreground
  hasta1,2678, marcado como no validado como silueta corporal.
- Cobertura total **90 frames únicos por vídeo sumados de491=18,33 %** (antes
  68/13,85 %). Sigue `PARCIAL_NO_SUFICIENTE_PARA_R3`.
- Siguiente **R1c pose articulada con rig T3** sobre subconjunto emparejado
  R0b+silueta; no se estiman proporciones aún. T3/app intactos.
