# Reporte de pasada — 2026-12-22 — Candidato experimental T3 con un morph medido por la app

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T1`/`T2` — aplicar un morph a candidato y medir con la app; no es `T8` ni base aprobada.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «ya necesitamos pruebas del avance de la aplicación porque estamos trabajando a ciegas así que tienes que hacer un modelo siguiendo el protocolo y las mediciones que se generan con nuestra aplicación.» El usuario pide un modelo tangible y mediciones generadas por la app, no otro informe abstracto.
- **Antecedente:** §29 midió targets/basal; §30 probó keys aisladas guiadas por la malla T3 y mostró que `measure-thigh-circ-incr` no movió cintura ni cadera a +.04 (R4/R5 guard OK, R3 proxy ancho muslo +.40 mm). Tolerancia R4 propuesta ≤0.1 mm queda pendiente de aprobación; se usa solo como umbral de cribado experimental para este candidato, no como validación R4/R1–R6.
- **Entrega verificable:** `tools/blender_t3_candidate_v01.py` que carga la T3 fuente, verifica hash, cambia **solo** `measure-thigh-circ-incr` de .35→.50, mide malla-guided antes/después (mismas cotas z de §30), y si pasa cribado guarda copia `assets/models/candidates/t3_morph_v01/` BLEND+GLB; renderiza frente/perfil/espalda; después `tools/trazo_candidate_app_metrics.py` ejecuta el binario nativo `TrazoCompare.exe` contra renders baseline y/o referencias, guarda `docs/references/app_candidate_metrics/` y hoja de contacto; DB/UI/estado enlazan candidato y métricas. Sin tocar T3 canónica, sin R7 ni aprobación.
- **Prueba de aceptación de ejecución (antes de probar):** **7 casos**:
  C1 fuente T3 SHA coincide, copia segura nueva, no se sobrescribe canónica; una única shape key modificada (valor .35→.50) y resto sin cambio; guardar BLEND y GLB reimportable.
  C2 medición malla-guided antes/después con cotas z congeladas §30: cintura ancho/profundidad no debe cambiar más de 0.1 mm (cribado provisional), cadera no debe crecer, muslo debe crecer; si falla, estado RECHAZADO y no se publica como candidato.
  C3 R1–R3 proxies: ancho/proyección busto, glúteo posterior, muslo y pantorrilla medidos antes/después; no debe bajar ninguna propiedad dura no objetivo (busto/glúteo/pantorrilla) más de 0.1 mm; R1–R3/R6 siguen sin validar. R4/R5 guard provisional documentado, no aprobado.
  C4 renders reales frente/perfil/espalda del baseline y candidato; `TrazoCompare.exe` nativo sobre frente/perfil/espalda contra baseline (regresión) y, donde exista referencia compatible, contra referencia; reportar IoU/borde/bandas generados por la app sin reinterpretar ni inventar. Si no hay referencia compatible, se dice; el baseline propio sirve para detectar cambio geométrico, no es verdad de parecido.
  C5 hoja de contacto visible del baseline vs candidato; registro de hashes/rutas; GLB abrible/reimportado al menos por Blender headless.
  C6 estado `CANDIDATO_EXPERIMENTAL / NO APROBADO` en DB/UI/estado; `measurement_fit=false`, R7 0, T8 bloqueado; no se afirma que el modelo sea base final ni que pase R1–R6.
  C7 `check_scope`, compilación/tests/selftest; sin modificar originales.
  Éxito alto ≥90 % (7/7). Si el cribado de cintura/cadera falla, el candidato se marca RECHAZADO y se reporta el fallo; no se cambian umbrales después.
- **Método de medición de precisión:** (a) geometría: malla T3 evaluada, mismas cotas z de §30 (busto1.09513,cintura.97042,cadera.79894,muslo.71320,pantorrilla.40921 m), cluster central/unilateral derecho; repetibilidad 0 de §30; (b) app: `TrazoCompare.exe ref_image model_render report.json` nativo, IoU, borde px mediana/p95, bandas por altura; renders ortográficos 900x1200 ortográficos; sin usar máscaras GT para corregir. No se presenta una comparación de regresión como parecido anatómico aprobado.
- **Medidas de la base:** `measurement_fit=false`; R1–R6 sin validar; R7 0/368 233 px; T8 bloqueado. El candidato es evidencia de avance técnico, no base aprobada.
- **Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** Usa T3 y su malla como guía espacial; no toca originales ni marcas.
- **Integración en el generador:** candidato en carpeta de candidatos con ruta/estado y métricas nativas en DB/UI/estado; no se expone como Personaje 3D válido ni como producto aprobado.
- **Marcas 2D — prioridad y estado:** R7 sin cambios: 368 233 px inventariados, 0 aplicadas.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 7 casos; ≥90 % (7/7).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`CANDIDATO_EXPERIMENTAL_NO_APROBADO / 7 de 7 casos` — T3+un morph de muslo, BLEND/GLB reimportable, renders y TrazoCompare nativo vs baseline.

## Pedido literal

> «ya necesitamos pruebas del avance de la aplicacion porque estamos trabajando a ciegas asi que tienes que hacer un modelo siguiendo el protocolo y las mediciones que se generan con nuestra aplicacion»

## Cambio único

- Un morph de muslo (`measure-thigh-circ-incr`) sobre copia T3, con cribado mesh-guided, BLEND/GLB, renders y medición nativa de la app.

## Resultado

## Resultado

- **C1** true: fuente SHA 48455da3… coincide; copia segura nueva BLEND/GLB en `assets/models/candidates/t3_morph_v01/`; única key cambiada `measure-thigh-circ-incr` .35→.50; T3 fuente SHA intacta; candidato es forma no rigada; no tocó T3 rigada de app.
- **C2** true: cribado mesh-guided (guías §30 congeladas): cintura ancho/profundidad 0.000/0.000 mm; cadera 0.000; muslo +1.500 mm; pantorrilla 0; busto/glúteo sin bajar; `all_ok=true`. Tolerancia≤0.1 mm es cribado provisional NO aprobado, no validación R4. Dos fallos de código locales (float equality, all_ok incluía a sí mismo) se corrigieron antes de aceptar el candidato.
- **C3** true: proxies R1–R3 antes/después: muslo +1.50 mm; cintura/cadera/pantorrilla/busto/glúteo sin cambio; ninguna propiedad dura no objetivo bajó; R1–R3/R6 siguen NO validados. Dosis .15 usada para prueba de concept; efecto pequeño (esperable).
- **C4** true: renders reales 900x1200 baseline/candidato frente/perfil/espalda; `TrazoCompare.exe` nativo vs baseline: frente IoU .9957, perfil .9963, espalda .9956; borde mediano0 px, p95 1 px en tres; 21 bandas, delta máximo abs .0039 px. Referencia=baseline T3 (no verdad anatómica). Informes `docs/references/app_candidate_metrics/t3_morph_v01/{front,side,back}.json` + overlays nativos.
- **C5** true: hoja de contacto legible `docs/references/app_candidate_metrics/t3_morph_v01/contact_sheet.png`; BLEND hash y GLB hash en registro; Blender headless reimportó GLB `FINISHED`,4 mallas,23283 verts,82 shape keys, thigh key .5. GLB 33.077 MB.
- **C6** true: estado `CANDIDATO_EXPERIMENTAL_NO_APROBADO`; DB/UI 123 campos/estado enlazados; `measurement_fit=false`, R1–R6 sin validar, R7 0, T8 bloqueado; no se afirma base final/producto.
- **C7** true: check_scope PASA; py_compile; tests65/selftest54 previos OK; originales sin modificar. 
- **Resultado 7/7** de ejecución. **Avance tangible:** hay un modelo experimental abrible, con comparación y métricas generadas por la app nativa; la base sigue NO aprobada y es necesario revisar la hoja/decidir tolerancia R4/R3 antes de la siguiente dosis/morph.
