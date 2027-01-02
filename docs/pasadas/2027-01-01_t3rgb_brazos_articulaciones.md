# Reporte de pasada — 2027-01-01 — Parte 1: articulaciones de brazo contra máscara observada

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T10` — diagnóstico solicitado por el usuario. No toca el solver, la pose ni `mask_iou`.
- **Fase del PLAN_PRODUCTO:** `2` — capacidad editable/integrada en desarrollo.
- **Historia de usuario / objetivo anatómico:** «Quiero saber si codo y muñeca de la máscara observada caen fuera de ella —lo que apunta a detección/segmentación— o si están bien y es el ángulo inicial de abducción del hombro en T3 el que abre el brazo.»
- **Entrega verificable:** por articulación, coordenadas observada y T3, error, `inside_observed_mask`, `inside_t3_silhouette` y distancia a la máscara observada; el archivo automático de cualquier foto.
- **Prueba de aceptación:** medir las 15 articulaciones contra la máscara observada real de 507×760, con codo y muñeca destacados; no usar la triangulación incompleta; confirmar en la foto actual si las articulaciones de brazo caen dentro o fuera; no cambiar la máscara, el IoU, la pose, los umbrales ni R1–R6; build, `--tests` y selftest PASS.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** harness C de la pantalla Foto y `IOU_REGIONES.json` actualizado. Clic nativo pendiente.
- **Método de medición de precisión (obligatorio si `BASE_ANATOMICA`):** no aplica; es una comprobación de pertenencia a la máscara calculada por el motor.
- **Medidas de la base (obligatoria si `PRODUCTO`):** R1–R6 no validados, R7 0/368233, `measurement_fit=false`, T3 NO APROBADO.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6 casos:
  1. 15 articulaciones con coordenadas observadas/T3 y error de reproyección.
  2. Pertenencia a la máscara observada real (no triangulación) y distancia al foreground.
  3. Pertenencia a la silueta T3.
  4. Resultado concreto en hombro, codo y muñeca de ambos lados en la foto actual.
  5. Sin cambios de máscara/IoU/pose/umbrales/4A/4B; tests y selftest PASS.
  6. Clic real nativo.
  Se espera 5/6 sin CUA; el 6 queda pendiente.
- **Herramientas existentes que reutilizo:** `g_rc_joints`, `g_reticula.mask`, `g_pose_rc`, `motor_t3_render_silhouette`, `photo_write_iou_regions`, `motor_reticula_iou_regions` y `build_win.py`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No.
- **Integración en el generador (obligatoria si `BASE_ANATOMICA`):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si `BASE_ANATOMICA`):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO — PARTE 1: HOMBRO/CODO/MUÑECA VS MÁSCARA OBSERVADA`

## Pedido literal del usuario

> «1. Brazos superiores: pose inicial vs. segmentación absorbida […] Inspecciona las coordenadas 2D de hombro, codo y muñeca en el .txt o en el predictor de los 15 puntos frente al borde real de la máscara observada. Si los puntos de codo/muñeca caen fuera de la máscara observada, el problema es el detector/estimador de pose 2D (o que la ropa/fondo se comió los brazos al segmentar). Si los puntos caen bien pero el brazo T3 sale abierto hacia afuera, el ángulo inicial de abducción del hombro en motor_t3 no está siguiendo el vector hombro→codo proyectado.»

## Punto de partida

- `IOU_REGIONES.json` ya separa áreas, centroides y cajas; no dice si las articulaciones caen dentro de la máscara.
- La triangulación observada (`reticula_observada_c_triangulos.csv`) cubre 71.878,7 px de los 80.902 px de la máscara; un punto fuera de la triangulación no prueba que esté fuera de la máscara.
- `correspondencias_c.csv` tiene los 15 pares observado/T3 y el error de reproyección; en la foto actual el hombro derecho tiene error 21,68 px y el codo derecho 4,59 px.

## Cambio único

- Se amplía `photo_write_iou_regions` para calcular, con la máscara observada real y la silueta T3 ya usadas por el IoU:
  - coordenadas 2D observadas `g_rc_joints[j]` y T3 proyectadas con `g_pose_rc`;
  - error 2D observado–T3 por articulación;
  - `inside_observed_mask` y `inside_t3_silhouette` (pixel de la articulación);
  - distancia euclídea al foreground más cercano de cada máscara, hasta 16 px.
- Se añade el array `joints` y un resumen de brazos al JSON/CSV; no se toca la obtención de la máscara ni el cálculo de IoU.
- Copia de seguridad en `build/backup_brazos_articulaciones_20270101/`.

## Verificación

