# Reporte — 2026-12-28 — T3-RGB: control local suave de plenitud lateral mamaria

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama T3-RGB; continuación del frente mamario poseado tras la campaña de 10 controles y la autorización del usuario «entonces continua con los senos».
- **Fase del PLAN_PRODUCTO:** `4` — pose, export y comprobación externa; experimento en build; T3 NO APROBADO.
- **Historia de usuario / objetivo:** la campaña mamaria poseada redujo mucho el error lateral pero dejó el relieve frontal prácticamente igual: el pico de relieve frontal del modelo es 5,3–6,0 px frente a 23,9 px de la referencia (déficit ~18 px). Se diagnosticó que la referencia frontal es una malla de torso 2D sin brazos y que los 10 controles actuales no generan el ensanchamiento mamario lateral necesario. El usuario pide continuar con los senos.
- **Entrega verificable:** (1) diagnóstico por filas del residuo frontal y evaluación del techo de los controles existentes; (2) prueba acotada de claves de torso/mama ya existentes que pudieran ensanchar el pecho sin inventar geometría; (3) si no bastan, diseño y ensayo en copia nueva de build de una clave aditiva local suave de plenitud lateral mamaria; renders privados, medición frontal/lateral, silueta completa, guardas R4/R5 acumuladas y revisión visual; (4) manifiesto, clasificación y siguiente decisión. No se aplica al editor ni se toca el candidato principal.
- **Prueba de aceptación técnica:** (1) cuantificar por filas el déficit frontal y el efecto máximo de los 10 controles y de las claves existentes probadas; (2) nueva clave relativa a Basis en copia nueva, slider 0..1, valor inicial 0, con soporte sólo en la región mamaria/torso y sin cambiar topología, UV, rig, pose ni otras claves; (3) simétrica y suave, sin pliegues ni festoneado en la revisión de renders privados; (4) no empeorar R4/R5 acumuladas (cintura ≤0,25 mm, cadera ≤0,50 mm) ni el perfil lateral de forma importante; (5) si hay ganancia clara del relieve frontal, dejar la clave y dosis recomendada lista para una campaña posterior de 11 controles; si no, documentar el límite y conservar los candidatos existentes; (6) SHA de estado y fuente sin cambios.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** no se modifica ni prueba la UI; el experimento es prototipo externo en build y no se cuenta como suficiencia nativa.
- **Método de medición:** malla visible poseada base v1.0 (13380 vértices, MASK activo) con rig limpio v03; mismo objetivo frontal (torso puro, 61 filas, cámara 447,42254517 px/m) y perfil lateral (41 filas, cámara 611,669 px/m) usados en la campaña anterior; sin nueva segmentación ni IA. Renders RGBA privados con las cámaras registradas. Guardas R4/R5 por proxies geométricos de bandas de reposo. La pose y la cámara siguen siendo hipótesis de trabajo no validadas.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. No se desbloquea ninguna puerta.
- **Porcentaje/casos definidos:** controles técnicos de integridad, medición y revisión visual; no es porcentaje de aprobación anatómica. Se publican todos los valores y también el resultado negativo si no hay ganancia.
- **Herramientas existentes que reutilizo:** `trazo_campana_pareto_mama_poseada.py`, `trazo_auditar_pareto_multivista.py`, `blender_t3_exportar_base_mama_poseada.py`, `blender_t3_candidatos_mama_pareto.py`, `trazo_analizar_candidatos_mama_pareto.py`, las cámaras registradas y la base experimental v1.0 SHA`d6521a10…2198`.
- **¿Usa relieve/hull/marcas/referencias de la elfa?** No. No toca referencias ni marcas.
- **Marcas 2D — estado:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA` tras verificar con `tools/check_scope.py`.

## Estado en una línea
`EN_CURSO_PRODUCTO / DIAGNOSTICO_FRONTAL_Y_CONTROL_LOCAL_MAMA_EN_BUILD / NO_APLICADO`

## Límites declarados antes de medir
- La referencia frontal es una malla de torso 2D derivada de segmentación; no es verdad anatómica independiente. El objetivo mide ensanchamiento interior relativo a la cuerda entre los extremos de la ROI, no volumen mamario absoluto.
- Los 10 controles tienen cotas de campaña [0,1]; se evalúa además el techo de `measure-bust-circ-incr` fuera de cota sólo como diagnóstico, no como dosis candidata.
- La nueva clave será un relleno geométrico local experimental; no es anatomía validada ni sustituye R1–R6/R7. Si produce bultos, unión antinatural o el cierre exige deformar cintura/cadera, no se promociona.

## Diagnóstico cuantitativo del relieve frontal
- El objetivo frontal mide el exceso de anchura del torso sobre la cuerda entre las filas 240 y 300 (z≈1,286–1,152 m a 447,42254517 px/m). La referencia observada tiene su pico de relieve en la fila 275 con **23,89 px**. La base poseada v1.0 predice un pico de **5,26 px** (fila 281), con RMSE frontal train **13,8262 px**. Los 13 puntos del frente de la campaña anterior tienen picos de sólo **3,58–5,97 px**; el mejor RMSE frontal fue 13,30 px (id 587). El déficit de pico es de ~18 px.
- La referencia frontal viene de `frontal_torso_wire.npz` (clase 22, excluye brazos); el modelo usa triángulos de torso puro. La comparación es torso-contra-torso, no una contaminación por brazos. El hueco no se cierra con los 10 controles actuales.

## Claves existentes probadas antes de crear geometría nueva
- `tools/blender_t3_mama_pruebas_existentes.py` SHA-256 `581c58219e975bbea226a0d5b957fe32c21bce2f9815678ae77374cad75d1fe5`; `py_compile` y Blender 5.3 RC0. Exporta 12 variantes reales sin guardar el blend: base, `torso-muscle-pectoral-incr` 0/1/2/3, `torso-muscle-dorsi-incr` 0/1/2/3 y `measure-bust-circ-incr` 1,5/2/3 (fuera de la cota de campaña, sólo diagnóstico). `PRUEBAS_EXISTENTES.json` SHA`347e9f21…70a`, `PRUEBAS_EXISTENTES.npz` SHA`97c58701…67c`. Medido con el raster de la campaña activa:

| Clave existente | Dosis | Pico relieve px | RMSE frontal px | RMSE lateral px | Lectura |
|---|---:|---:|---:|---:|---|
| `torso-muscle-pectoral-incr` |0/1/2/3|5,26/5,26/4,13/2,43|13,94/13,94/15,51/17,03|18,01/27,16/36,55/45,91|No ayuda al frente y degrada el lateral.|
| `torso-muscle-dorsi-incr` |0/1/2/3|5,38/4,77/9,86/13,34|14,33/13,91/9,99/7,17|19,836 en todas|En 2–3 sí levanta el frente y no cambia el perfil lateral, pero mueve hasta 50,7–78,8 mm y ensancha espalda/axilas.|
| `measure-bust-circ-incr` |1,5/2/3|6,14/8,98/10,59|13,15/11,20/9,02|24,65/29,25/37,50|Fuera de cota; no sirve sin aceptar gran degradación lateral.|

- `tools/blender_t3_mama_render_prueba_existente.py` SHA-256 `4a0f00a3a405e270878bbed91f2d13f96531aa8465de3e7df1b1e101e284245b`; renders privados base/dorsi2/dorsi3 en `build/mama_plenitud_lateral_v01/privadas_existentes/` y manifiesto `RENDERS_PRUEBAS_EXISTENTES.json` SHA`a8d3ba68…4d83`. En 3/4 y espalda, `dorsi` 2–3 se ve como ensanchamiento de la espalda/axilas; **no se adopta como control mamario**. Queda documentado como opción de torso separada si el usuario la aprueba explícitamente. `dorsi_0` y `dorsi_1` no mejoran el frente.

## Clave nueva de plenitud lateral mamaria
- `tools/blender_t3_mama_plenitud_lateral_v01.py` SHA-256 `d18fae70963bfaf53e4a3576b190512900efcd351980d9ce67613eb3044d3e23`; `py_compile` OK y Blender 5.3 RC0. Lee la base v1.0 SHA`d6521a10…2198` sin guardarla y crea en copia build la clave **`trazo_mama_plenitud_lateral_v1`**, relativa a Basis, rango 0–1, valor inicial 0, **92 claves** totales. Afecta **1050 vértices** (525 por lado), máximo unitario **14,758 mm**, medio 2,3485 mm, sólo en X; no toca otras claves, topología, UV, rig ni pose.
- Campo: campana vertical gaussiana centrada en z=1,222 m (σ=0,039), ventana C1 1,150–1,295 m, compuerta lateral `smoothstep((|x|-0,055)/0,055)`, compuerta frontal `smoothstep((0,060-y)/0,100)`, restricción al atlas de torso (región 1) y **10 iteraciones de difusión λ=0,5 sobre 10 891 aristas torso-torso**. Amplitud nominal 22,5 mm; tras difusión/compuerta el máximo real queda en 14,758 mm. Orientación: +X en el lado x>0 y -X en x<0. Sin cruce del plano medio.
- Manifiesto de generación `MAMA_PLENITUD_LATERAL_V01.json` SHA`d33a6852…fe3e`; plantilla a valor 0 `t3_pose_v1_mama_plenitud_lateral_v01.blend` SHA`a1f69fd9…931b7`. El perfil lateral puro (proyección Y,Z) no cambia por construcción: la deformación es sólo X.
- `tools/blender_t3_exportar_valores_mama_plenitud_lateral.py` SHA-256 `ad62ce0962fe5af8464d43c12ea2025c8087830dc3dd565fa8d91ed976598e38`; `VALORES_REALES.json` SHA`eb295d4f…4003`, `VALORES_REALES.npz` SHA`a1db36e7…ba36`. Exporta vértices visibles y completos reales por dosis; verifica que las otras 91 claves no cambian y que la plantilla no se guarda.
- `tools/trazo_analizar_mama_plenitud_lateral.py` SHA-256 `a02e7508db901abf0630ba9d119b4549f186393438599f95bdf896b28f18701d`; resultado `ANALISIS_MAMA_PLENITUD_LATERAL.json` SHA`c7da002e…e009`. Las zonas R4/R5 se calcularon con coordenadas Basis originales (232 y 630 vértices), corrigiendo un primer cálculo erróneo con coordenadas de reposo evaluadas.

| Dosis | Δ máx visible mm | Pico relieve px | Fila | RMSE frontal train px | RMSE frontal holdout px | IoU frente | RMSE lateral train px | Δ lateral máx | IoU lateral | Δα frente px | R4/R5 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
|0,00|0,000|5,2647|281|13,8262|14,0496|0,76625|19,976|0,0|0,79186|0|pasan|
|0,25|2,7046|5,7270|272|13,2854|13,4820|0,76735|19,976|0,0|0,79186|148|pasan|
|0,50|5,4093|7,0544|281|12,6118|12,8500|0,76843|19,976|0,0|0,79186|290|pasan|
|0,75|8,1139|7,5167|272|11,9219|12,1242|0,76958|19,976|0,0|0,79186|445|pasan|
|**1,00**|**10,8185**|**9,1274**|281|**10,9863**|**11,2114**|**0,77070**|**19,976**|**0,0**|**0,79186**|**590**|**pasan**|

- **Lectura:** a dosis 1,0 el pico frontal sube **+3,86 px** y el RMSE frontal baja **-2,84 px** (−20,5% relativo); el holdout baja de 14,05 a 11,21 px. Frente IoU completa sube +0,00445. **Lateral: RMSE, IoU y píxeles de alfa idénticos** (delta máximo 0,0 px). Aún quedan ~14,8 px de déficit de pico frente a la referencia (23,89 px) y el residuo por filas sigue siendo −5,3/−12,0/−14,5/−14,9/−12,0/−3,7 px en 245/255/265/275/285/295. El campo mejora el ensanchamiento lateral del pecho pero no cierra todo el frente.
- Guardas acumuladas frente a pose original a dosis 1,0 (idénticas a la base): cintura ancho 0,0 mm, profundidad +0,0610 mm (≤0,25); cadera ancho -0,000834 mm (≤0,50 y sin crecimiento); glúteo +2,1383 mm; muslo máx +25,8408 mm; pantorrilla +2,4305 mm. R4 y R5 pasan en todas las dosis. Son proxies geométricos, no auditoría antropométrica.
- Revisión visual del agente (privada, crops `privadas/contacto_plenitud_front.png` y `contacto_plenitud_lateral.png`): a 0,5–1,0 el borde lateral del pecho se ensancha de forma gradual y suave; no se ven bultos, pliegues ni colapso; el lateral se ve igual que la base. **Falta revisión estética del usuario.**
- **Copia de revisión:** `tools/blender_t3_materializar_mama_plenitud_lateral.py` SHA-256 `d4091954f703c707d01c0aed63c385cd856baf219419933700e307a7ba2a3a01`; copia a valor 1,0 `build/mama_plenitud_lateral_v01/t3_pose_v1_mama_plenitud_lateral_v1.0.blend` SHA-256 `4a31c17d340bbb7c743000289d7a1ba02234b87b7f5b3e5afb1e51e6bfd1e01f`; manifiesto `MAMA_PLENITUD_LATERAL_V1_CANDIDATO.json` SHA`0692ac67…a3a`. Reabierta: clave=1,0, 92 claves, rig `TrazoRigLimpio_v03`, 163 huesos, 4 huesos con pose no identidad, diferencia máxima en otros valores 0,0. No aplicada al editor.

## Resultado y decisión
- **Completado:** diagnóstico del déficit frontal, prueba de claves existentes, nueva clave local suave con ensayo 0–1, medición real de frente/lateral/IoU/guardas y copia experimental a valor 1,0. **6/6 controles técnicos** previstos.
- **Recomendación:** usar **`trazo_mama_plenitud_lateral_v1` a dosis 1,0** como **11.º control** en una campaña Pareto posterior (los 10 controles mamarios actuales + este campo). No es un candidato final ni se aplica al editor. Si se necesita más relieve frontal, se puede estudiar una versión v2 con mayor amplitud, pero sólo después de revisar visualmente esta y sin asumir que la amplitud extra sea natural.
- **No adoptado todavía:** `torso-muscle-dorsi-incr` 2–3 ayuda al frente pero ensancha espalda/axilas; queda como opción de torso separada. `measure-bust-circ-incr` >1 degrada demasiado el lateral; es sólo diagnóstico.
- **Límites:** la clave es un relleno geométrico local experimental; no es anatomía validada. El objetivo frontal sigue con residuo (~14,8 px de pico). La pose/cámara son hipótesis; no se validan R1–R6 ni R7. Estado `8c2a3dba…14bec`, fuente `6246ee2c…d82c`, app/GLB intactos; todo en build. T3 sigue **NO APROBADO**, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
