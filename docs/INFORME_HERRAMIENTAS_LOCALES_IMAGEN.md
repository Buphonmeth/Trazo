# Auditoría de herramientas locales de revisión de imágenes — 2026-12-21

**Alcance:** capacidades locales reales para medir referencias, revisar imágenes y
comparar la base actual con el objetivo de corregirla. **No** es una validación
de la base ni desbloquea `measurement_fit` (sigue **false**).
**Registro máquina:** [`LOCAL_IMAGE_TOOLS_AUDIT.json`](references/LOCAL_IMAGE_TOOLS_AUDIT.json).
**Bitácora:** [`2026-12-21_auditoria_herramientas_locales_imagen.md`](pasadas/2026-12-21_auditoria_herramientas_locales_imagen.md).

## Respuesta corta

**Sí hay que construir algo extra, pero no otro modelo de IA.** Ya están en local:
- segmentación nativa de persona: **BiRefNet-general-lite**;
- comparación nativa de siluetas: **TrazoCompare**;
- landmarks de pose: **RTMW Wholebody XL** (cargó offline);
- profundidad relativa: **Depth Anything V2 Small** (cargó offline);
- regiones ropa/pelo: **SAM2 B** (peso local);
- métricas curadas y auditoras de referencias/R7.

Lo que falta es convertirlas en **un evaluador de encaje semántico de la base**
(qué mide mal y dónde) y en **un verificador R7 por marca/grupo**. Después, un
solver de ajuste 3D. Sin esas piezas, las herramientas actuales solo dicen “la
silueta coincide mejor o peor”; no dicen cómo corregir la malla ni si R7 está
realmente aplicada.

## 1. Binarios nativos: existen, corren y son rápidos

### TrazoMeasure

- `dist/measure/TrazoMeasure.exe` (96 695 bytes; SHA-256 `2312522a…`).
- Modelo `dist/measure/birefnet-general-lite.onnx` (224 005 088 bytes; SHA-256 `56000243…`);runtime `onnxruntime.dll` 1.32.0.
- Fuente real: `app/src/main/c/measure_native.c`.
- Uso: `TrazoMeasure model.onnx image out_mask.bmp [out.json]`.
- Salida: máscara BMP y, con el 4.º argumento, JSON con `foreground_px`, `bbox`,
  **una fila [y,x0,x1] por altura**, centroide, ancho máximo y **21 bandas**
  normalizadas por altura.
- Prueba local de esta auditoría (sin red): panel frontal de la retícula
  341×1024 → **154 004 px**, máscara correcta, **16,35 s** en CPU.
  Evidencia: `build/auditoria_herramientas/measure_smoke.bmp/.json`.
- **Límites:** solo una máscara de persona/silueta; no landmarks, no regiones
  anatómicas, no separa personas solapadas, no volumen/profundidad/3D, no
  incertidumbre. En wireframe/transparencia la máscara tiene huecos de líneas:
  sirve para contorno exterior, no como superficie corporal rellena. Su texto
  de usage no menciona el JSON de salida aunque el código lo admite.

### TrazoCompare

- `dist/compare/TrazoCompare.exe` (97 993 bytes; SHA-256 `5a93f085…`).
- Fuente: `app/src/main/c/compare_views.c`.
- Uso real: `TrazoCompare ref_image model_render report.json [ref_mask model_mask]`.
- Mide: IoU de siluetas normalizadas a alto 512; error de borde mediano/p95 px;
  bandas de ancho `bands_ref/model` (21); `best_alignment` con escala uniforme
  0.90–1.02 en pasos 0.01 y `dx` −40..+40 en pasos 4; overlay BMP
  verde/rojo/cian. Las máscaras opcionales son argumentos 4 y 5 aunque la ayuda
  impresa solo muestre tres.
- Prueba local de esta auditoría: misma máscara como referencia y modelo →
  **IoU 1,0000**, borde mediano/p95 0, **472 ms**. Evidencia:
  `build/auditoria_herramientas/compare_smoke.json` y su `.overlay.bmp`.
- **Límites:** solo silueta 2D; no landmarks, regiones, espesor, volumen ni
  anatomía interna. Normaliza bbox por alto, centra X y alinea arriba: **no
  corrige pose, giro, perspectiva ni desalineación de paneles**. `best_alignment`
  no busca `dy`, rotación ni cámara. Sin máscara del modelo usa umbral de fondo
  por 8 esquinas y falla con fondos complejos. No cuantifica error por región
  anatómica ni por R1–R6/R7, no propone correcciones de vértices.
- Pruebas previas del proyecto: T1 **5/6 = 83,3 %**, T2 **4/5 = 80 %** solo
  sobre relieve alineado; no es suficiente para validar la base.

Ambos están conectados a la app en **2D → Medir referencia** y **2D → Comparar
vistas**; la pantalla de producto “Personaje 3D” sigue bloqueada por medidas.

## 2. Python local: capacidades presentes, pero investigación y no integradas

