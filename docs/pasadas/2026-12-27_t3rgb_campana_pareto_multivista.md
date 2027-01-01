# Reporte — 2026-12-27 — Campaña Pareto multivista con medición única por geometría

> **ALCANCE CORREGIDO 2026-12-27:** este JSON es el frente del **modelo analítico restringido** de diez claves mamarias, no de la malla aplicada completa. La auditoría posterior contra los vértices Blender reales (`2026-12-27_t3rgb_validacion_pareto_malla_real.md`, `build/validacion_pareto_malla_real/AUDITORIA_PARETO_MALLA_REAL.json`) encontró 36 morphs activos ajenos omitidos y el modificador `MASK`; en la malla visible real sólo `679` y `658` mejoran ambos objetivos en train y holdout. Las frases siguientes «geometría aplicada actual» y «los9 mejoran» valen sólo dentro de ese modelo restringido, no como validación del activo. El JSON se conserva sin reescribir como historial de la campaña. No usar sus dosis para aplicar sin corregir el evaluador.

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — cotejo 3D↔2D del motor de proporciones; se amplía el registro de búsqueda inversa experimental, sin abrir T4 ni declarar producto terminado.
- **Fase del PLAN_PRODUCTO:** `3` — motor de proporciones y variante editable en desarrollo.
- **Historia de usuario / objetivo anatómico:** «Quiero que una sola campaña evaluada contra las observaciones ya existentes explore el frente de compromiso entre vista lateral y frontal, incluidos todos los controles geométricos disponibles, sin volver a medir la referencia ni repetir la misma geometría en cada objetivo.» Pedido literal: «amplia la campaña pareto para que no estes midiendo muchas veces».
- **Entrega verificable:** campaña automática y determinista en `tools/trazo_campana_multivista_auto.py`; un JSON de campaña con controles10, frente no dominado real, métricas laterales/frontales train y holdout, trazas de presupuesto, caché de geometrías y SHA de observaciones. Se ejecuta una vez mediante el despachador del Laboratorio. No se aplica ninguna dosis al estado del modelo.
- **Prueba de aceptación:** (1) el mismo vector de dosis se evalúa una vez y alimenta ambos objetivos y la salida; (2) el frente contiene sólo propuestas mutuamente no dominadas y ninguna domina a otra del frente; (3) baseline está en el archivo; (4) ejecución por launcher termina con código0 aunque el resultado experimental sea no aplicable; (5) SHA del estado del modelo no cambia; (6) pruebas de dominancia, caché y determinismo pasan.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** se usa la acción existente `campana_multivista` del despachador que lee el Laboratorio; no se cambia la UI nativa ni se afirma un clic CUA. La prueba es CLI del mismo motor y del despachador; sigue siendo prototipo externo en desarrollo, no suficiencia de producto.
- **Método de medición de precisión:** mismas observaciones y registros geométricos ya usados por la campaña anterior: 41 filas laterales de borde anterior y 31 filas frontales de relieve regional mamario; raster de triángulos T3 reales, atlas de regiones puras y render ortográfico. Una evaluación de dosis rasteriza lateral y frontal una vez. No hay IA en la búsqueda ni nueva segmentación. Las máscaras/observaciones 2D no son verdad anatómica independiente. Sin umbral de aceptación estética o anatómica; se publica el frente y no se autoaplica.
- **Medidas de la base:** T3 sigue NO APROBADO; `measurement_fit=false`, R1–R6 no validados y R7 0/368233. La campaña no modifica el activo ni textos de aprobación.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6/6 pruebas técnicas listadas arriba; no es porcentaje de mejora anatómica. Cualquier propuesta sigue siendo experimental.
- **Herramientas existentes que reutilizo:** `trazo_campana_multivista_auto.py`, `MallaT3`, `AJUSTE_GEOMETRICO_APP_ULTIMO.json`, `OBJETIVO_FRONTAL_MAMA_REGIONAL.json`, `OBJETIVO_MULTIVISTA_FRONTAL_LATERAL.json`, `T3_GEOMETRIA_MAMAS_NATIVE.npz`, `T3_GEOMETRIA_MAMAS_CANDIDATE.npz`, `ATLAS_REGIONES_T3.npz`, claves locales y `trazo_laboratorio_acciones.py`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No. Usa únicamente observaciones y geometría 3D del desarrollo T3 ya registradas; no toca referencias, marcas ni originales.
- **Marcas 2D — prioridad y estado:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea
`EN_CURSO_PRODUCTO / EXPERIMENTO_DE_REGISTRO_Y_BUSQUEDA / NO_APLICADO`

