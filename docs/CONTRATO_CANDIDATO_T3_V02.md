# Contrato CP0 v02 — primer candidato T3: pantorrilla

**Fecha:** 2026-12-23. Sustituye al objetivo doble muslo+pantorrilla del [contrato v01](CONTRATO_CANDIDATO_T3_V01.md) **sólo como primer corte**. El v01 y el intento S0a se conservan como evidencia;no se reescriben.

## Motivo del cambio, antes de CP2/CP3

El S0a aplicó muslo y pantorrilla conocidos sobre el T3 rigado y fue rechazado porque `measure-thigh-circ-incr` movió la anchura de cadera +13,52 mm. El sondeo de acoplamiento mostró:

- muslo incr0,5→muslo+4,20 mm,cadera+3,12 mm;
- muslo incr1,0→muslo+18,20 mm,cadera+13,52 mm;
- pantorrilla incr1,0→sólo pantorrilla +15,16 mm;resto0;
- pantorrilla decr1,0→sólo pantorrilla −17,23 mm;resto0.

Por tanto el primer parámetro limpio será **pantorrilla**. El muslo se pospone a CP8 o requiere modelar explícitamente la cadera como parámetro acoplado.

## Objetivo del primer corte

Un candidato T3 de **pantorrilla** estimado desde una referencia real sin ropa,conservando rig/UV/morphs,y validado en una observación retenida.

## Referencia primaria

`docs/references/elfa_poses/01_sentada_pierna_arriba.jpg`.

Razón: sin ropa;Sapiens2 con las4 clases de pierna;RTMW23 **21/23 válidos≥0,50**,con las6 articulaciones de cadera/rodilla/tobillo en imagen y scores0,60–0,88. La antigua propuesta05 se descartó como primaria por tobillos débiles. `07_arrodillada_lago` es alternativa;no asumir que sea el mismo cuerpo.

## Parámetros del primer corte

| Clave | Baseline T3 | Rango | Estado |
|---|---:|---:|---|
| `measure-calf-circ-incr` |0,143333 |[0,1] |**parámetro único objetivo** |
| `measure-calf-circ-decr` |0,026667 |[0,1] |permitido para reducir;la dosis neta es `incr−decr` |
| `measure-thigh-circ-incr/decr` |0,35/0,133333 |— |**congelados** en el primer corte;no se tocan |

Cambio objetivo: Δdosis neta de pantorrilla respecto al baseline. Si el óptimo sale de rango o su incertidumbre es alta,abstenerse.

## Gates del primer corte

### CP2 — pose/cámara de T3 sobre la referencia

- las6 articulaciones de cadera,rodilla y tobillo están observables (scores RTMW base≥0,60 y en imagen);
- error medio de cadera,rodilla y tobillo **≤6 % de altura corporal**;resto de articulaciones válidas **≤8 %**;
- **IoU de silueta T3 posada vs foreground Sapiens2 ≥0,80**;
- overlay revisado sin intercambio de extremidades.

No se estima si no se cumple. Una alternativa de inicialización de pose como máximo; luego bloquear y declarar.

### CP3 — sensibilidad forward en pose alineada

- Spearman señal↔dosis de pantorrilla **≥0,90**;
- signo correcto en **6/6 comparaciones no nulas**;
- comprobar que la señal de pantorrilla no se explica igual por muslo/cualquier otro cambio no objetivo.

### CP4 — inversión sintética retenida

- MAE de dosis **≤0,15** en escala0–1;
- ningún cambio de signo en estados retenidos no nulos;
- incertidumbre/abstención;si no cumple,no es solver.

### CP5 — candidato

- T3 fuente SHA intacto;
- `.blend`/`.glb` candidata con rig163,UV1,82 claves;
- sólo cambian las dos claves de pantorrilla dentro de[0,1];
- si se amplía al muslo,se exige modelar/no empeorar cadera por separado.

### CP6 — retención

- mismos pesos en pose/vista retenida del mismo cuerpo y/o sintética;
- mejora de silueta ≥0,02 IoU **o** reducción≥15 % del error de anchura objetivo;
- sin empeorar más de5 % medidas visibles no objetivo;
- si no hay retenido real de identidad,se declara `SIN_HOLDOUT_REAL_DE_IDENTIDAD`.

### CP7 — producto

- cargar,mostrar,comparar y guardar/reabrir en `AvatarTrainingSuite.exe` con clic real;sin esto no se llama producto.

## S0b — bucle sintético con pantorrilla

Aplicar a una copia de T3 rigado **sólo** `measure-calf-circ-incr=.7` (baseline.143333),renderizar antes/después,guardar `.blend`/`.glb` y comprobar:

1. cambia exactamente esa clave;
2. pantorrilla crece;
3. cadera,muslo,cintura y busto Δ≤0,1 mm;
4. al reabrir conserva19158v/82 keys/163 huesos/1 UV;
5. GLB importable.

S0b demuestra el bucle de aplicación/exportación con un morph conocido. **No es T3 real ni estima desde imagen.**

## Qué falta y orden

```text
CP0 v02 (este documento) → CP1 observación01 → CP2 pose/cámara (cuello)
→ CP3 forward pantorrilla → CP4 inversión sintética → CP5 candidato
→ CP6 retención → CP7 app → CP8 muslo/cadera/más parámetros → CP9 detalles/ropa/recetas
```

**Guardas:** T3 NO APROBADO;`measurement_fit=false`;R1–R6 no validados;R7 0/368233. No se cambian umbrales después de ver el resultado.