Paquetes comprobados: `opencv-python 5.1.0.95`, `numpy 2.5.5`, `pillow 13.0.0`,
`onnxruntime 1.32.0`, `torch 2.16.0+cpu`, `transformers 5.27.1`, `rtmlib 0.0.16`,
`rembg 2.0.94`, `ultralytics 8.4.251`. No están `skimage`, `mediapipe`,
`segment_anything`, `depth_anything_v2` ni `openvino`.

| Herramienta | Qué aporta local | Estado / hueco |
|---|---|---|
| `auto_measure_pose_set.py` | Ocho poses: curvas persona, **23 puntos corporales RTMW con score**, 12 huesos y **profundidad relativa Depth V2**; overlay | Funciona con scripts de investigación, no nativo ni UI. `rembg` de Python **no tiene su BiRefNet en `~/.u2net`**; el BiRefNet nativo sí está. Profundidad relativa no métrica/no resuelve oclusión. Solo se procesaron las 8 poses, no las tres vistas base ni la retícula |
| `auto_measure_references.py` | Azul/rosa: regiones **SAM2** de ropa/pelo, piel, pose RTMW y depth relativa; curvas y filas clave | Consume precalculados de `build/` (existen hoy), pero **no hay en `tools/` un generador versionado de esos SAM/pose/depth de azul y rosa**. Describe referencias; no compara contra la malla |
| `measure_references.py` | Biblioteca curada, valida y deriva medidas/overlays de referencias | Específica de referencias; no evalúa mesh ni corrige |
| `measure_reticula_reference.py`, `measure_rig_reference_video.py` | Medición geométrica complementaria de retícula y video wireframe; límites explícitos | Solo contornos/bandas; no landmarks ni 3D |
| `trazo_marks2d.py` (TrazoMarks v0.1) | Audita **presencia global** de R7 en render alineado; capa 368 233 px; overlay | Insuficiente: no audita por marca/grupo, no aplica a UV/malla, exige render exactamente alineado/crop fijo; base real con 0 aplicadas (C5 falso) |
| `trazo_base3d.py` (T1) | Calibración de paneles frontales extra contra el hull frame0 | 5/6 = 83,3 %, sin vista rotada extra fiable ≥0,97; no reconstruye volumen ni corrige anatomía |
| `audit_reference_measurements.py` | Integridad de todas las medidas: 8 grupos, 24 archivos, 13 checks true, hashes | Solo integridad/hashes/conteos; no interpreta imágenes |

### Pesos locales verificados

| Peso | Ruta | Tamaño |
|---|---|---:|
| BiRefNet-general-lite ONNX | `dist/measure/birefnet-general-lite.onnx` | 224 005 088 B |
| SAM2 B | `sam2_b.pt` | 161 894 082 B |
| Depth Anything V2 Small | `~/.cache/huggingface/.../models--depth-anything--Depth-Anything-V2-Small-hf/.../model.safetensors` | 99 173 660 B |
| RTMW Wholebody XL | `~/.cache/rtmlib/hub/checkpoints/rtmw-dw-x-l_...onnx` | 228 708 578 B |
| YOLOX detector | `~/.cache/rtmlib/hub/checkpoints/yolox_m_8xb8-...onnx` | 101 400 344 B |

Total aproximado **815 MB**. Pruebas reales: Depth V2 Small cargó con
`HF_HUB_OFFLINE=1` (`24 785 089` parámetros); RTMW Wholebody XL cargó desde la
caché local en **2,389 s**. SAM2 B y el ONNX nativo están presentes. Conclusión:
**no hay que descargar otro modelo genérico**, pero sí empaquetar y hacer
reproducible la cadena.

## 3. Matriz de objetivos → cobertura real

| Objetivo necesario | Cobertura | Herramienta | Qué falta |
|---|---|---|---|
| Segmentar persona/silueta | **Cubierto nativo** | TrazoMeasure | Nada crítico para silueta; límites de instancia/volumen |
| Contornos, bandas y overlay | **Cubierto nativo** | TrazoMeasure + TrazoCompare | Corrección de pose/giro y comparación semántica |
| Separar ropa/pelo/piel | Parcial, Python | SAM2 + scripts | Integrar/reproducir offline; regiones por anatomía no por prompt |
| Landmarks corporales | Parcial, Python | RTMW Wholebody | No integrado a la app ni a medición comparativa; revisión humana de puntos |
| Profundidad | Parcial relativa | Depth Anything V2 Small | No métrica, no resuelve oclusión ni da volumen 3D |
| Comparar mesh vs referencias | **Insuficiente 2D** | TrazoCompare | No landmarks/regiones/R1–R6/R7/dz; solo silueta normalizada |
| Aplicar y verificar R7 | **No cubierto** | TrazoMarks v0.1 | Verificación por marca/grupo, transferencia UV/malla y medición real |
| Decidir qué corregir en la base | **No cubierto** | — | Evaluador de encaje + solver de deformación/ajuste 3D |
| Revisión visual unificada | Fragmentada | Menús de la app + scripts/JSON | Visor/registro de evidencia único, estados y revisión humana |

