# Reporte de pasada — 2026-12-21 — Limpieza de UI y partes obsoletas

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T4` — Estado del personaje/visor 3D; limpieza de la UI nativa de T4–T7.
- **Fase del PLAN_PRODUCTO:** `2` — base editable e integrada.
- **Historia de usuario / objetivo anatómico:** «Como usuario quiero una interfaz limpia: que 3D abra el personaje editable actual, sin menús duplicados ni reconstrucciones antiguas confusas, y que la pantalla use nombres claros en vez de siglas internas.»
- **Entrega verificable:** menú 3D limpio (solo Personaje 3D); accesos actuales apuntando a `SC_CHAR3D`; quitadas entradas obsoletas de export MakeHuman/reconstrucción antigua del menú; pantalla `SC_CHAR3D` con secciones POSE/ROPA/APARIENCIA, estado legible en dos líneas, sin jerga T4–T7; worker con status amigable; app recompilada y captura final.
- **Prueba de aceptación (casos definidos antes de probar):** **5 casos**: C1 el acceso principal 3D abre `SC_CHAR3D`; C2 el menú 3D no contiene reconstrucción antigua ni export MakeHuman obsoleto; C3 no quedan duplicados evidentes de la pantalla 3D/export en los menús; C4 la pantalla nativa renderiza con secciones y estado legible, sin jerga de desarrollo; C5 build/tests/selftest OK y worker sigue produciendo preview/estado válidos. Éxito alto ≥90 % (5/5).
- **Prueba en la app nativa:** `build/preview.exe char3d` captura 1280×860 de la pantalla; build `tools/build_win.py --app --preview`; 65 pruebas y selftest 54. La prueba con ratón en ventana real sigue pendiente por CUA (no se reintenta en esta pasada).
- **Herramientas existentes que reutilizo:** `screens_character.c`, `menu.c`, `app.c`, `screens_3d.c` (solo referencias), `trazo_app_worker.py`, `trazo_spec_preview.py`, `build_win.py`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No: limpieza de UI/estado de la base MPFB técnica. La línea de referencias/R7 sigue activa y sin cambios.
- **Integración en el generador (obligatoria):** la pantalla nativa existente se simplifica y los accesos 3D se unifican; no se añade otro prototipo externo.
- **Marcas 2D — prioridad y estado:** sin cambios; R7 preparada/no aplicada al hull; gate r7_marks sigue pendiente.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 5 casos; umbral ≥90 % (5/5). No se cambia el denominador después.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`LIMPIEZA_UI_OK / 5 de 5 (100 %)` — menú 3D único, pantalla Personaje 3D limpia, worker con estado legible; app y pruebas en verde.

## Pedido literal

> «limpia la aplicacion de las partes obsoletas y limpia el UI»

## Cambio único

- Retirar del menú las opciones 3D antiguas/de export obsoleto y unificar 3D con la pantalla actual; simplificar textos/secciones de `SC_CHAR3D` y humanizar el status. No se elimina código de medición/2D ni se cambia el modelo.

## Resultado

## Resultado

- **C1** true: el acceso rápido 3D (`M_VIEW_3D`) y la única opción del menú 3D llevan a `SC_CHAR3D`; `Ver` ya no tiene la entrada 3D. 
- **C2** true: el menú 3D contiene solo `Personaje 3D`; se retiraron del menú `Busto 3D del personaje`, `Exportar malla OBJ`, `Exportar job MakeHuman (MPFB)` y la reconstrucción antigua. El código de `screens_3d.c` sigue compilado como legacy, pero no tiene ruta de menú visible. 
- **C3** true: eliminadas las entradas duplicadas de reconstrucción antigua/export y el duplicado “Método y lecciones” de Ayuda; los atajos de Editor/Guardar quedan documentados como accesos, no duplicados. 
- **C4** true: captura nativa `build/preview/char3d_clean_final.png` (1280×860) muestra “Personaje 3D”, estado actual en dos líneas legibles (Pose: relajada | Ropa: casual / Piel: clara | Ojos: verdes | Pelo: cobrizo), secciones POSE / ROPA / APARIENCIA y botones de usuario; sin `T4-T7`, `CharacterSpec3D` ni IDs internos en la pantalla. La barra de estado inferior dice “Cambia la pose, la ropa o la apariencia de tu personaje”. 
- **C5** true: `build_win.py --app --preview` OK; `dist/AvatarTrainingSuite.exe` 657 KiB; 65 pruebas y selftest de 54 fotogramas OK; `trazo_app_worker.py --action refresh` genera status amigable y preview; `build/preview.exe char3d` OK. La prueba con ratón en la ventana real sigue pendiente (CUA no concedió acceso en la pasada anterior); no se reintentó.
- **Resultado 5/5 = 100 %** para la limpieza de UI. No se declara producto suficiente ni se abre T8: integración nativa inicial T4–T7, C6 interactiva pendiente; R7/base de referencia pendientes. No se tocaron mallas, GLB, hull ni referencias.
