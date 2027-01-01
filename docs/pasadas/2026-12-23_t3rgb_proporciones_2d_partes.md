# Reporte de pasada — 2026-12-23 — T3-RGB: proporciones 2D por partes anatómicas en las 53 observaciones A

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; primer cálculo de proporciones 2D por partes sobre las observaciones `A_dual_limpia` del consumidor multimodal.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Comienza a medir proporciones 2D por partes anatómicas sobre las53 observaciones A: longitudes y anchuras locales normalizadas,por observación,con abstención cuando la máscara no permite medir la parte. No promedies como estimación final.»
- **Entrega verificable:** `tools/trazo_rgb_part_proportions.py`; `t3_rgb_v2/proporciones2d_partes_R1/{PROPORCIONES_2D_PARTES.json,PROPORCIONES_2D_PARTES.npz,RESUMEN_PROPORCIONES_2D.md,VALIDACION_PROP.json}`.
- **Prueba de aceptación (PROP-1–PROP-5):**
  - PROP-1: consumir las53 A de `EVIDENCIA_FUSIONADA.json`;verificar11 giro+42 Raphael y trazabilidad a detección/silueta.
  - PROP-2: reconstruir máscara binaria rellenando el contorno R2 guardado en coords originales (offset R2a Raphael);comprobar que coincide con el área/bbox del descriptor;no usar máscaras nuevas ni modelos.
  - PROP-3: por observación calcular medidas locales corporales:
    * longitudes2D entre landmarks: hombro-hombro,cadera-cadera,tronco (centro hombros→centro caderas),brazo superior/antebrazo L/R,muslo/pierna L/R;normalizadas por altura del bbox de23 landmarks.
    * anchuras locales de silueta perpendiculares al eje del hueso mediante muestreo continuo alrededor del punto medio: brazo superior,antebrazo,muslo,pierna L/R;y anchuras de silueta a nivel torácico, cintura y cadera entre el centro de hombros y caderas (sección horizontal en esos niveles). Cada anchura se normaliza por altura del bbox de landmarks.
    * ratios adimensionales: hombros/cadera;tronco/(muslo+pierna);brazo superior/antebrazo L/R;muslo/pierna L/R. Se guardan por observación.
  - PROP-4: cobertura por medida (n finitos de53);resumen por vídeo con mediana,IQR y rango (solo descriptivo,no estimador final);listar abstenciones/motivos;no imputar ceros. Reportar si alguna medida de silueta se contamina por ropa/contacto sin poder resolverlo.
  - PROP-5: límites/integridad: son proporciones2D en píxeles normalizados,no circunferencias ni cm reales;pose/ropa sesgan;no se promedian como valor del sujeto;no se toca T3/app/R3 ni se entrena. 
  Se exige5/5 de ejecución. Cualquier resultado se reporta como descriptores por observación;sin validación real.
- **Prueba en la app nativa:** no aplica;análisis local CLI.
- **Método de medición de precisión:** longitudes/anchos locales2D normalizados por altura observada;no anatomía.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados,R7 0/368233.
- **Porcentaje esperado:**5/5 de generación;utilidad condicional. **Reutiliza:** fusión A,estado unificado,R0c y contornos R2. **Referencias de la elfa:** no.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] PROP-1: consumidas las **53 A** (11 giro+42 Raphael),con trazabilidad a detección/silueta. PASS.
- [x] PROP-2: reconstruida la máscara rellenando contorno R2 en coords originales;coincide con área almacenada (|ratio−1|<1 % en todas). PASS.
- [x] PROP-3: medidas11 longitudes normalizadas,11 anchuras de silueta normalizadas y ratios;abstenciones con motivo. PASS.
- [x] PROP-4: resumen por medida/vídeo,cobertura y cuantiles. PASS.
- [x] PROP-5: límites documentados;no cm reales,circunferencias,morphs ni estimación final. T3/app/R3 intactos. PASS.

