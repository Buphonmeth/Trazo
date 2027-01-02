# Reporte de pasada — 2027-01-01 — Diagnóstico de IoU por regiones anatómicas

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T10` — ampliación de diagnóstico solicitada por el usuario. No cambia el cálculo de `mask_iou` ni las puertas de aceptación.
- **Fase del PLAN_PRODUCTO:** `2` — capacidad editable/integrada en desarrollo.
- **Historia de usuario / objetivo anatómico:** «Cuando mida cualquier foto, necesito saber qué regiones están bajando el `mask_iou`, separando píxeles observados fuera de T3 y píxeles T3 que sobran, para poder corregir la causa.»
- **Entrega verificable:** función pública de desglose por las 17 secciones anatómicas; JSON y CSV automáticos por foto medida; global reconstruible desde las regiones; contribución exacta de cada sección a `1 − IoU`.
- **Prueba de aceptación:** la suma de regiones debe reconstruir los píxeles globales B/T3/inter/unión; el IoU global calculado debe coincidir con `mask_iou`; el caso sintético y la foto de prueba deben ejecutar el diagnóstico; la foto debe escribir el JSON/CSV automáticamente; no deben cambiar IoU, umbrales, 4A/4B ni R1–R6; `--tests`, selftest y build deben pasar. Clic nativo pendiente si no se usa CUA.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** harness C headless de la pantalla Foto y archivo de diagnóstico escrito por la app. Clic real nativo pendiente, sin CUA.
- **Método de medición de precisión (obligatorio si `BASE_ANATOMICA`):** no aplica; el diagnóstico usa la máscara observada y la silueta T3 ya calculadas por el motor.
- **Medidas de la base (obligatoria si `PRODUCTO`):** R1–R6 no validados, R7 0/368233, `measurement_fit=false`, T3 NO APROBADO.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6 casos:
  1. Función pública de 17 regiones con conteos observado/T3/intersección/sobrantes y participación de unión.
  2. Suma de regiones igual a global y global igual a `mask_iou` (caso sintético y foto).
  3. Archivo automático generado al medir cualquier foto, con ruta, región y causa.
  4. Diagnóstico sobre la foto de prueba actual, con ranking de regiones.
  5. Sin cambios de IoU, umbrales, 4A/4B, R1–R6; build, `--tests` y selftest PASS.
  6. Clic real nativo.
  Se espera 5/6 sin CUA; el 6 queda pendiente.
- **Herramientas existentes que reutilizo:** `g_reticula.mask`, `motor_t3_render_silhouette`, `motor_reticula_section_of` (17 secciones), `joints` de la foto, `trazo_photo_debug_dump_076` solo como antecedente, `--selftest` y `build_win.py`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No.
- **Integración en el generador (obligatoria si `BASE_ANATOMICA`):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si `BASE_ANATOMICA`):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO — DIAGNÓSTICO DE IoU POR REGIONES ANATÓMICAS EN CUALQUIER FOTO`

## Pedido literal del usuario

> «necesitamos un diagnostico de que regiones de las fotos nos está bajando el IoU para solucionarlo en cualquier foto que mida el usuario»

## Punto de partida

- `mask_iou` se calcula en `motor_reticula_build` comparando `g_reticula.mask` con la silueta global de T3 (`motor_t3_render_silhouette`); solo se conserva el escalar global.
- Existe `trazo_photo_debug_dump_076`, escrito para un estado IoU 0,760 con bandas fijas y=0/100/500; no es general ni se llama al medir una foto cualquiera.
- La retícula ya asigna cada vértice y triángulo a 17 secciones anatómicas mediante `section_of` a partir de las 15 articulaciones; no se estaba usando para el IoU.
- `mask_iou` actual de la foto de prueba: 0,555261; cobertura 0,884767; pose RMS 13,186704 px.

## Cambio único

