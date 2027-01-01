# Reporte — 2026-12-30 — T3-RGB: registro de secciones de la retícula con etiquetas

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — registro de secciones/etiquetas de la retícula para el cotejo por sección. Sin IA.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario:** «las subdivisiones que estaba haciendo la IA era algo que pudiste hacer simplemente dividiendo secciones de la reticlua y etiquetendolas en el registro que te pedi que hicieras pero supongo que tampoco hiciste el registro». No existía ese registro; se crea con una partición geométrica determinista de la retícula.
- **Entrega verificable:** `tools/trazo_secciones_reticula.py` divide la retícula (T3 proyectada y retícula observada) usando las 15 articulaciones: cabeza, cuello, pecho, cintura, cadera, brazos (superior, antebrazo, mano L/R), piernas (muslo, pantorrilla, pie L/R). Escribe `REGISTRO_SECCIONES_RETICULA.json` con definiciones, conteos y áreas por sección, y CSV por triángulo con `section_id` para T3 y para la observada. El cotejador añade la sección a cada fila y resume el residual por sección.
- **Prueba de aceptación:** (1) los conteos de triángulos por sección suman el total etiquetado; (2) T3 y observada usan el mismo vocabulario; (3) caso de muslos +10% → residual en secciones de muslo; (4) caso de brazos +8% → residual en secciones de brazo; (5) sin IA, sin tocar estado ni blend.
- **Herramientas que reutiliza:** anotaciones `actual_candidate/angle_000`, `t3_manual_joints_000.json`, retículas observadas del cotejador (`reticula_foto.npz`) y el esqueleto manual.
- **Resultado de la puerta:** PASA.
- **Prueba en la app nativa:** el registro lo consume el cotejador que ya ejecuta el trabajador manual de la app; la etiqueta por sección aparece en el CSV/JSON generado al medir. Sin cambios de UI.
- **Medidas de la base:** T3 sigue NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; no se toca estado ni blend.

## Método

- **Torso:** dentro del casco convexo hombros-caderas; bandas por proyección en el eje hombros→caderas: pecho [0;0,40), cintura [0,40;0,72), cadera [0,72;1].
- **Fuera del torso:** segmento más cercano entre cabeza (cabeza→barbilla), cuello (cuello→centro hombros), brazos (hombro→codo, codo→muñeca, muñeca→extensión de mano) y piernas (cadera→rodilla, rodilla→tobillo, tobillo→extensión de pie).
- **Lateralidad:** `_L` = izquierda de la imagen en T3 y en la observada (convención de la app).
- Es una partición por geometría determinista; no usa modelos de IA y no parte de una segmentación automática.

## Resultados

- **Registro:** `docs/references/motor_proporciones/t3_rgb_v2/registro_secciones_reticula/REGISTRO_SECCIONES_RETICULA.json` SHA `4b9b3d39…`; 17 secciones con id, etiqueta, regla, conteo y área; CSV por triángulo y por vértice para T3 y para cada retícula observada. `tools/trazo_secciones_reticula.py` SHA `4e9887a1…`; cotejador `tools/trazo_cotejo_reticula.py` SHA `769676a8…` (ahora añade columna `section` y resumen `per_section`).
- **T3 (26.756 triángulos):** suma por sección = 26.756. Conteos: CABEZA 9.220 · CUELLO 4 · PECHO 791 · CINTURA 642 · CADERA 204 · BRAZO_SUP_L 928 / R 927 · ANTEBRAZO_L 1.120 / R 1.121 · MANO_L 2.595 / R 2.595 · MUSLO_L 796 / R 795 · PANTORRILLA_L 415 / R 414 · PIE_L 2.094 / R 2.095.
- **Retículas observadas:** identidad 816 triángulos (16 de 17 secciones con algún triángulo; CUELLO 0), muslos 822, brazos 837, última fotorreticula 491; en todas la suma por sección coincide con el total.
- **Cotejador por sección, caso brazos +8 %:** residuales >5 px solo en `BRAZO_SUP_L` (55 triángulos, máx 13,01 px), `BRAZO_SUP_R` (55, 12,72), `ANTEBRAZO_L` (37, 11,88) y `ANTEBRAZO_R` (37, 11,88). Identidad: 0 secciones con >5 px. Caso muslos +10 %: `MUSLO_L` (95, máx 10,89) y `MUSLO_R` (91, 10,64); también `MANO_L/R` (109/118, máx 9,04/8,93) en la unión mano-muslo, donde el contorno cambia por el ensanchamiento.
- **Corrección del etiquetado:** primera versión por segmento más cercano asignaba al muslo exterior a MANO (2.845 triángulos); se corrigió con radio característico por segmento (puntuación distancia/radio, multiplicada por ancho de hombros). Quedó MANO en 2.595 triángulos y área 5.821 px² (antes 11.211). CUELLO queda casi vacío en este modelo (el mentón queda a 8 px de la línea de hombros); es una limitación del modelo/regla, no se oculta.
- **Sin IA ni cambios de geometría:** el registro y el cotejo no usan modelos de IA ni tocan blend/estado canónico (`b912c57a…`); el candidato sigue `671c1615…`. No se recompiló la app: el trabajador manual ejecuta el cotejador actualizado en tiempo de ejecución.

## Límites

Partición geométrica determinista, no segmentación anatómica: los bordes entre secciones son rectos (casco convexo del torso y segmentos con radio) y algunos triángulos de la unión pueden caer en la sección vecina. CUELLO casi vacío en este T3. La etiqueta se asigna por centroide del triángulo. El cotejo sigue midiendo solo el contorno exterior de la silueta y la dosis de morphs aún no se calcula con estos residuales. T3 NO APROBADO; measurement_fit=false; R1–R6 no validados; R7 0/368233.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
