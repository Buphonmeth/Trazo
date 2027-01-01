# Reporte — 2026-12-30 — T3-RGB: medir la foto con un solo botón

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — simplificar la pantalla de foto para que la cadena C se ejecute con una sola acción después de elegir la imagen.
- **Fase del PLAN_PRODUCTO:** `4` — pose, export y comprobación externa.
- **Historia de usuario:** «entonces la aplicacion ya no funciona simplemente selecionando una foto y un boton?».
- **Entrega verificable:** tras elegir una foto, un único botón primario «Medir esta foto» ejecuta la cadena C completa: alinear T3, crear retícula, medir triángulos y estimar la propuesta. El resultado se muestra en el panel sin exigir cuatro clics. La propuesta solo se aplica si existe y el usuario pulsa la acción explícita de aplicación en memoria. El esqueleto de 15 puntos sigue siendo ajustable y reiniciable, pero no es requisito para probar el flujo. Las opciones de investigación y el método manual antiguo siguen en «Opciones avanzadas».
- **Prueba de aceptación:** (1) compilación RC0; (2) la pantalla con foto muestra un solo botón principal «Medir esta foto», además de las acciones de cabecera y avanzadas; (3) una pulsación ejecuta las cuatro etapas C y deja el resultado o la abstención visible; (4) la medición no se pierde al estimar si la retícula ya existe; (5) no se fuerza el umbral de calidad ni se inventa una propuesta; (6) selftest y hashes canónicos intactos. 6/6 casos definidos antes de editar.
- **Prueba en la app nativa:** preview headless con clic simulado sobre la app renderizada y el motor C real; selftest de consola. No habrá clic humano real ni CUA.
- **Método de medición:** inspección del layout, simulación de pulsación/soltura en el renderizador headless, estados y números del motor, selftest y hashes.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; candidato y estado intactos.
- **Herramientas existentes que reutilizo:** `screens_photo.c`, motores C ya integrados, preview headless, selftest y `build_win.py`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No aplica: PRODUCTO.
- **Integración en el generador (obligatoria si BASE_ANATOMICA):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si BASE_ANATOMICA):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO`

## Pedido literal del usuario

> entonces la aplicacion ya no funciona simplemente selecionando una foto y un boton?

## Qué herramienta/producto mejora esta pasada

La pasada anterior quitó duplicados y ordenó la pantalla, pero dejó la cadena repartida en cinco acciones. El usuario quiere el caso normal de uso: elegir la foto y pulsar una vez para medir. Se conserva la trazabilidad técnica, no se cambia el motor ni las puertas de calidad.

## Punto de partida

- La pantalla actual tiene los pasos 1 Foto/esqueleto, 2 Alinear T3, 3 Retícula, 4 Medir, 5 Proponer/validar. La cadena C se ejecuta con 4 pulsaciones.
- `motor_medida_app` y `motor_inferencia_app` reconstruyen la retícula aunque ya exista, lo que puede borrar la medición previa.
- La app instalada es `7db4013b…`; candidato `68704706…` y estado `35d29a8a…`.

## Cambio único

- Añadir un botón principal «Medir esta foto» que ejecute la cadena completa y resuma el resultado.
- Simplificar el panel principal para que no pida recorrer cinco etapas; el esqueleto ajustable y lo avanzado no desaparecen.
- Reutilizar la retícula ya construida en la misma foto durante la medición y la estimación, sin tocar los solvers ni los umbrales.
- No se toca el candidato, el estado ni los scripts activos.

## Verificación

### Si PRODUCTO
- [x] Compilación RC0: preview RC0, app RC0, selftest RC0 y `--tests` en `TODO OK`.
- [x] Un botón principal «Medir esta foto»: el panel con foto muestra un único CTA de medición, de 46 px, y «Cambiar foto» en la cabecera; el resto queda en «Opciones avanzadas».
- [x] Una pulsación ejecuta pose, retícula, medida y propuesta: un clic simulado en `(1019,242)` lanzó `photo_measure_all` y produjo T3 alineado, retícula, medición y abstención de la propuesta en el mismo resultado.
- [x] Medición conservada al estimar: la captura de resultado mantiene «Medición: 832/5489 triángulos evaluables · contorno 55,23 px · inversiones 0» a la vez que «Sin propuesta: reticula_cobertura_baja». La causa es que medida e inferencia reutilizan la retícula de la misma foto si `g_rc_ready/g_pose_rc_valid/path` coinciden.
- [x] Puerta de calidad y abstención honestas: la retícula de la demo no pasa (cobertura 12,9 %, IoU 0,392) y la app lo dice; no se forzó el umbral, no se inventó propuesta y no se mostró «Aplicar» sin propuesta válida.
- [x] Selftest y hashes canónicos: `MOTOR_T3_PASS`, `MOTOR_REFINA_POSE_PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_MEDIDA_TRIANGULOS_PASS`, `MOTOR_INFERENCIA_MORFOS_PASS`, `selftest OK: 54 fotogramas, 1520x1000, 1520.0 dp`; candidato `68704706…` y estado `35d29a8a…` intactos.

### Si BASE_ANATOMICA
- No aplica.

Capturas, rutas y valores medidos (no solo impresiones):

- Antes: flujo de cinco pasos; 4 pulsaciones para alinear, crear retícula, medir y estimar.
- Después: con foto, un CTA principal «Medir esta foto» (46 px) y una sola pulsación. El panel queda en dos bloques: «MEDIR LA FOTO» y «RESULTADO»; no hay botones de etapa. La ruta avanzada conserva ajuste manual, método Python anterior, diagnóstico y «Aplicar propuesta (solo en memoria)» cuando exista una propuesta.
- Resultado del clic único en la demo: T3 3D alineado con error medio 14,96 px y máximo 19,24 px; retícula de 6208 vértices/5489 triángulos con cobertura 12,9 % e IoU 0,392; medición de 832/5489 triángulos evaluables, contorno 55,23 px, 0 inversiones; sin propuesta por `reticula_cobertura_baja (12,9 % < 75,0 %)`. La medición permaneció visible tras estimar.
- `screens_photo.c` (`e6da74ce…`, 68.997 bytes): `photo_measure_all` centraliza la cadena y las funciones de medida e inferencia reutilizan la retícula ya construida de la misma foto. `menu.c` (`ac522634…`) actualiza la pista de estado. `app.c` y los solvers no cambian en este pase.
- Regresión o fallo residual: el ejemplo integrado sigue sin superar la puerta de retícula, así que no se ejercitó el botón «Aplicar propuesta» con una propuesta válida; no se tocaron los umbrales. No hubo clic humano real ni CUA: el clic fue simulado en el renderizador headless.

## Resultado y decisión

- Qué queda aplicado y pendiente: flujo de un botón en `screens_photo.c`, app instalada `14946d99…` (935.211 bytes); versión anterior `7db4013b…` en `.viejo28-20261230`. Pendiente: clic humano real y una foto que supere la retícula para comprobar «Aplicar propuesta» con una propuesta real.
- **Porcentaje de éxito medido:** 6/6 comprobaciones definidas; `--preview` RC0, `--app --selftest` RC0 y `--tests` en `TODO OK`. El clic único completó pose, retícula, medida y estimación/abstención, y conservó la medida.
- **Decisión de pulido o avance:** se cierra la simplificación pedida; el caso normal es ahora elegir foto y pulsar una vez. No se amplía el alcance ni se toca el solver. La siguiente prueba debe ser humana.
- ¿Avanza la fase? no: sigue la fase 4; T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- Siguiente paso: abrir la app instalada, elegir una foto real y pulsar «Medir esta foto»; revisar el resultado y, si hay propuesta, la confirmación en memoria.
- ¿Necesita revisión/aprobación del usuario? Sí para aceptar el nuevo flujo visual.
- `docs/ESTADO_ACTUAL.md` actualizado: sí, fila nueva tras la del flujo por pasos.

## Registro de alcance

- Capa PRODUCTO: simplificación de la UI que ya usa el motor C; no es desviación.
- Capacidad disponible: una sola acción de medición tras elegir la foto; sin clic real todavía.
- No se abandona ninguna parte del flujo; no se añaden referencias ni se cambia la base.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
