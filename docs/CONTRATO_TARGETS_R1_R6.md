# Contrato de targets anatómicos — R1–R6 históricos retirados (R7 separado)

- **Fecha:** 2027-01-02
- **Versión:** 1.3 (retirada de R1–R3; R4–R6 ya retiradas en v1.2)
- **Estado:** v1.0 aprobada por el usuario; v1.1 R5 no evaluable; v1.2 retiró R4–R6; **v1.3** incorpora: «r1 a r3 son reglas para cuando la aplicacion no media fotos ni tenia un modelo base 3d como el actual creo que tambien estan arcaicas».
- **Ámbito:** registro **histórico** de targets anatómicos R1–R6. **Ninguno de R1–R6 es criterio activo** de la herramienta C ni de la validación de la base en esta versión. **R7 sigue separado** y no se retira.

## 0. Vigencia tras la enmienda 1.3

- **R1–R3 se retiran del contrato vigente.** Son objetivos cualitativos de la línea de referencia de 2026-12-21/22, anteriores al motor C de medición por foto. No son metas del motor, no tienen target numérico y no deben usarse como puerta de aceptación de la herramienta actual ni como criterios duros de esta versión.
- R4–R6 ya habían sido retiradas en v1.2 por ser reglas de curvas con movimiento simultáneo de varias regiones.
- **R1–R6 quedan como histórico** en este documento y en `R1_R6_TARGETS.json`; no reciben PASS/FAIL y **no bloquean** la versión actual.
- **R7 no se toca:** es una regla distinta (conservación de marcas anatómicas) y sigue separada, con estado 0/368233.
- La herramienta C se valida por su propio contrato (`CONTRATO_HERRAMIENTA_T3_RGB_C.md`), no por R1–R6.
- **`measurement_fit` sigue en false.** Al retirarse R1–R6 como targets activos, la puerta de aprobación de la base debe redefinirse por el usuario; no se declara validada ni aprobada por esta retirada.

## 1. Reglas históricas R1–R6 (NO vigentes en v1.3)

Se conservan solo para trazabilidad de la línea anatómica anterior. No se evalúan, no bloquean y no se presentan como validadas ni incumplidas.

| Regla histórica | Definición | Criterio histórico |
|---|---|---|
| R1 (histórica) | Busto grande, lleno y con caída natural como en las referencias sin ropa | Cualitativo sin target numérico: volumen, perfil, polo inferior, pliegue inframamario y altura del pezón, frontal y lateral, contra poses adultas sin ropa. |
| R2 (histórica) | Glúteos llenos y con proyección | Cualitativo: volumen y proyección sagital en perfil frente a poses sin ropa; no usar perfil vestido como anatomía. |
| R3 (histórica) | Muslos y pantorrillas con masa muscular/volumen, no delgados | Cualitativo: contorno y anchos en alturas alta, media y baja, y perfil, frente a poses sin ropa; no usar hull vestido como verdad. |
| R4 (histórica) | Cintura independiente del nivel de curvas | Prueba funcional con tolerancia ≤0,1 mm en ancho/profundidad de cintura; proxy cadera/hombro n=7, mediana 0,687, rango 0,588–0,745 (pose 07 excluida). Regla de curvas multi-región. |
| R5 (histórica) | La cadera no debe crecer tanto como busto, glúteos, muslos y pantorrillas | Prueba multicurva 6x/8x/10x/12x: la cadera no puede ser el mayor crecimiento; glúteos/muslos/pantorrillas no bajan >0,1 mm. Regla de curvas multi-región. |
| R6 (histórica) | Senos nunca tan separados; plenitud interna y escote continuo | Objetivo de diseño pose04/areola04_1: sep/hombros 0,777, sep/torso 0,637, pliegue 0,7211; tolerancias ±0,03/±0,03/±0,05 y envolventes de referencia. Regla de curvas multi-región. |

La evidencia numérica de partida de estas reglas es `docs/references/anatomy_targets/R1_R6_TARGETS.json`; queda como registro histórico.

## 2. R7 — regla separada que sigue vigente

R7 no es un target de proporción: es la conservación de **todas las marcas desde debajo de los senos hasta abajo** y su uso para modificar la malla (relieve/desplazamiento o textura UV si es pigmento), con inventario completo, verificación entrada=atendidas y vistas frontal/girada. Estado actual: **0/368233**. R7 no se retira en esta enmienda y se gobierna en `RASGOS_DUROS.md`.

## 3. Estado y consecuencias

- R1–R6: **históricos retirados** del contrato vigente; no PASS/FAIL, no bloqueo.
- R7: **0/368233**, gate separado.
- T3 sigue **NO APROBADO**; `measurement_fit=false`; ninguna base aprobada.
- La puerta de aprobación de la base y el uso de `measurement_fit` quedan pendientes de nueva definición por el usuario, porque la redacción anterior exigía R1–R6. No se cambia el estado por inercia.
- El contrato de la herramienta C v1.3 sigue vigente y mantiene sus propios pendientes: matriz/holdout, GLB/reimportación, prueba nativa y cadencia, cierre de anotación del registro.

## 4. Versionado y aprobación

- Versión 1.0 aprobada por el usuario el 2027-01-02; enmiendas 1.1, 1.2 y 1.3 registradas el mismo día por observaciones del usuario. Cualquier reaparición de un target R1–R6 como criterio activo exige nueva versión aprobada **antes** de medir.
- La retirada no borra el histórico ni rebaja los targets que se conservan como referencia.
- Aprobación del usuario: «pues a separar y aprobar los dos contratos»; correcciones posteriores: «la regla r5 no es posible con el motor y metas actuales», «r4 5 y 6 eran para cuando la figura se movia en varias regiones al mismo tiempo no son validas», «r1 a r3 son reglas para cuando la aplicacion no media fotos ni tenia un modelo base 3d como el actual creo que tambien estan arcaicas».