**Correcciones de implementación antes del resultado final:** el eje de muestreo torácico estaba girado (se pasó dirección horizontal en vez de vertical,dejando sin medida las3 anchuras de torso);se corrigió a dirección del eje corporal vertical y el muestreo normal quedó horizontal. Además una colisión de nombres entre ratio `silhouette_waist_to_hip_width` y ancho `silhouette_torso_waist` hacía fallar el resumen;se separó el tratamiento de anchuras/ratios. Pasada final **PASA5/5**.

## Resultados descriptivos por observación (no estimación final)

Las53 observaciones tienen los11 **ratios derivados de landmarks**;las anchuras de silueta tienen abstenciones:

| Medida normalizada por altura | n/53 | Mediana | IQR | Rango |
|---|---:|---:|---|---|
| Hombro-hombro (landmark) |53 |0,1591 |0,0761–0,1705 |ver JSON |
| Cadera-cadera (landmark) |53 |0,1034 |0,0663–0,1108 |ver JSON |
| Tronco |53 |0,2976 |0,2913–0,3027 |ver JSON |
| Brazo superior L / R |53/53 |0,1636 /0,1673 |— |ver JSON |
| Antebrazo L / R |53/53 |0,1347 /0,1362 |— |ver JSON |
| Muslo L / R |53/53 |0,2572 /0,2565 |— |ver JSON |
| Pierna L / R |53/53 |0,2308 /0,2293 |— |ver JSON |
| Silueta pecho / cintura / cadera |53/53 |0,2268 /0,1969 /0,2204 |— |ver JSON |
| Silueta brazo sup. L/R |45/44 |0,2199 /0,2229 |— |faltan8/9 |
| Silueta antebrazo L/R |47/47 |0,1527 /0,1622 |— |faltan6/6;IQR amplio |
| Silueta muslo L/R |53/53 |0,1956 /0,1977 |— |— |
| Silueta pierna L/R |51/49 |0,1528 /0,1518 |— |faltan2/4 |

Ratios adimensionales principales:

| Ratio | n/53 | Mediana | IQR |
|---|---:|---:|---|
| hombros/cadera (landmarks) |53 |**1,5443** |1,4444–1,6435 |
| tronco/pierna media |53 |**0,6149** |0,5857–0,6375 |
| brazo superior/antebrazo L |53 |1,2141 |1,1614–1,2673 |
| brazo superior/antebrazo R |53 |1,2183 |1,1806–1,2673 |
| muslo/pierna L |53 |1,1112 |1,0642–1,1861 |
| muslo/pierna R |53 |1,0992 |1,0624–1,1613 |
| cintura/cadera de silueta |53 |0,9073 |0,8762–0,9888 |
| muslo/pierna de silueta L / R |51/49 |1,2105 /1,2440 |amplio |

**Por vídeo:** hombros/cadera mediano giro1,5299 vs Raphael1,5485 (cercano),cintura/cadera de silueta 0,8974 vs0,9128;pero **tronco/pierna media giro1,0217 vs Raphael0,6036**. Esta diferencia grande muestra que el ratio2D de tronco/pierna es muy dependiente de la pose/dominio y no debe presentarse como proporción anatómica estable. Los anchos de antebrazo tienen cuartiles bajos y abstenciones por centro fuera de silueta/límites;se reportan como no disponibles,no como cero.

## Resultado
- **PROP PASA5/5.** Evidencia `t3_rgb_v2/proporciones2d_partes_R1/{PROPORCIONES_2D_PARTES.json,PROPORCIONES_2D_PARTES.npz,RESUMEN_PROPORCIONES_2D.md,VALIDACION_PROP.json}`;SHA `fed099b3…`. Se han medido **por observación** longitudes corporales, anchuras locales de silueta y ratios adimensionales sobre las53 A.
- **Lectura:** hay señal numérica aprovechable (p.ej.hombros/cadera≈1,54 y cintura/cadera de silueta≈0,91 consistentes entre vídeos),pero también variación fuerte entre dominios/pose (tronco/pierna1,02 vs0,60) y abstenciones en extremidades. Son **proporciones2D de imagen**,no circunferencias ni medidas anatómicas;no se colapsan a una media del sujeto. Próximo paso: validar estabilidad por pose/multivista o comparar contra una referencia controlada;no usar aún para morphs ni R3.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
