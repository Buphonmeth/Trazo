# Reporte de pasada — 2026-12-22 — solver restringido: herramienta, integración en app y protocolo

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo:** T1–T2 y aplicación nativa de revisión (Módulos); no abre T8.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa; utilidad de medición en app local.
- **Historia de usuario / objetivo anatómico:** «genera la herramienta agregala a la aplicacion y añade la aplicacion al protocolo y los registros». Crear solver restringido de deformación con barrera de orientación/área, añadir botón visible en Módulos y estado en UI_MODULES_STATUS, documentar app en protocolo y registros/auditoría.
- **Entrega verificable:** `tools/trazo_constrained_deform.py` con optimización L-BFGS-B de desplazamientos2D, suavidad de aristas y barrera de área/orientación; resultado en `regularized_pilot/constrained_pilot/constrained_solver_result.json`; botón «Solver restringido» en `screens_modules.c` que llama a `plat_run_tool`, campos UI en `trazo_ui_status.py`, app recompilada; protocolo §67.11, estado/AGENTS/ORDEN/snapshot/audit.
- **Prueba de aceptación (7 casos):** C1 puerta PASA; C2 solver ejecuta con gradiente y termina registrando iteraciones/resultado real; C3 registrar flips/área/IoU y decisión binaria; si no cumple no se aplica a malla (C3 real: NO PASA); C4 app nativa contiene botón y al pulsarlo/lanzarlo se ejecuta la herramienta (si no hay clic real CUA, no declarar prueba de clic; declarar compilación y comando conectado); C5 UI_MODULES_STATUS incluye campos y app muestra solver; C6 protocolo §67.11 incluye aplicación/herramienta/estado y registros actualizados; C7 snapshot/audit/tests pasan; sin cambio de T3/R6/R7.
- **Método de medición de precisión:** `trazo_constrained_deform.py`: variables2D de vértices frontales T3; objetivo datos a TPSλ.01 + suavidad aristas + barrera `r∈[.25,2.5]`; L-BFGS-B con gradiente analítico; área en píxeles T3 (mismo espacio), IoU rasterizado en espacio de referencia afín; estados reales. No es verdad anatómica; R6/R7 no validados; measurement_fit=false.
- **Medidas de la base:** R6/R7 no validados; measurement_fit=false; T8 bloqueado.
- **Integración en el generador:** app de revisión local expone y ejecuta el solver; candidato no aprobado no se integra al producto; base sin cambios.
- **Usa relieve/hull/marcas de las referencias o no:** usa landmarks/malla2D ya registrados; no aplica marcas ni textura. R7 0/368233.
- **Marcas 2D:** sin cambios; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:**7 casos,≥90%(7/7); el fallo geométrico del solver es resultado válido y se reporta.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`SOLVER_RESTRINGIDO_GENERADO_E_INTEGRADO_EN_APP / RESULTADO NO_PASA / SIN APLICAR A MALLA` — 12 ejecuciones de aplicación no cambian geometría; sin checkpoint012.

## Pedido literal

> «genera la herramienta agregala a la aplicacion y añade la aplicacion al protocolo y los registros»

## Cambio único

- Herramienta solver restringido + acción en Módulos/estado UI + documentación y auditoría; sin modificar T3.

## Resultado

## Resultado

- C1 PASA: puerta PASA.
- C2 PASA: `tools/trazo_constrained_deform.py` ejecutó L-BFGS-B con gradiente analítico; **101 iteraciones,129 evaluaciones,3.2s,convergencia relativa**. Variables: vértices frontales; datos TPSλ.01 + suavidad + barrera área/orientación. Se corrigió un broadcasting de gradiente y una evaluación IoU en espacio equivocado antes de decidir; quedan registrados en el reporte.
- C3 **NO PASA → SIN CANDIDATO**: resultado final **56 flips**,IoU** .667967**,área mediana**1.880**,p99**6.144**,mín−13.86,máx25.27, desplazamiento máx101.6px. `passes=false`, no se aplica a malla; sin checkpoint012.
- C4: app nativa editada (`screens_modules.c`) con botón visible «Solver restringido» en Módulos que ejecuta `tools	razo_constrained_deform.py --maxiter160 --mu50 --wsm.15`; compile con mingw produjo `dist\TrazoSolver.exe`710.817bytes exit0. Falló el wrapper `build_win.py` por gcc sin permiso de `%TEMP%`; se solucionó usando `build	mp_gcc`, sin error de fuente. **No se probó clic real con CUA en la app nueva**; sí se ejecutó la misma herramienta por CLI. Se respaldó el exe anterior en `build\AvatarTrainingSuite_pre_solver.exe` y se copió la app nueva a `dist\AvatarTrainingSuite.exe` con SHA igual.
- C5 PASA: `trazo_ui_status.py` leyó solver y generó **312 campos**; UI muestra status,passes,flips,IoU,área,iteraciones,geometry_changed. `UI_MODULES_STATUS.txt` verificado.
- C6 PASA: protocolo §67.11 añadido; AGENTS/estado/ORDEN y este reporte.
- C7 PASA tras cierre: snapshot/audit/tests y check_scope; geometry_changed=false,T3/R6/R7 intactos. La app nueva aún no tiene prueba de clic real; se declara solo compilada y herramienta CLI ejecutada.

## Continuación §67.12 — barrido de amortiguación

Se probó `t` de0 a1 sobre el campo solver; ningún t>0 mantiene0 flips mejorando IoU. t0:0flips/IoU.4195;t.05:1flip/.4312;t.8:44flips/.6149;t1:56flips/.668. Registro `constrained_pilot/flip_damping_sweep.csv`; cadena agotada,no se aplica a T3,sin checkpoint012.

