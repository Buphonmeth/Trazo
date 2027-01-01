# Medición nativa ONNX en la app (opción C, primera etapa)

## Qué ya está integrado

- **Worker nativo en C**: `app/src/main/c/measure_native.c` -> `TrazoMeasure.exe`.
  No usa Python. Usa ONNX Runtime C API, WIC (Windows Imaging Component) para
  decodificar JPG/PNG/BMP, preprocesa a 1024×1024 igual que rembg y ejecuta
  **BiRefNet-general-lite ONNX** (224 MB).
- Salida: `last_mask.bmp` (máscara de persona de 8 bits en BMP) y
  `last_measure.json` con width/height, foreground_px, bbox y una fila de
  contorno `[y,x0,x1]` por cada altura.
- **App**: menú `2D > Medir referencia (ONNX nativo)`. Abre el selector de imagen,
  lanza el worker embebido en `dist\measure`, espera (máx. 3 min), y al terminar
  abre `dist\measure_output` con la máscara y el JSON. El ejecutable principal
  sigue pesando ~650 KiB; el paquete de medición va aparte en `dist\measure`.
- Build nativo verificado con MinGW GCC y ONNX Runtime 1.32.0 SDK (NuGet,
  `runtimes/win-x64/native/onnxruntime.dll`, headers C). Import library generada
  con gendef+dlltool.

## Archivos empaquetados

- `dist/measure/TrazoMeasure.exe` — worker C.
- `dist/measure/onnxruntime.dll` — ONNX Runtime 1.32.0 CPU (20.6 MB).
- `dist/measure/birefnet-general-lite.onnx` — modelo BiRefNet lite (224 MB).
- `dist/measure_output/last_mask.bmp`, `last_measure.json` — última medición.
- `app/src/main/c/measure_native.c`, `platform.h`, `platform_win32.c`, `menu.c`.

## Pruebas ejecutadas

- `TrazoMeasure.exe model image out_mask.bmp out.json` sobre la referencia azul:
  `MEASURE_OK 376x815 foreground_px=201409`, 815 filas JSON. Comparable a la
  máscara Python BiRefNet (201006 px; diferencia 0.2 %, por interpolación).
- Sobre la referencia rosa empaquetada en `dist/measure`:
  `MEASURE_OK 612x1103 foreground_px=194256`, 1037 filas JSON.
- App y preview compilan; menú y acción conectados a `plat_measure_native()`.

## Reproducir el worker

1. Descargar `Microsoft.ML.OnnxRuntime` 1.32.0 de NuGet y extraer
   `runtimes/win-x64/native/onnxruntime.dll`, `libonnxruntime.a` (o generar con
   gendef/dlltool) y `build/native/include`.
2. `gcc -std=c11 -O2 -I app/src/main/c -I <ort_include>
   app/src/main/c/measure_native.c -o TrazoMeasure.exe <ort_import_lib>
   -lole32 -lwindowscodecs -luuid -lm`.
3. Copiar `onnxruntime.dll`, `TrazoMeasure.exe` y el modelo BiRefNet lite
   (release rembg v0.0.0: BiRefNet-general-bb_swin_v1_tiny-epoch_232.onnx,
   md5 4fab47adc4ff364be1713e97b7e66334) a `dist/measure/`.
4. Colocar el EXE actualizado y la carpeta `measure/` juntos.

## Alcance real de esta etapa

La app ya ejecuta **sin Python** la máscara de persona BiRefNet y extrae su
contorno denso JSON. **Aún no están portados a C** los otros modelos de la
opción completa: keypoints RTMW, SAM 2, Depth Anything V2. Siguen en el flujo
Python/herramientas de investigación y se pueden portar después a ONNX C
(empezando por exportar Depth Anything V2 Small a ONNX y convertir RTMW).
No se debe presentar esto como la opción C completa; es la primera etapa
funcional, probada y empaquetada.

## Análisis añadido (2026-12-21)

TrazoMeasure JSON añade centroid, max_row_width_px, max_row_width_y y bands_pct_height (21 bandas de ancho normalizado por altura). Ejemplo verificado sobre la referencia 04: docs/references/appmeasure_ref04.json. Limitación conocida: el worker nativo solo ejecuta BiRefNet; pose RTMW/SAM/Depth siguen en Python.


## Comparador multívista nativo añadido (opción A)

El menú 2D incorpora «Comparar vistas: modelo vs referencia». Usa TrazoMeasure para la máscara de cada referencia y TrazoCompare.exe (C nativo) para normalizar siluetas y calcular IoU, error de borde mediano/p95 y 21 bandas. Detalles y resultados de prueba: docs/COMPARADOR_MULTIVISTA_APP.md.
