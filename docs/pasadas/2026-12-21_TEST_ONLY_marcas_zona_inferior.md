# Pasada — 2026-12-21 — TEST ONLY: muestra de marcas inferiores en malla UV

## Estado

`TEST_ONLY_NO_APROBADO / FUERA DE ALCANCE COMO MODELO 3D`. No modifica ni promueve ningún candidato del personaje.

## Pedido literal

> «genera una version de pruebas para qeu me puedas mostrar resultados»

## Propósito

Tener una muestra tangible de que las marcas de la referencia 04 desde debajo de
los senos hacia abajo pueden residir en una malla con textura UV real. Se usa una
copia del relieve v3 (malla UV + píxeles originales) solo como banco de pruebas;
NO se presenta como cuerpo 3D ni como modelo final, porque el relieve usa una
foto desnuda como maqueta y tiene peines en la vista girada.

## Cobertura de referencias

04 es el banco de pruebas de marcas anatómicas inferiores; otras poses desnudas
sirven para detalles tapados; video y vestidas siguen siendo la referencia del
3D real. No se usa textura de video ni de vestidas en esta prueba.

## Archivos

- `assets/blender/TEST_ONLY_ref04_marks_uv.blend` (copia de banco de pruebas).
- Render frontal v3 `docs/media/3d/ref04_relief_v3_front.png`.
- Comparación de recorte 2D (referencia) vs recorte renderizado de la malla:
  `docs/media/3d/TEST_ONLY_ref04_lower_marks_2d_vs_mesh.png`.
- Métricas `docs/references/TEST_ONLY_ref04_lower_marks_metrics.json`.

## Verificación

Se elegirá la banda desde debajo del pliegue mamario hasta el borde inferior de
la referencia; se medirá coincidencia de píxeles en la zona (MAD) y se mostrarán
ambos recortes. La utilidad es demostrar transferencia, no aprobar el modelo 3D.


## Resultado de la muestra

- Escena de prueba: `assets/blender/TEST_ONLY_ref04_marks_uv.blend`.
- Comparación: `docs/media/3d/TEST_ONLY_ref04_lower_marks_2d_vs_mesh.png` — arriba recorte 2D original y abajo el mismo recorte renderizado desde la malla con textura UV; `docs/media/3d/TEST_ONLY_ref04_lower_marks_diff_x30.png` es el mapa de diferencia ×30.
- Zona: y ≥ 850 hasta el borde inferior (debajo de los senos): **368 233 píxeles de foreground** de la máscara nativa.
- Diferencia media absoluta RGB en la zona: **0,308 / 255**. El **98,94 %** de los píxeles de la zona tiene diferencia media ≤2 niveles. Se conservan las marcas: ombligo, línea alba, pliegues del abdomen, contorno de cintura/cadera, zona pubiana y contornos de muslos.
- La prueba demuestra que los píxeles de las marcas pueden estar en la textura UV de una malla. **No demuestra un cuerpo 3D válido**: es el mismo relieve de prueba con bordes/oclusiones imperfectos al girar y construido con una foto desnuda como banco de pruebas, no con video/vestidas. No se promueve como candidato.

## Confirmación del usuario

El usuario confirmó: «perfecto, la prueba fue un éxito». Queda registrada como prueba de transferencia UV exitosa; **no cambia su condición TEST_ONLY / fuera de alcance como cuerpo 3D**.
