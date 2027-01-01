# Reporte de pasada — 2026-12-23 — T3-RGB: segunda lámina generada de poses Raphael

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; admisión de otra referencia generada ampliada para observaciones corporales, sin alterar originales ni tratarla como verdad.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Aquí te mando otras poses como referencia a las otras poses que te di; regístralas y di qué información se puede extraer y con qué límites.»
- **Entrega verificable:** copia íntegra WebP en `refs_privadas/generado/`; `tools/trazo_raphael_extension2_register.py`; `t3_rgb_v2/raphael_extension2_R0/{RAPHAEL_EXTENSION2_MANIFEST.json,VALIDACION_RX2.json,landmarks_raphael_extension2.npz}`.
- **Prueba de aceptación (RX2-1–RX2-5):**
  - RX2-1: registrar adjunto WebP1376×768,SHA `a9843829…` sin reescritura;marcar `synthetic_generated:true,canonical:false,eligible_for_ground_truth:false`.
  - RX2-2: describir número de figuras y posturas visibles (esperado7);asignar índices por orden X.
  - RX2-3: ejecutar RTMW Wholebody ONNX local CPU una vez sobre la lámina;guardar133 xy/score/in_frame por detección;reportar nº de detecciones/cobertura.
  - RX2-4: comprobar si cada detección corresponde a una figura distinta/columna x;reportar23 válidos≥0,50,12 índices del rig,score medio,bbox. Si alguna figura no se detecta,no forzar7:reportar detecciones reales y abstención.
  - RX2-5: límites/integridad:imagen generada por IA,no original ni verdad;coherencia de identidad/proporciones entre paneles no garantizada;no se promedian tamaños;no se modifica T3/app/R3;no se entrena.
  Se exige5/5 de registro/extracción;número de detecciones se reporta tal cual (criterio de ejecución no exige7 si el detector da menos).
- **Prueba en la app nativa:** no aplica;registro/observación local CLI.
- **Método de medición de precisión:** cobertura/score de landmarks;no Anatomía real.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**5/5 de registro/extracción. **Reutiliza:** RTMW Wholebody local. **Referencias de la elfa:** no se tocan.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] RX2-1: adjunto WebP1376×768,55 078 bytes,SHA `a9843829…`,copiado byte-idéntico a `refs_privadas/generado/raphael_extension2_webp_a9843829.webp`;marcado sintético/no canónico/no verdad. PASS.
- [x] RX2-2: revisión visual: **7 figuras** en una lámina,con marca de agua `raphael.app`;etiquetas tentativas por posición. PASS.
- [x] RX2-3: RTMW Wholebody local detectó **7/7 figuras**;133 xy/score por detección guardados. PASS.
- [x] RX2-4: cada detección tiene **23/23 válidos≥0,50 y12/12 del rig**;7 centros X distintos,separación mínima≈98 px. PASS.
- [x] RX2-5: límites de imagen generada/estilizada/ropa documentados;T3/app/R3 intactos. PASS.

| # | Postura (interpretación visual) | xmedia px | Válidos≥0,50 de23 | Rig12 | Score medio |
|---:|---|---:|---:|---:|---:|
|0 | Vuelta atrás/tres cuartos |54,74 |23 |12 |0,8374 |
|1 | Sentada |196,28 |23 |12 |0,8975 |
|2 | Frontal de pie |430,75 |23 |12 |0,8888 |
|3 | Salto con brazo alto |646,16 |23 |12 |0,8568 |
|4 | Espalda de pie |895,24 |23 |12 |0,8555 |
|5 | Perfil lateral |1085,94 |23 |12 |0,9024 |
|6 | Inclinada hacia delante |1289,44 |23 |12 |0,8863 |

La lámina añade un rango de pose valioso: giro/espalda,sedente,salto con brazo alto,perfil y flexión frontal. RTMW las detecta con alta cobertura,pero las siete siguen siendo **observaciones sintéticas estilizadas**;no prueban coherencia de identidad/proporciones ni sirven para promediar tamaños.

## Resultado
- **RX2 PASA5/5.** Registro: `refs_privadas/generado/raphael_extension2_webp_a9843829.webp`;observaciones:`t3_rgb_v2/raphael_extension2_R0/{RAPHAEL_EXTENSION2_MANIFEST.json,VALIDACION_RX2.json,landmarks_raphael_extension2.npz}`;SHA manifiesto `b6d7c41b…`.
- **Uso:** nueva referencia ampliada **sintética/candidata** para cobertura de pose,pruebas cualitativas de priors (Anny/Multi-HMR/Sapiens) y estrés de segmentación. No es Raphael original,no es ground truth anatómico y no se incorporó todavía al estado unificado R0c+R2 (requiere siluetas propias y auditoría).

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
