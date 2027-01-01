# Reporte de pasada — 2026-12-21 — Diagnóstico de paneles rotados para limpiar el hull

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa (corregir volúmenes internos del hull).
- **Historia de usuario / objetivo anatómico:** «Esta pasada mide si los paneles frontales de los frames 8–57 del video sirven como vistas 3/4 adicionales para recortar los volúmenes fantasma del hull frame0 antes de aplicar textura/marcas.»
- **Entrega verificable:** informe de calibración de azimut (`docs/references/hull_frame0_extra_view_angles.json`) y decisión técnica documentada; no se modifica la malla si las vistas no son coherentes.
- **Prueba de aceptación:** proyecciones del hull a varios ángulos comparadas con las siluetas objetivo; si alguna vista tiene coincidencia suficiente y geo­metría consistente se propone una nueva pasada de carving; si no, se rechaza como fuente de carving y se registra el siguiente camino.
- **Herramientas existentes que reutilizo:** máscaras BiRefNet de 25 fotogramas ya medidas, `video_hull_frame0_remesh_v2_candidate.blend`, proyecciones del hull en NumPy, `TrazoCompare`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** Sí, es la línea activa de la base; el diagnóstico busca reducir los volúmenes fantasma del hull.
- **Integración en el generador (obligatoria):** si hubiese una vista 3/4 calibrada se usaría para mejorar el hull candidato; si no, se evita una base peor y se orienta la siguiente fase a otra fuente/corrección.
- **Marcas 2D — prioridad y estado:** la capa R7 (368 233 px, RGBA completa) sigue preparada y sin aplicar al hull; no se aplicaron nuevas marcas en esta pasada; la razón es pose/geometría incompatibles. No se filtra ninguna.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_BASE_ANATOMICA` — diagnóstico: los paneles rotados no calibran como vistas adicionales; no se modifica el hull.

## Pedido literal

> «continua con el proyecto siguiendo el protocolo»

## Cambio único

- Sin cambio de malla. Se proyecta la ocupación del hull frame0 a azimuts −10°…130° (paso 2,5°) y se compara con la silueta del panel frontal de los frames 0,1,8,16,25,32,40,49,57, centrada en su componente. Se registran mejores IoU y ángulo.

## Resultado

- Mejores coincidencias: frame0/1 0,9872 @0° (control); frame8 0,9724 @0°; frame16 0,8978 @0°; frame25 0,8006 @0°; frame32 0,7590 @−5°; frame40 0,8318 @0°; frame49 0,8480 @67,5°; frame57 0,6974 @−10°.
- Conclusión: los paneles no son vistas de turntable calibradas respecto al hull (pose/rotación cambian); un IoU de 0,70–0,85 al recortar eliminaría volumen válido. **No se usan para carving ni se cambia la base.**
- Siguiente camino: no seguir buscando otra regla UV ni recortes con estas vistas; obtener una vista 3/4 calibrada/pose equivalente, usar profundidad/pose, o avanzar en la capa de producto/otra base canónica con decisión del usuario.
- No se tocaron mallas; no hay nuevo candidato. `ESTADO_ACTUAL.md` actualizado.
