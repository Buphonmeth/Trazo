# Reporte de pasada — 2026-12-21 — Marcas 2D del video sobre base hull frame0 remesh v2

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa (prioridad de información/marcas 2D).
- **Historia de usuario / objetivo anatómico:** «Esta pasada aplica todas las marcas 2D visibles del frame 0 del video a la malla de la base femenina (hull remesh v2) para dar información real de vestido, piel y contorno, y valida si se conservan al girar.»
- **Entrega verificable:** nueva escena de base con UV real y textura de los paneles del video; renders frontal/perfil/espalda/3-4 y veredicto de duplicados. Si falla el giro, no se promueve y queda como diagnóstico.
- **Prueba de aceptación:** la malla conserva la silueta que pasa (front .9825, side .9848, back .9802 con TrazoCompare); las marcas del frame 0 (cuello/collar, pliegues del vestido, brillos, pelo, color de piel) se ven sobre la malla y no aparecen duplicados graves al girar 35°; si aparecen, se registra y no se promueve.
- **Herramientas existentes que reutilizo:** `video_hull_frame0_remesh_v2_candidate.blend`, `build/video_frame_000.png`, UV multivista con BVH visibility ya probado en hull anterior, `TrazoCompare`/overlays, scripts Blender existentes.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** Sí: usa el hull del frame0 y las marcas 2D del frame0 (video vestido) como entrada anatómica/apariencia de la base; no es reconstrucción del personaje final.
- **Integración en el generador (obligatoria):** si la textura se sostiene, la malla remesh v2 texturada pasa a candidata de base femenina para la biblioteca de bases; si no, la base sin textura sigue el activo geométrico candidato y el diagnóstico guía la limpieza interior.
- **Marcas 2D — prioridad y estado:** inventario visual del frame0: collar/cadena y colgante, escote del vestido, pliegues y sombras del drapeado, brillos metálicos, mechones de pelo, contorno de piel/hombros; todas se intentan transferir vía textura UV original. Inventario machine-count pendiente; no se filtra ninguna. Las marcas anatómicas de ref04/R7 (ombligo, línea alba, pliegues del abdomen, etc.) siguen pendientes porque esta malla está vestida y en pose distinta; no se sustituyen por esta textura.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`BASE_ANATOMICA` — intento de textura UV de marcas 2D del video sobre hull remesh v2: falla en 3/4 por volúmenes duplicados; NO PROMOVIDO; base sin textura sigue candidata.

## Pedido literal del usuario

> «continua siguiendo el protocolo»

## Qué herramienta/producto mejora esta pasada

- Transferir las marcas 2D del frame0 a la base; los detalles son información y su aplicación es prioridad operativa (protocolo 21).
- No se pide ampliar la app; se reutiliza la herramienta UV/BVH y TrazoCompare ya existentes.

## Punto de partida

- `assets/blender/video_hull_frame0_remesh_v2_candidate.blend` (54 152 vértices, 54 150 caras; silueta pasa 3 vistas; sin textura).
- Textura UV anterior por normal dominante y por BVH sobre hull sin remesh v2 falló en 3/4; se prueba si la superficie remesh v2 más uniforme permite sostenerla. No se sobrescribe ninguna escena existente.

## Cambio único

- Añadir UVMap real por cara con test de visibilidad BVH y elegir la vista más frontal visible entre los paneles del frame0 (frontral -Y, perfil +X, espalda +Y); textura de emisión con la imagen original del video, sin filtros; caras sin vista visible = material neutro.
- No se cambia la geometría remesh v2; no se tocan las marcas de ref04/R7 en esta pasada.

## Verificación

### Si BASE_ANATOMICA
- [ ] Activo que deja: escena `video_hull_frame0_remesh_v2_uvvideo_candidate.blend` y renders UV; si falla, base sin textura sigue candidata.
- [ ] Prueba de forma/calidad: silueta con TrazoCompare sin cambios geométricos; comparación visual frontal/perfil/espalda/3-4.
- [ ] Marcas 2D: inventario visual del frame0 declarado arriba; transferencia con UV original; comprobar que se conservan y no se duplican.
- [ ] Integración: candidata a base texturada de la biblioteca; pendiente anatomía/marcas R7.
- [ ] Limitaciones/fallos residuales: se registran.

## Resultado y decisión

- Activo entregado: **intento no promovido**. `assets/blender/video_hull_frame0_remesh_v2_uvvideo_candidate.blend`; renders `docs/media/3d/video_hull_frame0_remesh_v2_uvvideo_front.png`, `_side.png`, `_back.png`, `_threequarter.png`.
- UV por visibilidad BVH: 32 236 caras con vista, 21 914 caras neutras sin vista. Las marcas del frame0 (collar, escote/pliegues del vestido, brillos, pelo y piel) se ven en el frontal.
- **Fallo:** al girar 35° aparecen una segunda figura/brazo y textura duplicada; persisten volúmenes fantasma internos del hull que la textura no puede arreglar. No se promueve como base texturada.
- Silueta/geometría: no se cambió la malla remesh v2; la base sin textura sigue pasando las tres vistas (front 0,9825, side 0,9848, back 0,9802).
- **Marcas 2D:** inventario del frame0 intentado por UV; no se filtró ninguna. R7/ref04 (ombligo, línea alba, pliegues del abdomen, etc.) sigue pendiente: la malla está vestida y en otra pose; no se sustituye por esta textura.
- **Siguiente prioridad:** limpiar/definir volúmenes internos del hull (o reconstrucción con profundidad/pose) antes de reintentar textura y aplicar R7; conservar la base geométrica actual.
- `ESTADO_ACTUAL.md` actualizado. Scope guard: PASA (BASE_ANATOMICA). No aprobado por el usuario.
