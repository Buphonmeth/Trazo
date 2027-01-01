# Modelo de prueba con los datos actuales — revisión y resultado

**Fecha:** 2026-12-21. **Tipo:** `BASE_ANATOMICA` / T1.
**Estado:** `MODELO_PRUEBA_HULL_VISUAL_NO_APROBADO`; no es producto ni base validada.

## Qué set es el mejor para un modelo 3D

El mejor set disponible para **geometría 3D de prueba** es el **frame 0 del video original de giro** con sus vistas frontal/perfil/espalda y máscaras, del que ya se construyó:

- `assets/blender/video_hull_frame0_remesh_v2_candidate.blend`
- hull v2: 54 152 vértices, 54 150 polígonos (108 300 triángulos), 1 componente, 0 aristas de borde, 0 no-manifold, cerrado;
- silueta verificada: frontal IoU **0,9825**, perfil **0,9848**, espalda **0,9802**; borde mediano 1 px y p95 ≤3 px;
- bbox normalizado: 0,48692 × 0,30833 × 1,00000; volumen del sólido 0,076992.

### Por qué no se usó otro set como base 3D

- **Retícula Gemini de tres vistas:** es detallada, pero es una imagen generada/ilustrativa, sin escala, profundidad ni consistencia calibrada entre paneles; sus líneas están dibujadas sobre ropa/pelo. Sirve para 2D, no como verdad 3D.
- **Video de rig Gemini:** solo muestra desde cabeza hasta media pierna, sin pies ni huesos, y es una malla ilustrativa similar; no es un modelo completo ni calibrado.
- **Video Raphael:** figura estilizada que muta; los tercios convergen a orientaciones repetidas y no es un giro limpio de una sola malla; sin escala/profundidad/rig.
- **Base MPFB T3 (rig, 82 morphs):** es un activo 3D editable, pero **no deriva de las medidas aprobadas** y está bloqueada por `measurement_fit=false`/R7; usarla como verdad sería repetir el error de una base técnica no medida.
- **Una sola imagen:** solo permite medir silueta/topología 2D; no contiene información de profundidad ni de partes ocultas.

## Modelo de prueba generado

Se exportó una **copia** del mejor hull a GLB, conservando el blend original intacto:

- `assets/models/test_hull_frame0/trazo_test_hull_frame0.glb`
  - 1 950 544 bytes; SHA-256 `869d81a48178ae97ed0eebe420aac65634064111d3d8767b2d6409ad70c849ae`;
- `assets/models/test_hull_frame0/TEST_MODEL_MANIFEST.json` — procedencia, métricas, hashes, reimportación, límites y uso permitido;
- `assets/models/test_hull_frame0/test_model_preview.png` — front/perfil/espalda/tres cuartos.

Verificación de reimportación Blender 5.3: `FINISHED`; 54 152 vértices, 108 300 triángulos, 1 material gris neutro, 0 armaduras. El GLB no lleva textura, rig ni R7.

## Qué se puede generar hoy con los datos

| Resultado | ¿Posible? | Evidencia / límite |
|---|---|---|
| **GLB de modelo prueba — hull visual** | **Sí, generado** | este paquete; geometría de silueta cerrada y conexa, sin anatomía fina |
| **Mallas 2D topológicas anotadas** | **Sí** | `docs/references/wireframe_mesh/`: 16 paneles, 114 944 vértices, 177 642 triángulos, CSV por vértice V/E/T |
| **Anchos/contornos densos por panel** | **Sí** | `docs/references/wireframe_dense/`: 84 672 puntos de grid, 43 336 de contorno |
| **Medidas/landmarks por panel** | **Sí** | `docs/references/wireframe/WIREFRAME_MEASUREMENTS.json`; válidos/inválidos explícitos |
| **Base anatómica completa validada** | **No** | faltan R1–R6 sobre la geometría final, R7 aplicado, alineación con referencias y tu aprobación |
| **Modelo con anatomía fina, textura y R7** | **No** | hull es envoltorio; textura UV no aprobada; R7=0 aplicada |
| **Modelo rigado derivado de estas fotos** | **No** | no hay correspondencias/cámaras calibradas ni transferencia topológica veraz |
| **Modelo 3D desde una sola imagen** | **No** | una imagen solo aporta 2D; no se puede honestamente afirmar volumen/partes ocultas |

## Uso permitido y límites del modelo prueba

- Sirve para **prueba técnica, inspección visual y medición de silueta** contra las vistas; no para venderlo como personaje ni como base aprobada.
- Es un **hull visual**: no tiene anatomía fina, genitales, detalle interno, textura aprobada, rig ni marcas R7; su volumen no está validado como anatomía.
- `measurement_fit=false`, `r7_marks=false`, R7 0/368 233 y T8 bloqueado siguen vigentes. El modelo prueba no cambia esos gates.

## Siguiente paso útil

Usar los datos 2D anotados (contornos, anchos, landmarks) y TrazoFit para corregir/validar el hull o una base medida, aplicar R7 y recién entonces pasar a un modelo de producción. El GLB prueba es el punto de partida verificable, no el final.
