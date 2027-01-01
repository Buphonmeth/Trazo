# Reporte — 2026-12-30 — T3-RGB: retícula 2D y medida conectadas a la foto en la app

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T4` — integración nativa: cargar y representar en la app todos los puntos de la retícula 2D y su medida.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario:** «para que se pueda representar correctamente la medida 2d se debe conectar todos los puntos a la aplicacion». Hasta ahora la app solo abría el overlay PNG en un visor externo; no cargaba ni dibujaba los puntos.
- **Entrega verificable:** `tools/trazo_cotejo_reticula.py` escribe `reticula_2d_app.txt` con **todos** los puntos normalizados: `OBSV` (vértices de la retícula de la foto), `OBST` (sus triángulos), `T3V` (los 13.380 nodos T3 mapeados), `T3T` (13.973 triángulos T3 frontales en encuadre), `DISP` (vectores de los nodos evaluables) y `PHOTO`/`SIZE`. `app/src/main/c/screens_photo.c` carga ese archivo al pulsar el botón, comprueba que corresponde a la foto abierta y lo dibuja sobre la foto: cian = retícula observada (triángulos y vértices), magenta = retícula T3 (triángulos y nodos), amarillo = desplazamientos; etiqueta con los conteos. Binario recompilado e instalado.
- **Prueba de aceptación:** (1) el archivo contiene todos los puntos: en la prueba 362 OBSV, 491 OBST, 13.380 T3V, 13.973 T3T, 798 DISP; (2) la app compila RC0 y selftest OK; (3) el botón activa el overlay solo si la foto coincide; (4) prueba de clic real en la app nativa.
- **Herramientas que reutiliza:** cotejador, retícula observada (`reticula_foto.npz`), anotaciones T3, esqueleto manual, UI nativa de la pantalla de foto.
- **Resultado de la puerta:** PASA.
- **Prueba en la app nativa:** botón «Ver retícula 2D y medida en la foto» en la pantalla de foto; carga y dibuja el archivo; compilado RC0, selftest OK, instalado `0bd59afe…`; la app estaba abierta al instalar. **El clic real no se verificó** (sin CUA); pendiente de prueba manual tras reiniciar.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; no se toca estado ni blend.

## Resultados

- **Archivo de puntos (prueba con el render del candidato):** `reticula_2d_app.txt` SHA `98abb4f6…`, 644.286 bytes, 29.007 líneas: `OBSV 362`, `OBST 491`, `T3V 13.380`, `T3T 13.973`, `DISP 798`, una cabecera `PHOTO` y `SIZE 675 900`. Todas las coordenadas van normalizadas 0..1 respecto al encuadre observado, para que la app las escale a la foto mostrada.
- **App:** `screens_photo.c` SHA `7a77f8e5…`; `ret_load` lee el archivo (resetea contadores, tolera comentarios), rechaza si `PHOTO` no coincide con la foto abierta; `draw_reticula2d` dibuja triángulos y vértices observados (cian), triángulos y nodos T3 (magenta) y vectores de desplazamiento (amarillo); `scr_photo` lo dibuja bajo el esqueleto manual y muestra «Retícula 2D: N puntos de foto · M nodos T3 · K vectores». Botón de la pantalla de foto: «Ver retícula 2D y medida en la foto» / «Ocultar retícula 2D y medida». Sin la fotografía cargada o sin archivo correspondiente avisa.
- **Cotejador:** SHA `d69369d7…`; escribe `reticula_2d_app.txt` tras cada cotejo y lo declara en el JSON (`files.app_points`).
- **Compilación e instalación:** `tools/build_win.py --app --selftest` RC0; selftest OK (54 fotogramas, 1520x1000). Instalado `dist/AvatarTrainingSuite.exe` **`0bd59afe34fc6e9bbb379d3d2a2341bf836e7a115951b5d3b5136f3a9fd673b4`**; anterior `d5318fb4…` en `.viejo6-20261230`. La app estaba abierta al instalar (proceso con binario anterior): hay que cerrarla y abrirla una vez.
- **Sin IA y sin cambios de modelo:** no se tocó el estado `b912c57a…` ni el candidato `671c1615…`.

## Límites

El archivo sobre el que se probó la carga es el del render de prueba (`ultima_foto`), no el de una foto personal; la app solo lo muestra si `PHOTO` coincide con la foto abierta (en uso real, tras pulsar «Medir esta foto y aplicar a T3»). El overlay dibuja los 13.380 nodos T3 y 13.973 triángulos; no se verificó el rendimiento ni el resultado visual con clic real en la app. La alineación T3 sigue siendo 2D por similitud de segmentos; los vectores son desplazamientos 2D en píxeles, no dosis 3D. T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
