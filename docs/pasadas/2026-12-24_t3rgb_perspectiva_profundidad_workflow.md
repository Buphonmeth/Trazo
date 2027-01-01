# Reporte de pasada — 2026-12-24 — T3-RGB: corrección de escala por profundidad en el workflow

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — rama B T3-RGB; añadir la corrección de escala por profundidad de las medidas observadas al flujo de pose 07 de la app, antes de comparaciones/alineación/inversión.
- **Fase del PLAN_PRODUCTO:** `3` — estimador de proporciones sobre verdad sintética (apoyo técnico de la rama T3-RGB).
- **Historia de usuario / objetivo:** «La app debe tener en cuenta que lo que está más lejos se ve más pequeño; calcula dónde va mejor y agrégalo al workflow.»
- **Entrega verificable:** `tools/trazo_correccion_perspectiva.py`; resultado `t3_rgb_v2/perspectiva_R1/PERSPECTIVA_07.json` y resumen; acción `perspectiva_07` en el despachador del Laboratorio y paso del flujo `pose_workflow07`; botón/estado en la app nativa; app compilada.
- **Prueba de aceptación (PEP-1–PEP-7):**
  - PEP-1: usar el pointmap de CP1-07 (profundidad por píxel), la máscara Sapiens2, el torso y las anchuras BODY2 ya calculadas de la pose 07; no inventar profundidad.
  - PEP-2: calcular `factor_p = z_p / z_torso`, donde `z_p` es la mediana de profundidad de la clase dentro de una ventana local alrededor del punto de medición BODY2 (fallback: mediana de la clase) y `z_torso` la mediana de la clase Torso. Un factor >1 restaura una parte más lejana; <1 reduce una parte más cercana.
  - PEP-3: guardar por parte el ancho original, profundidad local, profundidad del torso, factor y ancho corregido `w_orig_norm × factor`; null+motivo si falta algún dato.
  - PEP-4: mantener los originales intactos y etiquetar el resultado como corrección experimental de escala por profundidad, NO validada ni equivalente a verdad 3D; no corrige aún el acortamiento por inclinación.
  - PEP-5: integrar `perspectiva_07` en el workflow de pose justo después de `cp1_07` y antes de `cp2_rigido/cp2_articulado/simetria/informe/review`; añadir botón en Laboratorio y estado/evidencia a `trazo_ui_status.py`.
  - PEP-6: ejecutar la acción desde el despachador de la app y comprobar el JSON, el resumen y que el estado de la app anuncia el resultado sin declarar gate superado.
  - PEP-7: compilar la app; no se declara clic real CUA ni producto validado; T3 sigue NO APROBADO, `measurement_fit=false`, R7 0/368233.
  Se exige 7/7 de ejecución/reporte; si el clic CUA no se hace, se declara pendiente.