- Se añade `motor_reticula_iou_regions` en `motor_reticula.c/.h`: recorre la máscara observada y la silueta T3, etiqueta cada píxel con `motor_reticula_section_of` y devuelve por sección `observed_px`, `t3_px`, `intersection_px`, `observed_outside_t3_px`, `t3_extra_px`, `iou`, `union_share` y `mismatch_share`.
- Se define `mismatch_share = (observed_outside_t3 + t3_extra) / union_global`. Su suma sobre las 17 secciones es exactamente `1 − mask_iou`; sirve para priorizar la región que más baja el IoU.
- Se añade un escritor `photo_write_iou_regions` en `screens_photo.c`, llamado al final de `photo_measure_all`: escribe JSON y CSV en `docs/references/motor_proporciones/t3_rgb_v2/iou_regiones_R1/ultima_foto/` con el global, las 17 secciones, los grupos macro y el ranking.
- No se cambia `mask_iou`, la máscara, el T3, la pose, los umbrales, la inferencia 4A/4B ni R1–R6. Es solo lectura y diagnóstico.
- Copia de seguridad en `build/backup_iou_regiones_20270101/`.

## Verificación

- **C1 PASA — desglose por 17 secciones anatómicas.** `motor_reticula_iou_regions` compara la máscara observada con la silueta T3 global, etiqueta cada píxel foreground con `motor_reticula_section_of` usando las 15 articulaciones de la foto y devuelve, por sección, observado, T3, intersección, observado fuera de T3, T3 extra, IoU, participación de unión y participación de sobrantes. El dato `mismatch_share` se define como `(observed_outside_t3 + t3_extra) / union_global`; la suma de las 17 secciones es exactamente `1−mask_iou`.
- **C2 PASA — reconstrucción global.** El selftest sintético da `MOTOR_RETICULA_IOU_REGIONES regions=17 B=188141 T3=188141 inter=188141 union=188141 B_out=0 T3_extra=0 IoU=1.000000 global=1.000000 result=PASS`. En la foto de prueba, la suma de las regiones da `observed_px=80902`, `t3_px=132965`, `intersection_px=76355`, `union_px=137512`; el IoU reconstruido y el `reticle_mask_iou` son ambos `0,555261`.
- **C3 PASA — escritura automática en cualquier medición.** `photo_measure_all` llama a `photo_write_iou_regions` después de construir y refinar la retícula. Para la foto actual se escribieron `docs/references/motor_proporciones/t3_rgb_v2/iou_regiones_R1/ultima_foto/IOU_REGIONES.json` y `IOU_REGIONES.csv`, con imagen, dimensiones, global, 17 secciones, 4 grupos macro y ranking. No se copió la foto ni se alteró la máscara.
- **C4 PASA — diagnóstico de la foto de prueba.** El error global es `1−IoU=0,444739`. Los píxeles T3 extra son **56.610** y los observados fuera de T3 son **4.547**: el **92,57 %** del error son píxeles T3 que sobran y solo el **7,43 %** son píxeles observados fuera de T3. El T3 ocupa 132.965 px frente a 80.902 del observado.

| Grupo macro | Observado px | T3 px | T3 extra px | Observado fuera px | IoU | Contribución a `1−IoU` |
|---|---:|---:|---:|---:|---:|---:|
| CABEZA_CUELLO | 9.943 | 18.044 | 8.324 | 223 | 0,532107 | 0,062155 |
| TRONCO | 27.531 | 32.433 | 4.902 | 0 | 0,848858 | 0,035648 |
| BRAZOS | 16.808 | 40.679 | 26.152 | 2.281 | 0,338152 | 0,206767 |
| PIERNAS | 26.620 | 41.809 | 17.232 | 2.043 | 0,560453 | 0,140170 |

  - **Brazos** es el grupo que más baja el IoU: 26.152 px T3 extra y 20,68 % de toda la unión; su IoU regional es 0,338. Le siguen piernas (14,02 %), cabeza/cuello (6,22 %) y tronco (3,56 %). El tronco es la zona mejor alineada (IoU 0,849, sin píxeles observados fuera de T3).
  - **Ranking de secciones:** 1) `BRAZO_SUP_R` 10.442 px, 7,59 % de la unión, IoU 0,218; 2) `CABEZA` 8.499 px, 6,18 %, IoU 0,451; 3) `BRAZO_SUP_L` 8.019 px, 5,83 %, IoU 0,377; 4) `MUSLO_R` 7.678 px, 5,58 %, IoU 0,522; 5) `MUSLO_L` 6.218 px, 4,52 %, IoU 0,613. Las cinco primeras secciones suman 40.856 px y explican el **66,8 %** de todo el déficit de IoU.
  - **Hipótesis cuantitativa:** si se eliminara todo el T3 extra manteniendo la intersección y los observados fuera, el IoU subiría a **0,9438**; si solo se eliminaran los píxeles observados fuera de T3, quedaría en **0,5742**. La corrección principal debe reducir/ajustar la silueta T3 sobrante (brazos y cabeza primero), no solo recuperar máscara observada.
  - Los pies tienen 0 px observados y 0 px T3 en esta foto; quedan fuera de encuadre y no participan en el IoU.
