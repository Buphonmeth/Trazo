# Reporte de pasada — 2026-12-23 — T3-RGB: estabilidad de proporciones 2D por pose/vista

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; siguiente paso tras PROP: comprobar qué proporciones 2D por partes son estables entre paneles/vistas del mismo frame y cuáles son dependientes de pose/ropa.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Continúa: ya tenemos las53 mediciones por observación; analiza su estabilidad por pose/vista antes de intentar convertirlas en circunferencias o malla.»
- **Entrega verificable:** `tools/trazo_rgb_part_stability.py`; `t3_rgb_v2/estabilidad_R1/{ESTABILIDAD_PROPORCIONES.json,ESTABILIDAD_PROPORCIONES.npz,RESUMEN_ESTABILIDAD.md,VALIDACION_EST.json}`. No nuevas mediciones ni modelos.
- **Prueba de aceptación (EST-1–EST-5):**
  - EST-1: leer `PROPORCIONES_2D_PARTES.json` validado (53 observaciones) y agrupar por vídeo+frame;reportar tamaños de grupo y cuántos tienen3 paneles.
  - EST-2: para ratios primarios (hombros/cadera,tronco/pierna,brazo/ap L/R,muslo/pierna L/R,cintura/cadera silueta,muslo/pierna silueta L/R) calcular por grupo dispersión relativa `(max−min)/mediana` y CV;resumir mediana,p90,máximo,n grupos. No eliminar outliers.
  - EST-3: usar etiquetas de orientación originales Raphael (`raphael_video_measurements.json`) para frame0/48/68/88 donde disponibles;presentar ratios por vista y evaluar si las variaciones coinciden con orientación o también ocurren entre paneles de misma orientación.
  - EST-4: clasificar cada ratio como `ESTABLE_POR_VISTA` si la mediana de dispersión relativa entre paneles es≤0,10 y el peor caso≤0,25;`INESTABLE` en otro caso;reportar cobertura. Criterio fijado antes;no cambiarlo tras ver resultados. Es una prueba de consistencia2D,no de exactitud anatómica.
  - EST-5: límites/integridad: no promediar como tamaño real,no imputar;grupos con <3paneles se reportan;Ropa/pose pueden explicar inestabilidad;T3/app/R3 intactos.
  Se exige5/5 de ejecución;estabilidad condicional. Solo ratios que pasen podrán considerarse candidatos para el siguiente paso (circunferencias/aproximación de forma).
- **Prueba en la app nativa:** no aplica;análisis local CLI.
- **Método de medición de precisión:** dispersión intra-frame de ratios2D normalizados;no anatomía.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**5/5 ejecución;estabilidad condicional. **Reutiliza:** PROP JSON y metadatos de orientación Raphael. **Referencias de la elfa:** no.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] EST-1: leídas las53 mediciones;25 grupos vídeo+frame:14 grupos Raphael de tamaño3,11 grupos giro de tamaño1 (sin réplica entre paneles en A). PASS.
- [x] EST-2: dispersión intra-frame y CV por ratio calculadas;se usan los14 grupos repetidos para el criterio. PASS.
- [x] EST-3: ratios por orientación original Raphael extraídos (front/front/front,profile/profile/profile,back/back/back y frame0 mixto). PASS.
- [x] EST-4: clasificación aplicada con criterio previo mediana≤0,10 y máximo≤0,25. PASS como reporte.
- [x] EST-5: no se imputó ni promedió como tamaño real;T3/app/R3 intactos. PASS.

## Resultados de estabilidad

De los25 grupos, sólo los **14 grupos Raphael** tienen3 paneles para medir dispersión intra-frame. Giro aporta11 observaciones A, todas con un solo panel asociado; no permiten esta prueba de consistencia.

| Ratio | Grupos≥2 | Disp. rel. mediana | p90 | Máxima | Clasificación |
|---|---:|---:|---:|---:|---|
| hombros/cadera |14 |0,1156 |— |0,9273 | **INESTABLE** |
| tronco/pierna |14 |0,0970 |— |0,1966 | ESTABLE_POR_VISTA |
| brazo/antebrazo L |14 |0,0784 |— |0,3490 | **INESTABLE** |
| brazo/antebrazo R |14 |0,0620 |— |0,2576 | **INESTABLE** |
| muslo/pierna L |14 |0,0534 |— |0,1017 | **ESTABLE_POR_VISTA** |
| muslo/pierna R |14 |0,0445 |— |0,1189 | **ESTABLE_POR_VISTA** |
| cintura/cadera silueta |14 |0,0610 |— |0,5276 | **INESTABLE** |
| muslo/pierna silueta L |14 |0,1148 |— |2,1140 | **INESTABLE** |
| muslo/pierna silueta R |14 |0,0903 |— |0,9429 | **INESTABLE** |

### Efecto de la vista y de la pose

En Raphael frame0 (front/profile/back):

- hombros/cadera: **1,513 / 1,971 / 1,619** (el perfil casi duplica la anchura aparente).
- cintura/cadera de silueta: **0,695 / 1,046 / 0,679**.
- muslo/pierna L: **1,081 / 1,109 / 1,012** (mucho más estable).

En frame48, los tres paneles son **front/front/front** y los ratios hombros/cadera son1,584/1,600/1,553;cintura/cadera0,909/0,916/0,918. En frame68 los tres son **profile/profile/profile**,pero hombros/cadera varía1,918/1,951/1,383,demasiado grande para explicarse sólo por orientación: hay efecto de pose/segmentación. Por tanto, **la inestabilidad no es sólo perspectiva**.

**Lectura:** los únicos candidatos que sobreviven a esta criba intra-Raphael son `tronco/pierna` y `muslo/pierna` de landmarks. Pero `tronco/pierna` ya mostraba diferencia enorme entre vídeos (giro1,022 vs Raphael0,604),así que no está validado como proporción anatómica;`muslo/pierna` es el más prometedor. Ningún ratio de silueta supera el criterio.

## Resultado
- **EST PASA5/5 de ejecución.** Evidencia `t3_rgb_v2/estabilidad_R1/{ESTABILIDAD_PROPORCIONES.json,ESTABILIDAD_PROPORCIONES.npz,RESUMEN_ESTABILIDAD.md,VALIDACION_EST.json}`. 
- **Conclusión:** de9 ratios evaluados,sólo **tronco/pierna** y **muslo/pierna L/R** de landmarks son estables dentro de los paneles Raphael con el criterio predefinido. Hombros/cadera y las anchuras de silueta no son estables por vista/pose. Sólo `muslo/pierna` parece candidato robusto;ninguno se valida aún como anatomía real. No se pasa a circunferencias con estos ratios inestables;R3 bloqueado,T3/app intactos.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
