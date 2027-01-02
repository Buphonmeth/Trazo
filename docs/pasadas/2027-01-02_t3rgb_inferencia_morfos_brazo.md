# Reporte de pasada — 2027-01-02 — T3-RGB: inferencia de morphs en C para BRAZO_SUP_L (opción A), propuesta validada no canónica

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama T3-RGB; inferencia de morphs por contorno para la región con peor IoU.
- **Fase del PLAN_PRODUCTO:** `4` — pose, export y comprobación externa.
- **Historia de usuario / objetivo:** el usuario eligió **A** tras el diagnóstico de `BRAZO_SUP_L`: ejecutar la inferencia de morphs ya existente en C (`complexion_fine`, ventana 0,70–0,91) sobre la foto para obtener una **propuesta validada de dosis**, no canónica.
- **Entrega verificable:** sonda C por el mismo camino que la app de foto; dos vueltas de propuesta y validación en memoria; JSON/CSV de cada vuelta; vector acumulado de dosis; métricas antes/después. **Nada se persiste en el modelo canónico.**
- **Prueba de aceptación:** (1) misma ruta C que la app (pose, refinador, registro, rama fina); (2) la inferencia devuelve `status=1` con propuesta; (3) `apply_validate` aplica con mejora de contorno e IoU sin regresión; (4) mejora el IoU global y `BRAZO_SUP_L`; (5) la pose y el modelo canónico quedan intactos; (6) evidencia reproducible. **6/6.**
- **Prueba en la app nativa:** sonda C con las mismas funciones de `screens_photo.c`; no es un clic de GUI y no se usó CUA. La app instalada sigue siendo la del arreglo de máscara (`302D4C3B…`); clic físico nativo pendiente (5/6).
- **Método de medición:** `motor_inferencia_morfos_complexion_fine` y `motor_inferencia_morfos_apply_validate` de `motor_inferencia_morfos.c`; IoU de máscara global y por 17 secciones; RMS de 15 puntos; reconstrucción de retícula con el registro v3. Compilado con GCC directo; **sin Python**.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. La propuesta es un ajuste por contorno de esta foto; no valida la base ni es un candidato persistido.
- **Resultado de la puerta:** `PASA` por revisión manual. No se ejecutó `tools/check_scope.py` porque el usuario prohibió Python.

## Pedido literal

> A

(opción A del reporte `2027-01-02_t3rgb_peor_iou_brazo_l.md`: ejecutar la inferencia de morphs en C para obtener una propuesta validada, no canónica)

## Punto de partida

- Nueva peor región: **BRAZO_SUP_L 0,621405** (0,6210 en la sonda), con 4.813–4.818 px de exceso T3; global 0,846456 en el harness de app / **0,846612 en la sonda**.
- La sonda de esta pasada reproduce la ruta de la app y obtiene: IoU 0,846612, 128.875 px observados, 133.065 T3, cobertura 0,8148, 2.752 pares, 745 sustituciones de sección del registro.
- Pose tras `motor_t3_pose_fit_3d`: `ok=1`, RMS 9,583162 px, máximo 22,226387, `quality=0,945995`, `depth=0,689213`. El refinador de pose se ejecutó y **revirtió** (`kept=0`, `rollback_iou_silueta_bajo (0.847 < 0.910)`), así que la pose quedó en la del ajuste 3D.
- La diferencia de 9 px observados entre la sonda (128.875) y el harness de app (128.884) explica el 0,846612 frente a 0,846456; las comparativas antes/después son dentro de la sonda.

## Camino C ejecutado

- `motor_t3_load` del `.bin` T3, foto `build/time_huge_titis.bmp` reducida a 507×760, 15 puntos manuales, `motor_registro_reticula_load` del registro v3.
- `motor_t3_pose_init` + `motor_t3_pose_fit_3d`; `motor_reticula_build`; `motor_refina_pose_reticula(6)`; reconstrucción de retícula y `motor_registro_reticula_aplicar_secciones`.
- Como `mask_iou=0,846612` está entre 0,70 y 0,91, la rama de la app es **`motor_inferencia_morfos_complexion_fine`** (lambda 0,015, `max_err=45 px`, secciones 1–14, contorno suavizado y simetría L/R, caja [0,1] por clave, `alpha_depth=0,5`); solo si la fina se abstiene se prueba `motor_inferencia_morfos_default`.
- `motor_inferencia_morfos_write` de cada propuesta y `motor_inferencia_morfos_apply_validate` con `min_net_improvement=1,2 %` (regla de la pasada fina en la app).
- Tras aplicar la vuelta 1 se reconstruyó la retícula con los morphs nuevos y se volvió a proponer (vuelta 2), como hace la app al re-inferir después de aplicar.
- **Diferencia declarada:** la sonda no repite `motor_refina_pose` entre vueltas; la app sí lo intentaría tras aplicar si el IoU sigue bajo 0,91. El refinador inicial se había revertido y la pose quedó igual.

## Vuelta 1 — propuesta fina y aplicación

