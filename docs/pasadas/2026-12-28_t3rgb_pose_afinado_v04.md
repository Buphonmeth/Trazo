# Reporte — 2026-12-28 — T3-RGB: residuo tras pose afinada y ajuste acotado de rodillas

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama T3-RGB; siguiente ajuste tras la pose afinada v03: analizar residuo por regiones y probar articulación de rodilla para la brecha de pantorrillas, sin aplicar al candidato.
- **Fase del PLAN_PRODUCTO:** `4` — prototipo de pose/cámara experimental; T3 NO APROBADO.
- **Historia de usuario / objetivo:** usuario pide continuar con el siguiente paso. Se conserva pose afinada v03 como línea base y se busca sólo una mejora adicional de pose en el tercio inferior; los déficits de volumen/forma se reportan para no engañar con IoU.
- **Entrega verificable:** `tools/blender_t3_pose_afinar_v04.py` o extensión de `blender_t3_pose_afinar_v03.py` que permita giro de `lowerleg01.L/R` sobre pivote de rodilla limpio; algunos ensayos acotados y, si uno mejora coherentemente ambas vistas y no produce artefactos, copia de trabajo y manifiesto nuevo. Sólo build.
- **Prueba de aceptación:** (1) partir del rest rig limpio v03 sellado y fuentes intactas; (2) mantener brazos40°/20° y caderas12° de la línea base; (3) probar pocos ángulos de rodilla (p. ej.0,4,8°); (4) render real frontal/lateral y medir IoU crudo; (5) si ningún ángulo mejora de forma creíble o hay solapamiento, declararlo y conservar v03 como mejor; (6) actualizar estado. No se exige que el ensayo gane.
- **Prueba en la app nativa:** no se toca la UI; sigue siendo prototipo externo en build.
- **Método de medición de precisión:** armadura limpia v03, `upperleg01` y `lowerarm` sin cambios; giro de mundo Y en `lowerleg01` sobre pivote de rodilla reconstruido; renders RGBA Cycles y máscaras foreground privadas existentes. Sin IA ni nueva segmentación.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; UI bloqueada.
- **Porcentaje y casos:** controles técnicos de integridad,render y evaluación; no hay porcentaje de éxito anatómico. Se publican todos los ángulos probados y la decisión razonada.
- **Herramientas existentes:** `blender_t3_pose_afinar_v03.py`, su rest rig v03, pose afinada y evaluación V03. No se toca el rig fuente ni la app.
- **¿Usa relieve/hull/marcas de la elfa?** No. **Marcas2D:** R7 0/368233 sin tocar.
- **Resultado de la puerta:** `PASA` tras `tools/check_scope.py`.

## Estado en una línea
`EN_CURSO_PRODUCTO / RESIDUO_POST_AFINADO_Y_ENSAYO_RODILLA / NO_APLICADO`

## Punto de partida medido
- Pose afinada v03: IoU crudo frontal0.7448/lateral0.7709; ajustado global.7556/.8238. Residuo frontal por bandas: cabeza0–200px sigue bajo por pelo/forma (~0.48–0.65); torso alto200–340px0.84/0.75; cintura-cadera340–500px0.795 con5927px de referencia sin cubrir; muslo500–700px0.814; piernas700+0.644 con2049px sin cubrir y huecos entre piernas.
- Residuo lateral: torso/brazo200–340px0.857–0.896; zona340–500px0.843; **muslo/cadera500–700px0.685 con9384px de referencia sin cubrir** y sin píxeles extra; pierna inferior0.602. El lateral falta volumen/deprofundización de forma, no lo arregla girar la rodilla en el plano frontal.
- Por eso el ensayo se limita a posible mejora frontal de separación de pantorrillas/rodillas; no se espera que resuelva el déficit lateral. No se cambian aún morphs de volumen.

## Registro de alcance
- `PRODUCTO` en desarrollo: ajuste experimental de una articulación en copia; no validación morfológica/anatómica ni aplicación.

