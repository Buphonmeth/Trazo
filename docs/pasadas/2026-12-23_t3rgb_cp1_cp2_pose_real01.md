# Reporte de pasada — 2026-12-23 — T3-RGB: CP1 observación real 01 y primer intento CP2 de pose/cámara

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; ejecutar el siguiente eslabón real de la ruta crítica: CP1 empaquetar la referencia sin ropa elegida y CP2 intentar alinear T3 (pose+cámara) con una señal propia.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Continúa» tras CP0/S0b;ahora toca CP1/CP2,siendo CP2 el cuello de botella.
- **Entrega verificable:** `t3_rgb_v2/cp1_observacion01_R1/{CP1_OBSERVACION01.json,VALIDACION_CP1.json,pointmap01.npz,rtmw23_01.npz,overlays…}` y `t3_rgb_v2/cp2_posefit01_R1/{CP2_POSEFIT01.json,VALIDACION_CP2.json,overlay/posesión}. El intento CP2 puede fallar la gate de pose;se reporta y no se estiman morphs.
- **Prueba de aceptación (CP12-1–CP12-6):**
  - CP12-1 CP1: sobre `docs/references/elfa_poses/01_sentada_pierna_arriba.jpg` obtener RTMW23 local (persona correcta,coordenadas originales,score,enframado),reutilizar Sapiens2 SNU y ejecutar Sapiens2 pointmap0.4B CPU en esta referencia;guardar pointmap XYZ/depth y overlay.
  - CP12-2 CP1: reportar visibilidad de cadera,rodilla,tobillo L/R,scores y si están dentro de imagen/máscara;verificar al menos los6 puntos de tren inferior usables (score≥0.5,en imagen;CP0 exige≥.6 para primaria). Si no se cumple,dejar CP2 como bloqueado por observación y no forzar.
  - CP12-3 CP2: construir una **hipótesis de pose inicial** de T3 hacia la referencia: usar la profundidad pointmap muestreada en los joints RTMW para obtener objetivos3D aproximados;mapear cadenas del rig real T3 (upper/lower arm/leg) por dirección e intentar un encaje global pelvis/escala. No usar morphs ni modificar fuente.
  - CP12-4: proyectar el T3 posado con la cámara resultante y renderizar overlay y máscara;calcular:a) error2D de articulaciones usadas,b) IoU silueta frente al foreground Sapiens2 de01. Reportar valores reales y comparar con gates CP0v02 (tren inferior≤6% altura,resto≤8%,IoU≥.80). No declarar cumplimiento si no.
  - CP12-5: si no se dispone de una pose inicial articulada creíble,se permite reportar `CP2_NO_LOGRADO` con la mejor hipótesis;no se pasa a CP3/CP4 ni se aplican morphs. Si se cumple,guardar pose candidate read-only (sin guardar T3 original) y declarar `CP2_GATE_SUPERADA_PROVISIONAL`.
  - CP12-6: límites/integridad:T3 fuente SHA intacto;sin morphs,sin R3,sin juicio anatómico;pointmap superficial ruidoso;pose hipótesis no aprobación;app/notificaciones sin cambios. Se registra que CP2 es el paso crítico.
  Se exige6/6 de ejecución/reporte honesto;capacidad condicional. Si CP2 falla,la ruta queda bloqueada exactamente ahí.
- **Prueba en la app nativa:** no aplica;CP1/CP2 son núcleo.
- **Método de medición de precisión:** reproyección de joints RTMW y IoU de silueta T3 vs Sapiens2;no anatomía real.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**6/6 ejecución. **Reutiliza:** Sapiens2 SNU/pointmap vendor,RTMW local,T3 rigado,RIG_JOINTS_MAP. **Referencias de la elfa:** no se alteran.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] CP12-1: `trazo_cp1_observation01.py` ejecutó RTMW23 local sobre01 y Sapiens2 pointmap0.4B CPU (71,51 s de inferencia);se guardaron XYZ/depth,overlay y hashes. PASS técnico.
- [ ] CP12-2: **FALLA CP1.** 20/23 con score≥0,5 y19/23 con score≥0,6,pero el **índice13 (rodilla izquierda) queda fuera de imagen** (x≈1114,9>1080),aunque con score0,612. Por tanto no se cumplen las6 articulaciones de cadera/rodilla/tobillo del gate CP0 v02.
- [ ] CP12-3: **no ejecutado**;el contrato prohíbe construir/forzar pose con observación que no pasa CP1.
- [ ] CP12-4: no ejecutado;no hay T3 posado ni IoU que reportar porque CP2 está bloqueado antes de empezar.
- [x] CP12-5: se registra `CP2_NO_EJECUTADO_POR_CP1_FALLA`;no se pasa a CP3/CP4 y no se aplican morphs.
- [x] CP12-6: T3 fuente SHA intacto;sin morphs/R3/app;límite de CP1 documentado.

### Auditoría de las ocho referencias sin ropa (RTMW fresco)

Se pasó RTMW local fresco por las8 imágenes originales para ver si existía alternativa que cumpliera el contrato. **Ninguna cumple simultáneamente las6 articulaciones inferiores con score≥0,60 y en imagen**:

| Referencia | Válidos≥0,50 de23 | Válidos≥0,60 | ¿6 inferiores≥0,60/en imagen? | Incumplimiento |
|---|---:|---:|---|---|
|01 sentada pierna arriba |20 |19 |No |rodilla L(13) fuera de imagen,score0,612 |
|02 arrodillada frontal |15 |15 |No |tobillos0,427/0,419 |
|03 sentada ventana |15 |15 |No |tobillos0,363/0,379 |
|04 sentada frontal brazos abajo |14 |13 |No |rodilla R fuera;tobillos0,39/0,40 |
|05 sentada noche |15 |15 |No |tobillo L fuera;otros tobillos0,39/0,28 |
|06 sentada espejo |15 |15 |No |tobillos0,37/0,43 |
|07 arrodillada lago |20 |19 |No,por poco |tobillo R0,5799<0,60;resto≥0,61 y en imagen |
|08 cuclillas guantes |17 |17 |No |rodilla R fuera;score bajo en otros puntos |

**07 es la más cercana**: todas las6 inferiores son visibles con score≥0,5(0,61–0,90),pero un tobillo queda0,5799,y el gate congelado pide≥0,60. **No se rebaja el umbral después de ver el resultado.**

Evidencia de auditoría:`t3_rgb_v2/cp1_observacion01_R1/CP1_CANDIDATOS_RTMW.json`;CP1 completo(01):`CP1_OBSERVACION01.json` y `VALIDACION_CP1.json`(3/4;FALLA por tren inferior).

## Resultado
- **CP1 FALLA para la referencia primaria01; CP2 queda BLOQUEADO y no se ejecuta.** Se guardó pointmap y RTMW de01,pero la rodilla izquierda sale del encuadre. La auditoría de las8 no encuentra ninguna que cumpla el gate≥0,60/en imagen;07 es la más cercana con un tobillo0,5799. **No se aplicó ningún morph ni se creó pose candidata.**
- **Decisión necesaria antes de continuar:** aprobar explícitamente usar07 con umbral relajado≥0,50 (contrato v03),o aportar/obtener una referencia mejor donde las6 articulaciones inferiores estén visibles con≥0,60. No cambiar el gate de forma unilateral.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
