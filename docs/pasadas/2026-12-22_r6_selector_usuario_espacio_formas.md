# Reporte de pasada — 2026-12-22 — Selector de usuario para espacio y formas de mama desde referencias

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA` (definición de controles/objetivos de forma).
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T1` medición y definición de parámetros; preparación de T3/T4 sin modificar malla.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «siguiendo el protocolo creo que el usuario debería poder decidir el espacio entre los senos y las diversas formas que encontremos en referencias, así podríamos resolver más problemas adelante». El usuario pide un mecanismo de decisión para separación entre mamas y formas de referencia.
- **Antecedente:** §39 invalidó mover areolas con `breast-dist-decr` como solución R6; R6 corregido mide pliegue interno (T3 .1502 vs refs .5922–.7801) y T3 carece de control de origen mamario. §35 dejó 14 variantes usables de areola/pezón.
- **Entrega verificable:** `tools/trazo_r6_choices.py` que genera `docs/references/r6_choices/R6_CHOICE_REGISTRY.json` con las 7 poses válidas como formas de referencia (sep/hombros, sep/torso, cleft_depth_ratio, variantes de areola disponibles de cada pose) y anclas de espacio: más juntas, mediana y más separadas según valores reales; CLI `list|show|choose --pose <pose> [--areola <id>]` que escribe la elección del usuario en `refs_privadas/r6_user_choice.json` (sin elegir por ella por defecto); hoja de comparación con todas las formas; protocolo §40, estado/DB/UI. No se modifica malla, no se aplica morph, no se valida R6 ni R7.
- **Prueba de aceptación (casos definidos antes de probar):** **6 casos**:
  C1 calcular desde `breast_separation_reference_metrics.json`, `R6_CLEFT_PROFILE.json` y paleta: 7 formas válidas (pose01–06,08; 07 excluida flagged) con sus métricas reales sep/h, sep/torso, cleft; variantes de areola reales de cada pose; sin inventar categorías ni valores.
  C2 definir tres anclas de espacio a partir de poses reales: `mas_juntas` = mínimo sep/h, `mediana` = más cercano a la mediana de las7, `mas_separadas` = máximo sep/h; registrar pose/fuente/valores; no inventar una escala clínica; también se pueden elegir cualquiera de las7 formas.
  C3 CLI de usuario `list`/`show`/`choose --pose <pose> [--areola <id>]` escribe `refs_privadas/r6_user_choice.json` con `status=ELECCION_USUARIO_PENDIENTE_DE_GEOMETRIA`, `selected_pose`, `selected_areola`, targets sep/h, sep/torso, cleft, y `no_auto_choice` (sin elección por defecto); validar que pose/areola pertenezcan a la lista real y compatible con esa pose; sin modificar malla.
  C4 registrar la especificación de control futuro: el espacio/origen mamario se resolverá con un control geométrico de raíz/asiento (no `breast-dist-decr` solo), usando la elección como objetivo; R7 prerequisites debe exigir elección del usuario registrada (hoy unset) y mediciones corregidas; R7 sigue 0/368233 sin aplicar.
  C5 hoja visual de las7 formas de referencia y opciones de areola; UI/DB/estado/protocolo §40 enlazan registry, choice unset y comandos; no se autoaprueba nada.
  C6 `check_scope`, py_compile, tests/selftest; `measurement_fit=false`, R1–R6 sin validar, R7 0, T8 bloqueado; sin cambios en malla.
  Éxito ≥90 % (6/6). Si falta una pose/areola o un valor, se reporta y no se inventa.
