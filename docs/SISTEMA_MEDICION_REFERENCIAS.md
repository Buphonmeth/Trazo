# Sistema de captura de medidas de referencias

## Qué es

Una biblioteca común (`docs/references/reference_library.json`) y un capturador
reproducible (`tools/measure_references.py`). Cada referencia es un registro con
imagen, encuadre, pose, landmarks, medidas y curvas. El sistema calcula las
distancias, normaliza por altura de cabeza, valida que los landmarks existan y
genera superposiciones para auditar cada punto.

No es segmentación automática: la captura de landmarks es manual/asistida sobre
rejilla. Eso permite auditar cada medida y marcar lo que el vestido o la pose
ocultan. La normalización por cabeza permite comparar proporciones entre
encuadres distintos; no convierte la ilustración en un escaneo.

## Uso

```powershell
$py = "C:\Users\Jesus\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe"
& $py tools\measure_references.py validate
& $py tools\measure_references.py overlay
& $py tools\measure_references.py report
& $py tools\measure_references.py list
```

Para añadir otra referencia:

1. Copiar la imagen a `docs/references/<id>.<ext>`.
2. `python tools/measure_references.py init <id> docs/references/<id>.<ext>`.
3. Rellenar en `reference_library.json`: `pose`, `framing`, `head_height_px`
   (corona→barbilla), landmarks `{id,name,x,y,conf}` y medidas
   `{id,name,type,p1,p2}`. Tipos: `distance`, `horizontal`, `vertical`, `ratio`
   (para ratio: `a` y `b` son medidas).
4. Opcional: añadir `curves` como filas `[y, borde1, borde2]` (sirven para
   interpolar splines y reconstruir el contorno; los bordes deben llevar su
   propia nota si son ropa).
5. Ejecutar `validate`, `overlay` y `report`. El overlay se escribe en
   `docs/media/3d/measure_<id>_overlay.png` y las medidas calculadas en
   `docs/references/reference_library_derived.json`.

Convenciones: píxeles de la imagen original; `x` local al panel si hay paneles;
`y` hacia abajo. Confianzas: `visible`, `visible_parcial`, `visible_vestido`,
`estimado`, `estimado_vestido`, `estimado_pose`, `oculto_vestido`, `oculto_pelo`,
`visible_zapato`.

## Referencias medidas en esta biblioteca

| id | imagen | medida | encuadre / pose |
|---|---|---|---|
| `azul_vestido` | 376×815 | **64 landmarks, 19 medidas, 1 curva** | plano medio 3/4, brazos levantados, pies fuera |
| `rosa_combate` | 612×1103 | **75 landmarks, 26 medidas, 1 curva** | cuerpo completo, contrapposto, botas de plataforma |

La referencia de tres vistas anterior sigue en
`docs/references/reference_measurements.json` como **nivel base casi más delgado
(6x mínimo)**. Esta biblioteca no asigna niveles a las nuevas referencias.

## Resultados de las dos nuevas referencias

Normalización por cabeza: ambos registros fijan la altura de cabeza a 238,5 mm
de la referencia base. Es una unidad relativa, no estatura ni escala física.

### azul_vestido — busto grande, vestido plateado

| Medida | px | cabezas | mm* |
|---|---:|---:|---:|
| Altura cabeza corona-barbilla | 141 | 1.000 | 238.5 |
| Ancho bideltoideo estimado | 178.2 | 1.264 | 301.4 |
| Distancia entre apices mamarios | 199.1 | 1.412 | 336.7 |
| Ancho visible de ambas mamas (bordes externos) | 282 | 2.000 | 477.0 |
| Altura de mama (inicio superior→polo inferior) | 153 | 1.085 | 258.8 |
| Caída apex derecho→polo inferior derecho | 76 | 0.539 | 128.6 |
| Fracción de caída inferior | 0.497 | — | — |
| Ancho de cintura visible | 83 | 0.589 | 140.4 |
| Ancho de cadera visible (pose girada) | 219 | 1.553 | 370.4 |
| Ratio cadera/cintura visible | 2.64 | — | — |

**Lectura:** volumen mamario muy grande, con el polo inferior ocupando ~50 % de
la altura visible de la mama; cintura muy estrecha y cadera ancha. La pose 3/4,
el vestido y el brazo levantado introducen error en cintura/cadera.

### rosa_combate — atlética, busto moderado

| Medida | px | cabezas | mm* |
|---|---:|---:|---:|
| Altura cabeza corona-barbilla | 145 | 1.000 | 238.5 |
| Ancho bideltoideo estimado | 154.1 | 1.062 | 253.4 |
| Distancia entre apices mamarios | 62.0 | 0.428 | 102.0 |
| Ancho de mamas (bordes externos) | 128 | 0.883 | 210.5 |
| Altura de mama (inicio→polo) | 75 | 0.517 | 123.4 |
| Caída apex derecho→polo inferior derecho | 33 | 0.228 | 54.3 |
| Fracción de caída inferior | 0.440 | — | — |
| Ancho de cintura | 118 | 0.814 | 194.1 |
| Ancho de cadera visible (contrapposto) | 266 | 1.834 | 437.5 |
| Ratio cadera/cintura de imagen | 2.25 | — | — |
| Largo cuello→ingle | 309 | 2.131 | 508.3 |
| Distancia entre centros de rodilla | 117.5 | 0.810 | 193.2 |

