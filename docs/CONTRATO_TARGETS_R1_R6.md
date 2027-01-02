# Contrato de targets anatómicos — R1–R3 vigentes (R4–R6 históricos retirados)

- **Fecha:** 2027-01-02
- **Versión:** 1.2 (retirada de R4–R6 del contrato vigente)
- **Estado:** v1.0 aprobada por el usuario; v1.1 registró la observación sobre R5; **v1.2** incorpora la corrección del usuario: «r4 5 y 6 eran para cuando la figura se movía en varias regiones al mismo tiempo no son validas».
- **Ámbito:** targets anatómicos **vigentes R1–R3** de la base de referencia. R4–R6 quedan como **reglas históricas de la línea de curvas multi-región**, no como criterios de la versión actual del motor/meta.
- **Regla de separación:** las metas de la herramienta están en `CONTRATO_HERRAMIENTA_T3_RGB_C.md`. R7 y `measurement_fit` son puertas separadas.

## 0. Vigencia tras la enmienda 1.2

El usuario precisó que **R4, R5 y R6 se definieron para cuando la figura se movía en varias regiones al mismo tiempo** (curvas multi-región) y **no son válidas** para el motor y las metas actuales: una foto, 15 puntos y un ajuste de silueta por foto.

Por tanto, en la versión 1.2:

- **R1–R3 anatómicos siguen vigentes** como targets cualitativos de la base, con protocolo aprobado.
- **R4–R6 quedan retiradas del contrato vigente**: no se evalúan, no reciben PASS/FAIL y **no bloquean** la validación de la base en esta versión. Se conservan como histórico de la línea de curvas multi-región en §5 y en `R1_R6_TARGETS.json`.
- La enmienda 1.1 («R5 no evaluable / bloqueante») queda **superada** por la 1.2: R5 no bloquea porque la regla se retira del alcance actual.
- **R7 sigue separado** (0/368233).
- La retirada no valida la base ni la herramienta: R1–R3 siguen **no validados**; T3 sigue **NO APROBADO**; `measurement_fit=false`.

## 1. Reglas vigentes R1–R3

| Regla | Definición | Criterio operativo aprobado |
|---|---|---|
| **R1** | Busto grande, lleno y con caída natural como en las referencias sin ropa | **Cualitativo, sin target numérico inventado.** Revisión frontal y lateral contra poses adultas sin ropa: volumen, perfil, caída del polo inferior, pliegue inframamario y altura del pezón. No se permite reducir volumen, copa o caída para estrechar una fila del torso. |
| **R2** | Glúteos llenos y con proyección | **Cualitativo.** Volumen y proyección sagital en perfil frente a poses sin ropa. El perfil de una referencia vestida no se usa como anatomía. |
| **R3** | Muslos y pantorrillas con masa muscular/volumen, no delgados | **Cualitativo.** Contorno y anchos en alturas alta, media y baja, y perfil, comparados con poses sin ropa. No se usa el hull vestido como verdad. |

### Notas

- R1–R3 no tienen umbral numérico aprobado ni se inventa uno. La aceptación es la comparación cualitativa con las referencias adultas sin ropa y la aprobación del usuario; sin evidencia/referencia válida el resultado es **INSUFICIENTE**.
- Las referencias vestidas (Raphael/Gemini) no determinan anatomía bajo la ropa; sirven para contorno/vestuario.
- La medición debe ser reproducible y documentada; no se presentan proxies 2D como verdad 3D.

## 2. Geometría final y validación

