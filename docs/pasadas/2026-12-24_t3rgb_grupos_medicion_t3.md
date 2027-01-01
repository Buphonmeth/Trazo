# Reporte de pasada — 2026-12-24 — T3-RGB: grupos de medición en copia T3

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — rama B T3-RGB, forward de medidas; se ajusta el operador geométrico para guardar las secciones como vertex groups y reabrir una copia T3. No se cambia el estimador ni se abre otra variante de inversión.
- **Fase del PLAN_PRODUCTO:** `3` — estimador de proporciones sobre verdad sintética (apoyo técnico de la rama T3-RGB).
- **Historia de usuario / objetivo anatómico:** «Quiero que los `vertex_ids` que devuelve el operador existan como grupos `med_*` en un `.blend` de medición guardado y verificado al reabrirlo, sin tocar la fuente.»
- **Entrega verificable:** copia `forward_R1/T3_LIMPIO_MEDICION.blend` con los ocho grupos de sección y `med_torso_anchor`; JSON del operador con sus IDs y recuentos; validación JSON tras reabrir la copia.
- **Prueba de aceptación:** C1 el operador crea los nueve grupos con los IDs que devuelve; C2 cada miembro tiene peso 1.0 y el recuento coincide con el JSON; C3 la copia reabierta conserva 19 158 vértices, 82 shape keys, 163 huesos, 1 UV y la malla; C4 las ocho secciones tienen IDs finitos/únicos y ninguna falta; C5 el SHA de la fuente T3 no cambia; C6 el JSON y la validación se escriben y son legibles. Se exige 6/6.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** no aplica; esta pasada es un operador Blender de desarrollo, no una entrega de interfaz ni de producto.
- **Método de medición de precisión (obligatorio si `BASE_ANATOMICA`):** T3 rigado de desarrollo, malla evaluada con modificadores no ARMATURE ocultos; secciones por pesos >0.35 al hueso, banda central adaptativa percentiles 35–65 y anchura Feret provisional. Los grupos sirven para inspección/medición futura; no son verdad anatómica ni validan R1–R6/R7.
- **Medidas de la base (obligatoria si `PRODUCTO`):** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. No cambia ningún gate.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6/6 casos (C1–C6), umbral 100 % para esta pasada técnica; sin fallo crítico de apertura/estructura.
- **Herramientas existentes que reutilizo:** `tools/blender_forward_t3_medir.py`, la muestra T3 limpia, Blender 5.3, `tools/check_scope.py`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No; sólo el activo T3 de desarrollo y sus pesos de hueso.
- **Integración en el generador (obligatoria si `BASE_ANATOMICA`):** los grupos y la copia permiten auditar las ocho observaciones del forward y preparar la matriz jacobiana para variantes T3 editables; no convierten a T3 en base aprobada.
- **Marcas 2D — prioridad y estado (obligatorio si `BASE_ANATOMICA`):** no se toca la capa de marcas 2D; R7 sigue 0/368233 porque esta pasada no aplica marcas ni textura UV.
- **Resultado de la puerta:** `PASA`.

> Si el resultado es `BLOQUEADO_POR_ALCANCE`, **no se edita nada**. Hay que
> corregir el enfoque o presentar al usuario opciones concretas de alcance.
> `BASE_ANATOMICA` y `PRODUCTO` son capas legítimas e inseparables: la primera
> construye el cuerpo femenino reutilizable con relieve/hull/marcas; la segunda
> entrega el generador editable y vestible. Ninguna se abandona.

## Estado en una línea

`EN_CURSO_BASE_ANATOMICA`

Solo el usuario puede marcar `APROBADO_POR_USUARIO`. No usar «terminado/completo»
si el flujo de usuario o el activo de base no está probado.

## Pedido literal del usuario

> me dijiste que
>
> vertex_ids por sección guardados en el operador: sí;
> creación de grupos med_* en copia de T3: pendiente;
> .blend de medición guardado: pendiente;
> reapertura y verificación: pendiente.

## Qué herramienta/producto mejora esta pasada

- Capacidades que faltan: persistir los IDs de sección en una copia Blender auditable para el forward de medidas.
- Opciones presentadas al usuario (beneficio/coste/riesgo/recomendación) y su decisión: el usuario pidió completar los grupo y el `.blend` pendientes; no se amplía el alcance.

## Punto de partida

- Fase, capa y archivos afectados: forward de medidas T3-RGB; `tools/blender_forward_t3_medir.py`.
- Escena/archivo base y versión: `assets/models/base_t3/trazo_base_t3_v01_rigged.blend`, SHA `d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6`.
- Estado en `docs/ESTADO_ACTUAL.md`: T3 NO APROBADO; `measurement_fit=false`.
- Bloqueo o intento anterior conocido que se evita: el operador ya devolvía `vertex_ids`, pero no persistía grupos ni guardaba copia; no se repite el anuncio sin ejecución.