## Límites declarados antes de medir
- Los objetivos serán dos pérdidas de ajuste (lateral y frontal) calculadas contra las mismas observaciones 2D. El frente no dominado no es aprobación anatómica ni criterio de aceptación.
- Se amplían los controles a los diez parámetros geométricos que forman la malla evaluada en esta campaña: cinco nativos mamarios, radial y cuatro modos locales. Los demás morphs del editor no forman parte de la geometría NPZ de esta búsqueda y no se finge que se hayan explorado.
- La validación por filas alternas es diagnóstica y no un holdout de identidad, pose o referencia independiente. No se elige un ganador único ocultando el compromiso lateral/frontal.
- No se aplican dosis, no se regeneran pesos, no se crean claves y no se vuelve a medir la foto. Se usa la cache por vector de dosis y cada vector se rasteriza una sola vez.

## Registro de alcance
- `PRODUCTO` en desarrollo: mejora el motor de búsqueda y su registro reproducible; no cambia el activo T3 ni pretende ser entrega nativa completa.
- Se abandonó alguna parte necesaria del flujo? No; no se toca vestido, marcas ni aprobación. La entrega se limita al banco de cotejo experimental expresamente pedido.

## Cambio ejecutado
- Reescrito `tools/trazo_campana_multivista_auto.py` SHA-256 `9a900e30031922841b7721055e5ebe316c0506eb008ff6e9c50055642a74d917`. Ya no maximiza una suma escalar de cuatro modos locales: evalúa simultáneamente **10 controles** (5 nativos mamarios, radial, 4 locales) con cota [0,1], guarda los dos errores de train sin agregarlos y obtiene el **frente no dominado** del archivo evaluado mediante NSGA-II (SBX, mutación polinómica, elitismo y crowding; pop.56, 12 generaciones, semilla20261227). Cada propuesta conserva sus dosis, ambos objetivos, métricas de todas las filas y holdout.
- La medición se hace una sola vez por vector de dosis: una geometría alimenta la proyección lateral y la frontal; la clave de caché es el vector redondeado a12 decimales. La relectura final del inicio comprobó que devolvía el mismo id sin añadir rasterizados. No se mide una referencia nueva, no se rehace máscara y no hay IA en la búsqueda. El archivo conserva las726 geometrías únicas con sus objetivos para auditoría; el `--self-test` cubre dominancia, ordenación, crowding, límites de la variación y repetibilidad de los operadores.
- La salida es un archivo nuevo `forward_senos/CAMPANA_PARETO_MULTIVISTA_ULTIMA.json`, sin sobrescribir la campaña escalar anterior. La acción del launcher `campana_multivista` ejecuta este motor; una campaña terminada devuelve código0 aunque no proceda aplicar ninguna dosis. No se tocó el estado, el candidato, la app ni los datos de observación.

## Verificación ejecutada
- `python -X utf8 tools/trazo_campana_multivista_auto.py --self-test` → `SELF_TEST_PARETO OK`; `py_compile` del motor → OK.
- Ejecución real **una vez** por el despachador común: `python -X utf8 tools/trazo_laboratorio_acciones.py campana_multivista`, `TRAZO_NO_DESKTOP_NOTIFY=1`. Resultado `LAUNCHER_RC=0`; `LAB_ESTADO.json`: `last_action=campana_multivista`, `status=TERMINADO_OK`, `returncode=0`, `elapsed_s=80.04`. La campaña informó78.38s totales, de los que78.33s son su presupuesto interno.
- Resultado: `forward_senos/CAMPANA_PARETO_MULTIVISTA_ULTIMA.json` SHA-256 `0a8420f0d471254d7ea48e28e51416c59ff8a489abd7f5e9771bbffba5455070`. El estado del editor antes y después es `8c2a3dba2a506f29b51bdedd4da8133246c59b0bf76ae358b92156b6caf14bec`; `aplicado=false`, `modelo_y_estado_sin_cambios=true`, `frente_sin_dominadas_entre_si=true`, `cache_comprobada=true`.
- Presupuesto de la única campaña: **726 geometrías únicas** para **729 peticiones** de dosis; 3 peticiones reutilizadas de caché, una de ellas la relectura deliberada del inicio. Se rasterizó una vez cada vista por geometría única. El frente de9 puntos se extrajo del conjunto completo de726, no sólo de la última generación.
- Línea de base recomputada con el **modelo analítico de diez claves mamarias** (radial0.55, nativos5 incluido `breast-dist-decr`0.4): lateral train **7.0202px**, frontal train **9.2811px**; lateral todas **6.7160px**, máximo17.6391; relieve frontal todas **9.3603px**, máximo15.0485; holdout filas alternas lateral6.3810px, frontal9.4415px. Las métricas «todas» coinciden con las de la campaña escalar previa, comprobación de que la ampliación reproduce **ese modelo**; la campaña previa usaba una suma escalar y no publicaba la partición train de esos mismos datos. Como se corrige arriba, no es la silueta completa del blend aplicado: allí el inicio visible real es19.9760/14.8321px train.

