# Reporte — 2026-12-31 — auditoría de las 92 claves reales y simulación de escala horizontal

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — auditar las claves reales del `.bin` y evaluar si una escala transversal puede destrabar el cotejo de silueta de la foto real.
- **Fase del PLAN_PRODUCTO:** `4` — pose, export y comprobación externa.
- **Historia de usuario:** tras el experimento 0.52, el usuario pidió comprobar si el `.bin` tiene claves de complexión/torso/brazos/peso con otros nombres, incluir `measure-bust-circ-incr` desde 1.0, y si no alcanza, evaluar una escala radial `body_scale_xz` en `MotorT3Pose`/`motor_t3` que reduzca 135k→85k px sin distorsionar la altura de las juntas.
- **Entrega verificable:** inventario de las 92 claves reales con valores; efecto medido de las claves no-`measure` sobre el área y el IoU; simulación de escala horizontal sobre la malla y sobre malla+esqueleto con reajuste de pose; diagnóstico de ejes; decisión documentada. **Sin cambios de producción y sin instalar app nueva**: la app sigue `dcbcbfad…` (prueba 0.52).
- **Prueba de aceptación:** (1) listar las 92 claves y valores; (2) medir el efecto de cada clave candidata sobre área/IoU; (3) medir combinaciones con `bust`, `torso-scale-vert`, `trazo_muslo_medial` y la propuesta 0.52; (4) simular escala horizontal X/Y manteniendo Z, con y sin esqueleto/reajuste; (5) confirmar ejes y que candidato/estado/app no cambian. 5/5 definidos antes de la auditoría.
- **Prueba en la app nativa:** no aplica en esta pasada (solo probes de motor; la app instalada es la del experimento 0.52).
- **Método de medición:** proyección y render de silueta T3 en la pose real 512×768; máscara observada de la retícula; IoU por píxel; barrido de cada clave de 0 a 1; combinaciones; escala horizontal de malla y de malla+esqueleto con `motor_t3_pose_fit_3d`.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; candidato y estado intactos.
- **Herramientas existentes que reutilizo:** `motor_t3`, `motor_reticula`, `motor_inferencia_morfos`, `motor_refina_pose`, probes de `build/`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No aplica: PRODUCTO.
- **Integración en el generador (obligatoria si BASE_ANATOMICA):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si BASE_ANATOMICA):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO`

## Pedido literal del usuario

> Auditoría de claves reales: hay claves fuera de `measure-*` (`$md-universal`, `hip-scale-horiz-incr`, `l/r-upperleg-scale-horiz-incr`, `torso-muscle-*`, `l/r-upperarm-muscle-incr`, `trazo_breast_scale_v1`…). Si tras incluir `measure-bust-circ-incr` y el resto de claves reales la complexión sigue siendo más estrecha que el rango de los morphs: escala radial corporal (`body_scale_xz`) en `MotorT3Pose`/`motor_t3` en [0.72, 1.25], para pasar de 135k a 85k px sin distorsionar la altura de las juntas.

## Punto de partida

- El `.bin` tiene **92 claves** (`n_keys=92`), no solo las 10 `measure-*` que usa `motor_inferencia_morfos_complexion`.
- La foto real: T3 135.082 px, observado 85.041 px; IoU 0.5493; pose.ok=1, RMS 14.280; coverage 0.8557.
- La propuesta 0.52 cambia 7 de 10 claves; 6 llegan a límite; el área baja a 127.980 px, IoU 0.5606; `apply_validate` revierte.

## Qué se midió

### 1. Inventario completo (nombres y valores actuales)

- **Macros globales `$md-...` (índices 1–42):** 42 claves; valores actuales 0 en las de edad/etnia y 0,01–0,22 en las `$md-universal-$fe-$ch/$yn-*`. Las `$md-$as/$ca/$af-$fe-$ch/$yn` son macros de edad/etnia/cuerpo; **no son complexión** y no se usaron.
- **Claves de composición corporal `$md-universal-$fe-$yn-*` (11–14):** `min$mu/min$wg=0.2068`, `min$mu/$av$wg=0.1699`, `$av$mu/min$wg=0.2151`, `$av$mu/$av$wg=0.1767`; las `$fe-$ch-*` (7–10) suman ~0,222. Son controles reales de músculo/peso, no `measure-*`.
- **Cuerpo/torso/brazos:** `torso-scale-vert-incr=0.542` (vertical), `stomach-tone-incr=0.56`, `torso-muscle-pectoral-incr=0.20`, `torso-muscle-dorsi-incr=0.20`, `l-upperarm-muscle-incr=0.95`, `r-upperarm-muscle-incr=0.95`.
- **Pecho/glúteo/cadera:** `measure-bust-circ-incr=1.000` (sí existe y está al máximo), `breast-trans-down=1.0`, `breast-volume-vert-down=1.0`, `breast-point-decr=0.421`, `breast-dist-decr=0.500`, `measure-hips-circ-incr=0.462`, `hip-scale-horiz-incr=0.0865`, `hip-scale-depth-incr=0.103`, `buttocks-volume-incr=1.0`.
- **Piernas:** `l/r-upperleg-scale-horiz-incr=0.169`, `l/r-upperleg-scale-depth-incr=0.129`, `l/r-lowerleg-scale-horiz-incr=0.091`, `l/r-lowerleg-scale-depth-incr=0.077`, `l/r-upperleg-muscle-incr=0.20`, `l/r-lowerleg-muscle-incr=0.45`.
- **Cabeza/cara:** `head-scale-horiz-incr=0.44`, `head-scale-vert-incr=0.44`, `mouth-lowerlip-volume-incr=0.50`, `eyebrows-angle-up=0.16`.
- **Claves propias Trazo:** `trazo_breast_scale_v1=0.55`, `trazo_glute_scale_v1=0.0`, `trazo_thigh_depth_sin_cadera_lateral_v1=1.0`, `trazo_muslo_forma_huso_v1=-0.54`, `trazo_mama_proyeccion_local_v1=0.808`, `trazo_mama_apice_anterior_v1=0.233`, `trazo_mama_retraer_polo_superior_v1=0.30`, `trazo_mama_retraer_polo_inferior_v1=0.0`, `trazo_muslo_medial_volumen_suave_v2=1.0`, `trazo_mama_plenitud_lateral_v1=0.239`.
- **Conclusión del inventario:** el modelo **sí** tiene controles de peso/composición/torso/brazos/piernas, pero no con el prefijo `measure-`; la búsqueda de `complexion` era demasiado estrecha. No hay `measure-chest`, `measure-upperarm` ni `measure-forearm`.

### 2. Efecto de cada clave sobre el área T3 y el IoU (pose real, 512×768)

- Base: área **135.082 px**, IoU **0.5493**. Se probó cada clave de 0 a 1 (o 1 a 0 si estaba en 1).
- **`torso-scale-vert-incr` 0.542→0:** área 120.009 (−15.073), RMS 46,67 mm; **IoU 0.6292** (la mejor clave no-`measure`). Es escala **vertical**, no radial.
- **`$md-$as-$fe-$ch` 0→1:** área 57.211 (−77.871), RMS 334,6 mm; `$md-$ca-$fe-$ch` 57.492; `$md-$af-$fe-$ch` 58.809; `$md-$as-$fe-$yn` 85.635. Son macros de edad/etnia/cuerpo; cambiarían a la persona, no la complexión.
- **`$md-universal-$fe-$yn-min$mu-min$wg` 0.207→1:** −14.233 px, RMS 9,17 mm; **pero al combinarlo el IoU baja**. Base + k11/k13 a 1: área 116.224, IoU **0.5305**. Base + los cuatro young a 1: área 120.481, IoU **0.5371**. Base + todos child a 1: área 123.273, IoU 0.5444.
- **`measure-bust-circ-incr` 1.000→0:** área 132.294 (−2.788), RMS 5,72 mm; **IoU 0.5493→0.5393** (empeora). El solver 0.52 lo dejó en 1.0 porque su Jacobiano en el límite era 0; pero usarlo no ayuda a la silueta de esta foto.
- **`trazo_muslo_medial_volumen_suave_v2` 1→0:** área 131.573 (−3.509); IoU 0.5376 (empeora).
- **Medidas de pierna/hombro:** `calf-circ-decr` 1.0: −2.241 px; `thigh-circ-decr` 1.0: −1.796; `knee-circ-decr` 1.0: −1.370; `shoulder-dist-decr` 1.0: −1.017; `thigh-circ-incr` 0: −808; `waist-circ-decr` 1.0: −651; `hips-circ-incr` 0: −558. Todas pequeñas comparadas con los 50.000 px que faltan.
- **Escalas/músculos de pierna/brazo:** efectos de cientos de píxeles (`l/r-lowerleg-muscle-incr` 0→0.45: −465/−439; `l/r-upperarm-muscle-incr` 0.95→0: −299/−284); no cambian el resultado.

### 3. Combinaciones (base; IoU contra la máscara observada)

| Configuración | Área T3 | IoU |
|---|---:|---:|
| Base | 135.082 | 0.5493 |
| Propuesta complexión 10 claves (0.52) | 127.980 | 0.5606 |
| 10 claves + `bust=0` | 125.444 | 0.5512 |
| Base + `torso0` | 120.009 | 0.6292 |
| 10 claves + `torso0` (mejor escala malla 0.80) | 92.156 | 0.6537 |
| 10 claves + `torso0` + `bust0` + escala malla 0.85 | 94.141 | **0.6586** |
| Base + `torso0` + escala malla 0.80 | 92.156 | **0.6537** |
| Base + escala malla 0.85 | 112.830 | 0.6237 |
| Base + escala malla 0.72 | 93.373 | 0.5939 |
| Base + young universal min/min a 1 | 116.224 | 0.5305 |
| Base + las 4 young a 1 | 120.481 | 0.5371 |
| Base + todos los `measure` de adelgazamiento al extremo | 126.221 | 0.5581 |
| Extremos de adelgazamiento + young1 + bust0 + med0 | 105.961 | 0.5077 |

### 4. Escala horizontal: ejes y simulaciones

- **Ejes reales del modelo:** la altura es **Z** (`joint_rest`: cabeza z≈1,650; tobillos z≈0,110; `cam_up=(0,0,1)` para cámara frontal). El plano transversal es **X/Y** (`rest` x ±0,4963, y −0,3215..0,1015; cámara en y≈−5,092). Por tanto, un `scale_xz` literal escalaría anchura **y altura**; lo correcto para “anchura/profundidad sin tocar altura” es **escala horizontal X/Y manteniendo Z**.
- **Escala solo de malla (esqueleto quieto), X/Y:** IoU máximo **0.6237** en s≈0.85 (área 112.830); s=0.80: 105.453 px, IoU 0.6154; s=0.72: 93.373 px, IoU 0.5939. El área se acerca a 85k, pero el IoU no supera 0,624.
- **Mejor combinación con claves:** 10 claves 0.52 + `torso0` + `bust0` + escala malla 0.85: área 94.141, IoU **0.6586**. No llega a 0.75–0.85, menos a 0.91.
- **Escala de malla + esqueleto, con reajuste de pose:** IoU 0.553–0.582; `pose.ok=0` en s=0.72–0.85 (RMS 27,8→13,0; profundidad 0.74–1.42), y solo ok en s=0.88, 0.92–1.00. Empeora la pose y la cobertura (0.59–0.86). **No conviene escalar el esqueleto.**
- **La clave `torso-scale-vert-incr`** (vertical) es la que más sube el IoU (0.6292) sin tocar la escala horizontal; sugiere que el desajuste no es solo de área/anchura, sino también de proporción vertical/pose/base.

## Resultado y decisión

- **No se implementa `body_scale_xz` en producción en esta pasada.** La simulación muestra que una escala horizontal global, aun combinada con las claves reales, topa en IoU **~0.659**; el área baja a ~94k px pero la forma no coincide. Implementarla como solución de raíz no está justificado por la evidencia, y escalar el esqueleto empeora `pose.ok`.
- **Hallazgo principal:** el `.bin` sí tiene claves fuera de `measure-*`, pero no cubren la complejidad de esta foto: las de composición (`$md-universal`) reducen área pero bajan IoU; la de torso vertical sube IoU a 0.629; las macros de edad/etnia reducen área a 57k pero cambiarían la identidad/edad; y las 10 claves `measure-*` se saturan. La foto real sigue bloqueada.
- **Porcentaje de éxito de la auditoría:** 5/5 comprobaciones definidas (inventario, efectos, combinaciones, escala con/sin esqueleto, integridad de app/canónicos). No es un éxito de desbloqueo: el IoU máximo medido con las claves + escala es 0.6586.
- **Siguiente decisión:** (a) no insistir con una escala global; investigar el desajuste regional/pose (torso vertical, hombros/brazos, máscara observada/sombra) con un diagnóstico por bandas y landmarks; (b) si se insiste en una escala de anchura, implementarla como **escala de espesor por hueso/región** (no global) y con la métrica de pose estricta, sabiendo que el techo medido con la escala global es ~0.66; (c) cambiar de base o de conjunto de morphs. No se baja `pose.ok` ni se toca `apply_validate`.
- **App:** no se instaló app nueva; sigue `dcbcbfad952e35bc125a851ed1f2206c3ebc39dce5af506ce9eaa090c544764a` (experimento 0.52), con `d1c41211…` en `.viejo34-20261231`. Candidato `68704706…` y estado `35d29a8a…` intactos; T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.

## Registro de alcance

- Capa PRODUCTO: auditoría de claves y simulación de escala; no se cambia producción ni se instala app nueva.
- Capacidad disponible: inventario completo de claves reales y evidencia cuantitativa del techo de la escala horizontal; no se declara desbloqueo.
- No se abandona ninguna parte del flujo; no se añaden referencias ni se cambia la base.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