- `status=1`, motivo `propuesta`; 24 claves consideradas, 423 pares de restricción; cobertura 0,8148.
- Contorno suavizado interno: **6,4039 → 5,9397 px (+7,248 %)**; ponderado 5,3207 → 4,9167 (+7,592 %); `d3_mean=0,001863 m`, `d3_max=0,021751 m`.
- Claves de brazo: `measure-shoulder-dist-decr` **0,393695 → 0,653966** (+0,260271); `l-upperarm-muscle-incr` y `r-upperarm-muscle-incr` **0,95 → 0,00** (−0,95 cada una). El motor también propone claves de cadera, tronco y piernas (tabla acumulada abajo).
- `apply_validate`: **aplicado y validado** (`applied=1`, `rollback=0`); contorno 9,0565 → 8,5792 px (**+5,270 %**); IoU **0,846612 → 0,861506**; observado 128.522; T3 130.581; cobertura 0,7987; 2.644 pares.

| Región | Antes | Vuelta 1 |
|---|---:|---:|
| IoU global | 0,846612 | **0,861506** |
| BRAZO_SUP_L | 0,6210 | **0,6429** |
| BRAZO_SUP_R | 0,6675 | 0,6953 |
| ANTEBRAZO_L | 0,7539 | 0,7944 |
| ANTEBRAZO_R | 0,7216 | 0,7609 |
| CABEZA | 0,7958 | 0,7955 |
| MUSLO_L / R | 0,8935 / 0,8703 | 0,9007 / 0,8751 |
| PANTORRILLA_L / R | 0,9402 / 0,8730 | 0,9761 / 0,9007 |
| MANO_L / R | 0,9035 / 0,9834 | 0,9797 / 0,9829 |

- BRAZO_SUP_L en la vuelta 1: observado 8.016, T3 12.266, extra 4.329, fuera 79 (antes T3 12.788 y extra 4.818).

## Vuelta 2 — nueva propuesta sobre la retícula reconstruida

- `status=1`, motivo `propuesta`; 24 claves, 339 pares; cobertura 0,7987.
- Contorno suavizado interno: **6,1302 → 5,8000 px (+5,387 %)**; ponderado 5,2414 → 4,9534 (+5,495 %); `d3_mean=0,001621 m`, `d3_max=0,004672 m`.
- Brazo: `measure-shoulder-dist-decr` **0,653966 → 1,000000** (+0,346034) queda en el **límite superior de la caja [0,1]** (`at_bound=+1`); `l-upperarm-muscle-incr` y `r-upperarm-muscle-incr` siguen en 0,0 (`at_bound=-1`).
- `apply_validate`: **aplicado y validado**; contorno 8,6694 → 8,3123 px (**+4,119 %**); IoU **0,861506 → 0,869083**; observado 128.132; T3 129.166; cobertura 0,7969.

| Región | Antes (vuelta 1) | Vuelta 2 (final) |
|---|---:|---:|
| IoU global | 0,861506 | **0,869083** |
| BRAZO_SUP_L | 0,6429 | **0,6629** |
| BRAZO_SUP_R | 0,6953 | 0,7212 |
| ANTEBRAZO_L | 0,7944 | 0,8286 |
| ANTEBRAZO_R | 0,7609 | 0,7943 |
| CABEZA | 0,7955 | 0,7952 |
| MUSLO_L / R | 0,9007 / 0,8751 | 0,8982 / 0,8705 |
| PANTORRILLA_L / R | 0,9761 / 0,9007 | 0,9782 / 0,8986 |
| MANO_L / R | 0,9797 / 0,9829 | 0,9827 / 0,9833 |

- BRAZO_SUP_L final: observado 8.016, T3 **11.904**, extra **3.963**, fuera 75 (antes T3 12.788 y extra 4.818). Sigue siendo la peor región con **0,6629**, por delante de BRAZO_SUP_R 0,7212 y CABEZA 0,7952.

## Vector acumulado de dosis (propuesta no canónica)

| Clave | Canónico | Vuelta 1 | Vuelta 2 (final) |
|---|---:|---:|---:|
| `measure-shoulder-dist-decr` | 0,393695 | 0,653966 | **1,000000** |
| `l-upperarm-muscle-incr` | 0,950000 | 0,000000 | **0,000000** |
| `r-upperarm-muscle-incr` | 0,950000 | 0,000000 | **0,000000** |
| `measure-hips-circ-incr` | 0,489097 | 0,900946 | 0,925636 |
| `measure-thigh-circ-incr` | 0,210274 | 0,065692 | 0,025806 |
| `measure-calf-circ-incr` | 0,148251 | 0,000000 | 0,000000 |
| `measure-thigh-circ-decr` | 0,239018 | 0,432492 | 0,477518 |
| `measure-knee-circ-decr` | 0,186667 | 0,483689 | 0,665429 |
| `measure-calf-circ-decr` | 0,026297 | 0,821341 | 0,942250 |
| `l-upperleg-scale-horiz-incr` | 0,169333 | 0,042984 | 0,023679 |
| `l-lowerleg-scale-horiz-incr` | 0,090667 | 1,000000 | 1,000000 |
| `l-upperleg-muscle-incr` | 0,200000 | 0,339305 | 0,403598 |
| `l-lowerleg-muscle-incr` | 0,450000 | 0,870996 | 0,951851 |
| `r-upperleg-scale-horiz-incr` | 0,169333 | 0,000000 | 0,000000 |
| `r-lowerleg-scale-horiz-incr` | 0,090667 | 0,968790 | 1,000000 |
| `r-upperleg-muscle-incr` | 0,200000 | 0,363195 | 0,377773 |
| `r-lowerleg-muscle-incr` | 0,450000 | 0,623977 | 0,710464 |

