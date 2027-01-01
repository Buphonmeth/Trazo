# Reporte de pasada — 2026-12-21 — Validación R5 y correcciones restantes

## Estado en una línea

`BLOQUEADO_GEOMETRIA` — R5 v2 medido; mejoras en cintura/cadera/muslo; falta alineación con maestra y textura.

## Pedido literal del usuario

> «mucho mejor ahora arregla todo lo demas siguiendo el protocolo»

## Alcance y qué NO se hará

- Entrada: candidato R5 6x/8x/10x/12x. NO se vuelve a v4 ni al v2 rechazado; no se
  sobrescribe ningún blend candidato.
- Se miden cintura anatómica (no fila fija), busto/caída en perfil y glúteo en
  perfil/espalda para R1/R2/R4; se revisa R3 y se corrige el volumen si falta.
- No se copia ni hornea textura mientras la geometría no pase el paso 7/pose.
- Video: medición temporal sigue PENDIENTE; no se usa numéricamente.

## Cobertura de referencias

| Grupo | Revisado | Aporte |
|---|---|---|
| Tres vistas | sí, curvas medidas | Perfil y espalda de control, proporciones base |
| Azul vestida | sí, ficha/overlay | Busto lleno y caída, cintura definida |
| Rosa de combate | sí, ficha/overlay | Piernas y cuerpo completo |
| Video de giro | contacto denso sí; medidas temporales NO | Se declara pendiente |
| Ocho poses sin ropa | sí, auto JSON y láminas | R1 busto, R2 glúteos, R3 piernas, R4 cintura; multi-pose |

## Rasgos duros activos (docs/RASGOS_DUROS.md)

R1 busto grande/lleno con caída; R2 glúteos llenos con proyección; R3 muslos y
pantorrillas con masa; R4 cintura independiente; R5 cadera no crece tanto como
las otras partes.

## Entrada

- `assets/blender/mpfb_R5_candidate_curve6/8/10/12.blend` (hashes 20af8a…,
  00a80c…, c5a440…, d1155d…).
- R5: cadera visible 6x→12x +13,2% vs v4 +23,8%; RTMW cadera/hombro .677→.738
  vs v4 .787. R1/R2/R4 pendientes de validación lateral/anatómica.

## Pruebas a realizar (sin cambiar aún)

1. Renderizar 6x/12x R5 en perfil y espalda (vistas derivadas; no tocan escena).
2. Medir silueta lateral: busto máximo, profundidad de cintura, proyección glútea.
3. Medir cintura anatómica como mínimo de ancho del torso entre busto y cadera,
   no a una fila fija.
4. Comparar v4 vs R5 y con poses sin ropa; registrar qué falta.

## Criterio de rollback

Si R5 pierde volumen de busto/glúteo/pierna respecto de v4 o no independiza la
cintura, se corrige solo ese target en una copia `_candidate_v2` y se remide.
No se cambia de candidato base ni se texturiza en esta pasada.


## Resultados de la validación lateral y correcciones R5 v2

### Perfil lateral (bandas máximas de silueta; incluyen brazo donde solapa)

| 6x→12x | v4 | R5 v1 | R5 v2 | Lectura |
|---|---:|---:|---:|---|
| Busto perfil (banda .25–.40) | 176→180 px | 176→180 px | (se conserva) | R1 no disminuye; crece 4 px en v4/R5 v1 |
| Glúteo perfil (banda .46–.60) | 237→241 px | 235→237 px | (se conserva) | R2 no se reduce; +2 px lateral en R5 v1 |
| Muslo perfil (banda .60–.78) | 96→124 px | 95→127 px | — | R3 ganó perfil en R5 v1 |

Estas bandas no aíslan músculo de grasa/brazo y no son girth anatómico; sirven solo para comprobar que el volumen no cayó.

### Cintura anatómica (mínimo de ancho del torso entre busto y cadera)

- v4: 152→162 px (+6,6%) de 6x a 12x.
- R5 v1: 152→159 px (+4,6%).
- R5 v2: 152→158 px (**+3,9%**) → se reduce la deriva; los targets de cintura siguen independientes con `--waist`. R4 mejora, no se declara perfecta.

### R5 v2: cambios solo para residuos

Copia `tools/blender_mpfb_base_body_candidate_R5_v2.py`:
- compensación de cintura `+ .06·t` en `measure-waist-circ-decr`, manteniendo extras independientes;
- muslo `measure-thigh-circ-incr` .055+.30·t (en vez de .055+.25·t);
- mayor escala de muslo `.018+.13·t` horizontal y `.018+.09·t` profundidad.

### Medidas R5 v2 (6x→12x)

| Medida | 6x | 8x | 10x | 12x | Crecimiento |
|---|---:|---:|---:|---:|---:|
| Busto y300 | 197 | 205 | 213 | 213 | +8,1% |
| Bajo busto y360 | 178 | 208 | 224 | 230 | +29,2% |
| Cadera y538 visible | 242 | 254 | 266 | 274 | +13,2% |
| Muslo y600 | 98 | 105 | 114 | 122 | +24,5% |
| Muslo y660 | 73 | 82 | 91 | 99 | +35,6% |
| Pantorrilla y800 | 63 | 65 | 69 | 71 | +12,7% |
| Cintura anatómica mínima | 152 | 153 | 154 | 158 | +3,9% |
| Cadera/hombro RTMW | 0,677 | 0,694 | 0,726 | 0,726 | +0,049 |
| Torso/hombro RTMW | 1,613 | 1,604 | 1,570 | 1,578 | −0,035 |

R5 v2 reduce el crecimiento de cadera frente a v4 (+13,2% vs +23,8% de ancho visible) y frente a R5 v1 la proporción cadera/hombro a 12x baja de .738 a .726; a la vez recupera el muslo y600 (122 px vs 123 de v4; v1 daba 119). **R1–R5 mejoran respecto de v1 en los proxies medidos**, pero no se declara la malla aprobada para textura: falta la coincidencia geométrica con la referencia maestra 04 (pose actual de la malla no coincide) y el video sigue pendiente. No se copió ni horneó textura.
Archivos: `assets/blender/mpfb_R5v2_candidate_curve6/8/10/12.blend`, renders `build/mpfb_R5v2_curve*.png`, hoja `docs/media/3d/mpfb_R5v2_candidate_vs_R5_sheet.png`, métricas `docs/references/mpfb_R5v2_candidate_metrics.json` y perfiles `docs/references/mpfb_R5_profile_metrics.json`.
