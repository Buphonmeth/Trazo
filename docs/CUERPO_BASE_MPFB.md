# Cuerpo base adulto MPFB: primera construcción medida

## Decisión

Se siguió la opción recomendada A: **cuerpo base adulto de MPFB/MakeHuman con
topología anatómica real y morphs MPFB**. El VRM anterior no se modificó en este
paso. La base nueva es otra línea de trabajo, independiente del VRM de anime.

Script: `tools/blender_mpfb_base_body.py`.

## Cómo se genera

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background `
  --python tools\blender_mpfb_base_body.py -- `
  --curve 0 --waist 0 --view front --out build\mpfb_base_curve6.png `
  --blend assets\blender\mpfb_base_curve6.blend --no-hair --no-panty --samples 16
```

`--curve` 0..3 = 6x, 8x, 10x, 12x. `--waist` 0..3 es independiente de las
curvas. `--view` front/side/back/threequarter. `--blend` guarda el .blend con
los shape keys MPFB cargados.

## Base mínima 6x (referencia de tres vistas = casi la más delgada)

Macro inicial: mujer adulta (gender 0.0, age 0.43), muscle 0.31, weight 0.29,
proportions 0.72, height 0.52, cupsize 0.78, firmness 0.30.
Después se cargan targets MPFB: cintura (`measure-waist-circ-decr` 0.40),
busto (volumen/caída/punta), cadera/glúteos, muslos, pantorrillas y tono suave.
Para alcanzar las proporciones medidas, los targets se usan con factor 2.0
sobre el peso nominal (shape key values hasta ~1.5; MPFB permite valores >1).

## Curvas

La cintura NO depende de `--curve`; solo de `--waist` (+0, 0.10, 0.18, 0.28).
Las curvas hacen crecer busto, cadera, glúteos, muslos y pantorrillas:
- 6x: base mínima;
- 8x, 10x, 12x: `t=(mult-6)/6`, interpolación lineal de los pesos de targets.
El busto incluye `breast-trans-down`, `breast-point-decr` y
`breast-volume-vert-down` para caída real de MPFB; no hay bolsas ni óvalos
agregados.

## Resultados visuales

- `docs/media/3d/mpfb_base_curves.png`: 6x, 8x, 10x, 12x.
- `docs/media/3d/mpfb_base_waists.png`: misma curva 6x con Normal/Fina/Muy fina/Extrema.
- `docs/media/3d/mpfb_base_min_side.png` y `mpfb_base_max_side.png`: perfil.
- `docs/media/3d/mpfb_base_min_back.png`: espalda.

La malla base, pecho, cintura, caderas, glúteos y piernas quedan continuos y
sin picos en las vistas revisadas. Los muslos y pantorrillas son parte de la
misma malla MPFB con sus morphology targets.

## Archivos editables

`assets/blender/mpfb_base_curve6.blend`, `...8.blend`, `...10.blend`, `...12.blend`.
Cada uno conserva malla, shape keys y cámara; se generaron sin pelo/ropa.

## Estado y pendiente

- [x] Base adulta MPFB y cuatro niveles de curva.
- [x] Cintura independiente comprobada visualmente en 6x.
- [x] Vistas frontal/perfil/espalda revisadas.
- [ ] Ajuste numérico fino contra landmarks (medir errores por vista; la base
  actual es primera aproximación y no cumple aún tolerancias de ±2–8 px).
- [ ] Integrar en la app/Realista 3D y en el pipeline de assets.
- [ ] Generar las 16 combinaciones (4 curvas × 4 cinturas) para la app.
- [ ] Ropa/peinado y empaquetado final.


## Segunda pasada de ajuste numérico (v2)

Después de ampliar las medidas se midió el render MPFB 6x por filas y se corrigieron
los morphs de forma iterativa (4 pruebas: fit4–fit7). Se bajó peso macro de
0,27→0,20, proporciones 0,72→0,62, cupsize 0,68→0,42, se redujo el estrechamiento
de cintura (medida `measure-waist-circ-decr` 0,20→0,02 + incr 0,08), y se añadieron
targets negativos de muslo/rodilla/pantorrilla en la base para acercar el grosor a
las anchuras auditadas. Las curvas y la cintura siguen siendo independientes.

Resultado de la última medición (objetivo escalado al alto del render):

| Fila | Objetivo px | Medido px | Error |
|---|---:|---:|---:|
| Hombros | 216,9 | 228 | +5,1 % |
| Busto y300 | 173,5 | 188 | +8,4 % |
| Bajo busto y360 | 159,8 | 168 | +5,1 % |
| Cintura y412 | 170,1 | 156 | −8,3 % |
| Cadera y460 | 200,9 | 204 | +1,5 % |
| Cadera máxima y538 | 232,8 | 232 | −0,3 % |
| Muslo y600 | 73,0 | 85 | +16,4 % |
| Muslo y660 | 55,9 | 61 | +9,1 % |
| Rodilla y728 | 45,7 | 58 | +26,9 % |
| Pantorrilla y800 | 54,8 | 57 | +4,0 % |

