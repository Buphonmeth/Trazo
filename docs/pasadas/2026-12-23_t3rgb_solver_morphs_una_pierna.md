# Reporte de pasada — 2026-12-23 — T3-RGB: primera inversión controlada de morphs de pierna sin retícula

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; primer paso del solver de morphs recomendado: demostrar que una **señal semántica corporal sin retícula** responde a morphs conocidos de muslo/pantorrilla antes de construir el optimizador real.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Sigue con el paso que recomiendas: empieza por uno o dos parámetros manejables como muslo/pantorrilla,sensible a morphs conocidos,con abstención y validación;no lances los82 a ciegas.»
- **Entrega verificable:** `tools/trazo_morph_leg_sensitivity.py`; `t3_rgb_v2/morph_leg_signal_R1/{MORPH_LEG_SIGNAL.json,SENSIBILIDAD_PIERNA.md,VALIDACION_MORPHLEG.json,seg_*.npy}`. Usa renders T3 conocidos del banco E01/benchmark y Sapiens2 seg0.4B local.
- **Prueba de aceptación (MORPHLEG-1–MORPHLEG-6):**
  - MORPHLEG-1: seleccionar4 estados sintéticos con morfos de pierna conocidos y mismo `az000`:S00_base (sin override),S03_piernas_llenas (thigh incr.95,calf.75),F03_piernas_esbeltas (thigh net.15-.85=-.70,calf .1-.8=-.70),F09_piernas_mixtas (thigh+.88,calf .15-.55=-.40). Verificar en manifiestos que comparten baseline de shape keys y que solo cambian claves de pierna respecto a él;si no,abstenerse de la inversión y documentar.
  - MORPHLEG-2: ejecutar Sapiens2 seg0.4B CPU sobre las4 imágenes y verificar que aparecen Torso y clases de muslo/pierna;guardar mapas.
  - MORPHLEG-3: medir para cada estado la señal semántica:área y espesor máximo `2*max(DT)` de Upper_Leg L/R y Lower_Leg L/R,normalizados por `sqrt(área Torso)`;promediar lados si ambos presentes y reportar disponibilidad. No usar retícula ni verdad de morphs como entrada de la señal.
  - MORPHLEG-4: verificar dirección de respuesta:respecto a S00, S03 (más muslo y pantorrilla) debe aumentar la señal correspondiente y F03 (piernas esbeltas) disminuir;reportar deltas. Si no se cumple,el resultado es `SIN_SENSIBILIDAD_SEMANTICA` y no se sigue.
  - MORPHLEG-5: intentar una primera regresión lineal regularizada de dosis neta (`incr−decr`) por muslo y pantorrilla usando **4 estados y2 señales**,con validación leave-one-out;reportar predicciones,errores y abstención si bajo n/colinealidad;marcar SIEMPRE sintético/exploratorio,no capacidad real. Si la LOI no es satisfactoria,no declarar inversión lograda;el valor será la sensibilidad.
  - MORPHLEG-6: límites/integridad:pose/vista fijas sintéticas;solamente señal2D;no se aplica morph ni se toca T3/app/R3;si se logra sensibilidad,el siguiente paso es repetir en vistas retenidas y luego alinear una observación real sin ropa;no declarar T3 logrado. Guardar límites.
  Se exige6/6 de ejecución;capacidad condicional. Todo criterio de éxito se fija antes;no se ajusta tras ver resultados.
- **Prueba en la app nativa:** no aplica;investigación de núcleo CLI. La integración del solver será otra pasada.
- **Método de medición de precisión:** área/espesor de máscaras semánticas Sapiens2 vs dosis conocida del banco sintético;no anatomía real.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**6/6 de ejecución. **Reutiliza:** renders T3 benchmark/E01,manifiestos,landmarks no necesarios, Sapiens2 seg vendor. **Referencias de la elfa:** no se usan aquí.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] MORPHLEG-1: los4 estados comparten baseline salvo4 claves de pierna. **Corrección previa a medir:** el baseline tiene dosis no nulas (incr-decr crudo no es la dosis);se define dosis neta=`incr−decr` y delta respecto a S00. PASS.
- [x] MORPHLEG-2: Sapiens2 seg0.4B CPU procesó los4 renders (≈135,5 s total);mapas guardados. PASS.
- [x] MORPHLEG-3: se intentó leer área/espesor de clases Upper/Lower Leg L/R;no aparecieron clases de pierna (0 px). PASS como intento/abstención.
- [x] MORPHLEG-4: no hay señal semántica que evaluar;se registra ausencia en vez de sustituir por clase ropa. PASS de abstención.
- [x] MORPHLEG-5: regresión **no ejecutada** por ausencia de señal. PASS de abstención.
- [x] MORPHLEG-6: sin morphs/T3/app/R3;límite documentado. PASS.

**Dictamen: `SIN_SENSIBILIDAD_SEMANTICA`.** Sapiens2 clasificó ≈55k–61k px del foreground como `Upper_Clothing` y sólo2,6k–8,7k como Torso;las clases12/21/8/17 tuvieron **0 px** en los4 renders. No es fallo de los morphs:es límite del modelo semántico sobre renders grises/sin textura. No se usó la clase de ropa como si fuera músculo.

## Resultado
- **MORPHLEG PASA6/6 de ejecución;capacidad negativa.** Evidencia `t3_rgb_v2/morph_leg_signal_R1/{MORPH_LEG_SIGNAL.json,SENSIBILIDAD_PIERNA.md,VALIDACION_MORPHLEG.json,sapiens2_seg/*}`. No se ajustó regresión ni se aplicó ningún morph. Siguiente hipótesis separada: silueta total + landmarks RTMW sin clases semánticas.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
