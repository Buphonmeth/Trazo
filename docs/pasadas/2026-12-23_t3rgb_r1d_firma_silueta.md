# Reporte de pasada — 2026-12-23 — T3-RGB R1d-a: compatibilidad de firma de anchuras de silueta real vs plantillas T3

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; **R1d-a**: tras NO SUFICIENTE de pose guiada por landmarks, medir si la silueta densa R2 real es compatible con las plantillas de silueta T3 S00_base (12 azimuts) mediante firma de101 anchuras normalizadas. Es diagnóstico previo a cualquier optimización silueta-dominante; no estima proporciones.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Antes de intentar pose articulada por silueta, comprueba si las siluetas reales se parecen siquiera a las plantillas de la malla T3 en reposo; si no, el problema no es sólo el optimizador.»
- **Entrega verificable:** `tools/trazo_rgb_silhouette_signature_r1d.py`; `t3_rgb_v2/pose_articulada_R1c/FIRMA_SILUETA_R1D.json`; comparación por grupo (giro R2a,Raphael R2a/R2b,Gemini R2a/R2b) contra T3 S00_base az0–330, usando perfiles R2a/R2b.
- **Prueba de aceptación (R1d-a1–R1d-a4):** usar sólo perfiles de anchura exterior normalizados por altura de R2a/R2b y máscaras GT T3 S00_base12 az; distancia RMS media de anchura por perfil y elegir mejor plantilla; reportar n,mediana,mín,p90,fracción RMS≤0,03/0,05 y azimuts frecuentes. **Capacidad `FIRMA_SILUETA_NO_COMPATIBLE_CON_REPOSO` si <50 % de siluetas tienen RMS≤0,05** (criterio declarado antes de formalizar; asegura no favorable). Si no compatible, no se abre optimización articulada ciega con estas plantillas; se documenta necesidad de normalizar pose/obtener mejor fuente. Integridad T3/app/R0/R0b/R2 intactos.
- **Prueba en la app nativa (obligatoria si PRODUCTO):** no aplica; diagnóstico CLI, T4 pendiente.
- **Método de medición de precisión (obligatorio si BASE_ANATOMICA):** RMS de perfiles de anchura normalizados; no anatomía.
- **Medidas de la base (obligatoria si PRODUCTO):** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**4/4 diagnóstico; capacidad condicional. **Reutiliza:** R2a/R2b `widths_norm`, benchmark_v01 `masks_gt` S00_base. **Referencias de la elfa:** no.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] R1d-a1: insumos R2a/R2b y máscaras T3 S00_base12 azimuts usados sin modificar. PASS.
- [x] R1d-a2: firma de101 anchuras calculada por cada silueta real (n=186) y comparada a las12 plantillas T3. PASS.
- [x] R1d-a3: aplicado criterio previo RMS≤0,05→ningún grupo≥50 %. PASS como reporte.
- [x] R1d-a4: sin alineación optimizada, sin morphs; T3/app/R0/R0b/R2 intactos. PASS.

| Grupo | n | RMS mediano | Mínimo | p90 | Fracción RMS≤0,05 |
|---|---:|---:|---:|---:|---:|
| Giro R2a |128 |0,13517 |0,07493 |0,16070 |0 % |
| Gemini R2a |4 |0,14472 |0,04617 |0,15763 |25 % |
| Raphael R2a |12 |0,05366 |0,03044 |0,05531 |33,3 % |
| Gemini R2b |12 |0,13789 |0,04742 |0,17971 |8,3 % |
| Raphael R2b |30 |0,05346 |0,02990 |0,05564 |36,7 % |

**Capacidad `FIRMA_SILUETA_NO_COMPATIBLE_CON_REPOSO`:** ninguna silueta real coincide suficientemente con la firma de anchuras de la malla T3 en reposo; incluso Raphael queda con RMS~0,053–0,054. Giro/Gemini ~0,135–0,145. La silueta incluye pose/brazos/ropa que la plantilla en reposo no explica.

## Resultado
- **R1d-a PASA4/4 como diagnóstico; compatibilidad de firma de silueta NO.** Evidencia `FIRMA_SILUETA_R1D.json` SHA `8b4dcdcf…`; validación `VALIDACION_R1D.json`.
- **Decisión:** con la evidencia disponible, ni landmarks (R1/R1b/R1c-b) ni la firma de silueta contra T3 en reposo son compatibles. **No se debe abrir una optimización articulada a ciegas ni estimar proporciones R3.** T3 real queda **NO SUFICIENTE con las fuentes/observaciones actuales**. Se necesita una nueva captura controlada/pose comparable o un modelo de pose independiente validado; no se modifica T3/app.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