- **C1 PASA — 15 articulaciones contra máscara real.** Se añadió `ARTICULACIONES_MASCARA.json` y `.csv`: por articulación, coordenadas observada y T3, error, pertenencia a la máscara observada y a la silueta T3, y distancia al foreground de cada máscara. No se usó la triangulación observada porque solo cubre 71.878,7 px de los 80.902 px de la máscara.
- **C2 PASA — puntos observados frente a máscara observada.** Los 15 puntos son los manuales de `build/time_huge_titis_joints.txt` (no un detector automático). En los seis puntos de brazo:
  - Codo derecho observado `(335.200, 312.550)`: **fuera de la máscara observada, 15,735 px**. También queda fuera de la silueta T3 a 3,300 px.
  - Codo izquierdo observado `(174.650, 314.450)`: **dentro de la máscara observada**; el T3 correspondiente tiene error 6,130 px y la proyección T3 del codo cae dentro de la máscara observada.
  - Muñecas izquierda y derecha: **ambas dentro de la máscara observada y de la silueta T3**; errores T3 1,345 y 2,768 px.
  - Hombros izquierdo y derecho: observados y T3 dentro de la máscara observada.
  - Recuento de brazos (índices 3–8): `arm_observed_points_outside_observed_mask=1`, `arm_observed_points_outside_t3_silhouette=2`, `arm_t3_points_outside_observed_mask=1`, `arm_t3_points_outside_t3_silhouette=2`. El codo derecho es el único punto observado fuera de la máscara.
- **C3 PASA — separación hombro vs. codo/muñeca.** Los hombros T3 son el mayor error de la cadena: **14,971 px** el izquierdo y **21,680 px** el derecho. Codos: 6,130/4,588 px. Muñecas: 1,345/2,768 px. El hombro observado `(179,4;190,95)` y el T3 `(166,14;197,90)` difieren 13,3 px en x y 7,0 px en y; el derecho difiere 12,0 px en x y 18,1 px en y.
- **C4 PASA — ángulo inicial de abducción.** El vector hombro→codo de T3 se abre hacia fuera **+6,50°** en el lado izquierdo y **−5,44°** en el derecho respecto al observado. La longitud T3 del brazo superior es **110,73 px** frente a **123,59 px** observados a la izquierda, y **110,42 px** frente a **133,22 px** a la derecha.
  - Patrón resultante: los puntos distales (codo/muñeca) están razonablemente alineados en 2D, pero el hombro T3 está más abierto y el brazo superior sale hacia fuera. Esto coincide con la segunda hipótesis: la posición/abducción inicial del hombro en T3 no sigue el vector hombro→codo observado, aunque hay una contribución de la máscara derecha.
  - El codo derecho observado fuera de la máscara, y el codo T3 a 19,1 px de la máscara observada, indican pérdida u oclusión de esa región en la segmentación. El lado derecho tiene por tanto **dos efectos**: hombro/abducción T3 y máscara que no cubre el codo.
  - Los codos T3 caen 2,08/2,58 px fuera de la propia silueta T3; es un detalle de borde del punto de articulación y no explica por sí solo el exceso de brazo.
- **C5 PASA — sin regresiones.** Build RC0; `--tests TODO OK`; selftest RC0 con 54 fotogramas; `MOTOR_T3_PASS`, `MOTOR_RETICULA_IOU_REGIONES PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_REGISTRO_RETICULA_PASS`, `MOTOR_INFERENCIA_MORFOS_PASS`. No se tocó `mask_iou`, la máscara, la pose, el solver, los umbrales ni R1–R6.
- **C6 PENDIENTE — clic real nativo.** No se usó CUA. La pasada queda **5/6**.

La app instalada es `dist/AvatarTrainingSuite.exe`, SHA `56FDD5CC79C599E965D098C3DDC03685066F239C93CAA111B9ABD514FF060FD8`, 1.086.806 B; la anterior `BD1D19F0…` quedó en `dist/AvatarTrainingSuite.exe.viejo67-20270101`. Evidencia: `docs/references/motor_proporciones/t3_rgb_v2/iou_brazos_R1/VERIFICACION_BRAZOS_ARTICULACIONES.json` y copias de `ARTICULACIONES_MASCARA.json`/CSV.

## Resultado y decisión

- **Parte 1 diagnosticada.** No es un fallo global del detector de codo/muñeca: las dos muñecas y el codo izquierdo están dentro de la máscara observada, y los codos/muñecas T3 están a 1,3–6,1 px de sus puntos observados. El problema principal de alineación está en los hombros T3, 15–22 px desplazados, con brazos superiores más cortos y abiertos 5–6,5° hacia afuera.
- **Causa doble en el lado derecho.** El codo derecho observado queda 15,7 px fuera de la máscara observada; su T3 correspondiente también queda fuera (19,1 px). Eso respalda pérdida/oclusión de la región del codo en la segmentación, además del problema de hombro/abducción.
- **Decisión:** no tocar todavía `motor_t3` ni el solver. Antes de corregir la abducción hay que verificar la semántica del punto “hombro” manual frente a la articulación T3 (el centro de la articulación puede no coincidir con el landmark externo) y revisar la máscara/oclusión del codo derecho. El siguiente paso es esa doble comprobación, no un morph de grosor de brazo.
- **Pendiente:** clic físico nativo (6/6). `measurement_fit=false`; R1–R6 no validados; R7 0/368233; T3 NO APROBADO.

## Registro de alcance

- Capa PRODUCTO: diagnóstico de correspondencias de articulaciones; no cambia la pose ni la anatomía. `measurement_fit=false`, R1–R6 no validados, R7 0/368233, T3 NO APROBADO.
- Activo reutilizable o capacidad de usuario: diagnóstico automático de si una articulación cae dentro de la máscara observada y de la silueta T3.
- ¿Se abandonó alguna parte necesaria del flujo? No.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
