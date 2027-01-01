# Reporte — 2026-12-29 — T3-RGB: restaurar Sapiens2 y dependencias para el flujo de foto

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama T3-RGB — restauración de las dependencias locales del botón automático de foto, necesarias para generar la máscara y la malla 2D desde una imagen. El usuario dijo «restauralo» tras explicar que Sapiens2 se archivó en F: y que el botón «Elegir foto o video y ajustar por malla» lo necesita.
- **Fase del PLAN_PRODUCTO:** `4` — dejar operativo el flujo de foto del prototipo.
- **Historia de usuario / objetivo:** recuperar en C: las carpetas `build/vendor/sapiens2`, `build/vendor/sapiens2_checkpoints` y `build/vendor/sapiens_deps` desde el archivo de F:, sin modificar el archivo, para que el botón de foto pueda volver a segmentar imágenes y alimentar el worker geométrico conectado a la clave calibrada.
- **Entrega verificable:** las tres carpetas restauradas en su ruta original; verificación de recuento, tamaños y SHA-256 frente al índice y frente a la copia de archivo; comprobación de rutas críticas (código Sapiens2, checkpoint y torch); estado/candidato/T3/exe sin cambios; reporte y evidencia.
- **Prueba de aceptación técnica:** R1 las tres carpetas locales existen con 494 + 2 + 26.882 = 27.378 archivos y 4.854.570.379 bytes; R2 los hashes de archivos ≥20 MiB del índice coinciden (6 archivos); R3 SHA-256 de todos los archivos coincide con la copia de archivo; R4 `vis_seg.py`, el checkpoint `.safetensors` y `torch/__init__.py` están presentes; R5 no cambian estado, candidato, GLB, T3 base ni exe.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** en esta pasada se restaura la dependencia y se verifica su integridad y presencia. No se ejecuta todavía el botón nativo ni una segmentación completa; si se desea, la prueba funcional del botón con CUA queda como siguiente paso. No se declara superada la puerta nativa por esta restauración.
- **Método de medición:** recuento, tamaños y SHA-256 de archivos; contraste con `INDICE_ARCHIVO_20261228.json`; comprobación de rutas críticas. Sin IA en esta pasada, sin cambiar dosis.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. La restauración no desbloquea ninguna puerta.
- **Porcentaje/casos definidos:** 5 criterios técnicos R1–R5; se publicará el resultado y la prueba funcional nativa quedará explícitamente pendiente.
- **Herramientas existentes que reutilizo:** archivo `F:\Trazo_archivo_20261228\trazo\build\vendor\{sapiens2,sapiens2_checkpoints,sapiens_deps}`, `INDICE_ARCHIVO_20261228.json` y `README_RESTAURACION.md`; sin cambios de código.
- **¿Usa relieve/hull/marcas/referencias de la elfa?** No. No se tocan referencias ni marcas.
- **Marcas 2D — estado:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA` tras `tools/check_scope.py`.

## Estado en una línea
`RESTAURACION_COMPLETADA / SAPIENS2_Y_DEPS_EN_C / IMPORT_OK / PRUEBA_NATIVA_BOTON_PENDIENTE`

## Datos de partida
- `build/vendor/sapiens2`: 494 archivos, 215.139.434 bytes, 1 hash ≥20 MiB en índice.
- `build/vendor/sapiens2_checkpoints`: 2 archivos, 3.741.199.732 bytes, 2 hashes ≥20 MiB en índice.
- `build/vendor/sapiens_deps`: 26.882 archivos, 898.231.213 bytes, 3 hashes ≥20 MiB en índice.
- Total: **27.378 archivos, 4.854.570.379 bytes (4,52 GiB)**. Las tres carpetas están ausentes en C:; C: con 21,93 GiB libres. No hay app, Blender ni Python en ejecución. Rutas críticas presentes en F:: `sapiens2/sapiens/dense/tools/vis/vis_seg.py` (3.098 bytes), `sapiens2_checkpoints/seg/sapiens2_0.4b_seg.safetensors` (1.626.451.404 bytes), `sapiens_deps/torch/__init__.py` (139.188 bytes).

## Ejecución y resultados
- **Copia:** `robocopy /E /COPY:DAT /DCOPY:T /MT:8 /R:1 /W:1` de las tres carpetas → **RC=1 en sapiens2, sapiens2_checkpoints y sapiens_deps** (archivos copiados, éxito). C: pasó de **21,92 a 17,41 GiB libres** tras la copia (17,45 tras la verificación). La copia de F: permanece intacta. Logs en `build/restauracion_sapiens2_20261229/robocopy_*.log`.
- **Verificación (`build/restauracion_sapiens2_20261229/VERIFICACION_RESTAURACION.json`, SHA-256 `d060dae62e73f883c971f67a7c6dd40ee23fce364a7ec48fd40f88e759098dc4`):** **RESTAURACION_VERIFICADA 15/15** en 330,9 s. **27.378 archivos / 4.854.570.379 bytes** en ambos lados; `sapiens2` 494 archivos/215.139.434 bytes; `sapiens2_checkpoints` 2/3.741.199.732; `sapiens_deps` 26.882/898.231.213; **27.378/27.378 SHA-256 idénticos al archivo**; 0 faltantes, sobrantes o diferencias de tamaño; **6/6 hashes ≥20 MiB del índice**; rutas críticas presentes (`vis_seg.py`, checkpoint/config Sapiens2 y `torch/__init__.py`); estado, candidato, GLB, T3 base y exe sin cambios.
- **Prueba de importación:** con `PYTHONPATH` apuntando a `sapiens2`, `sapiens_deps` y `tools`, Python **3.12.14** importó `torch 2.16.0+cpu` y `trazo_forward_t3_equivalencia_body2`; las cinco rutas (`SAPIENS_VIS`, `SAPIENS_CFG`, `SAPIENS_CKPT`, `SAPIENS_REPO`, `SAPIENS_DEPS`) existen. Confirma que las dependencias cargan; no ejecuta segmentación ni el botón nativo.
- **Estado canónico final:** `EDITOR_TAMANO_STATE.json` SHA `27647d…` (clave nueva 0,00), candidato `8e07cae5…60eef`, GLB `e9e9d99f…d1f3b`, T3 base `d2d1d05d…f3e6`, exe `b8c56bf6…a0b2e7`; sin cambios. Las tres carpetas restauradas siguen también en F: como copia de archivo.
- **Comprobación con la foto que falló** (intento previo del 29-dic 10:18, `19327770_009_63af.jpg`): tras la restauración se repitió el trabajador de entrada en modo `--validate-only` → **RC=0**, estado `MALLA_2D_GENERADA_VALIDADA_SIN_AJUSTE`: **8.816 vértices, 13.529 triángulos, 22.528 aristas**, `wire_npz_sha256 c4c02e23…b33104`. El `ERROR_SEGMENTACION` de entonces (no existía `vis_seg.py`) ya no ocurre. No se ejecutó el ajuste completo ni se aplicó dosis.

## Decisión y siguiente paso
- **Restauración completada y verificada.** El botón nativo de foto vuelve a tener sus dependencias en C: y el paso que fallaba (segmentación → malla) ya funciona con la foto del usuario. Queda **pendiente** ejecutar con CUA el clic completo del botón (segmentación → malla → worker → apply) y comprobar el resultado aplicado. Esta restauración no declara superada la puerta nativa de producto.
- Evidencia: `build/restauracion_sapiens2_20261229/EVIDENCIA_RESTAURACION_SAPIENS2.json`. T3 sigue **NO APROBADO**; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
