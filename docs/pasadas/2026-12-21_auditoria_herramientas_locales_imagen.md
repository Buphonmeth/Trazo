# Reporte de pasada — 2026-12-21 — Auditoría de herramientas locales de revisión de imágenes

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T1` — Mesa de Base 3D / revisión y medición local de referencias y renders; auditoría transversal de herramientas de imagen.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «Quiero saber qué herramientas locales tengo para revisar imágenes y qué les falta para medir referencias, comparar la base actual y poder corregirla, sin depender de red ni de afirmaciones no verificadas.»
- **Entrega verificable:** inventario técnico de binarios, scripts, modelos y dependencias; pruebas de ejecución reales; `docs/INFORME_HERRAMIENTAS_LOCALES_IMAGEN.md` con matriz capacidad→objetivo→hueco; registro JSON `docs/references/LOCAL_IMAGE_TOOLS_AUDIT.json`; recomendación explícita de qué construir y qué no; estado actualizado sin desbloquear `measurement_fit`.
- **Prueba de aceptación (casos definidos antes de probar):** **7 casos**:
  C1 inventario de ejecutables nativos y scripts de revisión/medición (no solo docs);
  C2 TrazoMeasure y TrazoCompare se ejecutan localmente y se registra hash/tamaño/salida real;
  C3 dependencias Python disponibles y pesos locales verificados (BiRefNet nativo, RTMW, Depth V2, SAM2) con ruta/tamaño;
  C4 matriz de capacidades y límites contrastada con código/documentación (medición, landmarks, regiones, profundidad, 3D, R7, overlay, UI);
  C5 huecos priorizados frente al objetivo de corregir la base actual (R1–R6/R7/3D);
  C6 recomendación concreta: qué construir extra, qué se puede reutilizar y qué NO hace falta;
  C7 sin declarar validada la base ni abrir T8; `measurement_fit` sigue false.
  Éxito alto ≥90 % (7/7). 
- **Prueba en la app nativa:** no es pasada de producto; se verifica que TrazoMeasure/Compare son binarios nativos ejecutados desde la misma cadena que usa la app y que las entradas de menú existen. La pantalla Personaje 3D sigue bloqueada por medidas.
- **Herramientas existentes que reutilizo:** `dist/measure/TrazoMeasure.exe` (BiRefNet ONNX), `dist/compare/TrazoCompare.exe`, `app/src/main/c/measure_native.c`, `compare_views.c`, scripts `auto_measure_pose_set.py`, `auto_measure_references.py`, `measure_references.py`, `trazo_marks2d.py`, `trazo_base3d.py`, `audit_reference_measurements.py`, y pesos en `dist/measure`, caché HuggingFace/rtmlib, `sam2_b.pt`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** La auditoría evalúa las herramientas para revisar esas referencias y comparar la base; no cambia mallas ni marcas.
- **Integración en el generador (obligatoria):** hallazgos y archivos de auditoría alimentan el plan de corrección de base; no se presentan como producto ni como validación.
- **Marcas 2D — prioridad y estado:** R7 sigue 368 233 px inventariados y **0 aplicadas**; TrazoMarks v0.1 solo audita presencia en un render alineado, no aplica ni verifica aplicación por marca.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 7 casos; umbral ≥90 % (7/7).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`AUDITORIA_HERRAMIENTAS_LOCALES / 7 de 7` — TrazoMeasure/TrazoCompare nativos ejecutados; pose/depth/SAM locales verificados; faltan TrazoFit y TrazoMarks v0.2; no T8.

## Pedido literal

> «necesito que audites las herramientas locales que tenemos para revisar imagenes y veas que es lo que les falta para poder lograr nuestros objetivos en local y si hay que construir algo extra»

## Cambio único

- Auditoría de herramientas locales de imagen y emisión de informe/registro. No se modifica el modelo ni la UI.

## Resultado

## Resultado

- **C1** true: inventario real de `dist/measure/TrazoMeasure.exe`, `dist/compare/TrazoCompare.exe`, fuentes `measure_native.c`/`compare_views.c`, scripts `auto_measure_pose_set.py`, `auto_measure_references.py`, `measure_references.py`, `measure_reticula_reference.py`, `measure_rig_reference_video.py`, `trazo_marks2d.py`, `trazo_base3d.py`, `audit_reference_measurements.py` y pesos locales.
- **C2** true: TrazoMeasure sobre el panel 341×1024 → `MEASURE_OK` fg 154004, 16,351 s, máscara/JSON `build/auditoria_herramientas/measure_smoke.*`; TrazoCompare con máscaras opcionales → IoU 1.0000, borde 0/0, 472 ms, report + overlay `build/auditoria_herramientas/compare_smoke.json*`. Ayudas CLI reales demuestran usage desactualizado vs código (JSON de salida y máscaras opcionales).
- **C3** true: librerías instaladas y pesos locales comprobados: BiRefNet ONNX 224 005 088 B, SAM2 B 161 894 082 B, Depth V2 Small 99 173 660 B, RTMW XL 228 708 578 B, YOLOX 101 400 344 B. Depth cargó con `HF_HUB_OFFLINE=1`; RTMW Wholebody XL cargó local en 2,389 s. `rembg` Python no tiene peso en `~/.u2net`; precalculados azul/rosa existen en `build/`.
- **C4** true: matriz en `docs/INFORME_HERRAMIENTAS_LOCALES_IMAGEN.md` y `docs/references/LOCAL_IMAGE_TOOLS_AUDIT.json`; código verificado: TrazoCompare solo silueta normalizada (alto 512, centro X, arriba; scale .90–1.02, dx pasos 4; sin dy/rotate/camera); TrazoMarks v0.1 solo presencia global en crop fijo; T1 5/6 (83.3 %), T2 4/5 (80 %) en relieve alineado.
- **C5** true: huecos priorizados P0–P3: reproducibilidad offline/rembg/dataset precomputes; **P1 TrazoFit** (evaluador semántico de encaje con silueta+landmarks+regiones+depth) y **TrazoMarks v0.2** por marca/grupo + UV; P2 TrazoReview unificado; P3 TrazoFit3D.
- **C6** true: recomendación `build_extra=true`, `build_new_model=false`: reutilizar nativo y pesos locales, construir TrazoFit y TrazoMarks v0.2; opcional TrazoReview; solver 3D solo después. No hace falta otra nube/modelo genérico.
- **C7** true: `measurement_fit` sigue false, pantalla Personaje 3D bloqueada, T8 no se abre; no se tocaron mallas, R7 ni UI. Esta pasada es auditoría de base, no producto.
- **Resultado 7/7 = 100 %** de la auditoría de herramientas. La base sigue pendiente de corrección real y validación R1–R6/R7.
