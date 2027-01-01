# Comparador multívista nativo (opción A)

## Uso en la app

Menú **2D → Comparar vistas: modelo vs referencia**.

La acción pide tres pares en secuencia (frontal, perfil, espalda): primero la imagen
de referencia recortada a una sola vista y luego el render de la malla. Para cada
referencia, la app ejecuta el worker nativo `measure\TrazoMeasure.exe` (BiRefNet)
para obtener su máscara; luego `compare\TrazoCompare.exe` compara esa máscara
contra el render del modelo (umbral de fondo para el render). Los resultados se
guardan en `compare_output/`: `ref_<vista>_mask.bmp`, `ref_<vista>_measure.json`,
`view_<vista>.json`.

## Qué mide TrazoCompare (C nativo, sin Python)

- Normaliza cada máscara al alto de su bounding box (512 px), centra en X y alinea arriba; documenta esa normalización en el JSON.
- **IoU** de las siluetas normalizadas.
- **Error de borde** mediano y p95 en px (distancia chamfer entre contornos mediante campo de distancia en dos pasadas).
- **bands_ref / bands_model**: 21 bandas de ancho normalizado por altura (cada 5 %).
- Píxeles de foreground de referencia/modelo y rutas JSON-safe.

El render de modelo se segmenta por diferencia al color de fondo (esquinas, umbral 28). Funciona para renders sobre fondo uniforme como el hull de clay; si el fondo es complicado, en una próxima opción se puede pasar una máscara externa. `TrazoCompare` acepta máscaras opcionales como argumentos 4 y 5.

## Prueba con el hull del video

Se probó la ruta equivalente a la app sobre `video_hull_v1_*` contra recortes de los paneles del frame25 (referencia BiRefNet; render con umbral de fondo). Reportes en `docs/references/compare_app_test/view_frontal.json`, `view_side.json`, `view_back.json`.

| Vista | IoU | Borde mediano | Borde p95 (px) |
|---|---:|---:|---:|
| Frontal | 0,9037 | 1,0 | 12,66 |
| Perfil | 0,9887 | 1,0 | 2,0 |
| Espalda | 0,8052 | 6,0 | 25,0 |

Estos números coinciden con nuestra medición Python previa (~0,904/0,988/0,801) y muestran por qué el hull aún no pasa: frontal y espalda están por debajo de IoU 0,97. La app ahora permite medirlo sin scripts externos.

## Archivos

- `app/src/main/c/compare_views.c` → `build/TrazoCompare.exe` / `dist/compare/TrazoCompare.exe`.
- `app/src/main/c/platform_win32.c`: `plat_compare_views` (solicita los 3 pares y lanza los workers).
- `app/src/main/c/menu.c`, `platform.h`: entradas de menú/acción nativa.
- `tests/host/platform_host.c`: stub de host.
- App recompilada: `dist/AvatarTrainingSuite.exe` (~652 KiB). El paquete medidor sigue en `dist/measure/` y el comparador en `dist/compare/`.

## Límites

La normalización por bbox iguala altura y centro horizontal, no corrige pose/ángulo; las vistas tienen que estar recortadas a una sola figura. El umbral de fondo del render es un MVP; para fondos no uniformes habría que medir el render con BiRefNet o suministrar máscara. La app aún no ejecuta RTMW/SAM/Depth. Esta herramienta mide y reporta, no modifica mallas.


## Mejora: estimador de mejor alineación (2026-12-21)

`TrazoCompare` ahora busca, sobre la máscara normalizada al 512, una escala uniforme entre 0,90 y 1,02 alrededor del centro y un desplazamiento horizontal dx entre −40 y +40 px en pasos de 4. Devuelve `best_alignment: {scale, dx_px, iou}` junto al IoU base. Coste medido: ~0,4 s por vista en C. Esto permite distinguir si el desajuste es solo de escala/centrado o de forma/silueta.

Resultado sobre `video_hull_v1` (máscaras BiRefNet del video y render con umbral de fondo, misma prueba de la app):

| Vista | IoU base | Mejor scale | dx_px | IoU con mejor alineación |
|---|---:|---:|---:|---:|
| Frontal | 0,9037 | 1,02 | 0 | **0,9112** |
| Perfil | 0,9887 | 1,00 | 0 | 0,9887 |
| Espalda | 0,8052 | 1,01 | −4 | **0,8318** |

La mejora de alineación no lleva frontal/espalda al umbral 0,97; confirma que el límite es de consistencia de forma/pose entre paneles. `TrazoCompare.exe` actualizado en `dist/compare/`. Reportes actualizados en `docs/references/compare_app_test/view_*.json`.


## Diagnóstico visual: overlay BMP (2026-12-21)

Cada llamada a TrazoCompare escribe también `<reporte>.overlay.bmp` (512×512) con
la silueta normalizada: **verde = coincide**, **rojo = solo referencia**,
**cian = solo modelo**. Permite ubicar dónde falta/sobra forma sin leer solo IoU.
Ejemplos del hull frame0 depurado: `docs/references/compare_app_test/frame0_clean/front_overlay.png`, `side_overlay.png`, `back_overlay.png`. En frontal el overlay es casi todo verde, con pequeñas franjas rojas en interior de brazos/cintura: la silueta frontal es fiel; los duplicados del 3/4 provienen del volumen interno/concavidades, no del encaje 2D. El BMP se convierte a PNG para lectura en documentación; el comparador lo genera en la carpeta de salida de la app.