- **C5 PASA — sin regresiones.** Build RC0; `--tests TODO OK`; selftest RC0 con 54 fotogramas; `MOTOR_T3_PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_RETICULA_IOU_REGIONES PASS`, `MOTOR_REGISTRO_RETICULA_PASS`, `MOTOR_INFERENCIA_MORFOS_PASS`. No se cambió `mask_iou`, la máscara, la silueta T3, la pose, los umbrales ni la inferencia 4A/4B; R1–R6/R7 siguen sin validar.
- **C6 PENDIENTE — clic real nativo.** No se usó CUA. La pasada queda **5/6**.

La app instalada es `dist/AvatarTrainingSuite.exe`, SHA `C47DAADA472C2D22422C0FC028075320D12891F66456B3CE394D5F0A0FA4A4CB`, 1.076.960 B; la versión anterior `2A440EE0…` quedó en `dist/AvatarTrainingSuite.exe.viejo65-20270101`. Evidencia: `docs/references/motor_proporciones/t3_rgb_v2/iou_regiones_paso_R1/VERIFICACION_IOU_REGIONES.json` y copias de `IOU_REGIONES.json`/CSV.

## Resultado y decisión

- **Diagnóstico integrado y automático.** Cada vez que la app mida una foto escribirá el desglose de IoU en `docs/references/motor_proporciones/t3_rgb_v2/iou_regiones_R1/ultima_foto/`. El archivo permite ver qué secciones sobran, cuáles faltan, cuánto pesa cada una y cuáles concentran el déficit.
- **Resultado actual:** el `mask_iou` no está limitado principalmente porque el usuario quede fuera de T3. Está limitado porque la silueta T3 es demasiado grande para esta foto: 56.610 px T3 extra frente a 4.547 px observados fuera de T3. Brazos (especialmente brazo superior derecho), cabeza y muslos concentran el problema; el tronco está razonablemente alineado.
- **Dirección de corrección:** primero revisar escala/pose/ancho de brazos y cabeza en T3 o la segmentación de esos brazos en la foto; después muslos y pantorrillas. Si se eliminara el T3 extra, el IoU podría llegar a ~0,944; corregir solo la máscara observada no alcanzaría el 0,91. No se aplicó ninguna corrección en esta pasada.
- **Decisión:** conservar el diagnóstico como capacidad de producto, sin tocar el cálculo de IoU ni sus umbrales. El siguiente paso es usar el ranking para aislar si el T3 extra de brazos/cabeza viene de pose/escala, de la forma del modelo o de la segmentación observada.
- **Pendiente:** clic físico nativo (6/6). `measurement_fit=false`; R1–R6 no validados; R7 0/368233; T3 NO APROBADO.

## Registro de alcance

- Capa PRODUCTO: diagnóstico del cotejo de silueta; no valida anatomía ni T3. `measurement_fit=false`, R1–R6 no validados, R7 0/368233, T3 NO APROBADO.
- Activo reutilizable o capacidad de usuario: informe automático de regiones que explica el `mask_iou` de cualquier foto medida.
- ¿Se abandonó alguna parte necesaria del flujo? No.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
