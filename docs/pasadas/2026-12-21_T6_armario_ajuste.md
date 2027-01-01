# Reporte de pasada — 2026-12-21 — T6 Armario 3D y ajuste (v0.1)

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T6` — Armario 3D y ajuste; v0.1 primera prenda superior/inferior (traje) + calzado reales sobre la base rigada T3.
- **Fase del PLAN_PRODUCTO:** `3` — apariencia y armario 3D.
- **Historia de usuario / objetivo anatómico:** «Como usuario, quiero vestir la base con ropa 3D real que siga al cuerpo y a la pose, guardar el conjunto en el personaje, cambiar su color y que sobreviva a guardar/reabrir y exportar.»
- **Entrega verificable:** `tools/trazo_wardrobe_integrator.py` (Blender): añade `female_casualsuit01` y `shoes01` a la base rigada T3, verifica skinning, seguimiento de morph/pose, cambia color, exporta GLB y reimporta; actualiza `wardrobe` del `CharacterSpec3D`; render antes/después; JSON de casos y porcentaje.
- **Prueba de aceptación (casos definidos antes de probar):** **9 casos**:
  C1 prendas superior/inferior + calzado se añaden desde MPFB; C2 quedan con piel/rig (armature modifier o grupos de huesos) y no son objetos sueltos; C3 siguen a un morph del cuerpo (los vértices de la prenda cambian al activar un morph); C4 siguen a una pose (giran/deforman con hueso); C5 cambio de color de la prenda es visible y queda en `wardrobe`; C6 segundo conjunto/switch entre outfits (al menos dos conjuntos guardados); C7 guardar/reabrir conserva wardrobe + 6 morphs + apariencia; C8 GLB con ropa reimporta conservando mallas/materiales/rig; C9 selector de armario en UI nativa de la app. Éxito alto ≥90 % (≥9/9; 8/9=88,9 % no alto). Si falla alguno, se registra y se avanza a T7 conforme a la regla.
- **Herramientas existentes que reutilizo:** `trazo_base_t3_v01_rigged.blend` (T3, rig+82 morphs), MPFB `HumanService.add_mhclo_asset` (patrón `blender_mpfb_fashion.py`), assets locales MPFB `clothes/female_casualsuit01`, `clothes/female_sportsuit01`, `clothes/shoes01`, `CharacterSpec3D` T4 y preview T5.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No directamente; T6 usa base MPFB técnica con rig. La línea de referencias/hull/R7 sigue activa y bloqueada por `r7_marks` en las puertas; no se sustituye.
- **Integración en el generador (obligatoria):** el conjunto de ropa se registra en `spec.wardrobe`; el GLB vestido y el JSON de resultados serán activos candidatos para la biblioteca. La UI nativa queda como C9 y el core se prueba vía Blender/CLI.
- **Marcas 2D — prioridad y estado:** R7 sigue preparada y sin aplicar a la base real; no se toca en T6. La base MPFB no tiene esas marcas; el gate T4 sigue bloqueando promoción.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 9 casos; umbral alto ≥90 %. Se espera que C9 (UI nativa) falle; C3/C4 pueden fallar si MPFB no transfiere morphs/rig a las prendas. Resultado esperado máximo 8/9=88,9 % → AVANZA_T7 si no hay 9/9.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`T6 v0.1 INSUFICIENTE` — ropa real + rig + pose + color + GLB y spec funcionan; no sigue morphs y falta UI nativa; 7/9 = 77,8 %; siguiente T7.

## Pedido literal

> «continua con el plan»

## Punto de partida y cambio único

- Base rigada T3 (`assets/models/base_t3/trazo_base_t3_v01_rigged.blend`), 6 morphs guardados en spec T5, apariencia final fair/green/copper. Se añaden prendas reales y se guarda el conjunto; no se modifica la base anatómica de referencia.

## Resultado

## Resultado

- Integrador `tools/trazo_wardrobe_integrator.py` + estado `tools/trazo_wardrobe.py`. Escena `assets/models/base_t3/trazo_base_t6_wardrobe_v01.blend`; GLB `assets/models/base_t3/trazo_base_t6_wardrobe_v01.glb` (33 113 116 bytes). Reporte `docs/references/t6_wardrobe_results.json`; previews `assets/characters/t4_mpfb_base/wardrobe_preview/{casual01_default,casual01_tinted,sports01_default}.png`.
- Añadidos dos conjuntos MPFB reales: `female_casualsuit01` + `shoes01` (2 197 + 1 722 vértices) y `female_sportsuit01` + `shoes02` (1 797 + 1 594); cada uno es un traje de una pieza que cubre torso y piernas, más calzado; no son prenda superior e inferior separadas.
- Skinning: todas las prendas tienen **ARMATURE modifier + 33–34 vertex groups** y parent al rig. Sin shape keys.
- **Morph follow:** al activar `$md-$as-$fe-$ch` a 0.3 los vértices del traje se mueven **0,0 m** → no sigue morphs. **Pose follow:** rotar `upperarm02.L` 0.3 rad mueve los vértices **0,0314 m** → sigue pose/rig.
- Color: tinte (0,62,0,74,0,86) sobre `Mujer_Base_MPFB.female_casualsuit01`; **24 677 píxeles** cambian >8 niveles (media 2,715/255 en foreground) entre previews → visible; `wardrobe` guarda tint y los dos conjuntos; `active_outfit=casual01`.
- GLB con outfit1 reimportado: **7 mallas**, 1 armature, 6 materiales, 8 imágenes, 82 shape keys; incluye ropa y calzado. Spec roundtrip conserva wardrobe(2), 6 morphs y apariencia fair/green/copper.
- Casos: C1 true, C2 true, **C3 false (0.0 m morph)**, C4 true, C5 true, C6 true (los dos conjuntos se alternan por visibilidad y render), C7 true, C8 true, **C9 false UI nativa**. **7/9 = 77,8 % <90** → `AVANZA_T7`.
- No se aprueba personaje; R7 sigue pendiente y la base real sigue bloqueada por `r7_marks`; no se cambió hull/GLB T3 fuente. Siguiente herramienta: T7 Editor de Pose.


## Nota de corrección 2026-12-21

T6 regenerado desde T3 rigado con ojos en la cara: GLB 33 143 044 bytes; reimport 7 mallas/1 rig/6 mats/8 imágenes/82 shape keys; resultados siguen 7/9 = 77.8 % → AVANZA_T7. Ver fix_ojos_cuello.


> **CORRECCIÓN DE PRODUCTO 2026-12-21:** T6 v0.1 es externo; la app no tiene armario. El 7/9 es core, no producto. No avanzar sin integrar en la app.
