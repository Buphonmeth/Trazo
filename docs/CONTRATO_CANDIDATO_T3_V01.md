# Contrato CP0 — primer candidato T3 de muslo y pantorrilla

**Fecha:** 2026-12-23. **Estado:** congelado antes de ejecutar CP2/CP3/CP4. No es aprobación de base,no abre R3 y no convierte un resultado sintético en T3 real.

## 1. Objetivo del primer corte

Producir un candidato editable de T3 con cambios aproximados de **muslo y pantorrilla** inducidos por una referencia adulta sin ropa,conservando rig/UV/morphs,y comprobar en una observación retenida que mejora la forma frente a la base.

No se buscarán los82 morphs,la cara,la ropa ni la apariencia en este corte.

## 2. Referencia primaria

**Primaria:** `docs/references/elfa_poses/01_sentada_pierna_arriba.jpg`.

Motivo: es una referencia sin ropa;Sapiens2 SNU tiene las4 clases de brazo y las4 de pierna;RTMW23 tenga **21/23 puntos válidos≥0,50**,con cadera/rodilla/tobillo L/R en imagen y scores:

```text
11=0.660  12=0.660  13=0.810  14=0.600  15=0.880  16=0.680
```

La propuesta inicial `05_sentada_noche` queda retirada como primaria: sus tobillos tenían scores0,234/0,474 y el derecho salía fuera de cuadro. Se conserva como dato pero no se usa para este corte.

**Alternativa/posible holdout:** `07_arrodillada_lago` (piernas4/4 y tobillos0,51/0,86). No asumir que es el mismo cuerpo que01. Si no se puede verificar la correspondencia de identidad,CP6 se hará sólo con estados/vistas sintéticas y se declarará falta de holdout real entre vistas.

## 3. Parámetros objetivo

Claves T3:

| Clave | Baseline T3 | Rango permitido | Dirección |
|---|---:|---:|---|
| `measure-thigh-circ-incr` |0,3500 |[0,1] |más muslo hacia1 |
| `measure-thigh-circ-decr` |0,1333 |[0,1] |menos muslo hacia1 |
| `measure-calf-circ-incr` |0,1433 |[0,1] |más pantorrilla hacia1 |
| `measure-calf-circ-decr` |0,0267 |[0,1] |menos pantorrilla hacia1 |

**Dosis neta objetivo por parte:** `d = incr − decr`. El cambio a estimar es `Δd = d − d_base`.

Sólo se permiten estas cuatro claves;cualquier otro cambio de morph invalida el candidato. Los valores estimados se limitan al rango[0,1];si el óptimo cae fuera o la incertidumbre es demasiado alta,se **abstiene** en vez de saturar.

## 4. Gates congelados

### CP2 — pose y cámara de T3 sobre la referencia

Debe existir una pose/cámara de T3 que produzca un overlay utilizable:

- las6 articulaciones de cadera,rodilla y tobillo (11–16) de la referencia están observables;no se admiten tobillos fuera de cuadro como en05;
- error de reproyección de la media de las articulaciones visibles del tren inferior (cadera,rodilla,tobillo) **≤6 % de la altura corporal observada**;
- error medio del resto de articulaciones válidas **≤8 % de la altura**;
- **IoU de silueta T3 posada vs Sapiens2/foreground ≥0,80** sobre la imagen completa;
- revisión visual del overlay: sin brazos/piernas intercambiados ni segmentos clave fuera del cuerpo.

Si no se cumple, **no se estima ningún morph**. Se permite una estrategia alternativa de inicialización de pose;si sigue fallando,se declara bloqueo de pose. No se cambian umbrales después de probar.

### CP3 — sensibilidad forward en la pose alineada

Sobre T3 ya alineado a la referencia01,medir dosis conocidas de muslo y pantorrilla con la señal silueta+RTMW/SILLEG o una señal local equivalente declarada antes:

- Spearman señal↔dosis estimada **≥0,90** para muslo y para pantorrilla;
- signo correcto en **≥6/6 comparaciones no nulas**;
- la señal de muslo no debe explicarse igual de bien por pantorrilla ni viceversa (comprobar cruce de respuestas;si están acopladas,se reduce a un parámetro o se para).

### CP4 — inversión y abstención

Antes de usar la inversión en la foto real,se valida con dosis conocidas retenidas:

- MAE de dosis estimada **≤0,15** en escala0–1 para muslo y pantorrilla;
- sin cambios de signo en los estados no nulos retenidos;
- salida con intervalo/indicador de confianza;si el residuo o la incertidumbre son altos,abstenerse.

Si no se cumple en sintético retenido,el estimador no se presenta como solver;se maximiza el conjunto de calibración o se reduce a un solo parámetro.

### CP5 — candidato aplicado

- T3 fuente SHA `d2d1d05d…` intacto;
- copia `.blend` y `.glb` nuevas;
- conserva rig de163 huesos,82 shape keys y1 UV;
- sólo cambian las cuatro claves de pierna dentro de[0,1];
- render en la pose alineada y comparación antes/después.

### CP6 — retención

Con los mismos pesos,sin reajustar:

- referencia/pose retenida del mismo cuerpo si existe,y/o vista sintética retenida;
- el candidato debe mejorar la silueta respecto a T3 base en **≥0,02 IoU** o reducir el error de la anchura objetivo en **≥15 %**;
- ninguna medida de zona no objetivo (cintura/cadera/busto) debe empeorar más de5 % en anchura visible;
- si no hay retención real disponible,se etiqueta `SIN_HOLDOUT_REAL_DE_IDENTIDAD` y no se declara T3 real completo.

### CP7 — producto

Cargar el candidato en `AvatarTrainingSuite`,verlo,compararlo y guardar/reabrir con clic real. Sin prueba nativa no se declara capacidad de producto.

## 5. Qué es S0 y qué no es

S0 aplica dosis conocidas a una **copia de T3 rigada**,guarda `.blend/.glb` y renderiza antes/después. Demuestra que el bucle de aplicación/exportación funciona.

S0 **no** es una estimación desde imagen real,no usa CP2/CP3/CP4,no abre R3 y no se presenta como candidato T3. Etiqueta obligatoria: `SINTETICO_NO_APROBADO_NO_T3_REAL`.

## 6. Evidencia mínima de salida

- contrato CP0 (este documento);
- S0 con SHA de fuente antes/después y candidato verificado;
- CP2 overlay/pose/cámara;
- CP3 tabla de dosis y curvas;
- CP4 pesos,error,confianza;
- CP5 `.blend/.glb` y render;
- CP6 retención y comparación;
- CP7 prueba nativa;
- todo reporte pasa `check_scope.py`;ningún `PASA` de ejecución se presenta como capacidad aprobada.

**Guardas:** T3 NO APROBADO;`measurement_fit=false`;R1–R6 no validados;R7 0/368233. Este contrato no modifica los gates.
