# Reporte de pasada — 2027-01-02 — T3-RGB: siguiente peor IoU (BRAZO_SUP_L), diagnóstico de proporción y decisión sin cambio

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama T3-RGB; diagnóstico de la región con peor IoU del cotejo de foto.
- **Fase del PLAN_PRODUCTO:** `4` — pose, export y comprobación externa.
- **Historia de usuario / objetivo:** «continua con la siguiente parte con el peor IoU». Tras reparar la máscara de sombra, la nueva peor región es `BRAZO_SUP_L` (0,621405). Se investiga su causa y solo se aplica un cambio si no degrada la pose ni cambia la forma del modelo sin decisión.
- **Entrega verificable:** diagnóstico cuantificado de `BRAZO_SUP_L`; descarte de la máscara, de los pivotes MPFB y de las dosis de morph como arreglo seguro; evidencia reproducible y decisión registrada. **Sin cambio en producción.**
- **Prueba de aceptación:** (1) identificar región y causa; (2) descartar que la máscara pierda piel; (3) comparar pivotes actuales, MPFB y la zona de mezcla de pesos del skinning; (4) medir dosis de morphs existentes; (5) no introducir regresión ni cambiar el modelo sin decisión. 5/5 de diagnóstico.
- **Prueba en la app nativa:** sin cambios de app; la instalada sigue siendo la del arreglo de máscara (`dist/AvatarTrainingSuite.exe`, SHA `302D4C3B…`). Clic físico nativo pendiente (5/6).
- **Método de medición:** sondas C compiladas con GCC directo sobre el `.bin` real, la máscara observada final de C y la misma foto de prueba; se miden IoU por regiones, RMS de 15 puntos, centros de transición de pesos y dosis de shape keys. Sin Python en esta pasada.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.
- **Porcentaje esperado y casos:** 5/5 criterios de diagnóstico.
- **Herramientas reutilizadas:** `motor_t3.c`, `motor_reticula.c`, `motor_registro_reticula.c`, `image.c`, el `.bin` T3, `IOU_REGIONES.json` y `ARTICULACIONES_MASCARA.csv` de la pasada de máscara.
- **Resultado de la puerta:** `PASA` por revisión manual. No se ejecutó `tools/check_scope.py` porque el usuario prohibió Python. No se usó Python para medir, editar ni compilar.

## Pedido literal

> continua con la siguiente parte con el peor IoU

## Punto de partida

- Peor región vigente: **BRAZO_SUP_L = 0,621405**, con 8.016 px observados, 12.785 px T3, 7.972 de intersección, **4.813 px de exceso T3** y 44 px observados fuera. Caja observada `[139,145..225,337]`, T3 `[113,137..225,340]`.
- Global: IoU 0,846456; 128.884 px observados; 133.093 T3. Pose sin cambios: RMS 9,585262 px, máximo 22,230721, `quality=0,945970`, `depth=0,689340`.
- Las demás regiones de brazo ya están mejor: BRAZO_SUP_R 0,667597, ANTEBRAZO_L 0,753320, ANTEBRAZO_R 0,718858; macro BRAZOS 0,699931.

## 1. La máscara no pierde piel en BRAZO_SUP_L

- En la fila 250, la silueta observada empieza en x≈150–160. El píxel `(120,250)` es fondo gris real `RGB(45,45,45)` y `(113,250)` es `RGB(44,44,44)`; la piel cálida aparece hacia x=160 (`RGB(50,42,39)` oscuro y x=170 `RGB(185,138,112)`). El exceso T3 en x=113–150 cae sobre **fondo**, no sobre piel perdida.
- El croma cálido ya está aplicado; no hay un segundo hueco de máscara identificable en esta región.

## 2. La diferencia es de forma del T3, no de pivote ni de pose

- El T3 tiene los hombros y el brazo más anchos que la referencia:
  - Distancia entre hombros manuales (J3–J4): **148,64 px**; T3: **172,38 px** → T3 un **16,0 % más ancho**.
  - Longitud de brazo superior observado: **123,6 px (izq)** y **133,2 px (der)**; T3: **111,6 px** y **111,5 px** → T3 **más corto**.
  - El T3 de `BRAZO_SUP_L` sobresale ~26 px por el borde exterior y su caja empieza 8 px más arriba.