**Lectura:** busto y cintura mucho menores que la referencia azul; cadera ancha
y piernas atléticas con rodillas separadas. El contrapposto, las botas y las
prendas hacen que el ancho de cadera y el largo de pierna no sean medidas
antropométricas neutras.

(*) mm sólo bajo la normalización de cabeza=238,5 mm; no es estatura real.

## Archivos

- Biblioteca: `docs/references/reference_library.json`
- Derivados calculados: `docs/references/reference_library_derived.json`
- Overlays: `docs/media/3d/measure_azul_vestido_overlay.png`,
  `docs/media/3d/measure_rosa_combate_overlay.png`
- Herramienta: `tools/measure_references.py`
- Imágenes: `docs/references/referencia_azul_vestido.jpg` (376×815),
  `docs/references/referencia_rosa_combate.jpg` (612×1103)

## Limitaciones que el sistema deja registradas

- `azul_vestido`: sin pies; no se puede usar para estatura. Vestido drapeado
  oculta contornos de torso/caderas; cadera girada.
- `rosa_combate`: contrapposto y brazos en movimiento; mangas y botas tapan
  cintura, caderas, tobillos y pies; el escote está cubierto por ropa.
- Los overlays usan azul para puntos visibles y rojo para estimados/ocultos;
  cualquier número marcado como estimado debe tratarse como tolerancia de
  ±8–15 px (≈14–27 mm a escala base), no como milímetro exacto.


## ANEXO v2 — expansión y auditoría (2026-12-21)

Se añadieron **33 landmarks y 10 medidas a `azul_vestido`** y **38 landmarks y 15 medidas a `rosa_combate`** tras revisar abdomen, busto, cadera, glúteos, muslos, rodillas, pantorrillas y tobillos. La biblioteca queda en **64 + 75 = 139 landmarks y 45 medidas**. La validación pasa.

### Correcciones

- `azul_vestido`: A26/A27 estaban dispersos en y700/y710; se fijaron en **y710, x=90..307**, ancho **217 px** (antes 219). Ratio cadera/y710 ÷ cintura = **217/83 = 2.614** (antes 2.64). A-M06 (caída derecha 76 px) se complementa con caída izquierda 64 px: la pose 3/4 produce asimetría real de imagen.
- `rosa_combate`: R27/R28 se movieron de y470/458 a **y500**; ancho auditado **259 px** (antes 266). R-M08 usa ahora los puntos nuevos; ratio cadera y500/cintura = **259/118 = 2.195**.
- `rosa_combate`: R-M13 (abdomen y350) se había calculado por error con dos puntos centrales separados 1 px. Se corrigió usando bordes laterales R74/R75: **117 px**.
- No se corrigieron por intuición las zonas que el vestido tapa; se añadieron como `estimado_vestido`/`oculto_vestido` con su banda de error.

### Medidas nuevas de `azul_vestido` (px)

| Medida | px |
|---|---:|
| ancho tórax bajo busto visible | 148 |
| ancho abdomen y560 | 109 |
| ancho cadera y590 | 150 |
| ancho cadera y630 | 187 |
| ancho cadera y670 | 210 |
| ancho cadera y710 | 217 |
| ancho muslo y750 | 206 |
| ancho muslo y790 | 194 |
| caída ápice izquierdo→polo izquierdo | 64 |
| fracción caída inferior derecha | 0.497 (ratio) |

Añadidos: xifoides, epigastrio, ombligo, hipogastrio, crestas ilíacas, mons, 10 puntos adicionales de contorno mamario (bordes superior/inferior interno/externo y surcos inframamarios), abdomen a y560, cadera a y590/630/670/710, muslos a y750/790.

### Medidas nuevas de `rosa_combate` (px)

| Medida | px |
|---|---:|
| ancho tórax bajo busto | 97 |
| ancho abdomen y350 (corregido) | 117 |
| ancho cadera y440 | 248 |
| ancho cadera y500 | 259 |
| ancho cadera y540 | 255 |
| ancho muslo superior derecho y560 | 78 |
| ancho rodilla izquierda / derecha | 42 / 47 |
| ancho pantorrilla izquierda / derecha | 47 / 48 |
| altura underbust→ombligo | 81 |
| altura ombligo→ingle | 121 |
| ratio cadera y500/cintura | 2.195 |
| ratio hombros/cadera | 0.595 |
| ratio busto/cintura | 1.085 |

Añadidos: xifoides, epigastrio, línea alba, hipogastrio, crestas ilíacas, 10 puntos de bordes y pliegues mamarios, bordes del abdomen a y350, cadera a y440/500/540, muslos a y560/620, rodillas y pantorrillas en cuatro puntos, tobillos y botas marcados como ocultos si aplica.

### Cómo se calcula ahora un ratio

`measure_references.py` acepta `type: "ratio"` con `p1`/`p2` iguales a IDs de otras medidas. El informe imprime `ratio=...` y no lo presenta como píxeles. Los reportes y overlays se regeneraron; `reference_library_derived.json` contiene los valores actualizados.