- **Prueba en la app nativa:** se añade botón/estado y se compila; el clic real CUA queda pendiente y no se cuenta como aprobado.
- **Método de medición de precisión:** pointmap monocular local Sapiens2 0.4B de CP1-07 (profundidad relativa de cámara), máscara Sapiens2 0.4B seg, RTMW/BODY2 ya guardados. La corrección es de primer orden por profundidad; no usa pointmap como espesor ni como verdad anatómica.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. No cambia ningún gate.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 7/7 técnicos; fallos críticos: usar profundidades inventadas, presentar la corrección como validada o sustituir el original.
- **Herramientas existentes que reutilizo:** `cp1_observacion07_R1/pointmap07.npz`, `ESPESORES_CUERPO_CALIBRADO.json` (BODY2), `trazo_laboratorio_acciones.py`, `trazo_ui_status.py`, `screens_modules.c`, `build_win.py`.
- **¿Usa relieve/hull/marcas/referencias de la elfa?** No.
- **Integración en el generador:** la nueva etapa entrega anchuras observadas corregidas por escala de profundidad para el futuro CP3/CP4; no produce un personaje ni morphs.
- **Marcas 2D — prioridad y estado:** no se tocan marcas 2D; R7 sigue 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_BASE_ANATOMICA`

Solo el usuario puede marcar `APROBADO_POR_USUARIO`. No usar «terminado/completo»
si el flujo de usuario o el activo de base no está probado.

## Pedido literal del usuario

> calcula donde es el momento del workflow de la aplicacionque es mejor para hacer ese calculo y agregalo

## Qué herramienta/producto mejora esta pasada

- Capacidades que faltan: las mediciones BODY2 normalizan por `sqrt(área torso)` pero no corrigen que una parte más lejana se vea más pequeña.
- Opciones presentadas al usuario: no se abrió una alternativa; el usuario pidió calcular el punto correcto e integrar la corrección.

## Punto de partida

- Fase, capa y archivos afectados: workflow de pose 07; `trazo_correccion_perspectiva.py` nuevo; `trazo_laboratorio_acciones.py`, `trazo_ui_status.py`, `screens_modules.c`.
- Escena/archivo base y versión: T3 SHA `d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6`; observación CP1-07 y BODY2 existentes.
- Estado en `docs/ESTADO_ACTUAL.md`: BODY2 70 auditado, solo 3/8 secciones confiables para J lineal; CP2 articulado no supera gate.
- Bloqueo o intento anterior: antes no se aplicaba corrección de profundidad en ningún punto del workflow.

## Cambio único

- Qué se cambia: nueva herramienta de corrección de escala por profundidad, inserida como paso `perspectiva_07` inmediatamente después de `cp1_07` en `pose_workflow07`; botón visible en Laboratorio y estado en UI. Se ejecuta la acción para producir el resultado.
- Qué **no** se toca y por qué: T3, referencias, BODY2 originales, jacobiana, CP2 y gates. No se reescribe la medición ni se afirma validación.
- Parámetros: radio local 6 px alrededor del `snap_point_px` BODY2; `z_torso=mediana de profundidad de la clase 22`; factor `z_p/z_torso`; corrección `w_norm_corregido = w_norm_original × factor`.
- Copia de seguridad/rollback: resultado nuevo en `perspectiva_R1/`; respaldo de la app previa antes de recompilar. Rollback: borrar salida y restaurar exe/respaldo; revertir botón/paso.

## Verificación

### Si `BASE_ANATOMICA`
- [x] Activo que deja esta pasada: informe `PERSPECTIVA_07.json` y etapa integrada; no cambia malla.
- [x] Prueba de forma/calidad y comparación con referencias aplicables: revisión de factores y anchos corregidos; no verdad anatómica.
- [x] Todas las marcas pedidas localizadas y aplicadas a la malla (R7 si aplica): no aplica; R7 sigue 0/368233.
- [x] Inventario de marcas 2D actualizado: sin cambios.
- [x] Cómo se integra en el generador: etapa temprana del workflow de pose 07; falta validar contra 3D y corregir inclinación.
- [x] Limitaciones o fallos residuales: la corrección queda experimental; `right_lower_leg` tiene `side_match=false`; no se validó clic real CUA. No corrige inclinación/segmentación.

Capturas, rutas y valores medidos (no solo impresiones):

- Antes: sin corrección por profundidad en el workflow.
- Después: `tools/trazo_correccion_perspectiva.py` (SHA `637f38a359c84e3ebc5c933b2be8f12d5fe422b264d24665400db8e21aca9b3a`) crea `perspectiva_R1/PERSPECTIVA_07.json` (SHA `39aa69519e9a7a9cc2f8d9e57c26e44bf5b4df8f8e998bee0842136492bad468`) y `RESUMEN_PERSPECTIVA_07.md`. La acción `perspectiva_07` se ejecutó por el despachador del Laboratorio con salida 0, `TERMINADO_OK` y 0,58 s.
- Factores de escala `z_parte/z_torso`: rango 0,91699–1,13149, mediana 1,01851. 8/8 partes corregidas numéricamente, 7/8 con `side_match=true`; `right_lower_leg` queda marcada `side_match falso` y no debe usarse sin revisión. Cuatro partes cambian más del 5 %: `right_upper_arm` +13,1 %, `right_lower_arm` +7,8 %, `left_upper_leg` −8,3 %, `left_lower_leg` −7,2 %.
- Integración: `perspectiva_07` quedó entre `cp1_07` y `cp2_rigido` dentro de `pose_workflow07`; botón «Perspectiva 07» en la pestaña nativa Laboratorio; `trazo_ui_status.py` pasa a 379 campos con `t3rgb_persp07_status=PERSPECTIVA_ESCALA_DEPTH_EXPERIMENTAL_NO_VALIDADA`, `n_corregidas=8` y factores mínimo/máximo.
- App compilada: `dist/AvatarTrainingSuite.exe` 742 974 bytes, SHA `1e77524ab1d6ad5b0ccf857e21fa0733ae691dae4f84ded2b5e503a09fbe26c4`; respaldo previo `build/AvatarTrainingSuite_pre_perspectiva_20261224.exe` SHA `26a286f7…fbc8`. `build_win.py --selftest` = OK, 54 fotogramas. No se hizo clic real CUA sobre el botón.
- Regresión o fallo residual: la corrección es sólo de escala por profundidad (z relativa monocular); no corrige inclinación/foreshortening, oclusión ni errores de segmentación. No sustituye BODY2 originales ni valida pose/forma. En pose07 los anchos BODY2 de brazos derechos ya eran sospechosamente pequeños; el factor no arregla esa fuente de error.

| Parte | Ancho normalizado original | Factor | Ancho corregido | Cambio |
|---|---:|---:|---:|---:|
| `left_upper_arm` | 0,203215 | 1,0023 | 0,203672 | +0,2 % |
| `left_lower_arm` | 0,104267 | 0,9909 | 0,103314 | −0,9 % |
| `right_upper_arm` | 0,023407 | 1,1315 | 0,026485 | +13,1 % |
| `right_lower_arm` | 0,014895 | 1,0784 | 0,016062 | +7,8 % |
| `left_upper_leg` | 0,552191 | 0,9170 | 0,506356 | −8,3 % |
| `left_lower_leg` | 0,317058 | 0,9276 | 0,294101 | −7,2 % |
| `right_upper_leg` | 0,280883 | 1,0377 | 0,291477 | +3,8 % |
| `right_lower_leg` | 0,050006 | 1,0348 | 0,051744 | +3,5 % |

## Resultado y decisión

- Qué queda **realmente** aplicado y qué queda pendiente: calculada e integrada la corrección de escala por profundidad para la observación07 y añadida a la app/flujo. Siguen pendientes validar que la corrección mejore la comparación 07/T3, corregir inclinación y segmentación, resolver pose/cámara, y construir J.
- **Porcentaje de éxito medido:** 7/7 casos técnicos = 100 %; clic real CUA pendiente y expresamente no contado como éxito de producto.
- **Decisión de pulido o avance:** usar esta etapa como preprocesado experimental de anchos observados; no declarar medidas validadas ni reales en centímetros. Es un avance parcial de instrumentación, no desbloquea CP2.
- ¿Avanza la fase? sólo en instrumentación de medición; el cuello de pose y la forma siguen bloqueados.
- Siguiente paso del PLAN_PRODUCTO: aplicar la corrección equivalente a las anchuras del forward T3 (por su propia profundidad de render) y probar si mejora la coherencia con las observaciones; después retomar pose/cámara y J.
- ¿Necesita revisión/aprobación del usuario? No para esta pasada técnica; activo sigue NO APROBADO.
- `docs/ESTADO_ACTUAL.md` actualizado: sí.

## Registro de alcance

- Capa usada: `BASE_ANATOMICA`; instrumentación de medición del activo T3 de desarrollo.
- Activo reutilizable o capacidad de usuario: paso de corrección por profundidad disponible en workflow y app.
- ¿Se abandonó alguna parte necesaria del flujo? No; no se toca relieve/hull/marcas/ropa y se preservan R7 y gates.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
