# Reporte de pasada — 2026-12-21 — Construcción de TrazoFit, TrazoMarks v0.2, TrazoReview y protocolo de medición precisa

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T1` — Mesa de Base 3D / evaluación de encaje; `T2` — Estudio de Marcas 2D/R7 (v0.2). Construcción de las piezas recomendadas por la auditoría local de imagen.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «Quiero que las herramientas locales dejen de mirar solo la silueta y midan el encaje semántico de la base (landmarks, zonas, regiones, profundidad relativa), que R7 se audite por componente/banda/UV y que exista un registro de revisión local. Después usaré esas medidas para corregir la base con más precisión.»
- **Entrega verificable:**
  - `tools/trazo_fit.py` — evaluador local TrazoFit: invoca trazo nativo (TrazoMeasure + TrazoCompare), agrega RTMW Wholebody 23 keypoints, alineación similarity RANSAC, error por landmark/grupo, bandas de silueta, regiones/profundidad opcionales; salida JSON + MD + overlays. Caso ejecutado sobre el hull frame0 frontal.
  - `tools/trazo_marks_v2.py` — TrazoMarks v0.2: auditoría por componentes conectados y bandas horizontales, opción de atlas UV, sin fingir aplicación; actualiza resultado sobre render TEST_ONLY y marca la base real pendiente.
  - `tools/trazo_review.py` — TrazoReview: genera un HTML autocontenido local con evidencia de referencias, herramientas, TrazoFit, R7 y estado de puertas.
  - `docs/PROTOCOLO_COPIA_REFERENCIAS.md` sección 17, `AGENTS.md`, plantilla y `check_scope.py` actualizados con el método de medición precisa (capas, incertidumbre, ocultos, umbrales, repetición).
  - Informe/bitácora, `docs/references/LOCAL_IMAGE_TOOLS_AUDIT.json` actualizado a herramientas construidas.
- **Prueba de aceptación (casos definidos antes de probar):** **7 casos**:
  C1 TrazoFit ejecuta en local sobre un canvas real de la base (hull frame0 frontal) y produce JSON/MD/overlays;
  C2 TrazoFit reporta silueta y capa semántica (landmarks por índice/grupo, inliers, error) con calidad/incertidumbre y no declara 3D ni validación R1–R6;
  C3 selftest TrazoFit mismo canvas: IoU=1, error de borde 0, error de landmarks ~0 (prueba de la matemática de alineación);
  C4 TrazoMarks v0.2 ejecuta sobre el render TEST_ONLY, produce desglose por componente/banda, mantiene base real pendiente (0 marcas aplicadas);
  C5 TrazoReview genera HTML local autocontenido, verifica secciones y evidencia;
  C6 protocolo/AGENTS/plantilla/checker exigen método de medición precisa, y esta pasada lo declara;
  C7 no se desbloquea `measurement_fit`, no se aprueba base ni se abre T8; no se modifican mallas.
  Éxito alto ≥90 % (7/7). No se cambia el denominador después.
- **Método de medición de precisión:** capas separadas: (1) silueta nativa, (2) landmarks RTMW con score y error por grupo, (3) regiones/GAP opcional, (4) profundidad relativa opcional; umbrales provisionales explícitos; incertidumbre y ocultos marcados; trazabilidad de hashes. R7 por componente/banda/UV, sin filtrado. Detalles en sección 17 del protocolo.
- **Prueba en la app nativa:** no es pasada de producto; las herramientas nuevas son locales de base y se ejecutan por CLI. La pantalla Personaje 3D sigue bloqueada; no se cambia la app ni se presenta esto como producto.
- **Herramientas existentes que reutilizo:** TrazoMeasure/TrazoCompare nativos, RTMW Wholebody XL cacheado, Depth Anything V2 Small/SAM2 opcionales, `auto_measure_references.py` y `elfa_poses_auto.json` como formato de landmarks/regiones, `trazo_marks2d.py` v0.1, registro maestro de medidas, `HULL frame0 clean` render `docs/media/3d/video_hull_frame0_clean_front.png` y su referencia `build/ref000_front.png`, máscaras `build/ref000_front_mask.png`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** Sí: evaluación del hull frame0 y auditoría R7 de ref04; no modifica la malla ni sustituye referencias.
- **Integración en el generador (obligatoria):** las herramientas generan evidencia de encaje y estado R7 para decidir y ejecutar la corrección de base; no integran producto ni desbloquean medidas.
- **Marcas 2D — prioridad y estado:** R7: 368 233 px en capa; **0 aplicadas a la malla**; TrazoMarks v0.2 mejora el diagnóstico, no convierte inventario en aplicación.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 7 casos; umbral ≥90 % (7/7).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_BASE_ANATOMICA` — construyendo evaluador semántico y auditor R7 v0.2; pendiente de verificación.

