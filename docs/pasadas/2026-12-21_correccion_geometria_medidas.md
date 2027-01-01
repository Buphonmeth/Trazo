# Reporte de pasada — 2026-12-21 — Corrección de geometría con medidas recabadas

## Estado en una línea

`INVALIDO / RECHAZADO_POR_USUARIO` — candidato v2 mejoró anchuras pero perdió busto/glúteos/piernas acordados; sin textura nueva.

## Pedido literal del usuario

> «ahora corrige el modelo con las medidas recabadas siguiendo el protocolo»

## Alcance y qué NO se hará

- Objetivo: corregir la geometría del cuerpo MPFB 10x (candidato) con las medidas
  ya recabadas en las referencias.
- No se copian píxeles ni se hornea textura en esta pasada: primero hay que
  reducir el error geométrico.
- La referencia 04 sigue siendo la vista maestra para una futura textura; esta
  pasada no afirma que el bloqueo de pose/silueta esté resuelto.
- No se sobrescribe `assets/blender/mpfb_base_curve10.blend`; se genera un
  candidato nuevo a partir de una copia del generador.

## Cobertura de TODAS las referencias

| Grupo | Revisado | Qué aporta a esta pasada |
|---|---|---|
| Giro de tres vistas | sí (medidas y curvas en `reference_measurements.json`) | Objetivos de silueta: hombros, bajo busto, cintura, cadera máxima, muslo, rodilla y pantorrilla; se usa para evaluar anchuras normalizadas |
| Azul vestida | sí (biblioteca y overlay) | Confirmación de busto grande con caída y cintura estrecha; referencia de forma, no se proyecta su ropa |
| Rosa de combate | sí (biblioteca y overlay) | Piernas y proporciones en pose; se usa como control cualitativo de que los cambios no rompan la figura |
| Video de giro | parcial: contacto denso 25 frames visto; **medidas temporales pendientes** | No se usa como objetivo numérico hasta producir `video_measurements.json`; se declara la carencia |
| Ocho poses sin ropa | sí (auto JSON y láminas; 04 como vista frontal) | Medianas multi-pose válidas: cadera/hombro 0,687; torso/hombro 1,644. La 04 sigue siendo maestra de pose/textura futura; las otras siete respaldan la forma |

## Estado de entrada

- `assets/blender/mpfb_base_curve10.blend` SHA-256
  `F916D19F5FECC3F88F972F5A60C520C1B9FB31503310B63834667A8A44E8BCBB`
  (escena MPFB 10x v4, sin textura nueva de referencia).
- `tools/blender_mpfb_base_body.py` SHA-256
  `DE196CB59BD49E59619ADDA39CCA0DA36748548F757208FCA00D1A7E4D4E90F3`.
- Estado en `docs/ESTADO_ACTUAL.md`: BLOQUEADO EN GEOMETRÍA. Escenas inválidas
  anteriores no se tocan.
- Bloqueo conocido: la malla posada 10x tiene hombros/cabeza más grandes, busto
  más pequeño y bajo, y el TPS de 5 anclas deformó el rostro. No se repetirá TPS.

## Geometría — hipótesis de esta pasada

Cambios acotados sobre una **copia candidata** del generador MPFB base10, antes
de rig/pose:

1. Reducir la escala de cabeza/rostro (los targets actuales `head-scale-*` la
   agrandan 0,22; se bajarán hacia 0 o negativo).
2. Aumentar volumen y altura del busto para acercarlo a las referencias sin ropa
   (más cupsize y peso de busto, menos caída negativa `breast-trans-down`).
3. Reducir hombros (más `measure-shoulder-dist-decr`) manteniendo cadera.
4. Revisar muslo/rodilla contra sobre-ancho medido previamente.
5. Mantener cintura independiente y sin nuevos atajos de textura.

Se medirá entrada y salida con la misma escala de estatura; no se declara
aceptación de textura hasta superar los umbrales del protocolo y posar contra la
04. Si el candidato no mejora mediblemente, se marca INVALIDO o se revierte.

## Criterio de rollback

Cualquier candidato se guarda con sufijo `_candidate_med20261221`; si empeora las
medidas o introduce artefactos, no se promueve y queda documentado. No se cambia
el generador original ni los cuatro `.blend` de trabajo.

## Resultados de la pasada (completado)
### Candidato geométrico v2 — 6x
Entrada base v4 vs candidato; anchuras en px normalizadas al alto de la imagen (1090 px), objetivos de tres vistas × escala.
| Fila | Objetivo px | Base actual px | Error base | Candidato v2 px | Error v2 |
|---|---:|---:|---:|---:|---:|
| shoulder | 216.9 | 226 | 4.2 % | 223 | 2.8 % |
| underbust | 159.8 | 215 | 34.6 % | 174 | 8.9 % |
| waist | 170.1 | 159 | -6.5 % | 161 | -5.3 % |
| hip460 | 200.9 | 229 | 14.0 % | 208 | 3.5 % |
| hip538 | 232.8 | 284 | 22.0 % | 238 | 2.2 % |
| thigh600 | 73.0 | 0 | None % | 89 | 21.8 % |
| thigh660 | 55.9 | 0 | None % | 62 | 10.9 % |
| knee728 | 45.7 | 0 | None % | 56 | 22.7 % |
| calf800 | 54.8 | 0 | None % | 58 | 5.9 % |

- Todos los errores de anchura bajaron o se mantuvieron: hombros +4,2→+2,8 %, bajo busto +10,1→+8,9 %, cintura −10,6→−5,3 %, cadera y460 +3,0→+3,5 %, cadera máxima +4,8→+2,2 %, muslo medio +30,5→+10,9 %, pantorrilla +15,0→+5,9 %. 
- Persisten **muslo superior +21,8 %**, **rodilla +22,7 %** y **bajo busto +8,9 %** por encima del objetivo. No se alcanzaron umbrales de aceptación geométrica del protocolo; **NO PASA** para textura.
- Archivos: `assets/blender/mpfb_base6_candidate_med20261221_v2.blend`, render comparativo `docs/media/3d/mpfb_candidate_med20261221_v2_compare.png`, métricas `docs/references/mpfb_candidate_med20261221_metrics.json`.
- Generador candidato: `tools/blender_mpfb_base_body_candidate_med20261221.py`; el generador original y los blends originales no se modificaron.
- No se horneó ni copió textura alguna. El video sigue con medidas temporales pendientes.
- **Estado final de la pasada: BLOQUEADO_GEOMETRIA** (candidato mejorado, no aprobado).


## Postmortem del rechazo del usuario

El usuario rechazó el candidato v2: «no tiene el tamaño de senos, piernas, o
gluteos que quedamos». La tabla de anchuras mejoró porque se redujeron el busto,
los glúteos y las piernas, que eran rasgos acordados de las referencias sin ropa.
Error: se optimizó un proxy (anchuras de la referencia de tres vistas con ropa)
en vez de las formas/volúmenes que el usuario pidió; no se incluyó la validación
de busto/caída/perfil, proyección glútea ni contorno de musculatura en la
aceptación. El candidato pasa a INVALIDO y no se promueve. Se añadió al protocolo
la jerarquía de rasgos duros (sección 10.b) y el requisito de medir volumen/perfil
y no solo anchura frontal.