- La forma viene ya en la malla evaluada del T3: el centro de los vértices con peso ≥0,5 en `upperarm01/02` queda **27,0 px fuera** del eje del hueso en el reposo evaluado del motor y **23,66 px** fuera en la pose final. No lo produce el ajuste de pose.
- El reparto por pesos muestra que incluso los vértices con <10 % de peso fuera de `upperarm` están ~25 px fuera del eje; no es un simple artefacto de mezcla con tronco.

## 3. Pivotes: los actuales coinciden con el skinning; los cubos MPFB no

Centro de la zona de mezcla de pesos entre `upperarm` y `lowerarm` (codo del skinning) y entre `upperarm` y tronco (hombro), medido en el `.bin` en reposo, frente al anclaje actual y al cubo MPFB:

| Punto | Mezcla de pesos (m) | Anclaje actual (m) | Distancia actual | Cubo MPFB (m) | Distancia MPFB |
|---|---|---:|---:|---:|---:|
| Hombro L | (0,15295, −0,01955, 1,32704) | (0,1558, −0,0184, 1,3252) | ~3,6 mm | (0,167713, −0,014605, 1,344567) | ~23,4 mm |
| Codo L | (0,30110, −0,01885, 1,18187) | (0,2999, −0,0202, 1,1843) | ~3,0 mm | (0,312936, −0,013201, 1,169306) | ~18,2 mm |

- Los pivotes del rig v03 están donde la piel cambia de hueso; los cubos MPFB están 1,8–2,3 cm fuera. Cambiarlos a MPFB sería métricamente útil pero **anatomicalmente incorrecto para esta malla**.
- Resultado de la sonda de pivotes (misma foto, misma máscara):

| Caso | RMS px | Depth | Global | Lsup | Rsup | Lfore | Rfore |
|---|---:|---:|---:|---:|---:|---:|---:|
| Actual | 9,583 | 0,6892 | 0,846612 | 0,6210 | 0,6675 | 0,7539 | 0,7216 |
| Solo hombro MPFB | 10,273 | 0,6446 | 0,859769 | 0,6909 | 0,7334 | 0,7874 | 0,7148 |
| Hombro+codo MPFB | 10,458 | 0,6221 | 0,858726 | 0,6903 | 0,7059 | 0,8164 | 0,7195 |
| Todo brazo MPFB | 10,337 | 0,6246 | 0,859520 | 0,6915 | 0,7075 | 0,8244 | 0,7347 |
| Solo codo MPFB | 9,287 | 0,6716 | 0,849165 | 0,6280 | 0,6632 | 0,7946 | 0,7286 |
| Codo+mano MPFB | 9,281 | 0,6723 | 0,848716 | 0,6284 | 0,6615 | 0,8081 | 0,7358 |

- Con hombro MPFB el error de hombros pasa de 16,0/22,2 a 21,0/23,9 px y las muñecas de 0,1 a 1,3/7,4 px; el RMS sube ~0,7 px. No se adopta.
- El codo solo mejora el RMS (9,287) pero mueve el pivote 1,8 cm fuera de la mezcla de la malla y empeora Rsup (0,6675→0,6632); es una compensación de ajuste, no una reparación. No se adopta.

## 4. Morphs existentes: ayudan solo cambiando la forma del personaje

Con la máscara final y los morphs declarados (la pose no cambia, RMS 9,583):

| Dosis | Global | Lsup | Nota |
|---|---:|---:|---|
| músculo +0,95 (actual), hombro 0,3937 | 0,846612 | 0,6210 | estado actual |
| músculo 0,00 | 0,848406 | 0,6286 | ganancia mínima |
| músculo −0,95 | 0,848666 | 0,6283 | extrapolación, ganancia mínima |
| hombro 0,75 (músculo 0) | 0,855869 | 0,6488 | cambia ancho de hombros |
| hombro 1,00 | 0,860274 | 0,6629 | dentro de [0,1] |
| hombro 1,50 | 0,867262 | 0,6920 | extrapolación |
| hombro 2,00 | 0,870229 | 0,7157 | extrapolación |
| hombro 3,00 | 0,872757 | 0,7514 | extrapolación; Lfore 0,7477 y cabeza 0,7918 retroceden |

