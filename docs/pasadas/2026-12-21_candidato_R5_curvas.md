# Reporte de pasada — 2026-12-21 — Candidato de curvas con R5 (cadera contenida)

## Estado en una línea

`BLOQUEADO_GEOMETRIA` — candidato R5 medido y no aprobado; sin textura.

## Pedido literal del usuario

> «ahora siguiendo el protocolo has otra prueba siguiendo lo que quedamos»

## Rasgos duros que se deben cumplir (docs/RASGOS_DUROS.md)

- **R1:** busto grande, lleno y con caída natural; no reducirlo para una anchura.
- **R2:** glúteos llenos, con volumen y proyección; no adelgazarlos.
- **R3:** muslos y pantorrillas con masa, no delgados.
- **R4:** cintura independiente del nivel de curva.
- **R5:** **la cadera no debe crecer tanto como las otras partes**. El ancho de
  pelvis debe crecer mucho menos que busto, glúteos, muslos y pantorrillas.
- Textura: no se copia ni se hornea en esta pasada (primero geometría).

## Alcance y qué NO se hará

- Se genera una copia candidata del generador con crecimiento diferenciado por
  parte y se renderiza 6x, 8x, 10x y 12x para medirlo.
- No se modifica el generador original ni los cuatro `.blend` base v4.
- No se usa el candidato v2 de la pasada anterior (marcado INVALIDO/RECHAZADO).
- No se promedian referencias en conflicto ni se cambia la cintura desde curvas.

## Cobertura de TODAS las referencias

| Grupo | Revisado | Aporte a esta pasada |
|---|---|---|
| Giro de tres vistas | sí, medidas base | Proporciones globales de referencia mínima 6x; no se usará para borrar volumen de busto/glúteo/pierna |
| Azul vestida | sí, biblioteca/overlay | Busto lleno con caída y cintura definida; control de forma |
| Rosa de combate | sí, biblioteca/overlay | Muslos/pantorrillas y cadera en cuerpo completo; control de forma |
| Video de giro | parcial (contacto denso 25 frames); **medidas temporales pendientes** | No se le asignan números; se declara pendiente para no inventar |
| Ocho poses sin ropa | sí, auto JSON y láminas | Rasgos R1 altura/volumen/caída de busto, R2 volumen/proyección glútea, R3 piernas; validación de que no se adelgacen |

## Estado de entrada

- Base de trabajo: `assets/blender/mpfb_base_curve6/8/10/12.blend` (v4, georregión
  con volumen); generador original `tools/blender_mpfb_base_body.py` SHA-256
  `DE196CB59BD49E59619ADDA39CCA0DA36748548F757208FCA00D1A7E4D4E90F3`.
- Estado en `docs/ESTADO_ACTUAL.md`: sin escena aprobada; pasa a probar una
  variante nueva. Candidato v2 `mpfb_base6_candidate_med20261221_v2.blend` es
  INVALIDO y no se usa.
- V4 actual tiene crecimiento excesivo de cadera: de 6x a 12x `hip/shoulder`
  RTMW pasa ~0,677→0,787 y los targets de cadera crecen (`hips-circ .17→.51`,
  `hip-scale-horiz .030→.190`). Eso viola R5.

## Hipótesis de cambio (una sola dirección)

Mantener los targets de volumen R1–R3 y reducir el crecimiento de pelvis:
- `measure-hips-circ-incr`: bajar crecimiento con t (base .15, pendiente .14 en
  lugar de .17/.34).
- `hip-scale-horiz-incr`: .028 + .055·t (en lugar de .030 + .16·t).
- `hip-scale-depth-incr`: .025 + .08·t (proyección, crece algo más que ancho).
- Glúteo: `buttocks-volume-incr` .15 + .44·t (más volumen que v4).
- Busto: cupsize .70 + .23·t; `measure-bust-circ-incr` .26 + .37·t;
  caída/volumen ligeramente mayores que v4 (ver script candidato).
