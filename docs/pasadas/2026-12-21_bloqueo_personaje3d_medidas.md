# Reporte de pasada — 2026-12-21 — Bloqueo de la base MPFB por medidas no validadas

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T4` — Estado del personaje/visor 3D; corrección de la base usada por la pantalla “Personaje 3D”.
- **Fase del PLAN_PRODUCTO:** `2` — base editable e integrada.
- **Historia de usuario / objetivo anatómico:** «Como usuario quiero que la pantalla de personaje 3D use una base que haya pasado las medidas acordadas (R1–R6 y marcas R7); una base MPFB técnica no validada no debe presentarse como personaje del producto.»
- **Entrega verificable:** pantalla “Personaje 3D” bloqueada en UI hasta validar medidas; manifiesto de puertas con gate `measurement_fit` requerido y falso; auditoría `t4_measurement_validation_audit.json` con lo que falta; protocolo/plantilla/checker actualizados con la puerta de medidas; estado corregido.
- **Prueba de aceptación (casos definidos antes de probar):** **5 casos**: C1 identificada la base usada y sus mediciones disponibles/faltantes; C2 añadida puerta `measurement_fit` requerida en el manifiesto y el candidato real queda bloqueado; C3 la UI nativa no abre la demo técnica como producto (menú/atajo bloqueados con aviso); C4 protocolo/plantilla/checker exigen perfil de medidas para `PRODUCTO`; C5 app recompilada y pruebas/selftest OK. Éxito alto ≥90 % (5/5).
- **Prueba en la app nativa:** `build_win.py --app --preview`; captura `build/preview/menu_3d_blocked.bmp` o el botón del menú 3D debe mostrar el aviso de bloqueo; `build/preview.exe`/tests. La prueba con ratón en ventana real sigue pendiente por CUA; no se simula como superada.
- **Medidas de la base (obligatoria si `PRODUCTO`):** `assets/blender/mpfb_R5v4_R6_candidate_curve10.blend`; R6 medido favorable y fit de anchuras en métricas previas, pero **NINGUNA validación completa R1–R6 sobre esta geometría final tras rig/export; R7=0 marcas aplicadas; alineación con referencias pendiente; no aprobada**. Gate `measurement_fit` requerido false; informe `docs/references/t4_measurement_validation_audit.json`.
- **Herramientas existentes que reutilizo:** `mpfb_R5v4_R6_candidate_curve10.blend` (base usada en T3–T7), sus métricas R6/perfil/fit existentes, `trazo_character.py` gates, `ESTADO_ACTUAL.md` (candidato no aprobado), `trazo_app_worker.py`, `screens_character.c`, `menu.c`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** La base usada en la app NO es la derivada de referencias; es MPFB técnica. La línea de referencias/hull/R7 sigue activa, pendiente y no se sustituye por esta base; el bloqueo es consecuencia de usar una base que no validó esas medidas.
- **Integración en el generador (obligatoria):** la pantalla seguirá en código como demo de desarrollo, pero no expuesta al usuario como producto hasta que exista una base validada en medidas. El siguiente trabajo vuelve a la base anatómica medida y a integrar esa, no a T8.
- **Marcas 2D — prioridad y estado:** capa R7 preparada (368 233 px) y no aplicada al hull actual; el candidato MPFB no la tiene; gate `r7_marks` sigue false.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 5 casos; umbral ≥90 % (5/5). No se cambia el denominador después.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`BLOQUEADO_POR_MEDIDAS / 5 de 5 de la corrección` — base MPFB de la pantalla no validó R1–R6/R7; pantalla y acceso 3D bloqueados; demo solo interna.

## Pedido literal

> «el personaje editable 3d otra vez parece qeu lo hiciste sin seguir el protocolo que te obliga asegurir las medidas tomadas»

## Punto de partida y cambio único

- T3–T7 usaron `assets/blender/mpfb_R5v4_R6_candidate_curve10.blend` como base técnica. El registro dice `CANDIDATO NO APROBADO`: R6 medido favorable, pero falta validación de perfil/volumen/cintura y alineación con la referencia, y no tiene R7.
- Se añade la puerta de medidas y se bloquea la pantalla; no se sigue presentando el técnico como personaje del producto.

## Resultado

## Resultado

- **C1** true: base identificada `mpfb_R5v4_R6_candidate_curve10.blend`; auditoría `docs/references/t4_measurement_validation_audit.json` con evidencia disponible (R6 parcial favorable, fit de anchuras y perfil) y **4 faltantes**: validación completa R1–R6 post-rig/export, R7 aplicado, alineación con referencias/video, aprobación. Estado previo ya decía “candidato no aprobado”.
- **C2** true: `gates.json` ahora incluye `measurement_fit` requerido y **false**; candidato real `eligible_for_promotion=false`, bloqueado por `r7_marks` y `measurement_fit` (portable_base core true). `t4_state_results.json` actualizado; HASH de evidencia actualizado.
- **C3** true: menú “Personaje 3D (bloqueado: faltan medidas)” y acceso rápido 3D muestran el motivo con toast en vez de abrir la pantalla; la pantalla queda solo para el arnés de desarrollo con encabezado “Personaje 3D — demo técnica bloqueada” y aviso de que la base no validó R1–R6/R7. Capturas `build/preview/menu_3d_blocked.png` y `char3d_blocked_demo.png`.
- **C4** true: AGENTS, protocolo sección 16, plantilla y `check_scope.py` exigen `Medidas de la base` para PRODUCTO; el gate `measurement_fit` es requisito. Sin esta puerta, una base técnica no validada no puede ser producto.
- **C5** true: app recompilada (658 KiB); 65 pruebas y selftest de 54 fotogramas OK; `check_scope.py` de esta pasada PASA. Prueba con ratón en ventana real sigue pendiente por CUA, no se simula.
- **Estado final:** `BLOQUEADO_POR_MEDIDAS`; la integración nativa T4–T7 queda como demo técnica bloqueada, no producto. No se abre T8 ni se presenta el candidato como personaje aprobado. R7 sigue pendiente y la base anatómica de referencias es el camino para reactivar la pantalla.