## 4. Huecos priorizados y qué construir

### P0 — reproducibilidad antes de UI
- Empaquetar manifiesto de pesos locales con hashes y usar siempre máscara
  nativa de TrazoMeasure donde el script Python use `rembg` sin peso.
- Documentar en el usage de TrazoMeasure el JSON de salida, y en TrazoCompare
  las máscaras opcionales argv4/argv5.
- Añadir generador/reproductor versionado para máscaras SAM2/pose/depth de azul
  y rosa (hoy existen solo precalculados). No construir otro modelo.

### P1 — lo que realmente falta para corregir la base
1. **TrazoFit — evaluador local de encaje semántico de la base.**
   Debe consumir render de la malla + referencia + medidas auditadas, usar
   silueta nativa, landmarks RTMW, regiones SAM2 y profundidad relativa; alinear
   por vista con pose/giro/landmark (no solo bbox), y producir:
   - error por vista y por zona anatómica (busto, cintura, cadera, glúteo, piernas);
   - error por landmark/bandas y su incertidumbre;
   - estado respecto a R1–R6 y evidencia de zonas no observadas;
   - overlay diagnóstico y decisión explícita (suficiente/insuficiente).
   No debe presentar profundidad relativa como metros ni silueta 2D como 3D.
2. **TrazoMarks v0.2 — verificador R7 por marca/grupo + preparación UV/malla.**
   Hoy solo cuenta píxeles presentes en un crop. Debe comprobar cada marca/grupo
   del inventario, su correspondencia UV/render en la base alineada y la
   cobertura aplicada vs pendiente. R7 actual: 0 aplicadas.

### P2 — experiencia de revisión local
3. **TrazoReview — visor/registro unificado local.** Agregar imágenes, máscaras,
   landmarks, regiones, profundidad, overlays y métricas por referencia con
   revisión humana y evidencia/hashes. Recomendado, pero no sustituye a
   TrazoFit ni desbloquea nada por sí solo.

### P3 — solo después de P1/P2
4. **TrazoFit3D — ajuste/solver de la malla.** Requiere correspondencia de
   landmarks y cámaras/poses alineadas; mide mejora en varias vistas y respeta
   R1–R6 y R7. Sin las piezas P1 sería otro número 2D engañoso.

## 5. Recomendación final

- **No entrenar ni descargar otro modelo**: ya hay segmentación, pose, regiones,
  profundidad relativa y detectores en local.
- **Sí construir TrazoFit y TrazoMarks v0.2**; después TrazoReview y, solo al
  final, el solver 3D. La prioridad no es “ver más imágenes”, sino poder medir
  el encaje real de la base y verificar R7 por marca.
- El gate `measurement_fit` sigue **false**, la pantalla “Personaje 3D” sigue
  bloqueada y **T8 no se abre**. Esta auditoría no modifica malla ni UI.

## Actualización 2026-12-21 — herramientas recomendadas construidas y probadas

- **TrazoFit** (`tools/trazo_fit.py`): ejecutado en hull frame0 frontal. Resultado diagnóstico: IoU **0.9596**, borde p95 **31.242 px** (falla silueta), landmarks RTMW calidad **MEDIA** (8/10 inliers), error p95 **9.29 px** (1.29 % de altura). Selftest con misma imagen: IoU 1, borde 0, error landmarks 0. Evidencia en `docs/references/trazo_fit_hull_front/` y `trazo_fit_selftest_front/`.
- **TrazoMarks v0.2** (`tools/trazo_marks_v2.py`): TEST_ONLY render: 98.936 % global, 1 componente conectado, 21 bandas, 504 cúmulos faltantes; banda inferior 17.717 %; grupos semánticos/UV/base real siguen pendientes y **0 marcas aplicadas**. Resultado `docs/references/t2_mark_audit_v2.json`.
- **TrazoReview** (`tools/trazo_review.py`): `docs/review/index.html`, autocontenido, con estado/referencias/TrazoFit/R7/herramientas.
- **Protocolo §17** y AGENTS/plantilla/checker: capas separadas, no mezclar máscaras, umbrales provisionales, calidad de landmarks, regiones/profundidad opcionales, R7 100 % final por marca/UV, 2D≠3D y repetibilidad.
- **TrazoFit3D (P3) no se construye todavía:** requiere cámaras/poses calibradas y correspondencias verificadas; sin eso sería fingir 3D.
- El hull real **no pasa** los umbrales diagnósticos; la base sigue bloqueada y `measurement_fit` sigue false. Hallazgo clave: la misma malla da IoU .9825 con máscara de umbral de fondo y .9596 con BiRefNet nativa en ambos lados; el protocolo ahora exige registrar la fuente/hash de máscara y no mezclarla.
