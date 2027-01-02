# Contrato de targets anatómicos R1–R6

- **Fecha:** 2027-01-02
- **Versión:** 1.1 (enmienda R5 sobre la 1.0)
- **Estado:** **APROBADO** por instrucción del usuario: «pues a separar y aprobar los dos contratos». Enmienda 1.1 registrada por la observación del usuario: «la regla r5 no es posible con el motor y metas actuales».
- **Ámbito:** restricciones anatómicas de la **base/geometría de referencia**. No son las metas del motor C ni las etapas R1–R5 de la rama T3-RGB.
- **Regla de separación:** las metas de la herramienta están en `CONTRATO_HERRAMIENTA_T3_RGB_C.md`. R7 y `measurement_fit` son puertas separadas.

## 1. Reglas aprobadas

| Regla | Definición | Criterio operativo aprobado |
|---|---|---|
| **R1** | Busto grande, lleno y con caída natural como en las referencias sin ropa | **Cualitativo, sin target numérico inventado.** Revisión frontal y lateral contra poses adultas sin ropa: volumen, perfil, caída del polo inferior, pliegue inframamario y altura del pezón. No se permite reducir volumen, copa o caída para estrechar una fila del torso. |
| **R2** | Glúteos llenos y con proyección | **Cualitativo.** Volumen y proyección sagital en perfil frente a poses sin ropa. El perfil de una referencia vestida no se usa como anatomía. |
| **R3** | Muslos y pantorrillas con masa muscular/volumen, no delgados | **Cualitativo.** Contorno y anchos en alturas alta, media y baja, y perfil, comparados con poses sin ropa. No se usa el hull vestido como verdad. |
| **R4** | Cintura independiente del nivel de curvas | **Prueba funcional directa.** Medir ancho y profundidad de cintura antes/después de mover controles de busto, cadera, glúteos o piernas. Tolerancia aprobada: **≤ 0,1 mm** en ancho y profundidad de cintura. El proxy cadera/hombro (n=7, mediana 0,687, rango 0,588–0,745, pose 07 excluida) es referencia, no sustituto. |
| **R5** | La cadera no debe crecer tanto como busto, glúteos, muslos y pantorrillas | **Prueba multicurva.** Comparar el crecimiento de ancho/contorno de pelvis con busto, glúteos, muslos y pantorrillas entre curvas. **La cadera no puede ser el mayor crecimiento**; si lo es, el candidato no vale. Glúteos, muslos y pantorrillas no pueden bajar más de **0,1 mm**. Rango de referencia cadera/hombro: 0,588–0,745 (n=7, mediana 0,687; pose 07 excluida). **Enmienda 1.1: regla vigente pero NO EVALUABLE con el motor C/meta actuales; bloquea la validación de la base (ver §1.b).** |
| **R6** | Senos nunca tan separados; plenitud interna y escote continuo | **Objetivo de diseño del usuario:** pose `04_sentada_frontal_brazos_abajo`, areola `04_1`. Valores: separación/hombros **0,777**, separación/torso **0,637**, pliegue interno `cleft_depth_ratio` **0,7211**. Tolerancias: ±0,03; ±0,03; ±0,05. Además deben quedar dentro de las envolventes de referencia: sep/hombros 0,707–0,843; sep/torso 0,394–0,637; pliegue 0,5922–0,7801 (7 poses, pose 07 excluida). Verificar frontal, 3/4 y lateral; no usar `breast-dist-incr` positivo ni abrir areola para “arreglar” R6. |

### Notas de interpretación

- **R1–R3:** el contrato no inventa umbrales numéricos. La aceptación es la comparación cualitativa con las referencias y la aprobación del usuario; si no hay evidencia/referencia válida, el resultado es **INSUFICIENTE**, no un número inventado.
- **R4:** una dosis de busto o cadera que cambie la cintura más de 0,1 mm se rechaza aunque mejore otra regla.
- **R5:** el crecimiento de la cadera se mide en la misma pose, escala, cámara y método que las demás partes; no se compara contra un proxy de otra vista. Si la cadera es la que más crece, no se acepta. Los proxies de silueta no mandan sobre esta regla.
- **R6:** deben cumplirse **a la vez** el target con tolerancia y la envolvente de referencia; el lado superior de sep/torso queda limitado por el máximo de referencia 0,637. La elevación de la areola es cosmética y no sustituye el pliegue/volumen interno. Si el método de medición cambia (cámara, luz, normalización, escala), hay que armonizarlo y aprobarlo **antes** de medir.
- **R7 no es R1–R6:** se conserva como gate separado (hoy 0/368233). Si R7 modifica la geometría, debe cerrarse antes de congelar y medir R1–R6.

## 1.b Enmienda 1.1 — R5 no evaluable con el motor y metas actuales

La observación del usuario es correcta: R5 no es posible con el motor C actual
ni con la meta actual de una foto. La regla **se conserva como restricción dura**;
no se borra ni se rebaja. Lo que cambia es su estado de evaluabilidad:

- El motor C de foto trabaja con **una foto, 15 puntos manuales y silueta
  frontal ortográfica**; ajusta un vector para esa foto. No genera las curvas
  6x/8x/10x/12x ni mide por separado el crecimiento 3D de busto, glúteo, muslo,
  pantorrilla y pelvis que exige R5.