La cadera máxima y la pantorrilla quedaron dentro de ~4 %. Persisten errores en
rodilla/muslo y cintura; **no se puede declarar aún que la base cumpla la tolerancia
de ±2–3 px**. Además, comparar por altura absoluta mezcla diferencias de proporciones
entre la ilustración con tacones y MPFB. La siguiente pasada debe alinear los
landmarks por clavícula, cintura y rodilla y volver a medir.

Los archivos de esta pasada son los `mpfb_base_curve*.blend` y las imágenes
`docs/media/3d/mpfb_base_curves_v2.png`, `mpfb_base_min_front/side/back.png`.
Datos de la medición: `docs/references/mpfb_base_fit_metrics_v2.json`.


## Ajuste multi-pose con referencias sin ropa (v3)

Se usaron las ocho referencias sin ropa del personaje elfa en diferentes poses. Se
calcularon ratios independientes de escala con los keypoints RTMW: la mediana de
las poses frontales válidas (excluida 07 por cadera imposible) es
**cadera/hombro = 0,687** y **torso/hombro = 1,644**.

La base 6x previa daba cadera/hombro 0,656 y torso/hombro 1,525, demasiado
estrecha de cadera y con torso corto respecto a hombros. Aplicados estos targets
en `blender_mpfb_base_body.py`:
- `measure-shoulder-dist-decr` 0.20;
- `measure-hips-circ-incr` 0.20;
- `hip-scale-horiz-incr` 0.032;
- `torso-scale-vert-incr` 0.10;
(con el factor 2.0 ya usado para targets MPFB).

Resultado medido con RTMW sobre el render 6x:
- hombros de articulación: 187,1 → **178,2 px**;
- cadera: 122,8 → **122,7 px**;
- cadera/hombro: 0,656 → **0,689** (objetivo 0,687);
- torso/hombro: 1,525 → **1,639** (objetivo 1,644).

Los ratios de forma de torso ya coinciden con las referencias sin ropa dentro de
~0,5 %. La forma del busto, cintura, caderas y piernas en las nuevas curvas sigue
requiriendo validación visual multi-pose; esta pasada corrigió las proporciones
de hombros/torso/cadera. Los .blend y renders de 6x,8x,10x,12x se regeneraron.
Datos: `docs/references/mpfb_base_fit_metrics_v3.json`.


## Pasada de volumen desde referencias sin ropa (v4)

La v3 solo cambió proporciones de hombros/torso/cadera; no aplicó la forma de las
zonas del cuerpo. En v4 se modificaron los morphs de volumen:

- **Busto:** cupsize 0,42→0,68 (base), bajando firmeza 0,30→0,28;
  `measure-bust-circ-incr` 0,05→0,26; caída `breast-trans-down` 0,19→0,32;
  `breast-point-decr` 0,08→0,12; `breast-volume-vert-down` 0,08→0,15.
- **Abdomen:** `stomach-tone-incr` 0,16→0,28; peso macro 0,20→0,22 y músculo
  0,22→0,25; la cintura sigue independiente (target 0,08 + extras por nivel).
- **Caderas/glúteos:** `buttocks-volume-incr` 0,035→0,15;
  `hip-scale-depth-incr` 0,01→0,025; `hip-scale-horiz-incr` 0,032→0,030 y
  `measure-hips-circ-incr` 0,20→0,17 para no romper el ratio de articulación.
- **Piernas:** `measure-thigh-circ-incr` 0,005→0,055 y reductores de muslo/rodilla
  bajados; `measure-calf-circ-incr` 0,004→0,025; mayor escala horizontal/profundidad
  de muslo y pantorrilla. El exceso de rodilla de la v2 queda reducido por el
  menor target reductor.

Los cuatro niveles 6x,8x,10x,12x y los .blend se regeneraron. El busto y los
glúteos crecen con la curva: 6x conserva la referencia mínima escogida antes;
8–12x muestran el volumen que aparece en las referencias sin ropa.

Medición RTMW del render final:

| Curva | Hombros | Cadera | Cadera/hombro | Torso/hombro |
|---|---:|---:|---:|---:|
| 6x | 180,9 | 122,5 | 0,677 | 1,613 |
| 8x | 178,0 | 131,3 | 0,738 | 1,628 |
| 10x | 177,9 | 131,2 | 0,738 | 1,636 |
| 12x | 177,8 | 139,9 | 0,787 | 1,643 |

La mediana sin ropa era 0,687 de cadera/hombro y 1,644 de torso/hombro. La v4
acerca el 6x a esos valores (0,677 y 1,613) y deja que las curvas altas ganen
cadera. Todavía no se ha validado el parecido de busto, cintura, glúteos y piernas
por superposición visual con cada pose; esta pasada es una aplicación de forma,
no una prueba de que el modelo sea idéntico. Tampoco se han aplicado rasgos de
personaje como orejas élficas, pelo, peinado, rostro o accesorios.

Datos: `docs/references/mpfb_base_fit_metrics_v4.json`.
