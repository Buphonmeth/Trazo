# Reporte — 2026-12-31 — diagnóstico de caja, anchuras y escala de pose en la foto real

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — diagnóstico del desajuste de silueta y de la escala de pose en la foto real, sin tocar producción.
- **Fase del PLAN_PRODUCTO:** `4` — pose, export y comprobación externa.
- **Historia de usuario:** tras la auditoría de claves, el usuario pide medir cajas/regiones de A (T3) frente a B (máscara observada), comprobar si el exceso de área viene de escala/perspectiva o de grosor, revisar el anclaje de escala a 5 puntos del torso y evaluar incluir `torso-scale-vert-incr` en complexión.
- **Entrega verificable:** tabla de cajas y anchuras por fila; diferencia de área por regiones; comparación de la pose 3D actual con variantes de escala inicial/prior; confirmación del código que usa 5 puntos en la similitud inicial y 15 en el LM 3D; decisión documentada. **Sin cambios de producción**; la app sigue `dcbcbfad…` (experimento 0.52).
- **Prueba de aceptación:** (1) cajas A/B y área; (2) anchuras por fila y diferencia por regiones; (3) verificar que el LM 3D final usa los 15 puntos y que el prior de escala no cambia el resultado; (4) probar inicialización con 15/10/9 puntos y reajuste de cámara; (5) comprobar que la app y los canónicos no cambian. 5/5 definidos antes de la medición.
- **Prueba en la app nativa:** no aplica en esta pasada; probes de motor sobre la foto real 512×768. La app instalada es la del experimento 0.52.
- **Método de medición:** pose 3D actual, retícula/máscara observada, silueta T3 renderizada, cajas, anchuras por fila, diferencia de área por regiones de 50 px; variantes temporales de `motor_t3.c` compiladas solo en `build/`.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; candidato y estado intactos.
- **Herramientas existentes que reutilizo:** `motor_t3`, `motor_reticula`, `motor_inferencia_morfos`; probes `bbox_probe.c`, `key_area_sweep.c`, `scale_probe.c`, `scale_combo_probe.c`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No aplica: PRODUCTO.
- **Integración en el generador (obligatoria si BASE_ANATOMICA):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si BASE_ANATOMICA):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO`

## Pedido literal del usuario

> Comparar el bounding box vertical de la máscara observada B (85.041 px) contra la silueta T3 A (135.082 px), y el IoU por región; comprobar si A sobresale arriba/abajo o los brazos están más abiertos. Desacoplar `cam_scale` de los 5 puntos del torso en `motor_t3_pose_fit`/`refina_3d` y evaluar incluir `torso-scale-vert-incr` en `motor_inferencia_morfos_complexion` (sin tocar producción todavía).

## Punto de partida

- T3 135.082 px, B 85.041 px, IoU 0.5493; pose.ok=1, RMS 14.280 (512×768), `cam_scale` 562.494.
- `motor_t3_pose_fit` inicializa la similitud 2D con 5 puntos índice {2,3,4,9,10} = cuello, hombros y caderas; `motor_t3_pose_fit_3d` corre después un LM de 36 parámetros con 30 residuales (15 articulaciones × 2).
- `pose3_prior_w(3)=4.0` regulariza la escala; el usuario sospecha que mantiene una escala larga.

## Mediciones

### 1. Cajas A/B

- **B observada:** x=50..363, y=6..767, área 85.041.
- **A T3:** x=115..395, y=0..767, área 135.082.
- La T3 empieza 6 px por encima de B; ambas llegan al borde inferior (recorte). La T3 es más ancha y su caja está desplazada a la derecha; la B incluye sombra/suelo en la parte inferior izquierda (x hasta 50).
- **Altura de juntas:** cabeza obs y=62,7 vs T3 y=51,3; tobillos obs y=768,0 vs T3 y=776,6. Tramo vertical cabeza-tobillo: B 705,3 px, T3 725,3 px → **+2,8 %**, no un 25 %. Los vértices T3 proyectan y=−7..838 (pies fuera del encuadre); la B visible es y=6..767.

### 2. Anchuras por fila (obs / T3)

| y | Ancho B | Ancho A | Diferencia |
|---:|---:|---:|---:|
| 20 | 26 | 84 | +58 |
| 60 | 46 | 107 | +61 |
| 140 | 25 | 219 | +194 |
| 180 | 181 | 275 | +94 |
| 300 | 114 | 237 | +123 |
| 660 | 52 | 126 | +74 |
| 750 | 163 | 100 | −63 |
| 765 | 225 | 92 | −133 |

La T3 es más ancha en cabeza, hombros/brazos, tronco superior y piernas; en las últimas filas es más estrecha que B, donde la máscara observada incorpora sombra/suelo. La T3 tiene hombro/tronco superior ya ancho en y=140, mientras B allí solo mide 25 px (cuello): hay un desajuste de altura/proporción del torso, no solo de ancho.

### 3. Diferencia de área por regiones

| Región (y) | B | T3 | Diferencia |
|---|---:|---:|---:|
| 0–100 (cabeza) | 4.379 | 8.733 | +4.354 |
| 100–500 (torso/brazos) | 57.100 | 89.753 | +32.653 |
| 500–750 (piernas) | 20.127 | 34.862 | +14.735 |
| 750–768 (recorte inferior) | 3.435 | 1.734 | −1.701 |
| **Total** | **85.041** | **135.082** | **+50.041** |

El exceso se reparte: ~65 % torso/brazos, ~29 % piernas, ~9 % cabeza, con un −3 % en el recorte inferior. La T3 no es solo “1,575× más gruesa”: su cabeza es ~2× más ancha que la de la foto (y=20: 84 vs 26; y=60: 107 vs 46) y su torso superior/hombros es ~1,57× el área observada. Es una diferencia de **proporción/estilo de la base**, no solo de complexión.

### 4. Escala: código y variantes

- `motor_t3_pose_fit` (2D) usa los 5 puntos del torso para la similitud inicial (escala/traslación/giro); el **LM 3D final sí usa los 15 puntos** (30 residuales) y recalcula RMS/calidad. La afirmación “el ajuste final usa solo 5 puntos” no es exacta.
- **Prior de escala relajado** con la inicialización de 5 puntos: 4,0 → 0,5/0,1/0,0. Resultado: `cam_scale` 562,494→562,494; RMS 14,280→14,282/14,283; ok=1; área 135.080; IoU 0,5494. **El prior no es lo que mantiene la escala**; los 15 residuales y la geometría la sostienen.
- **Inicialización con más puntos** (copias temporales de `motor_t3.c`):

| Inicialización | Área T3 | IoU | RMS | ok |
|---|---:|---:|---:|---:|
| 5 puntos torso (actual) | 135.082 | 0,5493 | 14,280 | 1 |
| 15 puntos (todos) | 110.954 | 0,6120 | 30,357 | 0 |
| 10 puntos (sin brazos) | 107.978 | 0,6195 | 30,620 | 0 |
| 9 puntos (sin cabeza/brazos) | 108.828 | 0,6170 | 30,557 | 0 |
| Recalcular cámara con 15 puntos conservando la pose de huesos de 5 | 110.351 | 0,6507 | 32,055 | 0 |

Más puntos en la similitud mejoran el área y el IoU (hasta 0,6507) pero **rompen `pose.ok`** (RMS 30–32 y sin depuración 3D aceptada). No es un arreglo rápido: habría que reformular el solver de pose (rotaciones + escala + robustez) para conservar la plausibilidad.

### 5. `torso-scale-vert-incr`

- Base + `torso-scale-vert-incr` 0,542→0: área 120.009, **IoU 0,6292** (mejor clave no-`measure`); es una clave **vertical** de proporción del torso, no de anchura.
- Combinaciones medidas: 10 claves 0,52 + `torso0` + `bust0` + escala horizontal de malla 0,85: área 94.141, **IoU 0,6586** (techo observado). Base + escala horizontal 0,85: 112.830, IoU 0,6237.
- Incluir `torso-scale-vert-incr` en complexión sería un experimento legítimo (es una clave real y sensible), pero es una deformación del torso relativa al esqueleto y no resuelve la cabeza/brazos/piernas; y el techo con todas las claves+escala simuladas es ~0,66. No se añadió a producción en esta pasada.

## Resultado y decisión

- **La hipótesis de sobreescala global por el anclaje de 5 puntos no se sostiene como causa única:** el tramo cabeza-tobillo de la T3 es solo +2,8 %; relajar el prior de escala no cambia nada; el LM 3D usa los 15 puntos. Sí es cierto que la similitud inicial usa 5 puntos del torso, pero cambiar a 15/10/9 o recalcular la cámara sube el IoU a 0,61–0,65 a costa de `pose.ok=0` (RMS 30–32).
- **La causa medida es la diferencia de proporción/estilo de la base T3:** es más ancha en cabeza (~2×), hombros/brazos y piernas; el exceso de área con la misma altura se reparte entre torso/brazos (65 %), piernas (29 %) y cabeza (9 %). La clave vertical `torso-scale-vert-incr` mejora el IoU al acortar la parte superior, pero no cubre las demás regiones.
- **La máscara B incluye sombra/suelo en la franja inferior** (y=750/765, x hasta 50); eso afecta el área y el IoU. Conviene limpiar la máscara antes de seguir midiendo.
- **No se toca producción** en esta pasada. App sigue `dcbcbfad952e35bc125a851ed1f2206c3ebc39dce5af506ce9eaa090c544764a` (experimento 0.52); anterior `d1c41211…` en `.viejo34-20261231`. Candidato `68704706…` y estado `35d29a8a…` intactos; T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.
- **Porcentaje de éxito de este diagnóstico:** 5/5 comprobaciones definidas (cajas/áreas, regiones, LM 3D/prior, variantes de escala, integridad). El objetivo de desbloquear la foto real no se cumple.
- **Siguiente paso, a decisión del usuario:** (a) limpiar la máscara observada (sombra/suelo) y repetir la comparación; (b) decidir si la base estilizada T3 es adecuada para una foto humana real o si se necesita otra base/morphs de cabeza/torso/brazos; (c) si se insiste en la vía geométrica, reformular el solver de pose+escala para usar todos los landmarks con restricciones antropométricas y luego probar `torso-scale-vert-incr` como clave candidata, con validación estricta; (d) no seguir bajando umbrales ni relajando `pose.ok`. No se auto-aplica ni se guarda el blend.

## Registro de alcance

- Capa PRODUCTO: diagnóstico de alineación/pose/escala y base; no se modifica producción.
- Capacidad disponible: evidencia de que el límite es la proporción/estilo de la base y no un simple factor de escala; decisión documentada para no aplicar `body_scale_xz`.
- No se abandona ninguna parte del flujo; no se añaden referencias ni se cambia la base.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