- Quedan sin cambio 7 claves: `measure-waist-circ-decr` 0,232012, `measure-waist-circ-incr` 0,167577, `measure-bust-circ-incr` 1,0, y las cuatro `*-scale-depth-incr` (l/r upperleg 0,129333, l/r lowerleg 0,077333). El detalle completo de 24 filas y el JSON del motor están en la evidencia.
- El motor propone **17 claves cambiadas**, no solo el brazo. El efecto sobre BRAZO_SUP_L (0,6210→0,6629) coincide con la dosis manual hombro 1,0 + músculo 0,0; el resto de la subida global (0,8603→0,8691) viene de tronco y piernas.

## Pose, modelo y límites

- **Pose sin cambios:** `ok=1`, RMS 9,583162 px, máximo 22,226387, `quality=0,945995`, `depth=0,689213` antes y después de las dos vueltas.
- **Nada se persiste:** las dosis se aplicaron solo en `m.key_values` de la sonda en memoria; el proceso terminó y el `.bin` canónico no se modificó. No se tocó app, C de producción, manifiesto, registro, `.blend` ni candidato.
- **Tope del hombro:** `measure-shoulder-dist-decr` llega a 1,0, el máximo de la caja de la inferencia. Un barrido manual fuera de caja (solo diagnóstico, no aplicado) da Lsup 0,6920 con 1,5 y 0,7514 con 3,0, pero cambia más la proporción del personaje. Para pasar de 0,6629 con esta herramienta haría falta autorizar extrapolación >1,0 u otro cambio de modelo (pesos/geometría).
- **Alcance:** la propuesta es un ajuste de contorno de una foto con pose aceptada y cobertura ~0,80; no es verdad anatómica, no valida R1–R6/R7, no cambia `measurement_fit` y no constituye candidato aprobado.

## Decisión y siguiente paso

- **Opción A ejecutada:** hay propuesta validada en memoria, con dos vueltas aceptadas y mejora de IoU global 0,8466→0,8691 y BRAZO_SUP_L 0,6210→0,6629, sin tocar la pose.
- **Para llevarla al producto** hace falta persistirla como candidato y reexportar desde Blender (hoy prohibido por la regla de no Python), con nueva validación; no se hizo. También hay que decidir si se acepta el vector completo (incluye cadera y piernas) o solo el subconjunto de hombro/brazo, lo que ya no sería la propuesta validada por el motor.
- **T3 NO APROBADO**; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; clic físico nativo 5/6.

## Evidencia

- `docs/references/motor_proporciones/t3_rgb_v2/peor_iou_R2/inferencia_R2/`:
  - `inferencia_arm.log` (vuelta 1 y vuelta 2, métricas y regiones).
  - `propuesta_1/propuesta_morfos_c.json` y `.csv`; `propuesta_2/propuesta_morfos_c.json` y `.csv`.
  - `VERIFICACION_INFERENCIA_R2.json` (resumen, hashes, vector acumulado).
- Sonda C: `build/probe_inferencia_arm.c`, compilada con GCC directo junto al motor real. No se ejecutó Python.
- Hashes vigentes sin cambio: `motor_reticula.c` `C4DF1197…`, app `302D4C3B…`, `.bin` `D6613423…`, manifiesto `602281EF…`.

## Registro de alcance

- Capa PRODUCTO: prototipo C de inferencia de morphs por contorno y su validación en memoria; mide la brecha de brazo/hombro y da un vector propuesto. No promueve candidato, no exporta, no valida la base.
- Activo reutilizable: propuesta JSON/CSV reproducible y sonda C del camino de la app; el modelo canónico queda intacto.
- ¿Se abandonó alguna parte necesaria del flujo? No; la persistencia y reexportación quedan pendientes de decisión explícita.

## Nota posterior (misma fecha)

Tras este reporte el usuario eligió **A** y corrigió el planteamiento de control: el vector se aplicó a un candidato mediante un bloque de memoria compartida C (`Local\TrazoBlenderSync`) leído por Blender. Resultado: candidato `B299A498…`, bin `9BA9C4E4…`, manifiesto `77883319…`, registro `44802A0A…`; IoU global 0,868890 y BRAZO_SUP_L 0,662966 en el harness de Foto. El detalle está en `docs/pasadas/2027-01-02_t3rgb_aplicado_shared_memory_blender.md`. Las frases de este reporte sobre "no persistida" describen el estado de la inferencia antes de esa aplicación.
