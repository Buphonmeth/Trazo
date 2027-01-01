# Reporte de pasada — 2026-12-24 — T3-RGB: CP2 con pose articulada desde pointmap07

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; siguiente intento CP2:pose articulada de brazos/piernas de T3 usando objetivos3D aproximados de pointmap07,tras fallar la similaridad rígida. La simetría07/01 es asimétrica y no rellena;no se fuerza espejo.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Continúa» tras implementar simetría en mediciones/pose/apariencia y mostrarla;el siguiente paso es intentar el primer encaje articulado real de CP2.
- **Entrega verificable:** `tools/trazo_cp2_articulado07.py` (camara/objetivos3D+llamada a Blender); `tools/blender_cp2_pose07.py` (aplicar rotaciones de huesos T3,render/salida); `t3_rgb_v2/cp2_posefit07_R1_articulado/{CP2_ARTICULADO.json,VALIDACION_CP2_ART.json,overlay,pose_candidate?}`. Puede fallar la gate;se reporta sin pasar a CP3/CP4.
- **Prueba de aceptación (CP2ART-1–CP2ART-6):**
  - CP2ART-1: leer CP1 07 RTMW/scores/pointmap;muestrear target3D en vecindad de cada joint;ajustar cámara pinhole `u=fx*x/z+cx,v=fy*y/z+cy` y reportar error de reproyección. No usar tobillo16 débil en el ajuste fuerte.
  - CP2ART-2: ajustar similaridad3D T3 rest→puntos target3D de articulaciones fuertes(5..15,sin16),guardar transformación y residuos;nunca modificar fuente.
  - CP2ART-3: en Blender cargar T3,rotar huesos de brazos/piernas hacia direcciones objetivo3D (cadena hombro→codo→muñeca,cadera→rodilla→tobillo) mediante cuaterniones/matrices;aplicar transformación global a la armadura/mesh. Si la implementación de pose falla,reportar error real y no fingir.
  - CP2ART-4: renderizar/proyectar T3 posado en07;medir error2D de joints fuertes y tobillo débil,IoU de silueta contra Sapiens2 foreground. Comparar con gates CP0v03(tren inferior≤6% altura,resto≤8%,IoU≥.80). `CP2_GATE_SUPERADA_PROVISIONAL` sólo si se cumplen.
  - CP2ART-5: guardar overlay y,si hay pose,un blend read-only de trabajo en build/candidates etiquetado NO APROBADO;T3 fuente intacta. Si IoU/errores no pasan: `CP2_ARTICULADO_NO_SUFICIENTE` y no CP3/CP4/morphs.
  - CP2ART-6: límites/integridad:objetivos pointmap son superficie visible y ruidosos;dirección de hueso no corrige longitudes ni forma;pose de rig es hipótesis;no se aplican morphs reales;R3/gates intactos.
  Se exige6/6 de ejecución/reporte honesto;capacidad condicional. Si no se logra Blender/pose,se documenta bloqueo y se para.
- **Prueba en la app nativa:** no aplica;CP2 núcleo CLI/Blender.
- **Método de medición de precisión:** error2D de joints y IoU T3 vs Sapiens2,como CP2;no anatomía.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados,R7 0/368233.
- **Porcentaje esperado:**6/6 ejecución. **Reutiliza:** CP1 07/pointmap,RIG_JOINTS_MAP,T3 rigado. **Referencias de la elfa:** no se alteran.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] CP2ART-1: cámara pinhole ajustada desde pointmap07↔RTMW;reproyección media **6,73 px**;11joints fuertes para cámara;tobillo16 débil fuera del ajuste. PASS.
- [x] CP2ART-2: similitud3D T3rest→pointmap07 ajustada con11joints;escala0,550919;error2D medio antes de articular14,835 % altura. PASS.
- [x] CP2ART-3: Blender cargó T3 y rotó4 huesos proximales+4 distales de brazos y piernas con cuaterniones;render CPU y blend de trabajo en build. PASS de ejecución;la deformación resultó gravemente incorrecta.
- [x] CP2ART-4: error inferior medio9,785 %(fuerte5:9,951),resto superior17,894 %,IoU **0,220067**;tres gates fallan. PASS de medición.
- [x] CP2ART-5: estado **CP2_ARTICULADO_NO_SUFICIENTE**;no se aprueba ni se pasa a CP3/CP4;sin morphs. PASS de honestidad.
- [x] CP2ART-6: T3 fuente SHA intacto;validación `PASA_EJECUCION_GATE_NO_SUPERADA`6/6;simetría no rellenó pose asimétrica. PASS.

### Resultados y lectura

| Métrica | Rigid baseline | Articulado v1 | Gate |
|---|---:|---:|---:|
| Error inferior medio (% altura) | 19,721 | **9,785** | ≤6 |
| Error resto superior medio | 13,127 | **17,894** | ≤8 |
| IoU silueta T3 vs Sapiens2 | 0,309662 | **0,220067** | ≥0,80 |

- El intento articulado **sí movió las piernas** y mejoró el error de joints inferior casi a la mitad.
- Empeoró el resto superior y el render muestra deformaciones graves(apéndices alargados/colgantes),por lo que **no es pose utilizable ni candidato**.
- Causa técnica observada: se asignaron matrices globales a huesos proximales/distales sin resolver correctamente los huesos intermedios twist y la columna;eso generó malformaciones en la malla.
- **No se debe escalar esta línea a ciegas**: el siguiente intento requeriría retargeting con representación local de rotaciones/huesos twist resueltos o un activo de pose válido,no seguir ajustando números sobre esta malla deformada.
- Como07/01 son asimétricas,la simetría no sirvió para inventar articulaciones;se mantiene la abstención.

Evidencia:`cp2_posefit07_articulado_R1/{CP2_PREP.json,CP2_BLENDER_POSE.json,CP2_METRICS.json,VALIDACION_CP2_ART.json,cp2_articulado07_render.png,cp2_articulado07_overlay.png}`,logs en build y `build/t3_cp2_articulado07_work.blend` como laboratorio.

## Resultado
- **CP2ART ejecutado6/6; gate NO superada.** Primer encaje articulado real de T3 a07:mejora el tren inferior(19,72→9,79 %) pero empeora brazos(13,13→17,89 %),hunde IoU(.31→.22) y deforma gravemente la malla. `CP2_ARTICULADO_NO_SUFICIENTE`;no hay pose aprobada,no se estiman morphs reales,no se toca T3 fuente. Siguiente paso: corregir retargeting (twist/hijos/columna) con representación local,no continuar con esta deformación.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
