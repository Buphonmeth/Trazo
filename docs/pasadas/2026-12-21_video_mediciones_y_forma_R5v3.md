# Reporte de pasada — 2026-12-21 — Medición temporal del video y corrección de forma R5 v3

## Estado en una línea

`EN_CURSO_GEOMETRIA` — sin textura. Primero se produce la medición temporal del
video; después se evalúa y corrige la forma del candidato R5 v2.

## Pedido literal del usuario

> «van bien los ajustes pero la forma de los senos gluteos y piernas no se parecen a las referencias del video»

## Alcance

- Producir `docs/references/video_measurements.json` con fotogramas, vistas
  (triptych frontal/perfil/espalda, transiciones y vistas individuales), marcas
  visibles y medidas de silueta/perfil, conforme a la sección 12 del protocolo.
- Usar esas medidas para juzgar y corregir la **forma** de busto, glúteos y
  piernas del candidato R5 v2, sin reducir sus rasgos duros R1–R3 salvo que el
  video lo indique expresamente. No copiar textura.
- Reportar cobertura de todas las referencias y estado real.

## Cobertura de referencias

Reviewed: three-view, blue, rose, 8 nude poses (auto JSON/láminas). Video now:
25-frame dense contact plus key frames 1,25,49,97,145,191 a resolución nativa.
Los demás grupos siguen informando proporciones/rasgos duros; el video manda
ahora en forma de busto/glúteo/pierna por petición del usuario.

## Entrada

- `assets/blender/mpfb_R5v2_candidate_curve6/8/10/12.blend` (candidate only).
- Video: `docs/references/imagenes/referencia_video_giro.mp4`, 1280×720, 24 fps,
  192 frames verified.
- Marcas observadas previas: frame025 muestra triptych frontal/perfil/espalda;
  frame97 vista trasera individual; resto de frames transición/otras vistas.

## Criterio de rollback

Se crean únicamente copias `*_R5v3`; si no mejoran la forma frente al video o
pierden rasgos duros, se descartan y el estado queda documentado. No se usa el
candidato v2 rechazado ni se toca el original v4.


## Medición temporal del video (completada)

Se guardó `docs/references/video_measurements.json` (12 paneles en seis frames: 1,25,49,97,145,191) a partir de máscaras BiRefNet y perfiles de silueta cada 10 px. Frame 25 contiene triptych frontal/perfil/espalda; 97 espalda individual; 145 perfil; 191 frontal. Los perfiles incluyen vestido y brazos donde corresponden; las marcas manuales aproximadas tienen confianza baja y las zonas tapadas se marcan no visibles. Observaciones: busto en perfil redondeado y firme (profundidad máx 236 px a y150 vs cintura 208 px a y300), glúteo bajo vestido con proyección moderada, piernas por abertura esbeltas con muslo lleno pero no masivo. Video ya no está «pendiente».

## Candidato R5 v3 guiado por video

Generador `tools/blender_mpfb_base_body_candidate_R5_v3.py` (copia de v2). Cambios: firmeza de busto `.30-.05t` (antes .28-.16t); menos caída `breast-trans-down .28+.18t` (antes .32+.36t); menos `volume-vert-down .13+.08t`; cupsize `.70+.20t`; glúteo `.15+.30t` (antes +.44t); profundidad cadera `.025+.05t` (antes +.08t); muslo `.055+.18t` (antes +.30t); pantorrilla `.025+.07t`; escalas de muslo menores. Se conservaron R5/R4 de v2 (cadera contenida, compensación de cintura).

| Medida 6x→12x | R5 v2 | R5 v3 video-guiado | Lectura |
|---|---:|---:|---|
| Busto y300 | 197→213 (+8,1 %) | 197→213 (+8,1 %) | se mantiene |
| Bajo busto y360 | 178→230 (+29,2 %) | 176→230 (+30,7 %) | R1 más lleno |
| Cadera visible y538 | 242→274 (+13,2 %) | 242→272 (+12,4 %) | R5 aún mejor |
| Cadera/hombro RTMW | 0,677→0,726 | 0,677→0,738 | sigue contenida |
| Muslo y600 | 98→122 (+24,5 %) | 98→116 (+18,4 %) | más contenido, hacia video |
| Muslo y660 | 73→99 (+35,6 %) | 73→93 (+27,4 %) | más contenido |
| Pantorrilla y800 | 63→71 | 63→71 | se mantiene |
| Cintura anatómica mínima | 152→158 (+3,9 %) | 152→154 (+1,3 %) | R4 mejor |

Verificación de perfil: v3 tiene busto más redondo/firme y glúteo/muslo más contenidos que v2; render `build/R5v3_curve12_side.png` y comparación `build/R5v3_side_video_compare.png`. **No se declara aprobado**: la comparación es cualitativa/perfil y el video tiene ropa, distintas vista y escala; falta coincidencia geométrica con maestra 04 y textura. R3 muslo bajó respecto a v2 por indicación del video; si el usuario prefiere más volumen, se ajusta sin cambiar cadera.

Archivos candidatos: `assets/blender/mpfb_R5v3_candidate_curve6/8/10/12.blend`; hoja `docs/media/3d/mpfb_R5v3_candidate_vs_R5v2_sheet.png`; métricas `docs/references/mpfb_R5v3_candidate_metrics.json`. Sin textura horneada.