## Cambio único

- Qué se cambia: el operador devuelve los IDs del torso y crea/llena nueve grupos `med_*`; con `--blend-out` guarda una copia con `save_as_mainfile(copy=True)`. Se añade una verificación Blender de sólo lectura.
- Qué **no** se toca y por qué: fuente T3, malla, rig, UV, shape keys, morphs, app nativa, marcas R7 y gates.
- Parámetros o valores concretos: peso 1.0; grupos `med_upper_arm_L/R`, `med_lower_arm_L/R`, `med_upper_leg_L/R`, `med_lower_leg_L/R`, `med_torso_anchor`.
- Copia de seguridad/rollback: la salida es un archivo nuevo; la fuente no se sobrescribe. Rollback: borrar la copia y el JSON de esta pasada.

## Verificación

### Si `BASE_ANATOMICA`
- [x] Activo que deja esta pasada (malla/textura/marcas/morphs/base): copia Blender con los nueve grupos de medición.
- [x] Prueba de forma/calidad y comparación con referencias aplicables: no aplica comparación anatómica; se comprueba integridad estructural y huella de geometría.
- [x] Todas las marcas pedidas localizadas y aplicadas a la malla (R7 si aplica): no aplica; R7 sigue 0/368233.
- [x] Inventario de marcas 2D actualizado: total / aplicadas / pendientes con motivo: sin cambios en esta pasada (no se tocan marcas 2D).
- [x] Cómo se integra en el generador y qué falta para que sea base editable/vestible: los grupos son entrada auditable del forward; falta equivalencia BODY2/jacobiana.
- [x] Limitaciones o fallos residuales: sigue siendo proxy geométrico NO VALIDADO y no equivale aún a BODY2; sólo se midió la T3 limpia, no se ejecutó el barrido de las 70 muestras.

Capturas, rutas y valores medidos (no solo impresiones):

- Antes: el operador sólo escribía el JSON proxy; no había `.blend` de medición.
- Después: ejecutado Blender 5.3.1 sobre T3 fuente. Copia `forward_R1/T3_LIMPIO_MEDICION.blend` (10 585 807 bytes, SHA `c9fe515ae0336bcb8a1d695c82520b3762ca2de80e402eff4cc1616b5d3861aa`), JSON `T3_LIMPIO_MEDICION.operador.json` y validación `VALIDACION_T3_LIMPIO_MEDICION.json` con estado `GRUPOS_MEDICION_VERIFICADOS` y C1–C6 todos verdaderos.
- Reapertura verificada: 19 158 vértices, 18 486 polígonos, 82 shape keys, 163 huesos, 1 UV; huella de geometría `62666931b49dac1d08f090f751f00bd482c359a4607535e9eb12d57f79e9a7da` igual a la registrada por el operador. Grupos e IDs exactos, todos con peso 1.0: `med_upper_arm_L/R` 133/133; `med_lower_arm_L/R` 117/117; `med_upper_leg_L/R` 230/225; `med_lower_leg_L/R` 179/183; `med_torso_anchor` 2 888. Ancla sqrt(área torso) 0,5405384587 m.
- Fuente T3 intacta: SHA `d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6` antes y después.
- Regresión o fallo residual: ninguna en la persistencia de grupos; la equivalencia de los anchos con BODY2 continúa pendiente y no se declara.

## Resultado y decisión

- Qué queda **realmente** aplicado y qué queda pendiente: aplicado y verificado el operador con creación de nueve grupos, `--blend-out`, copia guardada y reapertura; pendientes el barrido de las 70 muestras, la equivalencia BODY2, la jacobiana y el optimizador.
- **Porcentaje de éxito medido:** 6/6 casos = 100 %; fallos críticos: 0.
- **Decisión de pulido o avance:** el ajuste técnico de grupos y copia queda suficiente para esta pasada; no se inventa morph ni se declara validada la medición.
- ¿Avanza la fase? sí, como instrumentación del forward; T3 y los gates no cambian.
- Siguiente paso del PLAN_PRODUCTO: barrido de medición de las 70 muestras con este operador y prueba de equivalencia con BODY2 antes de construir J final.
- ¿Necesita revisión/aprobación del usuario? No para esta pasada técnica; el activo sigue NO APROBADO.
- `docs/ESTADO_ACTUAL.md` actualizado: sí.

## Registro de alcance

- Capa usada (BASE_ANATOMICA/PRODUCTO) y por qué no es una desviación: `BASE_ANATOMICA`; es instrumentación de medición sobre el activo T3 de desarrollo, sin cambiarlo.
- Activo reutilizable o capacidad de usuario que queda disponible: copia T3 con grupos de medición para construir/auditar el forward.
- ¿Se abandonó alguna parte necesaria del flujo (relieve/hull/marcas, integración, ropa, entrada del usuario)? No; no se toca ninguna y se preservan R7 y gates.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
