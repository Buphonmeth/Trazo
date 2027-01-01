# Reporte — 2026-12-28 — T3-RGB: re-registro del frente mamario sobre malla poseada y campaña Pareto con los 10 controles

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama T3-RGB; re-registro del relieve frontal/lateral del pecho sobre la malla poseada con el rig limpio v03 y la cámara general calibrada, y nueva campaña Pareto mamaria de 10 controles con medición única por geometría. No se abre T4 ni se declara base aprobada.
- **Fase del PLAN_PRODUCTO:** `4` — pose, export y comprobación externa del prototipo experimental; T3 NO APROBADO.
- **Historia de usuario / objetivo:** tras resolver el relleno medial suave del muslo y quedar pendiente la revisión visual, el usuario dice «continua con los senos». Se retoma el plan acordado: las mediciones morfológicas mamarias anteriores se hicieron sobre la malla en reposo; ahora se recalcula el relieve frontal y lateral del pecho sobre la malla poseada con rig limpio v03 y cámara general, y se repite la campaña Pareto con los 10 controles mamarios corregidos y una sola medición por geometría.
- **Entrega verificable:** exportador Blender de la base visible poseada y de las respuestas dosis 0/1 de los 10 controles; verificación del registro de cámara contra las observaciones existentes; nueva campaña Pareto en build con frente no dominado, caché por vector de dosis y métricas train/holdout; validación con vértices reales de Blender de los puntos del frente; si hay puntos que mejoran ambos errores, copia experimental rotulada sólo en build con dosis, renders privados y guardas R4/R5 acumuladas; sino, se conserva la base y se documenta el negativo. No se toca estado, candidato aplicado, app ni GLB.
- **Prueba de aceptación técnica:** (1) el blend base se lee sin guardar y conserva 91 claves, rig `TrazoRigLimpio_v03` y pose; (2) la geometría visible poseada tiene 13 380 vértices/26 756 triángulos y el registro de cámara frontal/lateral coincide con el histórico mamario (447.42254517 px/m frontal y 611.669 px/m lateral); (3) las pendientes reproducen las evaluaciones reales de Blender; (4) la campaña evalúa una sola vez cada vector y devuelve un frente sin dominadas; (5) los vértices reales de Blender de los puntos del frente coinciden con el modelo de pendientes (error submilimétrico y de objetivos ≤0.0005 px); (6) SHA del estado y del blend aplicado sin cambios. La aceptación es técnica, no anatómica ni estética.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** no se modifica ni se prueba la UI; la campaña es prototipo externo en build. No se cuenta como suficiencia nativa.
- **Método de medición de precisión:** malla evaluada real de Blender 5.3 con Armature en pose, MASK visible, y los mismos 10 controles mamarios (5 nativos, radial y 4 locales) en [0,1]; base `t3_pose_v02_relleno_medial_suave_v1.blend` experimental de build. Observaciones existentes ya registradas: relieve frontal regional de 61 filas y perfil lateral de 41 filas contra las referencias privadas de esta rama, con la cámara ortográfica registrada. Raster propio por triángulos (frontal: torso puro; lateral: banda central). Sin nueva segmentación, sin IA en la búsqueda, sin verdad anatómica. Holdout por filas alternas es diagnóstico débil, no independiente.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. Ninguna mejora de relieve desbloquea esas puertas.
- **Porcentaje/casos definidos antes de probar:** 6/6 controles técnicos anteriores. El éxito técnico no se confunde con aprobación estética ni anatómica; se publican todos los ensayos, incluidos negativos.
- **Herramientas existentes que reutilizo:** `trazo_campana_multivista_auto.py` (operadores NSGA-II, SHA, semilla, nombres de controles), `trazo_auditar_pareto_multivista.py` (raster lateral/frontal y métricas), `blender_t3_exportar_base_activa_pareto.py` (método de exportación), `blender_t3_validar_pareto.py` (método de contraste real), manifest de cámara `build/render_contraste_pareto_20261227/privadas/RENDER_PARETO_MANIFEST.json`, `OBJETIVO_FRONTAL_MAMA_REGIONAL.json`, `AJUSTE_GEOMETRICO_APP_ULTIMO.json`, atlas de regiones y base visible anterior para comprobar topología.
- **¿Usa relieve/hull/marcas/referencias de la elfa?** No. Usa la malla T3 de desarrollo, su rig limpio de build y observaciones 2D ya registradas de esta rama; no copia texturas ni rasgos.
- **Marcas 2D — estado:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA` tras verificar con `tools/check_scope.py`.

## Estado en una línea
`EN_CURSO_PRODUCTO / FRENTE_MAMARIO_SOBRE_MALLA_POSEADA / NO_APLICADO`

## Diseño declarado antes de medir
- La base de trabajo será la copia experimental a valor 1,0 del campo medial suave (`build/relleno_medial_suave_v02/t3_pose_v02_relleno_medial_suave_v1.blend`, 91 claves). Sus claves de tren inferior se mantienen fijas; el campo medial sólo actúa bajo z≈0.88 m y el pecho se mide en z≈1.10–1.29 m, por lo que no interfiere con las filas mamarias. La base sigue pendiente de revisión visual del usuario y no se aplica.
- Se conservan las definiciones de observación de la campaña mamaria anterior: relieve frontal = anchura bilateral de torso puro menos cuerda entre extremos de la ROI (61 filas y=240–300); perfil lateral = borde anterior central (41 filas y=238–318). No se miden de nuevo las referencias ni se cambia la máscara.
- Se recalcula la *respuesta geométrica* sobre la malla poseada: base visible poseada + pendientes reales dosis 0→1 de los 10 controles con el resto de claves fijo. El modelo de pendientes es una aproximación controlada; se contrasta con vértices reales de Blender en los puntos del frente.
- Se reutilizan los operadores NSGA-II y la caché por vector de dosis: una medición alimenta los dos objetivos. Semilla y presupuesto equivalentes a la campaña anterior (población 56, 12 generaciones), controles en [0,1]. Salida nueva en `build/campana_mama_poseada/`; no se sobrescriben campañas previas.
- Criterio de decisión: publicar línea base poseada, frente no dominado, mejora o no de ambos errores train y holdout por punto, error del modelo contra Blender real y límites. Cualquier copia experimental de dosis será sólo en build, con guardas R4/R5 acumuladas, revisión visual del agente y pendiente de aprobación del usuario.

## Re-registro geométrico sobre la malla poseada
- `tools/blender_t3_exportar_base_mama_poseada.py` SHA-256 `fb24ab4fb93a85f9ad00522fe9975c294896600d92e3b30d929343376c59a183`; `py_compile` OK y Blender 5.3 RC0. Lee sin guardar la copia experimental v1.0 SHA`d6521a10…2198` (91 claves) con rig `TrazoRigLimpio_v03`, 163 huesos y 4 huesos con pose no identidad (`upperarm01.L/R`, `upperleg01.L/R`). No guarda el blend ni toca estado/app.
- Base visible poseada exportada: **13 380 vértices, 26 756 triángulos** (MASK activo y Armature en pose). Se exportaron las pendientes reales dosis 0/1 de los 10 controles mamarios con la pose activa. `T3_BASE_POSEADA_VISIBLE_CONTROLES.npz` SHA-256 `0010d24c8b234b4c1cf4f9415906ed455e2c366094a26ba7360415eb337e9c0f`; manifiesto `T3_BASE_POSEADA_VISIBLE_CONTROLES.json` SHA-256 `1a1529a3ba54c30608c6088b069f9d53d95a165613c126d649e8f589f83f93a1`.
- El efecto de la pose respecto a la misma malla en reposo es real: 8766/13 380 vértices se desplazan más de 0,001 mm, máximo 389,7915 mm (brazos y piernas); 12 triángulos cambian de diagonal en quads no planos. El mapeo de vértices visible→original contra la auditoría tiene distancia máxima 0,0 m.
- **Verificación de cámara/registro:** el manifest de render (`build/render_contraste_pareto_20261227/privadas/RENDER_PARETO_MANIFEST.json`, SHA`d49ba282…e578`) da frontal 447,42254517 px/m y fila 305,36907145 para z=1,14 m; lateral 611,669 px/m y fila 294,239 para z=1,14 m. Coinciden con la observación mamaria existente (`OBJETIVO_FRONTAL_MAMA_REGIONAL.json` y `AJUSTE_GEOMETRICO_APP_ULTIMO.json`). No se re-midió la foto ni se cambió la máscara.
- Selección de triángulos conservada: 17 362 laterales (banda central) y 3844 frontales (torso puro), con la misma definición que la campaña anterior; no se añadieron regiones ni landmarks.

## Línea base y efecto del re-registro

| Línea base | Lateral RMSE train px | Frontal RMSE train px | Lateral holdout px | Frontal holdout px |
|---|---:|---:|---:|---:|
| Reposo visible (campaña anterior) | 19,9760 | 14,8321 | 19,6876 | 15,0702 |
| **Poseada v1.0 (esta pasada)** | **19,9760** | **13,8262** | **19,6876** | **14,0496** |

- El perfil lateral de las filas mamarias no cambia con la pose (delta 0,0 px, máximo 0,0 px): la pose de brazos no altera la silueta lateral de la banda central en z 1,04–1,38 m. El relieve frontal sí cambia: **-1,0058 px** de RMSE en train y **-1,0206 px** en holdout, con cambio máximo de residuo 2,0134 px en una fila. Ésta es la diferencia real entre medir sobre reposo y medir sobre la malla poseada; no es una mejora de forma.

## Campaña Pareto poseada
- `tools/trazo_campana_pareto_mama_poseada.py` SHA-256 `277d0a3e7bc36cdf84c22144318f25c1b35dfe1e018798b40040b97b56504a20`; `py_compile` y `--self-test` OK. Reutiliza operadores NSGA-II y raster de `trazo_campana_multivista_auto`/`trazo_auditar_pareto_multivista`; evalúa una vez por vector de dosis y alimenta los dos objetivos. Salida `build/campana_mama_poseada/CAMPANA_PARETO_MAMA_POSEADA.json` SHA-256 `84f6857a062e74f7a110af5d2a942d1bbce6fcd1a4300c89c5bd82e8c1944e80`.
- Semilla 20261227, población 56, 12 generaciones, 10 controles en [0,1]. **728 geometrías únicas, 729 peticiones, 1 acierto de caché** (relectura del inicio), 47,16 s. Estado antes/después `8c2a3dba…14bec`; `aplicado=false`.
- Frente no dominado: **13 puntos**. Mejoran simultáneamente lateral y frontal de train frente a la base poseada: **8**: `685, 727, 709, 697, 696, 703, 637, 587`. Mejoran también ambos holdout: **7**: `727, 709, 697, 696, 703, 637, 587` (todos los anteriores menos 685).

| id | Lateral train px | Frontal train px | Lateral holdout px | Frontal holdout px | ¿Mejora ambos train? | ¿Mejora ambos holdout? |
|---:|---:|---:|---:|---:|---|---|
|707|3,7842|15,0502|3,9701|15,3681|no|no|
|626|3,8322|14,9481|3,9774|15,2024|no|no|
|693|3,8498|14,5109|4,0141|14,7232|no|no|
|713|3,9507|14,3952|3,9311|14,6851|no|no|
|636|4,0365|14,3412|3,9020|14,5897|no|no|
|685|4,0371|13,8194|3,9036|14,0545|sí|no|
|727|4,3557|13,8036|4,1725|14,0432|sí|sí|
|709|4,5141|13,7196|4,2847|13,9328|sí|sí|
|**697**|**4,6453**|**13,6392**|**4,0635**|**13,9156**|**sí**|**sí**|
|**696**|**4,7375**|**13,4625**|**4,7536**|**13,6972**|**sí**|**sí**|
|703|4,8694|13,4068|4,3907|13,6784|sí|sí|
|637|5,5027|13,3326|4,9875|13,5713|sí|sí|
|**587**|**5,5791**|**13,3040**|**5,0587**|**13,5467**|**sí**|**sí**|

- **Lectura honesta:** el frente reduce mucho el error lateral regional (de 19,9760 a 3,7842–5,5791 px) pero el relieve frontal sigue en 13,30–15,05 px (base 13,8262). Aun en los puntos que mejoran ambos, la mejora frontal es de sólo 0,0068–0,5222 px; el problema del relieve frontal no queda resuelto por esta campaña. No hay ganador único: 707 minimiza lateral con frontal peor que la base; 587 minimiza frontal con lateral 5,5791 px.

## Validación con vértices reales de Blender
- Nuevo `tools/blender_t3_exportar_puntos_campana_mama_poseada.py` SHA-256 `3a77b7479e672378764deadb2ccd80372226748131bbd76ee4314f3100b69892`; Blender 5.3 RC0; exporta inicio + 13 puntos del frente sobre la copia poseada real (sin guardar el blend). `build/campana_mama_poseada/validacion_real/VERTICES_REALES_BLENDER.npz` SHA-256 `36bbb531f985c22a1f1868ecad1cf39ac1f6afddbccf4d0753d92491b2b04e2a`; manifiesto `VALIDACION_VERTICES_REALES.json` SHA-256 `2c8aaef5151dd06f039c77b8955ee5cd64e455a92c6a714406eb620c4c7d98f5`. La pose y las otras 80 claves se verifican sin cambios durante la evaluación.
- `tools/trazo_validar_campana_mama_poseada.py` SHA-256 `b3ca49e245538d9cd6de9893d6cd4025a4bc528c9667002931aee5aa3d833f0b`; resultado `VERIFICACION_FRENTE_REAL.json` SHA-256 `17f9e494c73d2b5b54518f995ac8c69821b0f3a2eefbe1fd157714f5e7a5bc88`. **14/14 casos**, error máximo de vértices **0,001989 mm**, error máximo de objetivos **0,0 px**, error máximo de métricas redondeadas 0,0 px. La triangulación dinámica de Blender difiere de la lista fija en algunos quads (se publica por caso); no cambia la verificación de vértices. Esto confirma la geometría evaluada y las métricas del sistema de shape keys, no la anatomía.

## Copias experimentales de dosis y revisión visual
- `tools/blender_t3_candidatos_mama_pareto.py` SHA-256 `fee6a51f1fb922afb738f3e218d9d493bda52686b0cc269d6b885995753321a1`; Blender 5.3 RC0. Del frente se materializaron tres puntos de compromiso que mejoran ambos errores train y holdout: **697, 696 y 587**, en copias nuevas de build. Fija sólo los 10 controles mamarios; las otras 80 claves no Basis (incluidas la medial v2 a 1,0 y las dosis de tren v02) permanecen.
- Manifiesto `build/campana_mama_poseada/candidatos/GEOMETRIA_CANDIDATOS_MAMA.json` SHA-256 `c26aa9af7e1637d8217ccc6363c02005cf926881a0acf52d2cd0229635280527`; análisis `RESULTADO_CANDIDATOS_MAMA.json` SHA-256 `163d0b0c6d3c66d3e80c86244244a4a6432b7585dd2a5170f8bcff784f624623`; verificación de reapertura `VERIFICACION_CANDIDATOS_MAMA.json` SHA-256 `165814c54e155a3dcc3c11d3811d6e1631ced726941389318c55d1d891b64287`.

| id | Archivo experimental en build | SHA-256 blend | Lateral train px | Frontal train px | IoU frente | IoU lateral | R4/R5 acumuladas |
|---:|---|---|---:|---:|---:|---:|---|
|697|`candidatos/t3_pose_v1_mama_pareto_id697.blend`|`3309733f…db4dc`|4,6453|13,6392|0,76654|0,80452|pasan|
|696|`candidatos/t3_pose_v1_mama_pareto_id696.blend`|`617ce4e8…f0204`|4,7375|13,4625|0,76613|0,80401|pasan|
|587|`candidatos/t3_pose_v1_mama_pareto_id587.blend`|`0602d77d…1bd3`|5,5791|13,3040|0,76641|0,80420|pasan|

- Base poseada v1.0 para comparar: IoU frente/lateral **0,76625/0,79186**; sus renders de esta pasada coinciden píxel a píxel en alfa con los de la pasada medial. Los tres candidatos cambian el alfa frontal en 24–70 px y el lateral en 1837–1947 px vs base; el lateral completo sube a ~0,804 en los tres. Píxeles de alfa cambiados: 697 70/1885, 696 32/1947, 587 24/1837 (frontal/lateral).
- **Guardas acumuladas frente a la pose original** (proxies geométricos): ancho de cintura 0,0 mm y profundidad +0,0610 mm (≤0,25); ancho de cadera -0,000834 mm (≤0,50 y sin crecimiento); glúteo +2,1383 mm; muslo máx +25,8408 mm; pantorrilla +2,4305 mm. R4 y R5 pasan en los tres; los controles mamarios no alteran estos proxies respecto a la base v1.0. No es auditoría antropométrica.
- **Revisión visual del agente (privada, pendiente de usuario):** en los crops ampliados frontal/lateral no se observan bultos, colapso ni normales invertidas gruesas. Respecto a la base, el perfil lateral tiene polo inferior más redondeado y algo menos pendiente; en frontal el hueco central se estrecha/cierra y el escote se ve más continuo. Los tres se ven coherentes; 697 es el más conservador (cierra el hueco y mantiene mejor el frente completo), 696 el compromiso intermedio, 587 el que más mejora el relieve frontal. No se afirma R6 validado ni aprobación estética.
- Reapertura Blender de los tres candidatos: **91 claves, rig `TrazoRigLimpio_v03`, 163 huesos, 4 huesos con pose no identidad**, dosis leídas con diferencia máxima <3e-8, medial v2=1,0 y dosis de tren v02 conservadas (0,529333 muslo bilateral, 0,366675 pantorrilla). Los blends candidatos no se modificaron tras guardar.

## Resultado y decisión
- **Completado:** re-registro real sobre malla poseada con rig limpio v03 y cámara registrada; exportación de base y pendientes; campaña Pareto de 10 controles con medición única; validación real 14/14; tres copias experimentales con renders privados, IoU, guardas R4/R5 y verificación de reapertura. **6/6 controles técnicos** previstos.
- **No aplicado:** estado `8c2a3dba…14bec`, candidato aplicado `6246ee2c…d82c`, app, GLB y la base v1.0 nunca se sustituyen. Todo vive en `trazo/build/`.
- **Recomendación:** revisar visualmente los tres blends en Blender; si se busca un único punto de partida, **696** es el compromiso más equilibrado entre lateral y frontal; **697** es la opción conservadora y **587** la de mayor ganancia frontal. Ninguno se promociona a candidato de la app hasta revisión del usuario y sin validar R1–R6/R7.
- **Límites:** la mejora lateral regional es grande pero el relieve frontal sigue con RMSE ~13,3–13,6 px frente a ~13,83 base: el hueco de relieve mamario no se cierra. La cámara general y la pose son hipótesis de trabajo; el holdout por filas alternas no es independiente; las observaciones son 2D y no identifican volumen interno. T3 sigue **NO APROBADO**, `measurement_fit=false`, R1–R6 no validados, R7 0/368233. Renders privados en `build/campana_mama_poseada/candidatos/privadas/` (incluidos `contacto_detalle_front.png` y `contacto_detalle_lateral.png`), no copiados a docs público.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
