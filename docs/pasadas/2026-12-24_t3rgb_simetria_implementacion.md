# Reporte de pasada — 2026-12-24 — T3-RGB: implementación de relleno contralateral y comprobación de asimetría

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; implementar la política SIM:relleno automático desde el lado contralateral cuando falta/está poco fiable una medida,y comprobación de asimetría cuando ambos lados existen,en mediciones corporales,pose y apariencia.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Entonces implementa el relleno contralateral automático y la comprobación de asimetría en mediciones,pose y apariencia.»
- **Entrega verificable:** `tools/trazo_simetria.py` (utilidades+ejecución local); `tools/test_simetria_contralateral.py` (casos sintéticos); `t3_rgb_v2/simetria_R1/{MEDIDAS_SIMETRIA.json,POSE_SIMETRIA.json,APARIENCIA_SIMETRIA.json,RESUMEN_SIMETRIA.md,VALIDACION_SIMETRIA.json}`. Aplica sobre BODY2,CP1 RTMW07/01 y biblioteca de areolas existentes. No modifica esos insumos.
- **Prueba de aceptación (SIMPL-1–SIMPL-6):**
  - SIMPL-1 **mediciones:** leer BODY2; por pareja L/R de brazos,piernas y pierna inferior usar `new_mid_width_norm_by_sqrt_torso_area` y `side_match` como fiabilidad. Si un lado falta o el `side_match` es falso y el otro es fiable,rellenar el lado ausente con el valor contralateral y estado `inferido_por_simetria_contralateral` + motivo. Si ambos son fiables,conservar por separado y calcular diferencia relativa;clasificar `simetria_compatible` si≤0,20 o `asimetria_robusta_observada` si>0,20 (no sobrescribir/promediar). Si ambos faltan,dejar `sin_observacion_contralateral`. No inventar valores.
  - SIMPL-2 **pose:** a partir de puntos RTMW23 con scores,canonicalizar tórax con hombros5/6 y caderas11/12 (origen centro tórax,eje vertical del torso,normalizado por longitud del torso). Calcular discrepancia de simetría entre lados espejados de shoulders,elbows,wrist,hips,knees,ankles disponibles. Si error medio≤0,12,permitir rellenar una articulación faltante o de score<0,60 con el espejo de su contralateral y marcarla inferida;si la pose es asimétrica,no inventar coordenadas (abstención) y reportar cuáles lados son observados. Probar sobre CP1 07 (asimétrica) y01/analizar;no usar para invalidar observaciones ni reemplazar RTMW fuerte.
  - SIMPL-3 **apariencia:** emparejar variantes de areola `<pose>_1` y `<pose>_2` de la biblioteca;si falta una usable,proponer la contralateral con estado inferido;si ambas existen,comparar color central medio y reportar `color_delta_rgb` y aviso de asimetría si>25 sin promedio forzado. Son apariencias no aplicadas a UV.
  - SIMPL-4: tests sintéticos: pareja incompleta→relleno; pareja completa ruidosa→regular/simétrica conservando ambos; asimetría grande→preservada/no se promedia; ninguno→abstención; pose simétrica con missing→espejo; pose asimétrica→abstención; apariencia faltante→contralateral; apariencia con diferencia grande→flag. Todos deben pasar.
  - SIMPL-5: ejecutar con datos reales existentes y reportar cuántos rellenos se hicieron en BODY2,cuántas asimetrías robustas se observaron,qué pasó en pose07/01 y apariencia;separar explícitamente `observado` y `inferido`. Guardar hashes.
  - SIMPL-6: límites/integridad: son heuristicas/etiquetas,no verdad anatómica ni validación de gates;no se modifica T3,referencias,paleta,BODY2,CP1 ni app;salida de relleno no cuenta como observación directa;`measurement_fit=false`.
  Se exige6/6 de ejecución. No se promete que una pose asimétrica se pueda rellenar por espejo:en ese caso la abstención es el resultado correcto.
