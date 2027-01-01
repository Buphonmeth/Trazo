# Reporte de pasada — 2026-12-21 — T7 Editor de Pose (v0.1)

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T7` — Editor de Pose; v0.1 biblioteca/presets + aplicación al rig + guardado en spec + preview.
- **Fase del PLAN_PRODUCTO:** `4` — pose, export y comprobación externa.
- **Historia de usuario / objetivo anatómico:** «Como usuario, quiero elegir una pose de biblioteca o básica, guardarla en mi personaje, reabrirla y ver que cuerpo y ropa se mueven con la pose; también quiero volver a rest.»
- **Entrega verificable:** `tools/trazo_pose.py` (biblioteca/presets en CharacterSpec3D), `tools/trazo_pose_preview.py` (Blender: aplica pose al rig de T6, mide desplazamientos, resetea y renderiza), escena candidata pose, previews y JSON de casos.
- **Prueba de aceptación (casos definidos antes de probar):** **7 casos**:
  C1 biblioteca con ≥2 poses + pose activa guardada en spec; C2 preset aplicado al rig cambia vértices del cuerpo; C3 ropa sigue la pose (delta de vértices de prenda >0,005 m); C4 reset a rest restaura posiciones (residuo <0,00001 m); C5 guardar/reabrir conserva pose activa + 6 morphs + apariencia + wardrobe; C6 preview de pose renderizado desde el estado; C7 editor/selector de pose en UI nativa de la app. Umbral alto ≥90 % (≥7/7; 6/7=85,7 no alto). Si falta UI nativa → siguiente T8.
- **Herramientas existentes que reutilizo:** T6 blend `assets/models/base_t3/trazo_base_t6_wardrobe_v01.blend` con rig y outfits MPFB; morphs/wardrobe/apariencia del spec T5/T6; `trazo_look_preview.py`/`trazo_character_preview.py` para cámara y render; shape keys 82 y armature T3.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No: usa la base MPFB técnica rigada T6. La línea de referencias/hull/R7 sigue activa y bloqueada; no se toca.
- **Integración en el generador (obligatoria):** la pose activa/biblioteca queda como campo del `CharacterSpec3D`; la escena pose y el preview son activos candidatos para T8. La UI nativa es C7 y no se implementa en esta v0.1.
- **Marcas 2D — prioridad y estado:** R7 preparada, no aplicada; gate `r7_marks` sigue bloqueando promoción. Sin cambios de marcas en esta pasada.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 7 casos; umbral ≥90 %. Se espera C7 falso por falta de UI nativa; C2/C3/C4 pueden fallar si el rig no responde como se espera. No se cambia el denominador después.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`T7 v0.1 INSUFICIENTE` — biblioteca de pose + rig + ropa + reset + preview funcionan; falta UI nativa; 6/7 = 85,7 %; siguiente T8.

## Pedido literal

> «continua con el proyecto»

## Punto de partida y cambio único

- Base T6 con rig y dos outfits (casual01 activo). Spec T4/T5/T6: 6 morphs, appearance fair/green/copper, wardrobe 2, pose rest. Se crea biblioteca de poses y aplicación; no se cambia la malla base.

## Resultado

## Resultado

- Implementado `tools/trazo_pose.py` (biblioteca `rest`, `arms_relaxed`, `arms_raise`; guarda pose activa en spec) y `tools/trazo_pose_preview.py` (Blender: abre T6, aplica morphs y pose, mide cuerpo/ropa, resetea, renderiza y guarda escena candidata). Reporte `docs/references/t7_pose_results.json`; previews `assets/characters/t4_mpfb_base/pose_preview/{rest,arms_relaxed,arms_raise}_front.png`; escena `assets/models/base_t3/trazo_base_t7_pose_v01.blend`.
- **`arms_relaxed`** en la base vestida: huesos `upperarm02.L/R`; cuerpo delta **0,16198 m**, ropa delta **0,03732 m**. `arms_raise`: 4 huesos, cuerpo 0,06004 m, ropa 0,02353 m. Reset: residuo **0,0** en cuerpo y ropa. Pose activa final `arms_relaxed` guardada en spec.
- Casos: C1 biblioteca ≥2 + activa true; C2 preset mueve cuerpo true; C3 ropa sigue pose true; C4 reset restaura true; C5 roundtrip conserva pose + 6 morphs + apariencia fair/green/copper + wardrobe(2) true; C6 preview renderizado desde el estado true; **C7 UI nativa de pose false**. → **6/7 = 85,7 % <90** → `AVANZA_T8`.
- Límite: no hay UI nativa para editar huesos/pose; la ropa sigue pose por rig (T6), no los morphs. No se tocó hull/base de referencia; R7 sigue pendiente y bloqueando promoción. Siguiente: T8 Exportación final y prueba E2E.


> **CORRECCIÓN DE PRODUCTO 2026-12-21:** T7 v0.1 es externo; la app no tiene editor de pose. El 6/7 es core, no producto. No avanzar a T8 sin integración nativa.