- Muslos: `measure-thigh-circ-incr` .055 + .25·t; piernas mantienen R3.
- Cintura: mismo `--waist` independiente y mismos targets; no cambia por curva.
- Homḃros/torso: se conservan los ajustes v4 (shoulder decr .20, torso .10).

## Métrica de evaluación

- Render 6x/8x/10x/12x del candidato, medición RTMW de cadera/hombro y
  torso/hombro, y anchuras frontales a filas equivalentes para busto y piernas.
- Aceptación de R5: el ancho de cadera (cadera/hombro RTMW y ancho máximo del
  contorno de pelvis) debe crecer mucho menos que busto y piernas de 6x a 12x.
  El candidato se rechaza si la cadera es la que más crece o si se adelgazan R1–R3.
- No se declara textura ni aprobación del usuario.

## Rollback

Candidato en `tools/blender_mpfb_base_body_candidate_R5.py` y renders
`build/mpfb_R5_curve*.png`; si empeora R1–R3 o R5 no pasa, no se promueve. Se
registra en ESTADO_ACTUAL y este reporte.

## Resultado del candidato R5 (completado; candidato no aprobado)
Generador candidato: `tools/blender_mpfb_base_body_candidate_R5.py`. Renders: `build/mpfb_R5_curve6/8/10/12.png` y `docs/media/3d/mpfb_R5_candidate_vs_v4_sheet.png`. Escenas candidatas en `assets/blender/mpfb_R5_candidate_curve6/8/10/12.blend` (separadas de v4). Métricas: `docs/references/mpfb_R5_candidate_metrics.json`.

### Crecimiento de 6x a 12x
| Parte / métrica | v4 | Candidato R5 | Lectura |
|---|---:|---:|---|
| Ancho busto y300 (silueta) | 197→213 px (+8,1 %) | 197→213 px (+8,1 %) | Se mantiene/genera igual |
| Bajo busto y360 (silueta) | 176→222 px (+26,1 %) | 178→230 px (+29,2 %) | R1 gana algo más de volumen |
| Cadera y538 (silueta visible) | 244→302 px (+23,8 %) | 242→274 px (+13,2 %) | **R5: cadera crece 10,6 puntos menos** |
| Cadera/hombro RTMW | 0,677→0,787 | 0,677→0,738 | **R5: se contiene el ensanchamiento de pelvis** |
| Muslo y600 (ancho max pierna) | 98→123 px (+25,5 %) | 98→119 px (+21,4 %) | Sigue creciendo; −3,4 % absoluto a 12x, revisar |
| Muslo y660 | 73→95 px (+30,1 %) | 73→96 px (+31,5 %) | R3 se mantiene |
| Pantorrilla y800 | 63→71 px (+12,7 %) | 63→71 px (+12,7 %) | R3 se mantiene |
| Ancho a fila fija y412 (proxy) | 152→162 px | 152→180 px | **Proxy no válido para R4**: la fila fija no es la cintura anatómica; no se usa como prueba de independencia |

### Dictamen
- **R5: hipótesis respaldada** por dos medidas: cadera/hombro RTMW y ancho visible de cadera crecen mucho menos que en v4, mientras busto bajo y muslos/pantorrillas mantienen su volumen/growth.
- **R1–R3:** visualmente el busto bajo/más lleno, glúteo y piernas se mantienen; el ancho del muslo a 12x bajó 4 px vs v4 y el perfil lateral de glúteo no se midió en esta pasada: **no se declara validación completa**.
- **R4:** los targets de cintura no cambiaron y `--waist` sigue independiente en el script, pero la medición por fila fija no es válida; falta una prueba anatómica de cintura. No se da por aprobado.
- **No se copió ni horneó textura.** El video sigue con mediciones temporales pendientes.
- Estado final: **BLOQUEADO_GEOMETRIA / candidato R5 no aprobado**; las escenas candidatas no sustituyen v4 ni son «la actual» aprobada.
