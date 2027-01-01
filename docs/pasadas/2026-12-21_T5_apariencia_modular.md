# Reporte de pasada — 2026-12-21 — T5 Estudio de Apariencia modular (v0.1)

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T5` — Estudio de Apariencia modular; v0.1 slots de piel/ojos/pelo + aplicación a preview.
- **Fase del PLAN_PRODUCTO:** `2` — base editable e integrada en el generador.
- **Historia de usuario / objetivo anatómico:** «Como usuario, quiero cambiar tono de piel, color de ojos y elegir un peinado/color de pelo en el personaje, guardar y reabrir conservando esos cambios y verlos reflejados en una vista previa, sin alterar cuerpo ni ropa.»
- **Entrega verificable:** `tools/trazo_look.py` para actualizar slots en `CharacterSpec3D`; `tools/trazo_look_preview.py` (Blender) que importa GLB, aplica morphs y apariencia y renderiza; previews comparativos; JSON de casos/porcentaje.
- **Prueba de aceptación (casos definidos antes de probar):** **7 casos**:
  C1 `CharacterSpec3D` tiene slots skin/eyes/hair con color; C2 al menos 2 presets de piel generan previews con diferencia visible medible; C3 al menos 2 presets de ojos generan diferencia visible medible; C4 un peinado/pelo real se aplica y se ve en la malla/render; C5 guardar/reabrir conserva apariencia y además cuerpo/ropa sin cambios; C6 preview renderizado desde el estado completo; C7 selector de apariencia integrado en UI nativa de la app. Alto ≥90 % (≥7/7; 6/7=85,7 no alto). Si C4/C7 fallan, siguiente T6.
- **Herramientas existentes que reutilizo:** `CharacterSpec3D` T4 (`assets/characters/t4_mpfb_base/character.json`), GLB T3 con 5 mallas y 4 materiales, `trazo_character_preview.py`, texturas dérmicas/ojos/cejas/pestañas incrustadas.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No directamente: T5 usa la base MPFB técnica; la línea anatómica de referencias sigue activa y pendiente de R7. No se sustituye ni se da por aprobada.
- **Integración en el generador (obligatoria):** los slots de apariencia se guardan en el spec de T4 y los previews se producen desde ese spec; la UI nativa queda como C7 y servirá para T6/visión de producto.
- **Marcas 2D — prioridad y estado:** capa R7 sigue preparada, sin aplicar al hull; no se toca en esta pasada. T4 mantiene el bloqueo por `r7_marks`.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 7 casos; umbral ≥90 % (7/7). Se espera que C4 (no hay pelo en la base MPFB de T3) y C7 (UI nativa no implementada) fallen → máximo 5/7 = 71,4 %, lo que por regla llevaría a T6 sin pulir T5. Si la aplicación de color de ojos/skin no produce diferencia medible, se registrará igualmente.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`T5 v0.1 INSUFICIENTE` — piel guarda y cambia visible; ojos sin efecto medible, pelo sin malla, UI nativa ausente; 4/7 = 57,1 %; siguiente T6.

## Pedido literal

> «continua con el plan»

## Punto de partida y cambio único

- Spec T4: base GLB, 6 morphs, appearance defaults (`skin/eyes/hair = default`), wardrobe vacío, pose rest. Se añaden slots de apariencia y previews; no se modifica el GLB ni la malla.

## Resultado

## Resultado

- Implementado `tools/trazo_look.py` (slots presets/color) y `tools/trazo_look_preview.py` (Blender: importa GLB, aplica morphs y tintes de material, renderiza frontal). Spec actualizado `assets/characters/t4_mpfb_base/character.json` (appearance final: skin `fair`, eyes `green`, hair `copper`; se conservan 6 morphs y wardrobe vacío; roundtrip exacto). Reporte `docs/references/t5_look_results.json`; métricas de imagen `docs/references/t5_look_diff_probe.json`.
- Previews en `assets/characters/t4_mpfb_base/look_preview/`: baseline, skin_tan, eyes_blue, final_fair_green_copper.
- **C1** slots skin/eyes/hair con tint guardados: true. **C2** piel `tan` vs baseline: diferencia media RGB 17,046/255 en foreground; **17 382 px** con diff>10 → cambio visible, true. **C3** ojos `blue` vs baseline: **0 píxeles** de diferencia; el material `Mujer_Base_MPFB.high-poly` fue teñido pero el render no refleja cambio → false. **C4** peinado/pelo real: false, la base MPFB T3 no incluye malla de pelo (slot guardado pero no visible). **C5** guardar/reabrir conserva apariencia, 6 morphs y wardrobe: true. **C6** previews renderizados desde spec: true. **C7** selector de apariencia en UI nativa: false (no implementado).
- **4/7 = 57,1 % <90** → `AVANZA_T6`. No se pule T5; deja los slots en el estado y el preview funcional de piel; ojos/pelo/UI quedan deudas registradas. La base real sigue bloqueada por `r7_marks`; no se aprobó personaje y no se tocó el GLB/hull.


## Nota de corrección 2026-12-21

Previews T5 regeneradas con ojos en la cara. La diferencia de ojos azules pasó de 0 a 23 px >10 (medible pero pequeña) y sigue sin superar el criterio de cambio visible; T5 sigue 4/7. Piel: 17 348 px >10; resultado sin cambios de decisión.


> **CORRECCIÓN DE PRODUCTO 2026-12-21:** T5 v0.1 es externo; la app no tiene selector de apariencia. El 4/7 es core, no producto. No avanzar sin integrar en la app.
