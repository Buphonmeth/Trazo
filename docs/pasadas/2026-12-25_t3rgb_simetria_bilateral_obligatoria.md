# Reporte de pasada — 2026-12-25 — Simetría bilateral obligatoria y siguiente refinamiento

## COMPROBACIÓN DE ALCANCE
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — modificación de candidato mediante propuestas fotográficas.
- **Fase del PLAN_PRODUCTO:** `3` — cuerpo editable.
- **Historia de usuario / objetivo anatómico:** «los cambios deben ser simétricos porque si no también se pierde estética… dale la siguiente pasada». La estética simétrica es criterio operativo de esta iteración; no es validación antropométrica ni perfección inicial.
- **Entrega verificable:** medir simetría espejo del candidato y base; convertir los cuatro pares bilaterales en objetivos iguales conservadores; penalizar discrepancia; bloquear aplicación de planes no bilaterales/controles unilaterales; generar y aplicar nueva propuesta r_a080 y verificar render/geometría. No revertir si el candidato ya es simétrico.
- **Prueba de aceptación:** RMS espejo actual no peor materialmente que base; cuatro pares iguales en salida; aplicación aceptada por guardia bilateral; estado/render/jiggle nuevos; geometría final RMS≤0.01mm y sin vértices>1mm; respaldo del estado previo; documentar límites. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Prueba en la app nativa:** se verifica modelo geométrico y render generados por despachador nativo; app estaba cerrada para evitar concurrencia. La pasada es de política de propuesta, no UI nueva. 
- **Método de medición de precisión:** distancia de cada vértice evaluado al más cercano de la malla tras reflexión X→−X; RMS/mm,máximo,%>1mm. Es simetría geométrica de la malla, no proporciones humanas ni validez estética subjetiva.
- **Medidas de la base:** T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Porcentaje esperado y fallos críticos:**6/6 técnicos; fallo si aplicación modifica con objetivos L/R distintos o si rompe simetría.
- **Herramientas reutilizadas:** traductor R2/exploratorio, despachador aplicar/render/jiggle, backups.
- **¿Usa relieve/hull/marcas de la elfa?** No. **Marcas2D:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea
`SIMETRIA_BILATERAL_APLICADA_Y_VERIFICADA / 85437f60…811`

## Verificación
- [x] SB-1: `tools/trazo_politica_bilateral.py` SHA `480e57a0…a569`,POLICY `PARES_BILATERALES_IGUALES_MEDIA_GEOMETRICA_CONSERVADORA`. Cuatro pares con objetivo idéntico; ambos válidos→media geométrica y fiabilidad multiplicada por1−discrepancia; un lado→espejo fiabilidad.35; ambos prior→.15; ninguno→inválido. El plan conserva8 directas originales separadas de fiabilidad bilateral efectiva.
- [x] SB-2: `tests/test_politica_bilateral.py` SHA `bfed5878…7942`,5/5 OK; log `build/test_politica_bilateral.log` SHA`8709f49c…4f90f`. Guardia en `cmd_aplicar` rechaza sin política, pares incompletos, objetivos desiguales o controles con nombre unilateral. `tools/trazo_medidas_a_modelo.py` SHA`c10459f0…8304`.
- [x] SB-3: r_a080 original directas L/R: brazo.732761/.401836→objetivo común.542632,factor.5484,rel.5484;antebrazo.500326/.319105→.399570,factor.6378,rel.6378;muslo.740640/.890344→.812049,factor.8319,rel.8319;pierna.484568/.468809→.476623,factor.9675,rel.9675.8/8 válidos con peso positivo,8 directas originales,14 controles. Mejora estimada17.8047% (más conservadora que20.14/19.71). Prediccionesδ: upperarmL+.010078,R−.001510;lowerarmL+.020426,R+.012930;upperlegL+.053123,R+.053522;lowerlegL+.001813,R+.000670. La simetría de objetivos no exige predicciones idénticas por lado.
- [x] SB-4: backup previo `build/backup_pre_simetria_bilateral_20261225/` 105archivos,manifiesto SHA`da6c0280…5871`,estado845. Aplicación con despachador y guardia:propuesta SHA`9678f305…30b0`,rc0,45.86s,previo845→**nuevo `85437f6026b8450bd27f03dad001589e5c3c646a8e0379c145b384f7ee1ab811`**,manifiesto coincide,render_changed/glb_import true;15controles distintos base,12dosis cambiaron respecto al previo. Render nuevo`9cf541e0…c458`,blend`174222a9…1384`,GLB`5515e36f…dfe8`;jiggle auto sincronizado con854…,blend`fb8df64f…a8f0`,GLB`89bf1931…3591`,84claves169huesos. Evidencia `build/aplicacion_simetrica_bilateral_20261225/`.
- [x] SB-5: medición por reflexión de la malla evaluada final (13.380vértices):current RMS**0.003124mm**,p95.000123mm,max.094894mm,0vértic>1mm y0>2mm,extensiónX±.4904784858. Original pre-aplicaciones RMS.003183mm;previo845 .003128mm. La base ya era simétrica y la nueva aplicación conserva la simetría geométrica. Evidencia `SIMETRIA_GEOMETRIA_FINAL.json`; no es validación antropométrica ni prueba de atractivo subjetivo.
- [x] SB-6: estado/documentación actualizados;T3fuente SHA`d2d1d05d…3e6e` intacta;binario sin cambios`5741afe7…04c9`;app permaneció cerrada para evitar concurrencia;la aplicación fue CLI con despachador real y no se hizo prueba visual nativa adicional esta pasada. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.

## Resultado y decisión
- **Porcentaje técnico:**6/6. **Estado:** `SIMETRIA_BILATERAL_APLICADA_Y_GEOMETRICAMENTE_VERIFICADA`.
- **Logrado:** objetivos por pares iguales, política conservadora y verificación por reflexión; cambio real del candidato con render/jiggle nuevos. Queda como iteración experimental reversible, sin afirmar perfección anatómica.

## Registro de alcance
- `PRODUCTO`: simetría bilateral conservadora para itaración estética del candidato experimental.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