## Resultado del ensayo de rodilla
- Extendido `tools/blender_t3_pose_afinar_v03.py` con `--knee-yaw-deg`; SHA-256 actual `a5865e0597ba73656495690e7b6595271764107652dddf0fb245c6e227a77485`. Sigue leyendo el rest v03 sellado SHA`76de9f8c…1e6611`; no cambia fuente/estado. Los artefactos primarios de la pose v03 ya sellados no se sobrescribieron; los ensayos nuevos viven en `build/pose_afinada_v04/pruebas/`.
- Se mantuvieron fijos brazos Y±40°/retrocesoX20° y caderas Y±12°. Se rotó sólo `lowerleg01.L/R` alrededor del pivote de rodilla limpio en Y±k, con `k={-4,4,8,12,14,16,18,20,24}`. Una sola pareja de renders reales por valor; sin nueva segmentación ni IA.

| k rodilla (L+/R−) | Frontal IoU crudo | Lateral IoU crudo |
|---:|---:|---:|
|0° (pose afinada previa)|0.7448|0.7709|
|−4°|0.6780|0.7709|
|4°|0.7113|0.7709|
|8°|0.7316|0.7709|
|12°|0.7448|0.7709|
|14°|0.7468|0.7709|
|**16°**|**0.7472**|**0.7709**|
|18°|0.7439|0.7709|
|20°|0.7377|0.7709|
|24°|0.7228|0.7709|

- El máximo fue k=16°, mejora frontal **+0.0024** (≈0.32% relativo) y **0.0** lateral. La revisión privada de k16 no muestra colapso grueso, pero la ganancia es minúscula y no corrige lateral/volumen. Por prudencia no se promociona una pose v04 nueva ni se sustituye la pose afinada v03: el ensayo es negativo para justificar más giros de rodilla.
- Evidencia del ensayo k16: manifiesto `build/pose_afinada_v04/pruebas/k16/POSE_AFINADA_MANIFEST.json` SHA-256 `a12f2b7199279149ae6638d739502b6841338b88d91ace002417b37cbef5b415`; copia de trabajo k16 `t3_pose_afinada.blend` SHA-256 `a697d8cb4473fa89bbde5024151f024358bd4dbe4042b35488ec47c50cea1f4d`; renders privados frontal SHA`cb0e09d3…062413`, lateral SHA`6baebf39…4bbc395`. La copia primaria adoptada sigue siendo `build/pose_afinada_v03/t3_pose_afinada.blend` SHA`4a86f9dd…371b69`.
- **Por qué no insistir:** el residuo ya es sobre todo de forma/proporción: lateral faltan9384px de referencia en la banda de muslo/cadera500–700px sin ningún píxel extra del render; en frontal baja la cobertura en cabeza/pelo y el tercio inferior, y el faltante de cintura-cadera340–500px es5927px. Los giros de rodilla no añaden ese volumen. La siguiente línea razonable es una campaña de forma/volumen (con prior anatómico y sin romper R4/R5) o perspectiva real; no seguir barriendo ángulos articulares.
- **Integridad:** rest v03, candidato aplicado y estado sin cambios; SHA estado`8c2a3dba…14bec`, fuente`6246ee2c…d82c`, rest`76de9f8c…1e6611`. No se aplicó nada al editor/app ni GLB. T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.

## Resultado
- **Completado:** residuo regional cuantificado, ensayo acotado de rodilla documentado y evaluado; mejor k16 sólo +0.0024 frontal/0 lateral, por lo que no se promueve. Se conserva pose afinada v03.
- **Pendiente:** forma/volumen —especialmente profundidad lateral de muslo/cadera—, posible perspectiva real y cabeza/pelo de la referencia; después validación morfológica/anatómica. Ninguna de estas cifras de silueta completa se usa como aprobación del frente mamario.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
