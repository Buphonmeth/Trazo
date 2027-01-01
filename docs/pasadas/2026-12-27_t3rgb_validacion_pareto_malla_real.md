# Reporte — 2026-12-27 — Validación del frente Pareto contra la malla Blender evaluada

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — cotejo 3D↔2D y validación de la variante editable; no se abre T4 ni se declara modelo aprobado.
- **Fase del PLAN_PRODUCTO:** `3` — motor de proporciones y variante experimental.
- **Historia de usuario / objetivo anatómico:** después de la campaña Pareto pedida, el usuario dice «continua». Se contrasta el resultado con la geometría realmente evaluada por Blender en la copia aplicada, sin confundir la geometría de diez claves del motor NPZ con el modelo entero que tiene otros morphs activos.
- **Entrega verificable:** nueva auditoría reproducible en `tools/blender_t3_validar_pareto.py` y `tools/trazo_auditar_pareto_multivista.py`; vértices reales exportados de la copia aplicada para el inicio y las9 propuestas; comparación con la geometría analítica de la campaña, métricas raster desde vértices Blender, hashes y registro. No se modifica ni se guarda el blend.
- **Prueba de aceptación técnica:** (1) SHA del blend aplicado y del estado del editor no cambian; (2) el blend se lee con Blender5.3 y se obtienen19 158 vértices evaluados por caso; (3) las10 poseen sus valores de las diez claves iguales a la propuesta/estado y el resto de claves permanece en los valores aplicados; (4) la diferencia de coordenadas Blender menos predicción NPZ se publica en vez de ocultarse; (5) se recalculan lateral/frontal con los vértices reales y se comparan con la campaña; (6) no se aplica ninguna dosis. Se acepta la auditoría por completitud técnica, no por ser favorable ni por bajar una cifra.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** no se toca ni se declara prueba de interfaz nativa. Se leerá la copia candidata aplicada actualmente por Blender en modo background; la auditoría es de núcleo experimental, no de suficiencia `PRODUCTO`. Cualquier clic CUA queda pendiente.
- **Método de medición de precisión:** malla evaluada real de Blender5.3 (`obj.evaluated_get`, mundo,19 158 vértices, triángulos reales36 972); proyección lateral y-z y frontal x-z con el mismo atlas de regiones puras; observaciones 2D ya registradas de41 filas laterales y61 frontales, sin nueva segmentación. Se separa el efecto de los diez controles del fondo de morphs no mamarios ya activos. IA: ninguna en la auditoría.
- **Medidas de la base:** T3 sigue NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. La auditoría no cambia esas etiquetas.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6/6 controles técnicos (1 inicio+9 propuestas evaluados, sin escritura del blend, trazabilidad de hashes, matriz de coordenadas, métricas reales y correspondencia de claves). El porcentaje no mide acierto anatómico ni mejora.
- **Herramientas existentes que reutilizo:** copia aplicada `trazo_t3_editor_custom_candidate.blend` (SHA`6246ee2c…d82c`), `trazo_campana_multivista_auto.py`, geometría nativa/atlas/observaciones, `ESTADO_ACTUAL.md`, despachador solo si hace falta. El script de auditoría no reescribe la campaña.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No. Sólo malla T3 de desarrollo y observaciones privadas ya registradas.
- **Marcas 2D — prioridad y estado:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA` tras ejecutar `tools/check_scope.py`.

## Estado en una línea
`EN_CURSO_PRODUCTO / AUDITORIA_GEOMETRIA_REAL_EN_COPIA / SIN_APLICAR`

## Punto de partida y límites conocidos antes de medir
- La campaña anterior evaluó `MallaT3` analítico con diez dosis mamarias sobre `basis_xyz_m` de T3, no el blend aplicado completo. El estado tiene otros morphs activos ajenos a esas diez claves. No se asume que «coincidan»: esta pasada mide la diferencia.
- La copia aplicada actual contiene las ediciones y las90 claves. Para evaluar una propuesta se cambian sólo los diez sliders mamarios de la copia en memoria a los valores del frente; se conservan todos los demás sliders del estado aplicado y no se llama a guardar.
- La malla real Blender incluye el efecto aditivo de las claves; si la predicción NPZ omitía morphs activos, las métricas reales podrían diferir. Que un frente sea no dominado dentro del modelo analítico no garantiza que siga siéndolo en la malla real. Esta pasada cuantifica y no autoaplica ni reelige en silencio.
- No se mide anatomía ni se declara aprobada la propuesta. No se repite segmentación ni IA.

## Registro de alcance
- `PRODUCTO` en desarrollo: validación del motor y de su contrato entre geometría de búsqueda y activo real; no es entrega final ni sustituye prueba nativa.
- No se abandona ninguna parte del flujo; R7 y aprobación anatómica siguen pendientes.

## Cambio ejecutado y verificación
- Nuevo `tools/blender_t3_validar_pareto.py` SHA-256 `873e93ee06c15693ad5f3944af52735dd9d6a978ac90b3e1faad9bbb42251083`. Blender5.3 leyó la copia aplicada SHA`6246ee2c…d82c`, fijó en memoria las diez claves de cada caso, mantuvo las otras79 claves (36 con valor activo no nulo ajenas a la campaña) y exportó vértices evaluados. **No guardó el blend** y su SHA no cambió. Blender RC0, 10 casos (inicio+9).
- Nuevo `tools/trazo_auditar_pareto_multivista.py` SHA-256 `802faa4b0a24d4a5f328c07a4190f349dfebfe6af4f21489510ddbf0afa7d1c5`; `py_compile` OK, `--self-test` OK, ejecución RC0. Resultado RAÍZ `build/validacion_pareto_malla_real/AUDITORIA_PARETO_MALLA_REAL.json` SHA-256 `b47374e76807917a8c0669e731e5ad255d4bbea5b458da33acf89f03ec94747a`. Evidencia de vértices `VERTICES_REALES_BLENDER.npz` SHA`705e89efe592bc46bc122d7eac2d89f6774f864bdfb26e767cbb029d971759cc`; manifiesto Blender `VALIDACION_VERTICES_REALES.json` SHA`cdcac0c4768c2946cdb997ad7e1b1f259eb571fab08580953f36ab124b5bea78`. Estado antes/después `8c2a3dba…14bec`, campaña original intacta SHA`0a8420f0…45070`.
- El raster independiente sobre los vértices analíticos reprodujo exactamente las métricas publicadas (diferencia máxima0.0px), de modo que la discrepancia posterior no es del formato de error. Sin embargo, la malla evaluada real no coincide con la analítica:
  - Shape keys completas (19 158 vértices, 36 972 triángulos): el inicio real menos la predicción NPZ tiene RMS por eje **X4.8281mm, Y4.9431mm, Z45.4493mm** y máximo vectorial **73.6887mm**. La geometría analítica de diez claves omite **36 morphs activos ajenos** del estado aplicado.
  - El modificador `Hide helpers` (`MASK`) deja **13 380 vértices y 26 756 triángulos** visibles para render, frente a19 158/36 972 de los datos. El mapa visible→original es exacto (distancia0, biyección). En la malla visible quedan3844 triángulos puros de torso frente a7078 del atlas analítico. Se puntuaron ambas variantes reales, sin inventar correspondencias.
  - Cambio propuesta menos cambio previsto (shape keys completas, referencia inicio): RMS vectorial≈0.07mm pero máximo vectorial3.17–3.64mm y638–664 vértices con discrepancia>0.1mm. No se oculta ni se atribuye sin prueba; el origen fino de esa no aditividad queda pendiente. Las métricas de evaluación siguientes usan directamente los vértices reales y no dependen de ese delta.
- **Inicio con malla visible (la que renderiza Blender):** lateral train **19.9760px**, relieve frontal train **14.8321px**; holdout19.6876/15.0702; todas19.8358/14.9497. Frente a lo publicado por la campaña analítica (train7.0202/9.2811; todas6.7160/9.3603), el modelo NPZ no representa la silueta aplicada. La malla completa sin MASK da inicio train22.1099/13.4124 y no se usa como silueta de render porque contiene geometría auxiliar oculta.

| id | campaña train L/F px | real visible train L/F px | real visible holdout L/F px | real visible todas L/F px |
|---:|---:|---:|---:|---:|
| inicio | 7.0202 / 9.2811 | 19.9760 / 14.8321 | 19.6876 / 15.0702 | 19.8358 / 14.9497 |
| 671 | 4.4876 / 8.9158 | 18.2761 / 15.2833 | 17.8811 / 15.5503 | 18.0845 / 15.4152 |
| 594 | 4.5155 / 8.7529 | 18.2450 / 14.9212 | 18.3338 / 15.1578 | 18.2884 / 15.0380 |
| 679 | 4.5544 / 8.7280 | 18.3001 / 14.7860 | 17.9626 / 15.0447 | 18.1362 / 14.9138 |
| 700 | 4.6228 / 8.6045 | 18.9369 / 15.3026 | 18.6160 / 15.5705 | 18.7810 / 15.4349 |
| 674 | 4.6461 / 8.4480 | 17.8342 / 15.3026 | 17.4841 / 15.5705 | 17.6643 / 15.4349 |
| 685 | 5.0808 / 8.4222 | 17.3334 / 15.1885 | 17.0518 / 15.4768 | 17.1966 / 15.3310 |
| 690 | 5.0988 / 8.4214 | 17.9933 / 14.8096 | 17.7697 / 15.1230 | 17.8846 / 14.9645 |
| 673 | 5.1390 / 8.4022 | 18.6509 / 14.8329 | 18.4325 / 15.1477 | 18.5447 / 14.9886 |
| 658 | 5.1814 / 8.3185 | 18.4191 / 14.7306 | 17.9830 / 15.0661 | 18.2077 / 14.8965 |

- **Frente real visible entre las10 geometrías exportadas:** `679`, `685`, `690`, `658`. Sólo `679` y `658` mejoran a la vez lateral y frontal en train y en holdout visible frente al inicio. `685` es el menor lateral real pero empeora frontal. La lista es sólo el frente empírico entre las10 ya probadas; no es frente global.
- **Consecuencia:** la afirmación anterior de que las9 propuestas mejoraban ambos errores en la geometría aplicada queda **REFUTADA para la malla visible real**. Sólo se sostiene en el modelo analítico restringido de diez claves. Se conservan ambos registros: la campaña como resultado de su modelo y esta auditoría como corrección de alcance. No se parchean métricas ni se elige/aplica una propuesta.

## Resultado y decisión
- **Completado:** contraste independiente con la malla Blender evaluada, doble export completo/visible, métricas reales, dominancia real entre las10 y hashes.
- **No completado:** campaña corregida con base y deltas de la malla real, render RGB/alfa, comparación con nueva referencia independiente, aprobación anatómica o clic nativo. El siguiente paso técnico es construir el evaluador con la geometría activa completa/visible y repetir una única campaña; antes, no usar el frente analítico para aplicar dosis.
- **Aplicado:** sólo scripts y evidencia de auditoría. **No aplicado:** ninguna dosis; estado y blend aplicado intactos.
- 2/2 scripts ejecutados OK; controles técnicos de integridad completados. No hay porcentaje de acierto anatómico ni umbral de calidad superado. T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
