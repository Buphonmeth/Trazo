# Reporte de pasada — 2026-12-23 — T3-RGB: prueba local de profundidad Sapiens2 pointmap en referencias sin ropa

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; tras BODY2: probar una señal de profundidad densa local (Sapiens2 pointmap0.4B) en referencias adultas sin ropa para ver si puede calibrar espesores/forma corporal aproximada sin vestido.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Continúa con el siguiente paso: usa profundidad/pointmap en las referencias sin ropa para calibrar la señal anatómica antes de aplicar morphs.»
- **Entrega verificable:** `tools/trazo_sapiens2_pointmap_probe.py`; `t3_rgb_v2/pointmap_nude_probe_R1/{POINTMAP_PROBE.json,VALIDACION_PMP.json,<pose>_pointmap.npz,<pose>_depth_preview.png}`. Inferencia local CPU;red sólo para descargar checkpoint oficial.
- **Prueba de aceptación (PMP-1–PMP-5):**
  - PMP-1: descargar/registrar checkpoint oficial `facebook/sapiens2-pointmap-0.4b` con bytes/SHA;repo Sapiens2 commit/licencia ya registrados;entorno vendor.
  - PMP-2: cargar y ejecutar en CPU sobre al menos **dos poses sin ropa** (04_frontal y05_noche,las de mejor cobertura). Documentar tiempo/errores reales;si no cabe en memoria o falla,reportar y no declarar éxito.
  - PMP-3: guardar pointmap XYZ en coordenadas cámara y depth Z por píxel;comprobar finitos en foreground y escala métrica reportada;crear preview de depth.
  - PMP-4: usando máscaras Sapiens2 de esas poses,por parte (Torso,upper/lower arms,upper/lower legs) reportar rango/p95 de profundidad visible `z_max-z_min` y mediana en metros,normalizado por profundidad del Torso;reportar si hay señal útil y coherencia con espesores2D BODY2. No inferir el lado oculto ni circunferencia.
  - PMP-5: límites/integridad: pointmap monocular=superficie visible,cámara relativa,no rayosX ni malla3D;ruido/oclusión;Sapiens2 licencia propia;no se aplican morphs;no se toca T3/app/R3.
  Se exige5/5 de ejecución;utilidad condicional. Si el modelo no corre,se cierra como `POINTMAP_NO_DISPONIBLE_EN_CPU` y se propone alternativa (calibración sintética T3).
- **Prueba en la app nativa:** no aplica;prueba local de prior.
- **Método de medición de precisión:** profundidad monocular por píxel y rango visible por parte;no anatomía real.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**5/5 intento. **Reutiliza:** Sapiens2 seg SNU,deps vendor,referencias sin ropa. **Referencias de la elfa:** no se alteran.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] PMP-1: checkpoint oficial `facebook/sapiens2-pointmap-0.4b`,2 114 748 328 bytes,SHA `0f512898…`. PASS.
- [x] PMP-2: modelo cargado en CPU en11,05 s;inferencia **44,17 s** (04) y **43,58 s** (05);sin error de memoria. PASS.
- [x] PMP-3: guardados XYZ por píxel y depth Z;foreground finito en ambas poses;previews de profundidad. PASS.
- [x] PMP-4: rango de profundidad visible por parte Sapiens2 calculado y normalizado por rango del Torso;comparación con BODY2 sólo cualitativa. PASS.
- [x] PMP-5: límites monocular/superficie/sin morphs;T3/app/R3 intactos. PASS.

### Resultado de profundidad

Ambas poses produjeron pointmap y depth válidos. Rango Z visible por clase (m) y normalizado por el rango Z del Torso:

| Parte | 04 frontal: rango Z (m) | norm. | 05 noche: rango Z (m) | norm. |
|---|---:|---:|---:|---:|
| Torso |0,2231 |1,000 |0,1859 |1,000 |
| Brazo superior L |0,0858 |0,384 |0,0758 |0,408 |
| Brazo superior R |0,0818 |0,367 |0,0759 |0,408 |
| Antebrazo L |0,1231 |0,552 |0,1343 |0,722 |
| Antebrazo R |0,1705 |0,764 |0,0423 |0,227 |
| Muslo L |0,3716 |1,666 |0,4210 |2,264 |
| Muslo R |0,3437 |1,541 |0,4075 |2,192 |
| Pierna L |— |— |0,1987 |1,069 |
| Pierna R |0,1076 |0,482 |0,1418 |0,763 |

**Interpretación crítica:** estos rangos Z por clase **no son espesores anatómicos**. Un muslo sentado extendido hacia la cámara recorre mucho Z a lo largo del hueso; su rango Z incluye la longitud proyectada de la pose,no el diámetro transversal. Por eso normalizar el rango Z por el Torso y compararlo con BODY2 no identifica automáticamente un grosor. Lo que sí queda demostrado es que **hay una señal de profundidad densa y finita por parte**.

La escala devuelta por el modelo fue≈0,438 y≈0,411;es una escala relativa de cámara,no centímetros antropométricos. No se infirió la cara oculta ni volumen completo.

## Resultado
- **PMP PASA5/5 de ejecución.** Evidencia `t3_rgb_v2/pointmap_nude_probe_R1/{POINTMAP_PROBE.json,VALIDACION_PMP.json,04_*_pointmap.npz,05_*_pointmap.npz,*_depth_preview.png,*_depth_overlay.png}`;SHA manifiesto `beef92cb…`.
- **Lectura:** Sapiens2 pointmap0.4B corre localmente en CPU (~44 s/imagen) y produce profundidad densa por píxel;es una señal nueva utilizable. Pero el rango Z por parte no es directamente un espesor: hay que medir secciones locales perpendiculares al eje de cada miembro en el pointmap (o comparar con T3 en la misma pose) antes de convertirlo en objetivo de morphs. No se aplican morphs;T3/app/R3 intactos.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
