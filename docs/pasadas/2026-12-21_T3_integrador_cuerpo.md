# Reporte de pasada — 2026-12-21 — T3 Integrador de Cuerpo Editable (v0.1)

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3` — Integrador de Cuerpo Editable; primera versión del pipeline base → rig/morphs/texturas → GLB → reimportación.
- **Fase del PLAN_PRODUCTO:** `2` — base editable e integrada en el generador.
- **Historia de usuario / objetivo anatómico:** «Como integrador del generador, quiero tomar la base MPFB con morphs y texturas, añadirle rig si es posible, exportar un GLB que conserve malla, morph targets, rig y materiales, y reimportarlo para comprobar que sirve como activo editable.»
- **Entrega verificable:** `tools/trazo_body_integrator.py` (Blender): carga R5v4, intenta rig estándar, exporta GLB a `assets/models/base_t3/`, reimporta y genera `docs/references/t3_body_integrator.json` con conteos/hashes.
- **Prueba de aceptación:** definir y medir: malla/texturas de entrada; rig presente; ≥6 shape keys/morphs activables; GLB exportado; GLB reimportado conserva malla, materiales/texturas, rig y ≥6 morphs; registra integración en biblioteca/app (pendiente si no existe UI).
- **Herramientas existentes que reutilizo:** `mpfb_R5v4_R6_candidate_curve10.blend` (malla 19 158 verts, 82 shape keys, texturas), `tools/blender_mpfb_pose.py` (patrón `HumanService.add_builtin_rig`), Blender glTF exporter/importer, scripts de build.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No en esta pasada: T3 usa la base MPFB existente como candidata técnica; la línea anatómica de referencias sigue activa pero no bloquea esta prueba.
- **Integración en el generador (obligatoria):** el GLB exportado y el JSON de manifiesto son el activo candidato para la biblioteca de bases; falta conectar el visor/CharacterSpec3D (T4) y UI de biblioteca si no se completa aquí.
- **Marcas 2D — prioridad y estado:** capa R7 preparada (368 233 px) sin aplicar a esta base MPFB; no se filtran ni se dan por aplicadas. Esta pasada no modifica marcas.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** **7 casos**:
  C1 base R5v4 carga con malla y texturas; C2 rig se añade correctamente; C3 ≥6 morphs/shape keys existen y son activables; C4 GLB exporta; C5 GLB reimporta malla; C6 reimporta materiales/texturas y rig; C7 ≥6 morphs persisten en el GLB reimportado. Umbral alto ≥90 % (≥7/7; 6/7=85,7 no alto). Si no alto o pulido sin avance, siguiente T4.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`T3 SUFICIENTE / 7 de 7 (100 %)` — base MPFB con rig, 82 morphs y accesorios exportada a GLB y reimportada; siguiente T4 para el objetivo de producto.

## Pedido literal

> «continua con el proyecto siguiendo el protocolo»

## Punto de partida y cambio único

- Base `assets/blender/mpfb_R5v4_R6_candidate_curve10.blend`: malla Mujer_Base_MPFB 19 158 verts; 82 shape keys; texturas `young_lightskinned_female_diffuse.png`, ojos, cejas, pestañas, sss; sin armature.
- Crear pipeline T3; no se toca la base de referencia original ni el hull. Se intenta rig estándar MPFB sobre la base y exportar GLB con morph targets y materiales.

## Resultado

- Implementado `tools/trazo_body_integrator.py` (Blender); GLB `assets/models/base_t3/trazo_base_t3_v01.glb` (~21,9 MB) y escena con rig `assets/models/base_t3/trazo_base_t3_v01_rigged.blend`; reporte `docs/references/t3_body_integrator.json`.
- Base: `mpfb_R5v4_R6_candidate_curve10.blend` (SHA-256 48455da3…25eaf), malla 19 158 vértices, 82 shape keys, texturas empaquetadas. Rig estándar MPFB **añadido**: `Mujer_Base_MPFB.rig`. Se activaron y revirtieron 6 morphs para comprobar que son mutables.
- GLB exportado (21 869 624 bytes) y reimportado en escena limpia: **5 mallas** (cuerpo, ojos, cejas, pestañas y helper `Icosphere`), **1 armature**, **4 materiales**, **4 imágenes**, **82 shape keys/morph targets**. La primera exportación solo incluía el cuerpo; al tener 7/7 (100 %) se pulió la misma herramienta: se añadieron los accesorios hijos del cuerpo/rig y se volvió a exportar/reimportar con los 7 casos definidos sin cambios. 
- Casos: C1 base/texturas true; C2 rig true; C3 6 morphs mutables true; C4 GLB exportado true; C5 reimport malla true; C6 reimport materials+rig true; C7 reimport ≥6 morphs true → **7/7 = 100 %**, umbral ≥90 % → **T3 SUFICIENTE**. 
- Límite honesto: T3 es el pipeline Blender/base portable; **no incluye aún biblioteca/visón dentro de la app ni `CharacterSpec3D`**, lo que corresponde a T4. No se aplicó R7 a esta base MPFB ni se tocó la base de referencia/hull.
- Siguiente herramienta de la cola: **T4 · Estado del personaje y visor 3D**. `ESTADO_ACTUAL.md` y `ORDEN_HERRAMIENTAS.md` actualizados.


## Corrección 2026-12-21 — ojos en el cuello

Tras T3 se detectó que ojos/cejas/pestañas quedaban a Z 1.429–1.462 (cuello) porque el rig movió el cuerpo a Zmax 1,704. Corregido con `tools/fix_t3_accessories.py`: reconstruidos sobre rig a Z 1.557–1.590; GLB T3 reexportado 21 899 552 bytes, hash c6d1… no el antiguo. Ver reporte fix_ojos_cuello. T4/T5/T6 regenerados desde el activo corregido.


> **CORRECCIÓN DE PRODUCTO 2026-12-21:** El pipeline Blender quedó verificado (7/7 core), pero la base GLB no está cargada como biblioteca nativa en la app. Se marca CORE_VERIFICADO / integración app pendiente; no equivale a producto suficiente.
