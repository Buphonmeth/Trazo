# Reporte de pasada — 2026-12-21 — R6: senos juntos, no separados

## Estado

`BLOQUEADO_GEOMETRIA` — R5 v4 con R6 medido: senos más juntos y centrados; candidato no aprobado; sin textura.

## Pedido literal

> «en las referencas que te he dado los senos nunca estan tan separados. agrega lo que necesites al protocolo para que dejes de hacer los senos como sea y despues genera otra muestra con el protocolo nuevo»

## Error identificado

El generador usaba `add("breast-dist-incr", .08 + .10 * t)` en todas las curvas,
un target que **aumenta la distancia entre los senos**. Nunca se comprobó la línea
de escote ni la plenitud interna contra las referencias. Eso explica el espacio
central amplio que el usuario rechaza.

## Regla nueva añadida al protocolo y a rasgos duros

R6 en `docs/RASGOS_DUROS.md` y sección 10.b del protocolo: los senos nunca tan
separados; nunca `breast-dist-incr` positivo; medir separación de centros de
areola/pezón respecto del ancho de tórax, hueco interno entre pechos y continuidad
de la línea central en 6x/8x/10x/12x y en frontal/3/4. Si el aumento de copa
separa los centros, compensar con `breast-dist-decr`.

## Cobertura de referencias

| Grupo | Revisado | Aporte |
|---|---|---|
| Tres vistas | sí | Control de silueta general |
| Azul vestida | sí | Escote y plenitud interna: los senos se tocan en la línea central |
| Rosa de combate | sí | Busto centrado y unido en pose dinámica |
| Video | sí, contacto denso + `video_measurements.json` | Perfil de busto redondeado/firme; no hay vista de senos abiertos separados |
| Ocho poses sin ropa | sí | En todas las poses los pechos se tocan o quedan mínimamente separados; nunca hueco amplio |

## Entrada y cambio único

- Entrada: `assets/blender/mpfb_R5v3_candidate_curve6/8/10/12.blend`.
- Candidato: copia `tools/blender_mpfb_base_body_candidate_R5_v4.py` (= v3).
- Cambio: eliminar `breast-dist-incr` en todas las curvas y aplicar
  `breast-dist-decr` con magnitud creciente moderada `.06 + .08*t` (se evaluará
  la separación real; no se toca el tamaño de copa, firmeza, caída, cadera,
  cintura ni piernas en esta pasada).
- No se usan transformaciones «a ojo» ni retoques asimétricos.

## Evaluación y rollback

Se renderizarán las cuatro curvas; se medirá separación de centros de areola/pezón
(color rosado) y ancho de tórax, al menos en 6x y 12x, además del ancho bajo busto
y de cadera para comprobar que no se rompen R1/R5. Candidato en
`build/mpfb_R5v4_curve*.png` / `assets/blender/mpfb_R5v4_candidate_curve*.blend`.
Si no reduce la separación o reduce volumen de busto, se corrige y si no se
promueve. Sin textura.


## Resultado de R5 v4 (R6) — medido

Se generó `tools/blender_mpfb_base_body_candidate_R5_v4.py` = v3 pero cambiando
`breast-dist-incr .08+.10t` por `breast-dist-decr .06+.08t`; no se tocó copa,
firmeza, caída, cadera, cintura ni piernas. Render/escenas:
`build/mpfb_R5v4_curve6/8/10/12.png` y
`assets/blender/mpfb_R5v4_R6_candidate_curve6/8/10/12.blend`.

Medición de centros de areola/pezón por color rosado en ventanas separadas
izquierda/derecha (para no confundir la línea de escote) y ancho del torso a la
altura del pecho:

| Curva | v3 separación centros | v4 separación centros | v3 sep/tórax | v4 sep/tórax |
|---|---:|---:|---:|---:|
| 6x | 149 px | **140 px** | 0,745 | **0,729** |
| 8x | 153 px | **139 px** | 0,715 | **0,688** |
| 10x | 157 px | **139 px** | 0,695 | **0,656** |
| 12x | 159 px | **137 px** | 0,691 | **0,649** |

- En v3 la separación **crecía con la curva** (149→159 px); en v4 queda estable
  y baja (140→137 px); la ratio baja hasta 0,649 a 12x.
- El ancho bajo busto de v4 no se reduce: 176 (6x)→230 px (12x), igual que v3; R1
  se mantiene. La cadera y la cintura no se tocan.
- La hoja comparativa es `docs/media/3d/mpfb_R5v4_R6_vs_R5v3_sheet.png`.
  Métricas en `docs/references/mpfb_R5v4_R6_breast_separation_metrics.json`.
- Los pechos v4 se ven más centrados y con mayor unión en la línea central; no
  se declara aprobado porque falta la alineación geométrica con la maestra 04 y
  la textura. No se horneó textura. Candidato v4 NO aprobado.