- Subir `measure-shoulder-dist-decr` (actual 0,393695) reduce el exceso del brazo porque **estrecha los hombros del personaje**, no porque corrija la máscara o el rig. Las dosis 1,5–3,0 son extrapolación y cambian la proporción de la base; no hay objetivo de proporción aprobado ni candidato regenerado.
- El músculo `upperarm-muscle-incr` prácticamente no explica el exceso (0,6210→0,6283 aun extrapolando a −0,95).

## 5. Decisión de esta pasada

- **C1 PASA** — región peor identificada: BRAZO_SUP_L, 0,621405.
- **C2 PASA** — la máscara observada no pierde piel aquí; el exceso T3 cae sobre fondo real.
- **C3 PASA** — los pivotes actuales coinciden con la zona de mezcla de la malla (~3 mm); los MPFB están a 1,8–2,3 cm y empeoran la pose. Se descartan.
- **C4 PASA** — las dosis de morph mejoran el IoU solo cambiando la proporción del personaje; no se aplican sin decisión.
- **C5 PASA** — no se modifica producción: ni C de motor/app, ni `.bin`, ni manifiesto, ni registro. T3 sigue intacto (`D6613423…`); app instalada `302D4C3B…`.

**Conclusión:** la región restante con peor IoU ya no es un fallo de segmentación ni de anclaje. Es la **diferencia real de proporción/silueta del T3** (hombros más anchos y brazos más cortos/gruesos que la foto). Para bajarla de forma legítima hace falta una pasada de proporciones/morphs con objetivo y validación, no un parche de pivote ni una dosis elegida a mano.

## Opciones para decidir

- **A (recomendada si se quiere reducir el IoU del brazo):** ejecutar la inferencia de morphs ya existente en C (`motor_inferencia_morfos_complexion`/`complexion_fine`) sobre la foto para obtener una **propuesta** de dosis declaradas, validarla con reconstrucción de retícula y RMS/IoU, y registrar la propuesta. No sería canónica sin nueva decisión y exportación de candidato.
- **B (recomendada si solo se buscan errores de medición):** aceptar BRAZO_SUP_L como residuo diagnóstico de la forma de la base; la máscara y la pose ya están reparadas y los demás errores de brazo están por encima de 0,66–0,75.
- **C:** si se autoriza cambiar la forma del modelo de medición, fijar un objetivo de proporción de hombro/brazo y aplicar la dosis en un candidato nuevo con reexportación desde Blender. La reexportación exige la herramienta Blender/Python hoy prohibida por el usuario; no se hizo.

## Evidencia

- `docs/references/motor_proporciones/t3_rgb_v2/peor_iou_R2/`:
  - `ACTUAL_IOU_REGIONES.json`, `ACTUAL_ARTICULACIONES_MASCARA.csv` (métricas vigentes).
  - `probe_arm_anchors.txt` (pivotes MPFB), `probe_arm_blend.txt` (centros de mezcla de pesos), `probe_arm_layers.txt` (capas por peso), `probe_arm_restpose.txt` (reposo del motor vs pose), `probe_arm_dose2.txt` (dosis de morphs), `dump_arm_rig.txt` (huesos, matrices y restricciones).
- Sondas C temporales en `build/`: `probe_arm_anchors.c`, `probe_arm_blend.c`, `probe_arm_layers.c`, `probe_arm_restpose.c`, `probe_arm_dose2.c`, `dump_arm_rig.c`.
- No se ejecutó Python en esta pasada. Los prototipos Python de la pasada anterior quedaron eliminados.

## Registro de alcance

- Capa PRODUCTO: diagnóstico de la precisión del cotejo de foto y de la proporción de la base de medición. No valida R1–R6/R7 ni abre `measurement_fit`.
- Activo reutilizable: evidencia y sondas C de pivotes/mezcla de pesos y dosis de morph; la máscara reparada de la pasada anterior se conserva.
- ¿Se abandonó alguna parte necesaria del flujo? No; se detiene el cambio de modelo hasta decisión explícita, conforme a AGENTS.