- La inferencia C considera claves `measure-*` y claves simétricas de
  brazos/piernas; **no** busca `buttocks-volume-incr`, `hip-scale-horiz/depth-incr`
  ni `trazo_glute_scale_v1`. La cadera se infiere con
  `measure-hips-circ-incr`; el volumen de glúteo queda fuera de su decisión.
  El vector aplicado actual sube `measure-hips-circ-incr` de 0,489 a 0,926 y
  deja `buttocks-volume-incr` en 1,0: es un ajuste de contorno, no evidencia de
  que R5 se cumpla; tampoco puede declararse que lo incumpla sin medirlo.
- R5 exige un **validador multicurva/3D** sobre geometría final con pose y
  cámara fijas, tablas separadas de crecimiento por parte y control de que la
  cadera no sea el mayor crecimiento; ese validador no existe en la meta actual.

**Consecuencia:** R5 queda en estado **NO EVALUABLE / BLOQUEANTE** con el motor C
y las metas actuales. No puede marcarse PASS ni FAIL; mientras no exista el
validador multicurva/3D (o el usuario cambie el alcance/herramienta), la
validación de la base T3 está bloqueada por R5 además de R6 y R7. La validación
de R5 no se obtiene con el motor de foto ni con el contrato de herramienta
v1.0; requiere una capacidad nueva y un contrato de validación propio.

## 2. Referencias y método

- Poses adultas sin ropa del proyecto. R1–R3 usan las referencias sin ropa válidas; R4/R5/R6 usan las **7 poses válidas** con la pose `07_arrodillada_lago` excluida por oclusión/perfil.
- La referencia elegida para R6 es pose 04 / areola 04_1, registrada por el usuario; es un **objetivo de diseño**, no una validación.
- Las referencias vestidas (Raphael/Gemini) no determinan anatomía bajo la ropa; sirven para contorno/vestuario, no como verdad de R1–R6.
- Medición reproducible y documentada: misma pose/cámara/luz para antes/después; registrar método, escala, tolerancias, resultados y hashes.
- No se presentan proxies 2D como mediciones 3D validadas; no se mezclan métodos en un mismo ranking.

## 3. Geometría final y validación

- R1–R6 se miden sobre **una única geometría final congelada**, después de rig/export y de cerrar los cambios de forma, incluidos los que haga R7. La geometría final aún debe elegirse; no se declara congelada en esta aprobación.
- Geometría actualmente candidata (`B299A498…`) no está validada; la base T3 v01 sigue siendo activo de desarrollo NO APROBADO. Las mediciones históricas de R1–R6 de otros candidatos no son válidas para la geometría final.
- Cualquier cambio posterior de malla, pesos, rig, shape keys/valores actuales o exportación invalida la medición: se crea una nueva versión y se repite R1–R6. Cambios de pose/cámara/luz no cambian la forma, pero obligan a repetir las comparativas que dependan de ellos.
- Resultado por regla: **PASA / NO PASA / INSUFICIENTE**, con evidencia. Solo el usuario aprueba; no hay autoprobación.
- `measurement_fit` solo podrá ser `true` cuando el `measurement_profile` esté validado sobre la geometría final, R1–R6 estén medidos y aprobados, R7 esté aplicado/verificado y el usuario apruebe. Hoy: `measurement_fit=false`.

## 4. Estado al aprobar este contrato

- **Targets/criterios:** aprobados en esta versión 1.0. R1–R3 siguen cualitativos; R4/R5 tienen regla funcional/multicurva; R6 tiene target pose04 y tolerancias.
- **Validación:** **ninguna regla R1–R6 validada todavía** sobre la geometría final. Estado global: T3 NO APROBADO; `measurement_fit=false`; R7 0/368233.
- **R1–R3:** pendientes de medición/revisión cualitativa sobre la geometría final.
- **R4:** el proxy hip/shoulder existente (n=7, mediana 0,687, rango 0,588–0,745) es evidencia de referencia; falta la prueba funcional directa sobre la geometría final.
- **R5:** **no evaluable con el motor C/meta actuales**; la regla se mantiene y bloquea la validación de la base hasta disponer de un validador multicurva/3D y aprobar su protocolo. No hay PASS/FAIL de R5.
- **R6:** la elección pose04/areola04_1 está registrada; el T3 medido en su momento tenía pliegue interno insuficiente (cleft 0,1502 frente al objetivo 0,7211) y separación/torso 0,656 por encima del máximo 0,637. Los intentos de control/escultura no cerraron R6 ni R4/R5; no hay geometría aprobada.
- **R7:** 0/368233; no se mezcla con la validación R1–R6.
- Aprobar este contrato **no valida la base**; fija desde ahora qué se medirá y con qué tolerancia. No se cambian targets después de ver resultados.

## 5. Versionado y aprobación

- Versión 1.0 aprobada por el usuario el 2027-01-02; enmienda 1.1 registrada el mismo día por la observación del usuario sobre R5. Cualquier cambio de target, tolerancia, referencia o método exige nueva versión aprobada **antes** de medir.
- Las tolerancias R4 (≤0,1 mm), R5 (cadera no mayor; partes no bajan >0,1 mm) y R6 (pose04: ±0,03/±0,03/±0,05) son las reglas documentadas en los controles de la línea y quedan adoptadas aquí.
- Aprobación del usuario: «pues a separar y aprobar los dos contratos».
