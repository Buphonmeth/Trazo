# Reporte de pasada — 2026-12-23 — T3-RGB: sensibilidad de morphs de pierna usando silueta total + landmarks

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; tras MORPHLEG (Sapiens2 etiquetó las piernas sintéticas como ropa): probar la alternativa separada de medir silueta total guiada por landmarks RTMW externos,sin retícula interna ni clases semánticas.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Sigue con el paso recomendado: demuestra sensibilidad de uno o dos morphs de pierna con una señal 2D disponible y abstráete de usar como verdad la retícula sintética.»
- **Entrega verificable:** `tools/trazo_morph_leg_silhouette_sensitivity.py`; `t3_rgb_v2/morph_leg_signal_R2/{MORPH_LEG_SILHOUETTE.json,SENSIBILIDAD_PIERNA_SILUETA.md,VALIDACION_SILLEG.json}`. Mismos4 estados/renders az000 y landmarks semánticos ya disponibles;no nuevas inferencias pesadas.
- **Prueba de aceptación (SILLEG-1–SILLEG-6):**
  - SILLEG-1: cargar4 renders RGBA,extraer máscara de alfa (sin usar nombre de clase) y23 landmarks RTMW del manifiesto semántico;verificar detección24/24 sumando4 imágenes? (23×4=92 puntos) y máscaras no vacías.
  - SILLEG-2: definir por observación4 medidas:muslo L/R y pierna L/R. Para cada hueso cadera-rodilla o rodilla-tobillo,muestrear11 estaciones t∈[0.25,0.75]; en cada una medir longitud del segmento continuo de primer plano sobre la perpendicular al hueso pasando por el punto;ancho=mediana de estaciones válidas;normalizar por ancho de hombros RTMW. Guardar n válidos/11 y abstención si<6.
  - SILLEG-3: verificar signos esperados respecto a S00 (dosis neta `incr−decr` respecto al baseline de S00):S03 thigh+.733,calf+.633;F03 thigh−.917,calf−.817;F09 thigh+.663,calf−.517. Reportar señales,delta y signo acierto para muslo y pierna. No usar verdad como entrada de la señal;solo para verificar después.
  - SILLEG-4: si las4×2 señales disponibles,presentar correlación de Spearman señal↔dosis esperada y una regresión lineal ridge/OLS sólo como demostración **sintética,exploratoria**,con LOO;informar predicciones/errores o abstención si n/colinealidad no permite. No declarar T3 real.
  - SILLEG-5: veredicto `SENSIBILIDAD_SILUETA_LOGRADA` si los8 signos (4estados×2partes) son correctos y las4×2 medidas existen;en otro caso `SENSIBILIDAD_NO_DEMOSTRADA`. No cambiar umbral.
  - SILLEG-6: límites/integridad:pose/vista fija sintética,alfa de render para la máscara,landmarks RTMW no verdad;próximo sería vistas retenidas y luego observación real sin ropa;no se aplica morph,no T3/app/R3,medidas2D.
  Se exige6/6 de ejecución;capacidad condicional. Si no hay sensibilidad,se reporta y no se construye optimizador.
- **Prueba en la app nativa:** no aplica;prueba de núcleo CLI.
- **Método de medición de precisión:** anchura perpendicular de silueta alfa en estaciones del hueso RTMW,dosis conocidas del banco;no anatomía real.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**6/6 ejecución. **Reutiliza:** renders alpha,T3 benchmark/E01,SEMANTIC_MANIFEST. **Referencias de la elfa:** no se usan.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] SILLEG-1:4 renders RGBA y alfa>127 cargados;se ejecutó RTMW local sobre los4 para tener la misma fuente (el manifiesto semántico previo sólo cubría benchmark);92/92 puntos con score≥0,5;mapas no vacíos. PASS.
- [x] SILLEG-2: anchura perpendicular en11 estaciones por hueso (rango t=.25–.75),mediana de estaciones válidas y normalización por hombros RTMW;las4×4 medidas existen (muslo/pierna L/R),con10–11 estaciones válidas por hueso. PASS.
- [x] SILLEG-3: signos respecto a S00 calculados para las4estados×2partes;S00 es delta0 y coincide trivialmente. PASS.
- [x] SILLEG-4: Spearman y regresión exploratoria reportadas. PASS.
- [x] SILLEG-5: **8/8 signos** (incluido el cero del baseline);las8 medidas existe → `SENSIBILIDAD_SILUETA_LOGRADA`. PASS.
- [x] SILLEG-6: sin morph/T3/app/R3;límites sintéticos. PASS.

### Señal de silueta

Anchura normalizada por hombros RTMW (promedio L/R):

| Estado | Dosis muslo Δ | Dosis pierna Δ | Señal muslo | Señal pierna |
|---|---:|---:|---:|---:|
|S00_base |0,000 |0,000 |0,50774 |0,30373 |
|S03_piernas_llenas |+0,733 |+0,633 |0,58560 |0,34316 |
|F03_piernas_esbeltas |−0,917 |−0,817 |0,41091 |0,23737 |
|F09_piernas_mixtas |+0,663 |−0,517 |0,56647 |0,26129 |

**Seis signos no triviales,seis correctos** (más dos ceros triviales del baseline). Spearman señal↔dosis: **1,000** para muslo y **1,000** para pierna (n=4). La señal de silueta total responde de forma monótona al muslo y a la pantorrilla,incluido F09 donde muslo sube y pantorrilla baja.

### Regresión exploratoria (no validación real)

Con N=4 y dos señales,el ajuste lineal de2 dosis por OLS tiene error in-sample MAE muslo≈0,0048,pierna≈0,0323. El **leave-one-out** sube a0,0492 y0,3316 y **falla el signo de pantorrilla en F09** (predice+0,357 cuando verdad=−0,517). Por tanto:

- la **sensibilidad cualitativa está demostrada**;
- la **inversión cuantitativa con tan pocos estados no**:no se usa como solver todavía.

Además,los landmarks aquí son RTMW local sobre render sintético;la verdad de morphs sólo se usó para verificar signos,no como entrada de la señal.

## Resultado
- **SILLEG PASA6/6 de ejecución; `SENSIBILIDAD_SILUETA_LOGRADA`.** Evidencia `t3_rgb_v2/morph_leg_signal_R2/{MORPH_LEG_SILHOUETTE.json,SENSIBILIDAD_PIERNA_SILUETA.md,VALIDACION_SILLEG.json,*_rtmw23.npz}`. La silueta total con landmarks RTMW es sensible a los morphs de muslo y pantorrilla en el banco T3;la regresión cuantitativa no está lista con N=4 (LOO falla signo de pantorrilla en F09). **No se aplicó morph ni se validó forma real.**

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
