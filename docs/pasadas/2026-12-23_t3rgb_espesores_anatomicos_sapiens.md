# Reporte de pasada — 2026-12-23 — T3-RGB: espesores anatómicos 2D en referencias sin ropa

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; después de SNU: derivar de las máscaras Sapiens2 sin ropa un primer perfil de **espesores locales por parte anatómica**, sin confundirlos con ropa.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Continúa: usa la segmentación de las8 referencias sin ropa para medir espesores/grosores aproximados de brazos,piernas,torso por pose y ver qué señal corporal tenemos para guiar morphs.»
- **Entrega verificable:** `tools/trazo_body_part_thickness.py`; `t3_rgb_v2/espesores_cuerpo_R1/{ESPESORES_CUERPO.json,ESPESORES_CUERPO.npz,RESUMEN_ESPESORES_CUERPO.md,VALIDACION_BODY1.json}`.
- **Prueba de aceptación (BODY1-1–BODY1-5):**
  - BODY1-1: para cada una de las8 poses cargar mapa Sapiens2 predicho y sus landmarks RTMW corporales del `wireframe` correspondiente;verificar dimensiones coincidentes y cobertura de clases.
  - BODY1-2: para cada máscara de parte anatómica (upper/lower arm L/R,upper/lower leg L/R,Torso) calcular área,perímetro y **espesor local máximo** `2*max(distancia euclídea al fondo)` (distancia de transformada);calcular **espesor máximo normalizado** por `sqrt(área_torso)` y por espesor máximo del Torso. No estimar el ancho por bbox global ni usar ropa.
  - BODY1-3: además, para brazos/piernas usar landmarks hombro-codo,etc.,y calcular espesor en el punto medio como longitud de la intersección de la máscara de esa clase con la perpendicular al hueso;reportar n disponible y abstenciones.
  - BODY1-4: reportar por pose y parte;resumen descriptivo mediana/IQR/rango de ratios normalizados entre las8 poses. No promediar como medida final;al no haber vistas repetidas del mismo cuerpo no se puede estimar ruido intra-sujeto.
  - BODY1-5: límites/integridad: espesores2D en píxeles normalizados;dependen de pose/ángulo/oclusión/segmentación;no son circunferencias,no son cm reales,no se aplican morphs ni T3/R3. Sapiens2 licencia propia registrada. 
  Se exige5/5 de ejecución;utilidad condicional. Sólo partes presentes se miden;faltantes=`null`+motivo.
- **Prueba en la app nativa:** no aplica;análisis local.
- **Método de medición de precisión:** espesores2D de máscaras semánticas;no anatomía real.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**5/5 ejecución. **Reutiliza:** SNU mapas Sapiens2,wireframes/landmarks sin ropa. **Referencias de la elfa:** no se alteran.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] BODY1-1:8 mapas Sapiens2 y8 wireframes RTMW cargados;dimensiones coincidentes. PASS.
- [x] BODY1-2: DT máximo y anchura perpendicular por parte calculados;normalización por sqrt(área Torso). PASS.
- [x] BODY1-3: anchuras perpendiculares disponibles sólo parcialmente;abstenciones registradas con motivo. PASS.
- [x] BODY1-4: resumen mediana/IQR/rango por parte;sin promedio final. PASS.
- [x] BODY1-5: no se aplicaron morphs ni se tocó T3/app/R3. PASS.

### Espesor máximo local (2·máx.DT), normalizado por sqrt(área Torso)

| Parte | n/8 | Mediana | IQR | Rango |
|---|---:|---:|---|---|
| brazo superior L |8 |0,1657 |0,1233–0,1736 |0,0977–0,2116 |
| brazo superior R |8 |0,1370 |0,1145–0,1626 |0,0366–0,2154 |
| antebrazo L |7 |0,1814 |0,1212–0,2016 |0,0917–0,2323 |
| antebrazo R |7 |0,1061 |0,0463–0,1596 |0,0075–0,1941 |
| muslo L |8 |0,5339 |0,4329–0,6311 |0,2030–0,8431 |
| muslo R |8 |0,4651 |0,3203–0,5370 |0,2022–0,6430 |
| pierna L |3 |0,4082 |0,3673–0,4460 |0,3264–0,4837 |
| pierna R |6 |0,1016 |0,0152–0,2588 |0,0037–0,3862 |
| torso (ratio dt/sqrt area) |8 |0,7180 |— |0,6034–0,7856 |

### Anchura perpendicular al hueso en punto medio

Cobertura muy baja: brazo superior L0/8,R1/8;antebrazo L4/8,R3/8;muslo L6/8,R5/8;pierna L1/8,R1/8. Las razones más frecuentes son centro del hueso fuera de la máscara Sapiens2 de esa clase,clase ausente/parcial u oclusión. Por tanto este método **no está listo** para medir todas las partes;los valores disponibles se conservan por pose en JSON/NPZ.

**Lectura:** el espesor máximo por distancia euclídea es más disponible que el corte perpendicular,pero tiene dispersión enorme (p.ej.muslo L0,20–0,84;antebrazo R hasta0,007 por fragmento). Parte de esa dispersión es real por pose/oclusión y parte por errores de segmentación;no se puede usar todavía como verdad ni aplicar morphs directamente. Tampoco hay vistas repetidas del mismo cuerpo para estimar ruido.

## Resultado
- **BODY1 PASA5/5 de ejecución.** Evidencia `t3_rgb_v2/espesores_cuerpo_R1/{ESPESORES_CUERPO.json,ESPESORES_CUERPO.npz,RESUMEN_ESPESORES_CUERPO.md,VALIDACION_BODY1.json}`. Primer perfil de espesores2D por partes sin contaminación principal de vestido,pero con cobertura parcial y dispersión alta.
- **Decisión:** no aplicar morphs todavía. El siguiente paso debería mejorar la correspondencia de clases/lados y calibrar la dispersión con múltiples vistas o con el modelo T3 en pose;este perfil sirve como **observación candidata**,no como objetivo validado. T3/app/R3 intactos.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