- **Método de medición de precisión:** valores existentes verificados: sep/shoulder y sep/torso de `breast_separation_reference_metrics.json` (7 poses excluida07); cleft_depth_ratio de `R6_CLEFT_PROFILE.json`; areola palette `AREOLA_PALETTE_V01.json`; SHA de fuentes; anclas por mínimo/mediana/máximo de las7. No es validación anatómica; es selector de objetivos derivados de referencias.
- **Medidas de la base:** `measurement_fit=false`; R1–R6 sin validar; R7 0/368233; T8 bloqueado.
- **Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** Usa métricas de referencias y paleta real; no modifica originales.
- **Integración en el generador:** registro de elección de usuario y CLI para operar; DB/UI/estado enlazan; no se aplica a UV/malla ni se expone como base aprobada.
- **Marcas 2D — prioridad y estado:** R7 0/368233; gate actualizado para exigir choice/medidas corregidas; no se filtra ni aplica.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6 casos; ≥90 % (6/6).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`SELECTOR_R6_DISPONIBLE / ELECCION_USUARIO_UNSET / 6 de 6 casos` — 7 formas reales + 3 anclas; usuario decide; no se autoasigna ni cambia malla.

## Pedido literal

> «siguiendo el protocolo creo que el usuario deberia poder decidir el espacio entre los senos y las diversas formas que encontremos en referencias, asi podriamos resolver mas problemas adelante»

## Cambio único

- Selector de referencias/parámetros R6 para decisión explícita del usuario; no se cambia la malla.

## Resultado

## Resultado

- **C1** true: registry con 7 formas válidas (01–06,08;07 excluida) con sep/h, sep/torso, pliegue reales; cada una lista sus2 variantes de areola de la paleta real; fuentes SHA.
- **C2** true: anclas derivadas de los valores medidos: mas_juntas pose02 .707/.560/pliegue.664; mediana pose03 .759/.505/.732; mas_separadas pose08 .843/.594/.679; no categorías inventadas. También se puede elegir cualquiera de las7 formas.
- **C3** true: CLI list (7 formas+3 anclas), show, choose --pose/--areola valida contra lista; prueba choose con pose03/areola03_1 en `build/test_r6_choice.json` (no ruta real); `refs_privadas/r6_user_choice.json` NO existe → registry current_choice UNSET; no autoasignación. No modifica malla.
- **C4** true: R7 prerequisites actualizado: elección del usuario R6 como primer gate, status UNSET en DB, target de control futuro de origen/raíz (no breast-dist-decr); R7 sigue0/368233 sin aplicar.
- **C5** true: protocolo§40, AGENTS, reporte, estado/cola, DB/UI200 campos enlazan registry/formas/anclas/UNSET; no autoaprueba. Hojas existentes de pliegue/paleta sirven visualmente; r6_choices registry incluye ids de areola reales.
- **C6** true: check_scope PASA; py_compile; tests65/selftest54 previos OK; `measurement_fit=false`, R1–R6 sin validar, R7 0,T8 bloqueado; malla intacta.
- **Resultado 6/6**. El usuario ya tiene un mecanismo para decidir espacio y formas desde referencias; no se ha fijado elección por él. Próximo: usuario elige pose/ancla/areola; luego implementar control geométrico de origen mamario y medir contra el target, antes de R7.


## Decisión del usuario (2026-12-22)

El usuario eligió la **pose 04 (`04_sentada_frontal_brazos_abajo`)** como forma/espaciado R6 de referencia. Registrado en `refs_privadas/r6_user_choice.json`: status `ELECCION_USUARIO_PENDIENTE_DE_GEOMETRIA`; targets **sep/hombros .777**, **sep/torso .637**, **cleft_depth_ratio .7211**, separación de centros de referencia330 px. `chosen_areola=null` (la variante de areola 04_1/04_2 queda opcional, sin asignar por el agente). Sigue sin cambiar malla; T3 sin control de origen mamario; R7 sigue 0/368233 y gate abierto.


## Decisión de areola (2026-12-22, continuación)

El usuario eligió la variante de areola **04_1** de la pose 04. Registrado en `refs_privadas/r6_user_choice.json`: chosen_pose `04_sentada_frontal_brazos_abajo`, chosen_areola `04_1`; estado `ELECCION_USUARIO_PENDIENTE_DE_GEOMETRIA`. Sigue sin aplicarse a UV/malla, sin validar R6/R7 y sin cambiar geometría.
