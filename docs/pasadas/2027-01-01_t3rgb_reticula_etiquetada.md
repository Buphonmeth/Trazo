# Reporte de pasada — 2027-01-01 — Retícula T3 etiquetada por orientación y anclada a vértices

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T10` — ampliación explícita solicitada por el usuario para registrar la retícula por orientación y anclarla al modelo; no cambia el solver de pose ni los gates.
- **Fase del PLAN_PRODUCTO:** `2` — capacidad editable/integrada en desarrollo.
- **Historia de usuario / objetivo anatómico:** «Necesito que los puntos de la retícula estén registrados por frontales, traseros, superiores, inferiores y laterales y anclados al modelo 3D para poder mover el modelo sin complicaciones.»
- **Entrega verificable:** el registro binario de la retícula pasa a v2 con, por cada uno de los 13.380 nodos: normal de superficie, dirección principal (FRONT/BACK/UP/DOWN/LEFT/RIGHT), banderas direccionales y el índice del vértice T3 (kept vertex) al que está anclado. Una función C evalúa esos nodos con la pose/morphs del T3; un CSV y una imagen muestran las categorías y el movimiento.
- **Prueba de aceptación:** cargar el registro v2 y verificar 13.380 anclas únicas contra `motor_t3_eval_kept_pose`; comprobar que todos los nodos tienen orientación; comprobar casos concretos (talón = trasero, punta del pie = frontal, planta = inferior); posar el T3 y comprobar que cada nodo etiquetado coincide con su vértice anclado y que las etiquetas no cambian. Añadir a las pruebas existentes y no alterar las medidas R1–R6 ya calculadas.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** se probará la carga/evaluación en harness C headless; el clic físico en la ventana nativa queda pendiente y no se usará CUA. La app instalada se actualizará por renombrado, sin cerrar la ventana abierta.
- **Método de medición de precisión (obligatorio si `BASE_ANATOMICA`):** no aplica.
- **Medidas de la base (obligatoria si `PRODUCTO`):** R1–R6 no validados, R7 0/368233, `measurement_fit=false`, T3 NO APROBADO. Esta pasada no valida anatomía.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6 casos, umbral 6/6:
  1. Registro v2 carga, 13.380 anclas únicas y verificación contra el T3.
  2. Cobertura direccional completa: 13.380 nodos con dirección principal y al menos una bandera; sumas de dirección principal = 13.380.
  3. Casos anatómicos: talón trasero, punta frontal y planta inferior correctos.
  4. Evaluación con pose: cada nodo coincide con su vértice T3, hay movimiento real y la etiqueta principal no cambia.
  5. Tests/selftest existentes pasan y R1–R6 de la retícula no cambian.
  6. Clic real en la ventana nativa.
- **Herramientas existentes que reutilizo:** `tools/trazo_registro_reticula_bin.py`, `motor_registro_reticula.c/.h`, `motor_t3_pose_fit_3d`, `motor_t3_eval_kept_pose`, `motor_registro_reticula_autotest`, harness C y `build_win.py`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No.
- **Integración en el generador (obligatoria si `BASE_ANATOMICA`):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si `BASE_ANATOMICA`):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO — RETÍCULA ETIQUETADA Y ANCLADA AL T3; CLIC NATIVO PENDIENTE`

## Pedido literal del usuario

> «pues se necesita que esten registrados por frontales, traseros, superiores, inferiores y laterales y anclarlos al modelo 3d para poder mover el modelo sin complicaciones. hazlo y me muestras el resultado, no hagas tantas comprobaciones a lo tonto»

## Qué mejora esta pasada

- El registro actual describe secciones y posiciones, pero no guarda la orientación local de cada punto ni un ancla explícita al vértice T3. Esta pasada añade ambos datos y una evaluación que los mueve con la pose y los morphs.
- No se reescribe todavía el emparejamiento retícula-foto ni el solver de pose: primero queda el registro etiquetado y verificado, que es la base que faltaba.

## Verificación

