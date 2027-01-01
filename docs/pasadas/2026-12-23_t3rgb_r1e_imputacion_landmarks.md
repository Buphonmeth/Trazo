# Reporte de pasada — 2026-12-23 — T3-RGB R1e-a: ¿se pueden inferir articulaciones ocultas por correlación?

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; intento autorizado por el usuario: inferir posición de articulaciones no visibles desde partes visibles por correlación.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Intenta comprobar si, a partir de los landmarks corporales visibles reales, se puede predecir la posición de articulaciones ocultas usando correlación aprendida; valida en datos retenidos y mide error/incertidumbre.»
- **Entrega verificable:** `tools/trazo_rgb_landmark_impute_r1e.py`; `t3_rgb_v2/imputacion_R1e/IMPUTACION_LANDMARKS_R1E.json`; predicciones de articulaciones objetivo y comparación contra baseline/media y error normalizado por altura. Sólo cuerpo; cara no usada.
- **Prueba de aceptación (R1e-a1–R1e-a4):**
  - R1e-a1: usar R0b xy normalizado por altura,scores,inframe,present de los3 vídeos; sólo índices corporales0–16; sin verdad de morphs.
  - R1e-a2: tres patrones de oclusión predeterminados: P1 ocultar codo+muñeca izquierdos(7,9); P2 ocultar rodilla+tobillo derechos(14,16); P3 ambos pares(7,9,14,16). Inputs = resto de puntos corporales visibles en cuadro con score≥0,30; targets deben estar realmente visibles score≥0,50 para poder evaluar.
  - R1e-a3: regresión ridge por coordenada objetivo (estandarización con train) evaluada por **5 folds agrupados por bloques temporales por vídeo** (frames contiguos no cruzan train/test) y por **leave-one-video-out**. Reportar n por fold/video, error medio euclidiano en % de altura corporal, comparación contra baseline de media del train y cobertura.
  - R1e-a4: dictamen predefinido `UTIL_PRELIMINAR` sólo si pooled CV error≤5 % altura y mejora relativa≥30 % vs baseline en los3 patrones; si no `NO_DEMOSTRADO`. Nunca se presenta como pose/generación de mesh; T3/app/R0/R0b/R2/v1 intactos.
  Se exige4/4 de ejecución del intento; capacidad condicional. No se usan landmarks de cara; sólo cuerpo.
- **Prueba en la app nativa:** no aplica; experimento CLI de inferencia estadística.
- **Método de medición de precisión:** error de posición normalizado en % de altura y comparación retenida; no anatomía real.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**4/4 intento; éxito de inferencia según criterio R1e-a4. **Reutiliza:** R0b descriptores; numpy. **Referencias de la elfa:** no.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] R1e-a1: R0b, índices corporales0–16, normalización por altura y scores; sin morphs/verdad. PASS.
- [x] R1e-a2: tres patrones fijados; muestras con inputs visibles score≥0,30 y targets visibles score≥0,50 para evaluar: P1 n=485,P2 n=430,P3 n=429. PASS.
- [x] R1e-a3: ridge y baseline evaluados en5 folds temporales por vídeo y leave-one-video-out. PASS.
- [x] R1e-a4: dictamen e integridad; sin mesh/morphs. PASS.

**Resultado inesperadamente favorable en el experimento controlado:** error medio euclídeo en % de altura corporal:

| Patrón oculto | n | Ridge 5-fold | Baseline media train | Mejora |
|---|---:|---:|---:|---:|
| P1 codo+muñeca izq (7,9) |485 |**1,8168 %** |14,0011 % |87,0 % |
| P2 rodilla+tobillo der (14,16) |430 |**1,5741 %** |8,0699 % |80,5 % |
| P3 ambos pares |429 |**1,8244 %** |11,1724 % |83,7 % |

Cumple el criterio previo (≤5 % altura y mejora≥30 % en los3)→**`UTIL_PRELIMINAR`**. En leave-one-video-out el error ridge fue: P1 3,50 % Gemini,2,33 % giro,8,18 % Raphael; P2 4,40/3,96/7,02; P3 4,69/2,68/5,34. Sigue superando ampliamente al baseline, aunque Raphael al cruzar dominio empeora. 

**Hallazgo:** sí hay correlación útil entre articulaciones visibles y ocultas del cuerpo, incluso con un modelo lineal simple. **Límites:** la evaluación ocultó coordenadas que sí estaban observadas para poder medir error; no es aún oclusión real; sólo2D y no reconstruye3D/rotaciones del rig ni proporciones. El modelo lineal no debe presentarse como estimador de pose/morphs.

## Resultado
- **R1e-a PASA4/4 y `UTIL_PRELIMINAR`.** Evidencia `imputacion_R1e/IMPUTACION_LANDMARKS_R1E.json` SHA `b6de7553…` y `VALIDACION_R1E.json`. Se reabre la vía de inferencia por correlación, sin tocar T3/app.
- **Siguiente paso R1e-b:** pasar de imputar coordenadas2D a inferir pose articulada completa/rotaciones del rig con un modelo pose-consciente entrenado en poses sintéticas del T3 (incluyendo oclusiones reales) y validar en datos retenidos con silueta; usar el resultado lineal como baseline fuerte, no como pose3D. R3 sigue bloqueado.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
