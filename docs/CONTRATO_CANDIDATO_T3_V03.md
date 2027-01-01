# Contrato CP0 v03 — candidato T3 con referencia07 y estándar proporcional para tobillo débil

**Fecha:** 2026-12-24. Nuevo contrato. No edita v01/v02. Objetivo del primer corte: **pantorrilla sola**,referencia primaria `07_arrodillada_lago.jpg`.

## 1. Referencia y motivo del cambio

La primaria01 quedó bloqueada (rodilla izquierda fuera de imagen). La auditoría RTMW de las ocho referencias dejó a07 como la más completa:

- 20/23 puntos con score≥0,50 y19/23 con score≥0,60;
- las seis articulaciones inferiores están **en imagen**;
- 11 caderas L/R:0,7322/0,6453;
- 13/14 rodillas L/R:0,8976/0,6138;
- 15 tobillo L:0,8283;
- **16 tobillo R:0,5799 → observación débil,no cumple el umbral heredado≥0,60**.

No se rebaja el umbral ni se relabela el tobillo como observación fuerte. Se aplica la regla nueva del usuario: la medida que no se puede capturar con la calidad requerida se estima con un **estándar proporcional anclado al mismo cuerpo** y se marca como inferida.

## 2. Estándar proporcional propuesto para el tobillo derecho16

La observación débil del tobillo16 se conserva separada (`observado_debil`,score0,5799) y se complementa con una estimación inferida:

```text
ancla_same_body = |knee14 − hip12|_2D  (longitud del muslo derecho visible,score14≥0,60)
r_shin_over_thigh = longitud tibia T3 / longitud muslo T3
                  = 0,4076031613 / 0,3944412361 = 1,033364… 
                  (RIG_JOINTS_MAP.json,rig real T3 en rest)
expected_shin_len = r_shin_over_thigh * ancla_same_body
```

Con la dirección observada débil `u = (ankle16_weak − knee14)/|…|`:

```text
ankle16_inferred = knee14 + u · expected_shin_len
```

Registro obligatorio:

- `estado = inferido_estandar_proporcional`;
- `ancla = longitud muslo derecho 12→14 observada`;
- `razón/estándar = 1,033364 de RIG_JOINTS_MAP T3 rest` (se conserva también la derivación tibia/muslo por lado);
- `fuente = rig T3 observado;no población` y `dirección = observación débil16`;
- `incertidumbre = |longitud_tibia_observada_debil − expected_shin_len|` y/o rango de razón izquierda/derecha T3. Se reporta el valor exacto en CP1;no se oculta que el estándar es un prior proporcional,no una medición directa.

El tobillo16_inferred se usa como **objetivo complementario/verificador** para el encaje,con peso menor que las articulaciones fuertes. El tobillo16 observado débil sigue reportado con su score0,5799;ninguno de los dos se presenta como observación fuerte ni como verdad anatómica.

## 3. Objetivo de forma del primer corte

Sigue siendo **pantorrilla sola**:

| Clave | Baseline T3 | Rango | Estado |
|---|---:|---:|---|
| `measure-calf-circ-incr` |0,143333 |[0,1] |parámetro objetivo |
| `measure-calf-circ-decr` |0,026667 |[0,1] |permitido para reducir |
| resto de claves,incluido muslo |— |— |**congeladas** en este corte |

No se estiman morphs en esta pasada CP1/CP2. La estimación CP4 será una pasada posterior y sólo si CP2 pasa.

## 4. Gates heredados de v02

### CP2 — pose/cámara de T3 sobre07

- articulaciones fuertes: las cinco inferiores con score≥0,60 y en imagen (caderaL/R,rodillaL/R,tobilloL) se tratan como observadas;
- tobilloR16: observación débil + estándar proporcional inferido descrito arriba;se reportan ambos y su diferencia;
- error medio de cadera,rodilla,tobillo **≤6 % de altura corporal** para el conjunto inferior;para el tobilloR débil se reporta error separado contra su observación y contra el punto inferido. La media usa la observación débil etiquetada,no el inferido como si fuera observado;
- resto de articulaciones válidas **≤8 % de altura**;
- **IoU de silueta T3 posada vs foreground Sapiens2 ≥0,80**;
- overlay revisado sin intercambio de extremidades.

Si no se cumple,no se pasa a CP3/CP4. La compensación por estándar es explícita;no se declara superada una puerta que dependa de un dato que siga fuera de tolerancia.

### CP3–CP7 (heredados,para después)

- CP3 sensibilidad forward de pantorrilla en pose alineada:Spearman≥0,90 y6/6 signos no nulos.
- CP4 inversión sintética retenida:MAE de dosis≤0,15,sin cambios de signo;abstención/incertidumbre.
- CP5 candidato:fuente T3 intacta;rig163/UV1/82 claves;sólo claves de pantorrilla[0,1].
- CP6 retención:mejora≥0,02 IoU o reducir≥15 % error de anchura objetivo;sin empeorar>5 % zonas no objetivo. Si no hay holdout real de identidad,declararlo.
- CP7 producto:cargar/ver/guardar/reabrir en app con clic real. Sin prueba nativa no se llama producto.

## 5. Límites

- El estándar proporcional no captura una medida nueva:es una inferencia anclada a un segmento visible del mismo cuerpo,con supuestos de proporción.
- La pose CP2 puede fallar;es el cuello de botella.
- No se aplican morphs ni se toca T3 fuente en esta pasada;T3 NO APROBADO;`measurement_fit=false`;R1–R6 no validados;R7 0/368233.