- **C1 PASA — registro v2, anclas y verificación.** [`reticula_modelo_registro.bin`](../../assets/models/motor/reticula_modelo_registro.bin) mide 1.217.776 B, SHA-256 `ba065eb284d33f15…`. El loader v2 lee 13.380 nodos, 13.380 anclas únicas que cubren todos los vértices kept, normales normalizadas y las seis direcciones. La sonda contra el `.bin` del motor dio `geom_err_m=0.000000715`. El metadato v2 está en [RETICULA_MODELO_REGISTRO_V2.json](../references/motor_proporciones/t3_rgb_v2/reticula_etiquetada_R1/RETICULA_MODELO_REGISTRO_V2.json).
- **C2 PASA — cobertura direccional.** Cada nodo tiene una dirección principal y al menos una bandera. Primarias: **3.279 frontales, 1.954 traseros, 1.060 superiores, 1.318 inferiores, 2.884 laterales izquierdos y 2.885 derechos; suma 13.380**. Banderas (un nodo puede tener varias): frontales 5.466, traseras 3.130, superiores 2.691, inferiores 3.200, izquierdas 4.666 y derechas 4.666; 8.783 nodos tienen más de una dirección. Umbral de bandera 0,35.
- **C3 PASA — ejemplos registrados.** Talones `TV05846` y `TV12443`: `BACK`; punta del pie `TV04934` y `TV11552`: `FRONT`; planta `TV06267` y `TV12864`: `DOWN`; punto superior de la cabeza `TV00882`: `UP`; espalda `TV03931`: `BACK`; pecho frontal `TV08473`: `FRONT`; laterales de muslo `TV04313`: `LEFT` y `TV10943`: `RIGHT`. Cada uno guarda su normal y su ancla `anchor_kept`.
- **C4 PASA — el modelo se mueve y el ancla lo sigue.** Con la pose real de la foto de prueba (`motor_t3_pose_fit_3d`), `fitted=1`, `ok=1`, `cam_3d=1`, RMS **14,2799 px**, máximo **36,6575 px**, profundidad 0,65749 rad. `motor_registro_reticula_eval_pose` movió **12.993 de 13.380 nodos**; desplazamiento máximo **0,575271 m**, medio **0,156142 m**. Para los 13.380 nodos, la posición evaluada coincidió con `motor_t3_eval_kept_pose` en el vértice anclado con **error 0,000000 m**; las etiquetas no cambiaron. El nodo que más se movió fue `TV06677` (pie izquierdo, etiqueta principal `DOWN`).
- **C5 PASA — sin regresión.** `--tests TODO OK`; selftest RC0 con `MOTOR_T3_PASS`, `MOTOR_REGISTRO_RETICULA_PASS`, `version=2 anchors=13380` y 54 fotogramas. Las medidas R1–R6 de la retícula conservan exactamente los valores anteriores (R1 0,306785; R2 0,312270; R3 muslo 0,187775; R4 cintura 0,249359; R6 0,013697). El harness de la app que mide la foto escribió `RETICULA_MODELO_MEDIDAS.json` con `registry_version=2` y el bloque `orientation`.
- **C6 PENDIENTE — clic real nativo.** No se usó CUA. La app instalada es [AvatarTrainingSuite.exe](../../dist/AvatarTrainingSuite.exe), SHA-256 `f6ad74f764434465e1741da0ced1341571d6cf46f0118857bea588531b2c8579`, 1.051.460 B; la anterior `2042e86e…` está en `dist/AvatarTrainingSuite.exe.viejo57-20270101`. Resultado de la pasada: **5/6**; el registro y el anclaje quedan verificados, pero no se declara suficiente el criterio de producto hasta la prueba nativa.
- **Nota de fuente.** El `.blend` actual (SHA `4c316949…`) cambió después de la anotación NPZ (SHA de origen `39f2dbf0…`), aunque el `.bin` del motor sigue siendo `75a0b29e…`. No se regeneró la malla ni se cambió la geometría anotada: el registro v2 conserva la fuente de la anotación, registra ambos hashes y la verificación C contra el `.bin` real pasa con 7,15e-7 m. Copia del registro v1 anterior en `build/backup_reticula_etiquetada_20270101/`.
- **Evidencia visual:** [orientaciones](../references/motor_proporciones/t3_rgb_v2/reticula_etiquetada_R1/reticula_orientaciones.png) y [reposo frente a posado](../references/motor_proporciones/t3_rgb_v2/reticula_etiquetada_R1/reticula_anclaje_reposo_posado.png). Resumen y CSV completo: [RETICULA_MODELO_ETIQUETADA.json](../references/motor_proporciones/t3_rgb_v2/reticula_etiquetada_R1/RETICULA_MODELO_ETIQUETADA.json) y [RETICULA_MODELO_ETIQUETADA.csv](../references/motor_proporciones/t3_rgb_v2/reticula_etiquetada_R1/RETICULA_MODELO_ETIQUETADA.csv).

## Resultado y decisión

- **Resultado:** la retícula T3 queda registrada por orientación (normal, dirección principal y banderas) y anclada por índice al vértice T3 que la mueve. El anclaje se comprobó con una pose real y con las etiquetas conservadas; la app carga el registro v2 y lo incluye en su salida de medidas. La pasada queda **5/6** por C6.
- **Decisión:** este resultado es la base de datos que faltaba, no el emparejamiento retícula-foto. El siguiente paso es usar estas etiquetas y anclas en el cotejo con la retícula observada, respetando frente/espalda/arriba/abajo/lados y visibilidad; todavía no se ha reescrito ese emparejamiento ni el solver. No se tocan umbrales, pesos ni gates.

## Registro de alcance

- Capa PRODUCTO: estructura de datos y verificación del motor; no cambia la aceptación de pose ni la validación anatómica. `measurement_fit=false`, R1–R6 no validados, R7 0/368233, T3 NO APROBADO.
- Activo reutilizable o capacidad de usuario: retícula T3 con orientación y anclaje a vértice para usarla en el emparejamiento y en el posado.
- ¿Se abandonó alguna parte necesaria del flujo? No.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