- R1–R3 se miden sobre **una única geometría final congelada**, después de rig/export y de cerrar los cambios de forma, incluidos los que haga R7. La geometría final aún debe elegirse; no se declara congelada en esta aprobación.
- El candidato actual `B299A498…` no está validado; la base T3 v01 sigue siendo activo de desarrollo NO APROBADO. Las mediciones históricas de otros candidatos no son válidas para la geometría final.
- Cualquier cambio posterior de malla, pesos, rig, shape keys/valores actuales o exportación invalida la medición: nueva versión y repetir R1–R3. Cambios de pose/cámara/luz no cambian la forma, pero obligan a repetir comparativas dependientes de ellos.
- Resultado por regla: **PASA / NO PASA / INSUFICIENTE**, con evidencia. Solo el usuario aprueba; no hay autoprobación.
- `measurement_fit` solo podrá ser `true` cuando el `measurement_profile` esté validado sobre la geometría final, **R1–R3 vigentes** estén medidos y aprobados, R7 esté aplicado/verificado y el usuario apruebe. Hoy: `measurement_fit=false`.
- R4–R6 no se incluyen en esa validación de la versión actual. Si se reabre la línea de curvas multi-región, se reactivarán con una nueva versión de contrato.

## 3. Estado al aprobar la versión 1.2

- **Targets vigentes:** R1–R3 cualitativos con protocolo aprobado.
- **Validación:** ninguna de R1–R3 validada todavía sobre la geometría final. T3 NO APROBADO; `measurement_fit=false`; R7 0/368233.
- **R1–R3:** pendientes de medición/revisión cualitativa sobre la geometría final.
- **R4–R6:** **retiradas del contrato vigente** (histórico multi-región); no son PASS/FAIL ni bloqueo en esta versión. No se presentan como validadas ni como incumplidas.
- **R7:** 0/368233; no se mezcla con R1–R3.
- Aprobar este contrato **no valida la base** ni la herramienta; fija desde ahora qué se medirá y con qué criterio.

## 4. Referencias de R1–R3

- Poses adultas sin ropa del proyecto; revisión frontal y lateral (y perfil para R2/R3).
- R6 pose04/areola04_1 **no forma parte de este contrato vigente**; queda como referencia histórica de la línea retirada.
- No se usan referencias vestidas como verdad anatómica.

## 5. Reglas históricas R4–R6 (NO vigentes en v1.2)

Estas reglas se conservan solo para trazabilidad de la línea de curvas multi-región; **no se evalúan, no bloquean y no se usan para aprobar el motor actual**.

| Regla histórica | Definición | Criterio histórico |
|---|---|---|
| R4 (histórica) | Cintura independiente del nivel de curvas | Prueba funcional directa con tolerancia ≤0,1 mm en ancho/profundidad de cintura; proxy cadera/hombro n=7, mediana 0,687, rango 0,588–0,745 (pose 07 excluida). |
| R5 (histórica) | La cadera no debe crecer tanto como busto, glúteos, muslos y pantorrillas | Prueba multicurva 6x/8x/10x/12x; la cadera no puede ser el mayor crecimiento; glúteos/muslos/pantorrillas no bajan >0,1 mm. Retirada del contrato v1.2. |
| R6 (histórica) | Senos nunca tan separados; plenitud interna y escote continuo | Objetivo de diseño pose04/areola04_1: sep/hombros 0,777, sep/torso 0,637, pliegue 0,7211; tolerancias ±0,03/±0,03/±0,05 y envolventes de referencia. Retirada del contrato v1.2. |

La evidencia numérica de partida de estas reglas es `docs/references/anatomy_targets/R1_R6_TARGETS.json`; queda como registro histórico.

## 6. Versionado y aprobación

- Versión 1.0 aprobada por el usuario el 2027-01-02; enmiendas 1.1 y 1.2 registradas el mismo día por observaciones del usuario. Cualquier cambio de target, alcance o método exige nueva versión aprobada **antes** de medir.
- La retirada de R4–R6 de la v1.2 es una decisión del usuario; no se borra su histórico ni se rebajan los targets R1–R3.
- Aprobación del usuario: «pues a separar y aprobar los dos contratos»; corrección posterior: «r4 5 y 6 eran para cuando la figura se movia en varias regiones al mismo tiempo no son validas».
