# Reporte — 2026-12-30 — T3-RGB: pantalla de foto en modo manual T3 limpio

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T4` — pantalla nativa de medición manual T3.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario:** «mira la cagada que me entregaste. esto es lo que me presenta cuando cargo una imagen en la aplicacion». Al cargar una imagen, la pantalla seguía mostrando el panel antiguo: «Procesar todo», «Detectar personas y puntos (auto)», entrenamiento, búsqueda, etc.; el botón de medir manual y la retícula estaban enterrados al final del panel con scroll.
- **Entrega verificable:** `screens_photo.c` usa por defecto `photo_panel_manual`: título «Medición T3 · manual», instrucciones, botón principal «Medir esta foto y aplicar a T3 (manual, sin IA)», botón «Ver retícula 2D y medida en la foto» y acciones de esqueleto. El panel antiguo (auto/entrenamiento/búsqueda) ya no se llama ni queda en el binario. Compilado e instalado.
- **Prueba de aceptación:** (1) la pantalla de foto entra siempre por el panel manual; (2) el binario contiene los textos del panel nuevo y no contiene «Procesar todo (1 botón)»; (3) selftest OK visitando SC_PHOTO; (4) prueba visual tras reiniciar la app.
- **Resultado de la puerta:** PASA.
- **Prueba en la app nativa:** botón principal y de retícula en el panel manual; compilado RC0, selftest OK (que visita SC_PHOTO en los fotogramas 4–10 sin error), instalado `170e3f5f…`. La app estaba abierta al instalar. No hice clic ni captura real; pendiente de que el usuario cierre y reabra la app.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.

## Resultados

- `screens_photo.c` SHA `fea904bb…`: `g_photo_modo_manual = 1` por defecto; `scr_photo` llama a `photo_panel_manual` y no a `photo_panel`. El panel nuevo muestra, en este orden: título, instrucciones, nombre de la foto, **Medir esta foto y aplicar a T3 (manual, sin IA)**, **Ver/Ocultar retícula 2D y medida en la foto**, estado de la retícula cargada (conteos), leyenda de colores, Reiniciar esqueleto, Guardar medidas CSV, Abrir overlay del cotejo (PNG), aviso de límites. La cabecera cambia a «Medición T3 · manual».
- **Binario:** la búsqueda de cadenas en `AvatarTrainingSuite_nuevo.exe` encuentra «Medición manual T3» y «Medir esta foto y aplicar a T3 (manual, sin IA)» y **no** encuentra «Procesar todo (1 botón)»: el panel antiguo no está en el binario. Compilación RC0 y selftest OK (54 fotogramas, incluido SC_PHOTO). Instalado `dist/AvatarTrainingSuite.exe` **`170e3f5fd58304fec200e97ae9e2237cecf4e843a46198dff239333610c7c8ff`**; anterior `0bd59afe…` en `.viejo7-20261230`. La app estaba abierta al instalar: hay que cerrarla y abrirla de nuevo.
- **Sin IA y sin cambios de modelo:** no se usó IA ni se tocó el estado `b912c57a…` ni el candidato `671c1615…`.

## Límites

No hice clic ni captura de la app nueva; la comprobación es de compilación, selftest y cadenas del binario. El panel manual usa el esqueleto heurístico inicial y GrabCut/GrabCut manual; la retícula T3 sigue alineada en 2D por segmentos y los vectores son px 2D, no dosis 3D. T3 NO APROBADO; measurement_fit=false; R1–R6 no validados; R7 0/368233.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
