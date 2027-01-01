# Pasada — 2026-12-21 — Geometría 3D inicial desde el video (frame 25 triptych)

## Estado

`NO PROMOVIDO / BLOQUEADO_GEOMETRIA` — prototipo 3D derivado del video con bandas y rellenos falsos; no se transfieren marcas.

## Prerrequisito del protocolo

Regla 17: el 3D se trabaja con el video y las vistas vestidas; las ocho poses sin
ropa solo aportan detalles anatómicos faltantes/tapados.

## Entrada y cobertura

- Video canónico `docs/references/imagenes/referencia_video_giro.mp4`, frame 25 t=1,000 s (192 frames/24fps/1280×720). La máscara de los tres paneles es `build/video_mask_025.npy` (BiRefNet) y las medidas temporales están en `docs/references/video_measurements.json`.
- Panel frontal x67..448, perfil x521..779, espalda x877..1221; frame25 los contiene simultáneamente (triptych).
- Tres vistas, azul y rosa: referencias vestidas para proporciones; no se proyectan aquí. Ocho poses sin ropa: solo control de detalles anatómicos futuros; no se usan como textura ni como maqueta 3D.

## Cambio único

Construir una malla de volumen (loft) por secciones elípticas: para cada fila y,
radio X = ancho de silueta frontal /2, radio Y = ancho de silueta perfil /2; unir
las secciones con cuadriláteros. UV real desde los paneles originales del video:
mitad frontal con píxeles del panel frontal, mitad posterior con píxeles del panel
espalda. Material de emisión usando la imagen original del frame (sin filtros de
color ni retoques). No se usa la foto desnuda.

## Validación

Renderizar vista frontal/perfil/espalda de la malla a resolución comparable y
comparar la silueta con las máscaras de cada panel del video (IoU/ borde);
mostrar comparación. Si no está suficientemente alineada o hay artefactos graves,
no se promueve y se informa. No es un cuerpo anatómico cerrado ni una reconstrucción
fotorrealista; es un volumen inicial derivado de los contornos del video.


## Resultado del prototipo

- Se generó una malla loft por filas con radio X del ancho frontal y radio Y del ancho de perfil; UV real usando el panel frontal en la mitad delantera y el panel espalda en la trasera; material emisión con los píxeles originales del frame25.
- Escena: `assets/blender/video_loft_frame25_candidate.blend`; renders `docs/media/3d/video_loft_front.png`, `video_loft_side.png`, `video_loft_back.png`.
- **Fallo observado:** bandas horizontales y rellenos falsos en el frontal (especialmente brazos/manos separados del torso y piernas); al tomar `xs.min()..xs.max()` por fila se rellenan huecos entre componentes y las elipses se deforman. No es una reconstrucción válida ni una base para textura/marcas todavía.
- **No se transfirieron** las marcas de la zona inferior a esta malla. No hay IoU aprobado ni estado candidato.
- Rollback: el prototipo no se promueve. Siguiente intento debe separar componentes por fila (torso/brazos/piernas) o reconstruir con volúmenes separados y resolver los huecos de oclusión antes de UV/marcas.
