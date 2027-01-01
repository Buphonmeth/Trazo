# Reporte de pasada — 2026-12-21 — Cobertura UV por prioridad: frente, perfil, espalda

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa (información/marcas 2D).
- **Historia de usuario / objetivo anatómico:** «Esta pasada completa la textura de la base femenina parcial aplicando primero las marcas del frente y, solo en caras no visibles desde el frente, los paneles de perfil y espalda, para cubrir más superficie sin duplicar cuerpos al girar.»
- **Entrega verificable:** nueva escena candidata con UV real de cobertura por prioridad y renders; si el giro es limpio y la silueta pasa, base candidata con textura completa por cobertura; si no, rollback a la candidata frontal parcial.
- **Prueba de aceptación:** geometría remesh v2 sin cambios; TrazoCompare ≥0,97 en tres vistas; render frontal con marcas 2D; 3/4 sin brazos o cuerpos pintados duplicados; inventario de caras cubiertas/neutras declarado.
- **Herramientas existentes que reutilizo:** `video_hull_frame0_remesh_v2_uvfront_candidate.blend` (frente texturizado, 13 098 caras), `build/video_frame_000.png`, UV con BVH visibilidad, TrazoCompare, render existentes.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** Sí, la base y las marcas 2D son parte activa de la línea anatómica.
- **Integración en el generador (obligatoria):** si pasa, se propone como candidata de base femenina con textura completa por cobertura para la biblioteca; si falla, se conserva la candidata parcial frontal.
- **Marcas 2D — prioridad y estado:** inventario visual del frame0: collar/colgante, escote/pliegues/brillos del vestido, pelo, contorno de piel/hombros; el frente ya está aplicado (13 098 caras visibles). Esta pasada intenta conservar las frontales y añadir textura de perfil/espalda en caras restantes. No se filtra ninguna marca. R7/ref04 sigue pendiente por pose/ropa.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`NO PROMOVIDO` — cobertura UV completa (frente→perfil→espalda) vuelve a duplicar cuerpo/brazo en 3/4; rollback a candidata frontal parcial.

## Pedido literal

> «continua con el proyecto siguiendo el protocolo»

## Punto de partida y cambio único

- Base actual: `video_hull_frame0_remesh_v2_candidate.blend` (54 152 vértices, silueta .9825/.9848/.9802) y candidata frontal parcial `_uvfront_` (13 098 caras texturizadas, 41 052 neutras).
- Cambio: para cada cara, elegir la primera vista **visible** en este orden: frente (-Y), perfil (+X), espalda (+Y); prioridad frontal. La cara usa UV del panel correspondiente; si ninguna vista la ve, material neutro. No se modifica la geometría. Se prueba que mantener el frente como primera opción evita los duplicados del UV multivista previo.

## Verificación

- [ ] Render frontal con marcas del video y giro 3/4 sin segundo cuerpo/brazo pintado.
- [ ] Cobertura de caras: total, cubiertas y neutras; qué paneles se usaron.
- [ ] Silueta TrazoCompare: front/side/back (debe seguir pasando).
- [ ] Limitaciones residuales (especialmente caras ocultas y R7).


## Resultado (no promovido)

- Script `tools/texture_remesh_v2_uvcover.py`; escena `assets/blender/video_hull_frame0_remesh_v2_uvcover_candidate.blend`; renders `docs/media/3d/video_hull_frame0_remesh_v2_uvcover_{front,side,back,threequarter}.png`.
- Cobertura BVH: 32 236 caras visibles, 21 914 neutras. El frente conserva la prioridad y las caras restantes usan perfil/espalda.
- **Fallo:** en 3/4 reaparecen cuerpo/brazo duplicados pintados, igual que en el UV multivista anterior. La prioridad frontal no lo evita. El problema es la forma/volumen del hull (posible espesor, concavidades y superficies no visibles simultáneamente), no solo el orden de selección.
- **Rollback:** no se promueve. Se conserva `video_hull_frame0_remesh_v2_uvfront_candidate.blend` (solo caras frontales visibles texturizadas; resto neutro), que no duplica pintura al girar, aunque no está completa. No se transfirieron las marcas R7.
- Siguiente paso: corregir/regenerar la geometría de la base (no seguir cambiando la regla UV sobre el mismo hull), por ejemplo reconstrucción con profundidad/pose o limpieza real de volúmenes internos; luego volver a cobertura y R7.
