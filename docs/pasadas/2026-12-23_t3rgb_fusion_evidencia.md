# Reporte de pasada — 2026-12-23 — T3-RGB: consumidor multimodal de evidencia sobre estado unificado

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; segundo eslabón de integración tras UEST: un consumidor que lea el estado común R0c+R2 y combine ambas señales en una evidencia por detección con abstención.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Haz que las herramientas funcionen juntas: que un consumidor use a la vez landmarks y silueta, calcule coherencia entre ambos y decida qué observaciones son aptas para etapas de pose, en vez de tratar cada prueba como una compuerta aislada.»
- **Entrega verificable:** `tools/trazo_rgb_fusion.py`; `t3_rgb_v2/fusion_R2_evidencia/{EVIDENCIA_FUSIONADA.json,EVIDENCIA_FUSIONADA.npz,RESUMEN_FUSION.md,VALIDACION_FUS.json}`. Consume `estado_unificado_R2/UESTADO_OBSERVACIONES.json`.
- **Prueba de aceptación (FUS-1–FUS-5):**
  - FUS-1: leer estado unificado y datos R0c/R2 enlazados; no recalcular detecciones ni siluetas; 887 detecciones y186 emparejamientos como entrada.
  - FUS-2: por detección con silueta calcular **cruce real de señales**: centro X(diferencia ya medida), fracción de23 landmarks dentro del bbox de silueta, ratio de alturas bbox landmarks/silueta, validez23/12, score medio y calidad de reconstrucción de silueta. Reportar también las701 detecciones sin silueta como evidencia modal incompleta,no como cero.
  - FUS-3: puntuación heurística multimodal 0–1 (media de: cobertura landmarks,score medio,calidad silueta,IoU geométrico de centro,inside_fraction,acuerdo de altura) y clasificación operativa: `A_dual_limpia` si matched+silueta limpia+valid12≥8+inside_fraction≥0,90+ratio altura∈[0,80,1,20]+centro_norm≤0,05; `B_solo_landmarks` si no hay silueta; `C_dual_dudosa` si matched pero falla coherencia. Etiquetas heurísticas,no capacidad validada.
  - FUS-4: resumen por vídeo y fuente de silueta con cuántas A/B/C; cuantiles de score; lista de A en NPZ/JSON; salida legible por consumidores posteriores. No imputar ni promediar tamaños.
  - FUS-5: límites/integridad: las etiquetas son cribado de observación2D,no validan pose/forma/T3; silueta Gemini wireframe marcada no limpia;R3 bloqueado;T3/app intactos;sin modelos/red.
  Se exige5/5. El consumidor debe usar ambas señales conjuntamente;no basta copiar métricas de una sola.
- **Prueba en la app nativa:** no aplica;consumidor CLI local.
- **Método de medición de precisión:** coherencia geométrica landmark–silueta y score heurístico;no anatomía real.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**5/5 integración. **Reutiliza:** estado unificado R0c+R2. **Referencias de la elfa:** no.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] FUS-1: consumido el estado unificado validado (887 detecciones,186 emparejamientos). PASS.
- [x] FUS-2: por cada una de las186 detecciones con silueta se cruzaron centro,inside_fraction,ratio de alturas,cobertura,score y calidad de reconstrucción;las701 restantes quedan `B_solo_landmarks`. PASS.
- [x] FUS-3: clasificación aplicada: **A=53**,**B=701**,**C=133**;suma887. PASS.
- [x] FUS-4: resumen por vídeo,cuantiles de score y salidas JSON/NPZ/Markdown generados. PASS.
- [x] FUS-5: sin imputar ni promediar tamaños;Gemini wireframe marcado no limpio;T3/app/R3 intactos. PASS.

| Vídeo | Total | A dual limpia | B solo landmarks | C dual dudosa |
|---|---:|---:|---:|---:|
| giro |311 |11 |183 |117 |
| Gemini |255 |0 |239 |16 |
| Raphael |321 |42 |279 |0 |
| **Total** |**887** |**53** |**701** |**133** |

Score heurístico de las186 observaciones con silueta: mínimo0,735801;mediana0,824488;máximo0,973231. **A** exige a la vez silueta limpia,valid12≥8,landmarks dentro del bbox≥90 %,ratio de alturas0,80–1,20 y centro≤0,05. Es un consumidor que **usa ambas señales conjuntamente**;no una aprobación de pose.

## Resultado
- **FUS PASA5/5.** `tools/trazo_rgb_fusion.py` consume el estado unificado y produce una evidencia combinada por detección:53 observaciones `A_dual_limpia` (11 giro +42 Raphael),701 `B_solo_landmarks` y133 `C_dual_dudosa` (giro/Gemini). Evidencia `t3_rgb_v2/fusion_R2_evidencia/{EVIDENCIA_FUSIONADA.json,EVIDENCIA_FUSIONADA.npz,RESUMEN_FUSION.md,VALIDACION_FUS.json}`;SHA fuente incluido en la validación.
- **Uso:** las etapas siguientes pueden filtrar `A_dual_limpia` para propuestas que usen landmarks+silueta;`B` conserva sólo observación de landmarks;`C` se abstiene de estimación conjunta. Esto ya es una unidad sinérgica de observación,pero sigue sin existir un estimador de pose/forma validado. T3/app/R3 intactos.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
