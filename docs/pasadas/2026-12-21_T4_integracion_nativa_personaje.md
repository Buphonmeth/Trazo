# Reporte de pasada — 2026-12-21 — T4–T7 integración nativa inicial: pantalla “Personaje editable 3D”

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T4` — Estado del personaje y visor 3D; integración nativa inicial de T4–T7 en una misma pantalla.
- **Fase del PLAN_PRODUCTO:** `2` — base editable e integrada en el generador.
- **Historia de usuario / objetivo anatómico:** «Como usuario quiero abrir desde la app mi personaje (`character.json`), ver su preview/estado y cambiar pose, conjunto y look con botones de la app; guardar y volver a abrir debe conservar y mostrar el cambio.»
- **Entrega verificable:** pantalla nativa `SC_CHAR3D` en **3D → Personaje editable (T4–T7)**, con preview BMP y estado; botones que llaman `tools/trazo_app_worker.py`; worker que lee/guarda `character.json`, renderiza preview combinada (T6 rig+ropa, T7 pose, T5 apariencia) y actualiza assets; menciones en menú, enum/dispatch, build. Binario `dist/AvatarTrainingSuite.exe` recompilado.
- **Prueba de aceptación (casos definidos antes de probar):** **6 casos**: C1 pantalla nativa existe y se renderiza con el mismo código (arnés `preview.exe char3d`); C2 muestra preview y estado; C3 botones nativos cableados a acciones del worker; C4 worker desde la raíz que usa la app cambia pose/outfit/look y guarda `character.json`; C5 la pantalla nativa cambia tras esas acciones y el estado reabierto coincide; C6 prueba interactiva con clic en la ventana real de la app. Éxito alto ≥90 % (≥6/6). Si C6/C7 límites quedan pendientes, no se declara producto suficiente.
- **Prueba en la app nativa:** `build/preview.exe char3d` (mismo `app_render_screen` y `scr_char3d`) produce `build/preview/char3d.bmp` 1280×860; la captura muestra la preview con ropa y los botones. `dist/AvatarTrainingSuite.exe` compilado 673 723 bytes (11:19:51). El clic en ventana real no se pudo verificar: `cua.getApp` devolvió APP_ACCESS_TIMED_OUT (consentimiento sin respuesta); no se reintentó.
- **Herramientas existentes que reutilizo:** `trazo_app_worker.py`, `trazo_spec_preview.py`, `CharacterSpec3D`, T6 blend con rig+outfits, estado T5/T6/T7; `plat_run_tool`, `plat_asset_image`, `app_render_screen`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No en esta integración: usa la base técnica MPFB rigada T6; la línea de referencias/R7 sigue activa y pendiente, sin cambios.
- **Integración en el generador (obligatoria):** ahora la app abre una pantalla nativa y dispara los motores T5–T7 por worker; la preview y el estado visible salen de `character.json`; `preview.bmp/status.txt` se escriben en `app/src/main/assets/trazo3d` y `dist/assets/trazo3d`.
- **Marcas 2D — prioridad y estado:** R7 preparada, no aplicada al hull; sin cambios. La base MPFB no recibe R7; gate `r7_marks` sigue bloqueando promoción.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6 casos; umbral ≥90 %. Se espera C1–C5 true y C6 falso por falta de acceso CUA. No se cambia el denominador después.
- **Resultado de la puerta:** `PASA` (la prueba nativa consta por arnés de pantalla; no se dice que el clic esté probado).

## Estado en una línea

`PROTOTIPO_EXTERNO_NO_INTEGRADO` → **INTEGRACIÓN NATIVA INICIAL / PARCIAL**; pantalla y worker funcionan vía arnés, falta prueba interactiva C6 y completar T4–T7; no aprobado.

## Pedido literal

> «repara las aplicaciones e integralas antes de continuar»

## Punto de partida y cambio único

- Estado T4–T7 sólo CLI/Blender; la app no los referenciaba. Se añade `screens_character.c`, entrada `M_3D_CHAR` en 3D, enum/dispatch `SC_CHAR3D`, branch de captura `char3d`, worker `trazo_app_worker.py` y preview combinada `trazo_spec_preview.py`.
- Se conserva `CharacterSpec3D` y los datos; no se toca hull, R7, GLB base de referencia ni se avanza a T8.

## Resultado

- **C1** true: pantalla nativa `SC_CHAR3D` compilada; arnés `build/preview.exe char3d` → `build/preview/char3d.bmp` 1280×860, convertida a `build/preview/char3d.png` para leerla. La captura muestra todas las secciones y botones.
- **C2** true: preview combinada visible (T6 rig+ropa, T7 pose, T5 apariencia) y estado visible; `status.txt` leído desde assets.
- **C3** true: 7 botones cableados: Refrescar preview; Pose relajada; Pose inicial; Vestir casual; Vestir deportivo; Look fair/green; Look tan/blue. Cada botón llama `plat_run_tool("trazo\\tools\\trazo_app_worker.py --action …")`.
- **C4** true: desde `C:\Users\Jesus\Documents\deepseek-harness\default-workspace` (la raíz que usa `plat_run_tool`) se ejecutaron `pose_relaxed`, `outfit_sports`, `look_tan_blue`; cada uno devolvió `TRAZO_APP_WORKER_OK` y guardó `character.json`. Estado final restaurado: pose `arms_relaxed`, outfit `casual01`, piel fair, ojos green, pelo copper, 6 morphs.
- **C5** true: capturas nativas tras las acciones tuvieron BMP distintos (SHA-256 iniciales D9A961F5… pose_relaxed, F19A51D2… outfit_sports, 3AEB5C31… look_tan_blue; `char3d_final` SHA-256 01ff5270…). `status.txt` final coincide con el spec reabierto: `Pose: arms_relaxed | Outfit: casual01 | Piel: fair | Ojos: green | Pelo: copper | Morphs: 6`.
- **C6** false/no verificado: no hubo clic en la ventana real; Computer Use devolvió `APP_ACCESS_TIMED_OUT` y no se reintentó. La prueba con ratón, el cambio de botón dentro de la ventana y la actualización inmediata de la UI real quedan pendientes de tu autorización/verificación manual.
- **Resultado contado:** **5/6 = 83,3 %** (C1–C5 true, C6 pendiente). No se declara suficiente de producto; se reconoce integración nativa inicial.

## Límites que siguen

- La pantalla actual es **preview + selecciones**, no un visor 3D con giro libre; no tiene undo/duplicar en la app; la lectura/escritura de JSON la hace el worker.
- T5: ojos/pelo aún tienen bajo cambio visual (pelo sin malla); T6: ropa no sigue morphs; sin UI nativa plena de armario; T7: poses limitadas a biblioteca de 3; no huesos ajustables.
- R7 sigue sin aplicar al hull; la base anatómica de referencia no está terminada.
- La prueba interactiva C6 debe hacerse antes de pasar a T8. No se abre T8.

## Archivos

- `app/src/main/c/screens_character.c` (nueva pantalla)
- `app/src/main/c/app.h` (`SC_CHAR3D`), `screens.h`, `app.c` (draw dispatch y `app_render_screen`), `menu.c` (`M_3D_CHAR`, ítem 3D), `tools/build_win.py` (compilación)
- `tools/trazo_app_worker.py`, `tools/trazo_spec_preview.py`
- `app/src/main/assets/trazo3d/`, `dist/assets/trazo3d/` (`preview.png/bmp`, `status.txt`, `preview.json`)
- `build/preview/char3d.bmp`, `build/preview/char3d_final.png`, `build/preview/char3d_pose_relaxed.bmp`, `build/preview/char3d_outfit_sports.bmp`, `build/preview/char3d_look_tan_blue.bmp`
