# Reporte de pasada — 2026-12-21 — Revisión de datos y modelo de prueba (hull visual frame 0)

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T1` — Mesa de Base 3D / salida candidata de prueba; consume T2–T3 como evidencia no aprobada.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «Revisa qué puedes generar con los datos que ya podemos extraer de la mejor imagen o set de imágenes que tengas, para hacer un modelo prueba.»
- **Entrega verificable:** informe de capacidades por fuente; selección razonada del mejor set para 3D; GLB de prueba exportado desde el mejor hull candidato; manifiesto JSON con procedencia/métricas/límites; verificación de reimportación y topología; confirmación de que no se aprueba ni sustituye la base.
- **Prueba de aceptación (casos definidos antes de probar):** **7 casos**:
  C1 inventario y comparación de lo que permiten: 16 paneles 2D anotados, tres vistas originales/máscaras, retícula, video de rig, base MPFB y hull actual;
  C2 elección razonada del mejor set para 3D: frame0 del video original + sus vistas/máscaras y hull visual (no la retícula generada ni la base MPFB bloqueada);
  C3 inspección real del hull elegido: vértices, polígonos, triángulos, bbox y conectividad/límites;
  C4 exportación de un GLB de prueba desde ese hull y reimportación verificable;
  C5 manifiesto con procedencia, métricas, limitaciones y uso permitido; 
  C6 informe explícito de lo que SÍ y NO se puede generar con los datos actuales (2D≠3D, sin textura/R7/anatomía fina);
  C7 protocolo/estado actualizados, `measurement_fit` sigue false, R7 0, UI bloqueada, T8 no; check_scope/tests.
  Éxito alto ≥90 % (7/7).
- **Prueba en la app nativa:** no aplica como producto; es salida BASE. No se toca UI ni se desbloquea Personaje 3D.
- **Método de medición de precisión:** conteos Blender reales del hull (bmesh/loop triangles), bbox, conectividad y bordes; métricas de silueta ya registradas por T1 (no se re-miden como si fueran nuevas). Se conserva el candidato original; el GLB de prueba es copia exportada.
- **Medidas de la base:** sigue bloqueada por `measurement_fit=false`; R1–R6 no validados; R7 0 aplicadas. El modelo prueba es `NO_APROBADO`.
- **Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** El hull frame0 y su set de tres vistas son referencias de la línea activa; no se convierte en personaje final ni sustituye R7.
- **Integración en el generador (obligatoria):** el GLB/manifiesto queda como artefacto de prueba para inspección y corrección posterior, no como activo canónico ni producto.
- **Marcas 2D — prioridad y estado:** R7 368 233 px inventariados, 0 aplicados; el hull de prueba no lleva marcas.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 7 casos; ≥90 % (7/7).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`MODELO_PRUEBA_HULL_EXPORTADO / 7 de 7` — hull frame0 v2 exportado a GLB y reimportado; cerrado/conexo; no anatómico ni aprobado; informe de capacidades creado.

## Pedido literal

> «revisa que puedes generar con los datos que ya podemos extraer de la mejor imagen o set de imagenes que tengas para haver un modelo prueba»

## Cambio único

- Auditoría de capacidades y exportación de GLB de prueba desde el mejor hull candidato con manifiesto de límites. No se modifica el candidato original, la base canónica ni la UI.

## Resultado

## Resultado

- **C1** true: inventario comparado en `docs/INFORME_MODELO_PRUEBA.md`: 16 paneles 2D anotados (114 944 vértices/177 642 triángulos/CSV V-E-T), tres vistas originales con máscaras y hull v2, retícula ilustrativa, video de rig parcial, Raphael estilizado y MPFB bloqueada. Cada fuente con lo que permite y lo que no.
- **C2** true: mejor set para 3D = frame0 del video original con sus tres vistas/máscaras y hull visual remesh_v2 (siluetas .9825/.9848/.9802). Se descartó la retícula como verdad 3D (ILUSTRATIVA, no calibrada), el rig video (media pierna), Raphael (mutante/estilizado), MPFB (bloqueada/no medida) y una sola imagen (solo 2D). Razones en manifiesto (`best_set_for_3d`) e informe.
- **C3** true: inspección Blender del hull: **54 152 vértices, 54 150 polígonos, 108 300 triángulos**, 1 componente, **0 aristas de borde, 0 no-manifold**, cerrado, volumen 0,076992, bbox 0,48692×0,30833×1,00000 (altura normalizada). 
- **C4** true: exportado `assets/models/test_hull_frame0/trazo_test_hull_frame0.glb` (1 950 544 bytes; SHA-256 `869d81a4…`); reimportación Blender 5.3 `FINISHED`: 54 152 vértices, 108 300 triángulos, 1 material gris, 0 armaduras. Blend original intacto.
- **C5** true: `TEST_MODEL_MANIFEST.json` con estado `MODELO_PRUEBA_HULL_VISUAL_NO_APROBADO`, hashes, procedencia, métricas de topología y silueta, verificación de reimportación, mejor set y límites; preview `test_model_preview.png`.
- **C6** true: informe `docs/INFORME_MODELO_PRUEBA.md`: sí se puede generar GLB de hull visual y 2D topológico/denso/anotado; **no** se puede generar una base anatómica completa validada, modelo con textura/R7/rig ni 3D fiable desde una sola imagen. Se documenta que el modelo prueba es envoltorio sin anatomía fina.
- **C7** true: estado/cola actualizados; no se tocaron blend/malla originales ni R7; `measurement_fit=false`, `r7_marks=false`, R7 0 aplicadas, T8 bloqueado, UI Personaje 3D bloqueada. `check_scope` PASA; 65 tests OK y selftest 54 OK (sin cambios C). El modelo prueba no es producto.
- **Resultado 7/7 = 100 %**. Hay un **modelo prueba 3D verificable** (hull visual GLB) y un informe honesto de los límites de los datos actuales; no he convertido un hull en una base anatómica aprobada.
