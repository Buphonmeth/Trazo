# Pasada — 2026-12-21 — UV real del hull frame0 con píxeles del video

## Estado

`TEXTURA UV NO PROMOVIDA / NO APROBADA` — frontal se ve bien, 3/4 con texturas duplicadas; el hull geométrico sin textura sigue siendo el candidato válido.

## Pedido literal

> «continua con el protocolo»

## Prerrequisitos

Regla 18 (app): la validación de las tres vistas ya se hizo con TrazoCompare en la pasada anterior (front .9816, side .9782, back .9790; p95 ≤3). Regla 17: esta textura viene del video/vestido; las poses desnudas NO se usan como textura 2D de cuerpo completo. R7 (marcas anatómicas inferiores de las poses desnudas) queda pendiente y no se simula en esta pasada.

## Cambio único

No se cambia la geometría del hull frame0. Se añade un UVMap real por dominancia de normal de cara:

- caras que miran ±Y: panel frontal (ny<0) o panel espalda espejado (ny>0);
- caras que miran ±X: panel perfil;
- tapas superior/inferior: proyección frontal.

Cada vértice se mapea a coordenadas de píxel del frame 0 original
(`build/video_frame_000.png`) mediante los centros de panel usados en el carving
(cf=229, cs=637.5, cb=1061; W=1280 H=720). Material de emisión con la imagen
original, sin filtros ni igualación de color. Se renderizan frontal/perfil/espalda
y 3/4; la silueta debe seguir coincidiendo con las referencias y la textura debe
moverse con la malla. No se usa Window/screen-space.

## Rollback

Nueva escena `video_hull_frame0_textured_candidate.blend`; si la textura Produces
artefactos graves o no se sostiene al girar, se marca no promovida y no se toca el
hull validado.


## Resultado textura UV video frame0

- Escena: `assets/blender/video_hull_frame0_textured_candidate.blend`. Renders: `docs/media/3d/video_hull_frame0_uv_front.png`, `_side.png`, `_back.png`, `_threequarter.png`.
- Frontal: se reconocen vestido, piel y patrones del frame 0; la malla conserva su geometría y UV real por caras (normales ±Y/±X, emisión con imagen original sin filtros).
- **Fallo:** en 3/4 aparecen brazos, vestido y piernas duplicados/ghost por proyectar cada panel plano sobre caras de profundidades distintas; los bordes de caras no coinciden entre proyecciones. No es un atlas UV consistente ni textura multicámara. No se declara aprobado.
- **Rollback:** este intento de textura no se promueve. Se mantiene `video_hull_frame0_candidate.blend` sin textura como candidato geométrico que pasa las tres siluetas. No se transfirieron marcas R7. Siguiente paso real: costuras/atlas UV por islas de profundidad o texturizado multicámara; no planar por normal dominante sobre hull vóxel.