- **Prueba en la app nativa:** no aplica;núcleo CLI. La integración futura en solver/editor será otra pasada con prueba nativa.
- **Método de medición de precisión:** diferencia relativa L/R y error de simetría normalizado en marco torácico;proxy de cribado,no anatomía.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados,R7 0/368233.
- **Porcentaje esperado:**6/6 ejecución. **Reutiliza:** BODY2,CP1 observaciones07/01,biblioteca de apariencias de areola. **Referencias de la elfa:** no se tocan.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] SIMPL-1: BODY2 procesado (8 poses×4parejas=32):**4 rellenos contralaterales**,8 pares simétricos compatibles,17 asimetrías robustas observadas,3 sin observación contralateral. No se promediaron asimetrías. PASS.
- [x] SIMPL-2: marco torácico normalizado y error de simetría calculados para07 y01. **Ambas quedan `pose_asimetrica_abstiene_relleno`**:07 error0,196042,01error0,146783>0,12;0 rellenos. El test sintético demuestra que una pose simétrica sí puede rellenar una articulación ausente. PASS.
- [x] SIMPL-3:7 parejas de apariencia de areola:2 compatibles,5 con diferencia de color a revisar,0 rellenos reales (todas tenían ambos lados). El test sintético demuestra que si falta una variante propone la contralateral. PASS.
- [x] SIMPL-4: tests sintéticos **8/8** PASS (`tools/test_simetria_contralateral.py`) incluyendo relleno,asimetría preservada,abstención sin contralateral,pose simétrica/asimétrica y apariencia. PASS.
- [x] SIMPL-5: evidencia `t3_rgb_v2/simetria_R1/{MEDIDAS_SIMETRIA.json,POSE_SIMETRIA.json,APARIENCIA_SIMETRIA.json,RESUMEN_SIMETRIA.json,RESUMEN_SIMETRIA.md,VALIDACION_SIMETRIA.json}` creada con hashes de entrada. PASS.
- [x] SIMPL-6: no se modificaron T3,BODY2,CP1,apariencia ni app;toda inferencia etiquetada;gates intactos. PASS.

### Resultado real de la ejecución

**Mediciones BODY2**

| Estado | Pares |
|---|---:|
| Relleno contralateral (un lado faltante/no fiable) | **4** |
| Simetría compatible (ambos observados, diferencia≤20 %) | **8** |
| Asimetría robusta observada (ambos,>20 %;no se promedia) | **17** |
| Sin observación contralateral (ambos faltantes) | **3** |

Las17 diferencias robustas son una señal de alarma sobre ruido de segmentación/pose en BODY2,no una afirmación de anatomía asimétrica.

**Pose**

-07_arrodillada_lago: error simétrico medio normalizado **0,196042** → asimétrica;no se rellena ningún tobillo por espejo.
-01_sentada_pierna_arriba: **0,146783** → asimétrica;tampoco se rellena.
- El relleno de pose sólo se aplica si la pose normalizada es compatible con simetría(≤0,12). El caso sintético simétrico lo comprobó.

**Apariencia**

-7 parejas evaluadas: **2 compatibles**,**5 con diferencia de color central a revisar**;
- no hubo apariencias faltantes reales,por lo que los rellenos reales son0;el caso sintético de variante faltante pasó.
- La diferencia de color incluye iluminación/inclinación;no se promediaron las dos apariencias.

## Resultado
- **SIMPL PASA6/6 de ejecución y8/8 tests unitarios.** El relleno automático contralateral y la comprobación de asimetría ya existen como módulo CLI (`tools/trazo_simetria.py`) y se ejecutaron sobre mediciones,pose y apariencia. Se rellenaron4 pares de medidas;las poses reales analizadas son asimétricas y se abstuvo el espejo;apariencia queda indexada con avisos. **No se integró aún en los botones/solver de la app ni se aplicó a T3**;los datos inferidos no cuentan como observaciones directas. T3/app/gates intactos;`measurement_fit=false`.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
