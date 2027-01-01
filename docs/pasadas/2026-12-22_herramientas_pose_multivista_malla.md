# Reporte de pasada — 2026-12-22 — herramientas 1–3: pose articulada, reconstrucción calibrada y limpieza de malla

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo:** T1–T2/T3 base anatómica: pose/cámara, reconstrucción multi-vista y superficie de malla.
- **Fase del PLAN_PRODUCTO:** `1` — construir base anatómica femenina reutilizable.
- **Historia de usuario / objetivo anatómico:** «construye 1-3». Construir las tres capacidades acordadas: (1) normalización de pose articulada, (2) reconstrucción multi-vista con calibración/optimización, (3) extracción y limpieza de malla. No se declara base aprobada.
- **Entrega verificable:** tres herramientas ejecutables: `tools/trazo_pose_articulated.py` usa los 23 landmarks/pose por frame para medir articulación y normalizar con anclas de hombros-caderas y extremidades disponibles; `tools/trazo_multiview_calibrate.py` busca corrección de calibración/escala/desplazamiento por vista y tolerance morfológica para maximizar reproyección del carving; `tools/blender_clean_voxel_mesh.py` importa el OBJ WIP, suelda, remalla por vóxeles, decima y reporta topología. Cada una escribe JSON/CSV/OBJ y se ejecuta de verdad.
- **Prueba de aceptación (6 casos externos):** C1 `check_scope` PASA antes de editar; C2 cada herramienta ejecuta exit0 y produce registro; C3 el resultado incluye métricas antes/después y limitaciones; C4 ninguna afirma base validada/R1–R7 si no lo es; C5 `STATE_AUDIT` sigue pasando y T3 conserva SHA; C6 los registros se añaden a protocolo/estado.
- **Método de medición de precisión:** medidas 2D de landmarks RTMW y solapamiento de siluetas normalizadas; carving re-proyectado por vista con IoU; malla medida por vértices/caras, componentes, aristas de borde/no-manifold con Blender. Todo es diagnóstico geométrico; no es verdad anatómica ni valida R1–R7; `measurement_fit=false`.
- **Medidas de la base:** R6/R7 no validados; R7 0/368233; `measurement_fit=false`; T8 bloqueado.
- **Integración en el generador:** estas herramientas dejan datos/registros para la línea de base; solo un candidato validado podría integrarse al generador, y ninguno se promueve aquí.
- **Usa relieve/hull/marcas de las referencias o no:** usa video, máscaras, poses RTMW y rejilla de vóxeles ya generados; no aplica textura ni marcas. R7 0/368233.
- **Marcas 2D:** sin cambios; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6 casos, ≥90 %; se publican salidas reales y los fallos geométricos.
- **Resultado de la puerta:** `PASA`.

## Cambio único de la pasada

Las tres capacidades pedidas (1–3), sin tocar mallas aprobadas ni originales.

## Resultado

## Resultado ejecutado

1. **Pose articulada:** `tools/trazo_pose_articulated.py` ejecutó exit0;192/192 troncos normalizados. Disponibilidad: hombros,codos,muñecas,caderas y rodillas192/192; tobillos160/169; puntos de ojos/talones parciales. Guardadas coordenadas canónicas,validez y ángulos/longitudes de cadena. **No rota extremidades en las máscaras ni reconstruye3D.**
2. **Calibración multi-vista:** `tools/trazo_multiview_calibrate.py` ejecutó exit0. **Corrección de medición importante:** la reproyección anterior pintaba solo posiciones de vóxeles con paso4 y dejaba huecos; los IoU previos .4908/.5001/.4440 estaban artificiosamente bajos. Reproyectando intervalos ocupados por fila, línea base paso4:frontal.9592,lateral.9712,espalda.8717,media.9340. Búsqueda por coordenadas de dilatación (12 ensayos) mejoró a radios front3,lat1,back1: **frontal.9538,lateral.9757,espalda.8983,media.9426**,1.555.731 vóxeles. Es búsqueda sobre los mismos datos, sin holdout: exploratoria,no base aprobada.
3. **Extracción/limpieza malla:** `tools/trazo_voxel_mesh_build.py` extrajo frontera real de seis caras:177.522 vértices,177.696 quads,0 aristas boundary,141 no-manifold,1 isla. `tools/blender_clean_voxel_mesh.py` en Blender5.3 ejecutó soldadura,remesh voxel.012 y decimación.35: **16.908 vértices,21.609 polígonos,33.832 triángulos,0 boundary,0 no-manifold,2 islas**; guardó BLEND+GLB WIP en `docs/references/pose_carving/calibrated_v01/clean/`.
- **Corrección adicional del carving sincronizado:** el IoU .2208/.2489/.2011 publicado antes tenía el mismo defecto de huecos; al rellenar intervalos es **.9007/.9672/.8275**,media.8985. Se anotó la corrección en su resumen. La versión calibrada global sigue siendo mejor en media(.9426) pero es búsqueda exploratoria.

Los IoU miden coherencia de siluetas,no verdad anatómica. Las tres herramientas construidas/ejecutadas; **base sigue sin validar**,R6/R7 no validados,measurement_fit=false,T3 intacto.

Sin cambios en T3; no hay aprobación de base.