## Pedido literal

> «construye lo que recomiendas y actualiza el protocolo y la forma de medir para tener aun mas precision»

## Cambio único

- Construcción de las herramientas locales recomendadas (TrazoFit, TrazoMarks v0.2, TrazoReview) y actualización del método de medición/protocolo. No se corrige todavía la malla; no se aprueba la base.

## Resultado

## Resultado

- **C1** true: `tools/trazo_fit.py` ejecutado sobre hull frame0 frontal (`build/ref000_front.png` vs `docs/media/3d/video_hull_frame0_clean_front.png`), con silueta nativa BiRefNet y RTMW local. Evidencia fijada en `docs/references/trazo_fit_hull_front/front_fit_report.json`, resumen `.md` y `front_silhouette_overlay.png` / `front_landmarks_overlay.png`.
- **C2** true: el informe contiene capa silueta (IoU/IoU best/bandas/peores bandas), capa semántica (23 puntos con score, 10 pares válidos, 8 inliers, error por índice y grupo, huesos derivados) y transformación similarity; `regions`/`relative_depth` quedan `NO_SUMINISTRADO` sin inventar datos. Calidad de landmarks **MEDIA** (no ALTA), error p95 **9.29 px**. No declara 3D/validación.
- **C3** true: selftest mismo lienzo (`build/ref000_front.png` con su máscara en ambos lados): IoU **1.0000**, borde mediano/p95 **0/0**, error landmarks mediana/p95/max **0/0/0 px**; calidad MEDIA por solo 10 keypoints con score ≥0.55 (no se bajó el umbral). Evidencia `docs/references/trazo_fit_selftest_front/`.
- **C4** true: `tools/trazo_marks_v2.py` sobre render TEST_ONLY alineado: cobertura **98.936 %** (364314/368233), **1** componente conectado (capa global), **21** bandas, **504** cúmulos faltantes; banda inferior (y520–521) cobertura **17.717 %** (163/920 px); mayores cúmulos 588/375/236 px. Semántica por grupo y atlas UV son opcionales y quedan **PENDIENTES**; base real 0 aplicadas; success 7/10=70 %, no se declara R7. JSON `docs/references/t2_mark_audit_v2.json`, overlay `docs/references/t2_mark_audit_v2_overlay.png`.
- **C5** true: `tools/trazo_review.py` → `docs/review/index.html` autocontenido (4 118 275 bytes, 7 imágenes embebidas, 5 secciones estado/referencias/trazofit/r7/herramientas). Incluye selftest, hull real, métricas, overlays y avisos. 
- **C6** true: protocolo sección 17 (capas, no mezclar máscaras, umbrales provisionales, calidad de landmarks, regiones/profundidad opcionales, R7 100 % final por marca/UV, 2D≠3D, repetibilidad); AGENTS, plantilla y `check_scope.py` exigen `Método de medición de precisión` en BASE_ANATOMICA; `check_scope` de esta pasada PASA. Scripts compilan (`py_compile` exit 0).
- **C7** true: `measurement_fit` sigue **false**; base no aprobada; UI Personaje 3D bloqueada; T8 bloqueado. No se modificaron mallas, GLB ni UI. TrazoFit3D (P3) no se construye aún porque no hay cámaras/poses/correspondencias calibradas; construir un solver hoy sería fingir 3D.
- **Hallazgo de precisión:** el hull frontal dio **IoU 0.9596** con BiRefNet nativa para ambos lados, frente a **0.9825** del informe anterior con umbral de fondo para el render. La diferencia es de máscara, no de malla. Umbrales: IoU ≥0.97, borde p95 ≤5 px, error landmarks p95 ≤2.5 % altura con calidad ALTA. El caso real marca **FALLA_SILUETA** y calidad MEDIA: no es producto suficiente.
- **Resultado 7/7 = 100 %** de la pasada de construcción/verificación de herramientas. El siguiente trabajo es corregir la base real usando TrazoFit/medidas auditadas y aplicar/verificar R7; no más inventario ni T8.
