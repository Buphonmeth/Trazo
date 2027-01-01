# Reporte — 2026-12-28 — T3-RGB: prueba de engrosamiento circunferencial suave del muslo sobre v02

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama T3-RGB; prueba aceptada por el usuario tras explicar que el volumen de v02 creció sobre todo hacia fuera y el hueco interno apenas cambió.
- **Fase del PLAN_PRODUCTO:** `4` — ensayo experimental en build; T3 NO APROBADO.
- **Historia de usuario:** el usuario plantea que la silueta interna no crece como la externa; confirmado en datos (hueco medio v02 25.76px vs26.24 pose base, área exterior+326px). Se propone un morph de circunferencia ya existente, suave y circunferencial, y usuario dice «perfecto, aplica la prueba».
- **Entrega verificable:** nueva campaña pequeña sobre blend v02 que prueba `measure-thigh-circ-incr` en dosis adicionales acotadas; renders frontales/laterales privados; análisis de hueco interno, bordes exteriores, IoU y guardas R4/R5 acumuladas contra pose original; manifiesto y, si procede, copia experimental nueva en build. No se toca modelo principal/editor/app.
- **Prueba de aceptación técnica:** (1) baseline v02 sellado y mismo rig/pose/cámara; (2) sólo cambia `measure-thigh-circ-incr`; (3) dosis pequeñas prefijadas, incluida una que deje ancho de cadera acumulado≤0.50mm si la sensibilidad se confirma; (4) medir hueco interno por filas y borde exterior; (5) medir R4/R5 acumulados respecto a pose original, no sólo delta local; (6) revisión de suavidad visual y decisión explícita. Si la ganancia de hueco es mínima o hay artefacto, no se promociona.
- **Prueba en la app nativa:** no se toca UI; todo build.
- **Método de medición de precisión:** morph nativos reales de la copia v02; render RGBA Cycles con cámara registrada; métricas de gap por línea central y borde exterior con refs privadas existentes; guardas geométricas R4/R5 de campañas previas acumuladas a pose original. Sin IA ni nueva segmentación.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; UI bloqueada.
- **Porcentaje/casos:** todos los valores pequeños de la prueba se publican, incluidos negativos; no hay porcentaje de éxito anatómico. No se elige por un solo número.
- **Herramientas existentes:** candidato experimental v02 SHA`39f8c935…a218`, pose rig limpio v03, proxies y resultados de campañas 1/2, `RESULTADO_CAMPANA_FORMA.json`, máscaras privadas. El campo medial rechazado no se usa.
- **¿Usa relieve/hull/marcas de la elfa?** No. **Marcas2D:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA` tras `tools/check_scope.py`.

## Estado en una línea
`EN_CURSO_PRODUCTO / PRUEBA_CIRCUNFERENCIA_MUSLO_SOBRE_V02 / NO_APLICADO`

## Diseño predeclarado
- Base: `build/campana_forma_tren_inferior_v02/t3_pose_afinada_forma_tren_v02.blend` SHA`39f8c935…a218`, con muslo profundidad bilateral`.529333`, pantorrilla`.366675`, pose afinada. Sólo se suma a `measure-thigh-circ-incr`, actual`.33997`.
- Dosis adicionales a probar: **0, +0.02, +0.03, +0.04, +0.05, +0.06** (máximo final`.39997` aprox.). La sensibilidad previa de primera ronda fue +1.023mm de ancho de cadera por +0.10 del morph; +0.04 sería el mayor candidato previsible dentro de≤0.50mm, pero se medirá, no se asume. No se usarán músculo, cadera, waist ni campo medial.
- Guardas **acumuladas** desde pose original: R4 ancho/profundidad cintura Δ≤0.25mm; R5 ancho cadera Δ≤0.50mm y, si positivo,≤25% del máximo crecimiento de glúteo medio o muslo ancho/profundidad. R2/R3 proxies no deben reducirse. Se exige además que el borde exterior/perfil no tenga artefacto y el hueco interno baje de forma apreciable, no sólo unas décimas de px.
- Medidas de gap: filas470–760, línea central x=256, igual que ensayo medial rechazado. Se publica gap medio/suma/máximo, delta borde exterior y IoU. Se revisará render a la dosis más prometedora y controles.

## Registro de alcance
- `PRODUCTO` en desarrollo: prueba de morph existente en copia de build. No es aplicación ni validación anatómica.

## Ejecución y medición
- `tools/blender_t3_prueba_circunferencia_muslo.py` SHA-256 `54fab97b761995a9a4ceb1091953319b6d9ee1ca872eabd1330fd7c5bf99247e`; `py_compile` OK, Blender5.3 RC0. Parte de v02 SHA`39f8c935…a218` sin modificarlo. Se probaron `measure-thigh-circ-incr` actual`.33997` +0,.02,.03,.04,.05,.06. Geometría `build/prueba_circunferencia_muslo/CAMPANA_FORMA_GEOMETRIA.json` SHA-256 `ff19cc402190f04c81d3b0de9e35c503d88e9fd4ade925b95f911f34155d571e`; renders privados front/lateral por dosis.
- `tools/trazo_evaluar_prueba_circunferencia_muslo.py` SHA-256 `12a7b1d9750af7fece83b26b9fd61777f4b63c6a37e89ebf9ad1cf7b0b25de6f`; resultado `build/prueba_circunferencia_muslo/RESULTADO_PRUEBA_CIRCUNFERENCIA.json` SHA-256 `a50f0fae85799a469af0363e1fa0077d020054fab1d554953f56a6640f8654cf`. Calcula gap filas470–760 (ref.media10.443px,mediana11,suma3039), borde exterior, IoU y guardas R4/R5 **acumuladas frente a pose original**, no sólo delta local.

| Dosis adicional | IoU frontal | IoU lateral | Gap medio px | Reducción media gap | Delta max borde exterior | R4/R5 acumuladas |
|---:|---:|---:|---:|---:|---:|---|
|0 v02|0.74544|0.78483|25.760|—|—|pasa|
|+.02|0.74586|0.78532|25.698|0.07px|1px|pasa/pasa|
|+.03|0.74602|0.78553|25.660|0.10px|1px|pasa/pasa|
|+.04|0.74629|0.78580|25.622|**0.14px**|1px|**pasa/pasa**|
|+.05|0.74656|0.78606|25.564|0.20px|1px|pasa/**FALLA**|
|+.06|0.74685|0.78632|25.480|0.28px|1px|pasa/**FALLA**|

- **R5 acumulada:** +.04 deja ancho cadera +.409mm (≤.50) respecto a pose original, con crecimiento máximo de muslo (ancho/profundidad) ya acumulado+26.452mm y glúteo medio+1.750mm. El crecimiento de cadera es pequeño frente al muslo; pasa. +.05 suma+.512mm y+.06+.614mm, por encima de.50mm; no se reinterpreta la guarda para hacerlos pasar. R4 ancho/profundidad cintura permanece0mm en todas.
- **Resultado:** las dosis +.02–.04 son suaves, sin el festoneado del campo medial manual; IoU sube en ambas vistas pero de forma muy pequeña (~+.00085/+ .00097 a+.04). El **gap interno apenas baja0.14px de media (0.54% relativo;25.76→25.62)**. Incluso dosis que fallan R5 apenas lo reducen0.20–0.28px. El morph circunferencial reparte el crecimiento hacia todo el contorno, sobre todo al exterior; no cierra de forma apreciable el hueco interno. No se promociona ninguna dosis ni se crea nueva copia experimental: **v02 sigue siendo la candidata recomendada**.
- **Lectura para el usuario:** confirma tu explicación. El crecimiento circunferencial suave es fisiológicamente más coherente que empujar sólo la superficie interna, pero este morph concreto no tiene selectividad medial suficiente. Para resolver el hueco habría que diseñar una deformación suave de todo el volumen medial (no un campo x con recorte), o aceptar que el hueco es una diferencia de proporción/forma no cubierta por los controles actuales. No seguir subiendo circunferencia si solo cambia el contorno externo.
- **Integridad:** estado`8c2a3dba…14bec`, candidato aplicado`6246ee2c…d82c`, v02`39f8c935…a218` y plantilla medial sin cambios. La prueba sólo vive en build; no se aplica al editor/app/GLB. T3NOAPROBADO;`measurement_fit=false`;R1–R6 no validados;R7 0/368233.

## Resultado
- **Completada la prueba pedida:** dosis pequeñas de circunferencia real, render, gap, borde exterior, IoU y guardas acumuladas. No recomendada ninguna dosis por beneficio interno despreciable. Se conserva v02. Siguiente paso sólo si el usuario lo pide: campo superficial suave de volumen medial o aceptar el hueco como límite de los morphs y revisar frente morfológico.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