| id archivo | lateral train px↓ | relieve frontal train px↓ | lateral todas px | relieve frontal todas px | lateral holdout px | relieve frontal holdout px |
|---:|---:|---:|---:|---:|---:|---:|
| 671 | 4.4876 | 8.9158 | 4.2261 | 8.9738 | 3.9330 | 9.0334 |
| 594 | 4.5155 | 8.7529 | 4.2326 | 8.8155 | 3.9136 | 8.8797 |
| 679 | 4.5544 | 8.7280 | 4.3006 | 8.8016 | 4.0167 | 8.8771 |
| 700 | 4.6228 | 8.6045 | 4.3212 | 8.6706 | 3.9799 | 8.7383 |
| 674 | 4.6461 | 8.4480 | 4.3467 | 8.5175 | 4.0084 | 8.5887 |
| 685 | 5.0808 | 8.4222 | 4.8125 | 8.4742 | 4.5136 | 8.5276 |
| 690 | 5.0988 | 8.4214 | 4.8288 | 8.4723 | 4.5280 | 8.5246 |
| 673 | 5.1390 | 8.4022 | 4.8483 | 8.4530 | 4.5230 | 8.5051 |
| 658 | 5.1814 | 8.3185 | 4.9104 | 8.3748 | 4.6087 | 8.4325 |

- **Lectura del frente analítico restringido:** ningún punto domina a otro en las dos pérdidas de train. Los9 puntos mejoran simultáneamente ambos errores de train y ambos de holdout **dentro de ese modelo restringido**, pero no hay ganador único: 671 reduce más el lateral con peor relieve frontal; 658 reduce más el frontal con peor lateral. Los9 exploran radial bajo (0–0.0722 frente a0.55 inicial). Como corrige la auditoría real, esos9 no son el frente de la malla visible aplicada: allí sólo679 y658 mejoran ambos train y holdout, y el frente empírico entre las10 es679,685,690,658. No aplicar dosis desde este JSON restringido.
- Las9 propuestas son experimentales y **ninguna se aplicó**. El frente es sólo el frente del archivo finito de726 geometrías; no demuestra optimalidad global, identificabilidad de dosis ni validez anatómica. La geometría NPZ no contiene los demás morphs del editor y no se simularon. Holdout por filas pares/impares de las mismas dos vistas no es independencia de pose, cámara, referencia o identidad.
- **Corrección de vigencia asociada:** la cifra5.4989px de la fila P0 del estado se midió con una evaluación que omitía la dosis radial0.55 realmente aplicada; no describe la geometría aplicada y queda marcada como no comparable en `ESTADO_ACTUAL.md`. La línea base válida de la geometría actual es6.7160px lateral todas (7.0202 train). No se tocó el modelo al corregir la etiqueta. Sigue sin haber umbral de aceptación satisfecho ni clic CUA; no se declara suficiencia nativa.

## Resultado y decisión
- **Aplicado:** motor de campaña y registro; launcher en `TERMINADO_OK`. **No aplicado:** dosis, geometría candidata, estado del editor, app.
- **Entrega reutilizable:** frente no dominado y archivo completo de evaluaciones en un JSON con hashes de entradas. Sirve para elegir por compromiso lateral/frontal o iniciar otra validación; no constituye aceptación automática.
- **Límites pendientes:** holdout independiente de otra referencia/vista, validar en geometría aplicada y render real, conectar decisión de propuesta al editor/app y mantener la etiqueta NO APROBADO. `measurement_fit=false`; R1–R6 no validados; R7 0/368233.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
