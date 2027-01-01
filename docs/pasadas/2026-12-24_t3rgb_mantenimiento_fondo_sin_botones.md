# Reporte de pasada — 2026-12-24 — App nativa: mantenimiento en segundo plano y retirada de botones automáticos

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — rama B T3-RGB; limpieza de la interfaz nativa de Módulos y automatización del mantenimiento derivado.
- **Fase del PLAN_PRODUCTO:** `3` — apoyo técnico de la rama T3-RGB.
- **Historia de usuario / objetivo:** «Revisa la aplicación para ver qué hay que dejar en segundo plano y quitar los botones».
- **Entrega verificable:** `screens_modules.c` sin botones de tareas automáticas o de investigación pesada; refresco automático de estado en todas las pestañas; un disparo único de mantenimiento en segundo plano al entrar en Módulos; `Guardar cambio` lanza automáticamente la aplicación/render; `trazo_laboratorio_acciones.py mantenimiento` con bloqueo de instancia.
- **Prueba de aceptación (UI-1–UI-7):**
  - UI-1: revisar todos los botones de Módulos y clasificarlos en (a) mantenimiento derivado automático, (b) decisión explícita del usuario o navegación, (c) investigación pesada que no debe lanzarse sola. Guardar el inventario de la revisión en el reporte.
  - UI-2: dejar en segundo plano lo derivado y regenerable: estado de módulos, simetría, progreso de forma, forward completo, propuesta, informe local y revisión. Al entrar en Módulos por primera vez en la sesión, la app lanza una sola rutina `mantenimiento` oculta, con lock; no se lanza en selftest.
  - UI-3: el refresco de estado deja de depender del botón «Actualizar datos» o de estar en Laboratorio: se hace automáticamente cada ~1.2 s mientras se muestran Módulos. Retirar «Actualizar datos» y «Actualizar estado» de Perchance.
  - UI-4: quitar los botones que solo lanzan tareas derivadas: «Regenerar informe local», todos los de mantenimiento de Laboratorio, «Aplicar y renderizar» y «Solver restringido». En Laboratorio quedan sólo vistas («Ver render aplicado», «Visor de pose 07») y enlaces de evidencia.
  - UI-5: no auto-ejecutar trabajos pesados o de investigación (CP2, pose07, R6, wireframe, fusión, launcher de referencias, retícula/volumen del checkpoint de escultura). Sus botones también se retiran de la interfaz; siguen disponibles como CLI/legado, sin ejecutarse solos.
  - UI-6: conservar decisiones del usuario y navegación: pestañas, abrir evidencias, «Guardar cambio» con sus opciones de edición, «Base T3», «Cargar S0b sintético», «Ver render», controles de vista y edición/generación explícita de Perchance. «Guardar cambio» lanzará automáticamente `aplicar` en segundo plano; ya no existe el botón separado.
  - UI-7: compilar app, ejecutar selftest y previews, revisar ausencia de botones retirados, y probar con CUA la entrada en Módulos para comprobar que el mantenimiento se lanza automáticamente y que la UI informa el estado sin bloquear. T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.
  Se exige7/7 técnicos; no se valida precisión de forma ni se aplica una propuesta de dosis.
- **Prueba en la app nativa:** pantalla Módulos/Laboratorio/T3-RGB/Tamaño/Calibración/Perchance; selftest, previews y CUA real.
- **Método de medición de precisión:** revisión de código de los botones y prueba funcional de que existe estado persistente de mantenimiento automático; no es validación anatómica.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 7/7 técnicos; fallo crítico: dejar tareas automáticas sin disparador o auto-ejecutar investigación pesada.
- **Herramientas existentes que reutilizo:** `trazo_laboratorio_acciones.py`, `screens_modules.c`, `platform_win32.c` (`plat_start_tool`/`plat_run_tool`), `trazo_ui_status.py`, `build_win.py`.
- **¿Usa relieve/hull/marcas/referencias de la elfa?** No.
- **Integración en el generador:** interfaz más simple para el usuario; el mantenimiento derivado queda en worker oculto y las decisiones del usuario se conservan.
- **Marcas 2D — prioridad y estado:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_BASE_ANATOMICA`

## Pedido literal del usuario

> revisa la aplicacion para ver que hay que dejar en segundo plano y quitar los botones

## Clasificación de botones de Módulos

### A. Mantenimiento derivado → segundo plano automático; retirar botón

- Cabecera: «Solver restringido» (solver técnico experimental, no decisión de producto), «Actualizar datos».
- Calibración: «Autoverificar retícula 3D (local)» y «Medir volumen por regiones (local)» son investigación pesada sobre el checkpoint de escultura, no mantenimiento derivado; pertenecen al grupo C.
- Perchance: «Actualizar estado» (el refresco pasa a ser automático).
- T3-RGB: «Regenerar informe local» (el informe entra en la cadena automática).
- Tamaño: «Aplicar y renderizar» (se lanza automáticamente al guardar cambios).
- Laboratorio: «Cadena de laboratorio», «Ajustar pose 07», «CP2: rígido 07», «CP2 articulado v1», «Fusión RGB + informe», «Wireframe mesh», «R6 pliegue», «Analizar referencias (launcher)», «Perspectiva 07», «Propuesta forma». No todas se ejecutarán solas (ver C); todas salen de la barra de botones.

### B. Decisión del usuario o navegación → se conservan

- Pestañas del hub, «Abrir módulo» del Resumen, «Ver…», «Abrir…», «Carpeta», enlaces de evidencia de Laboratorio y Calibración.
- Tamaño: «Guardar cambio», «Base T3», «Cargar S0b sintético», «Abrir estado JSON», «Ver render»; sliders.
- Perchance: editar consulta, «Guardar cambio», «Añadir nueva», «Quitar seleccionada», activar/desactivar, «Generar en cuarentena» y «Abrir Perchance»; son decisiones explícitas de contenido, no mantenimiento.
- Vista de pose: controles de zoom/rotación/opacidad, «Restablecer vista», «Guardar ajuste» y abrir visor HTML externo.
- Inicio conserva «Preparar/Actualizar base de referencias» como botón primario único de puesta en marcha.

### C. Investigación pesada → sin botón y sin auto-arranque

- CP1/CP2 y flujo de pose07, R6 pliegue, Wireframe mesh, Fusión RGB, launcher de referencias, retícula/volumen del checkpoint de escultura. No son actualizaciones derivadas rápidas ni necesarias para el flujo de edición; se retiran de la interfaz y siguen como CLI/legado. No se borran scripts ni resultados.

## Cambio

- Worker `mantenimiento`: lock de instancia y ejecución de la cadena derivada `simetria` (que encadena `progreso_forma`, `forward_completo`, `propuesta_forma`, `informe`, `review`).
- `scr_modules`: refresco periódico de estado en todas las pestañas y disparo único oculto del mantenimiento al entrar en Módulos, salvo selftest.
- Sólo quedan botones que abren resultados, navegan o representan una decisión explícita del usuario. El mantenimiento no tiene botón.

## Verificación

- [x] UI-1: revisada toda la pantalla Módulos (`screens_modules.c`). Quedan **45 llamadas `ui_button`** y todas son navegación/consulta de evidencia, control de vista o decisión del usuario. Inventario persistido en `docs/references/motor_proporciones/t3_rgb_v2/limpieza_ui_R1/REVISION_BOTONES.json`. Se retiraron **17 etiquetas de botón** de tareas automáticas o investigación pesada.
- [x] UI-2: `trazo_laboratorio_acciones.py mantenimiento` con lock `MANTENIMIENTO_AUTO.lock`; probado por CLI: salida0 en2,29 s, `auto_mantenimiento=TERMINADO_OK`, `auto_mantenimiento_returncode=0`, etapas hijas `progreso_forma:0, forward_completo:0, propuesta_forma:0, informe:0, review:0`. `scr_modules` lo lanza oculto una vez por sesión al entrar en Módulos y no lo hace si `TRAZO_SELFTEST` o `TRAZO_NO_AUTO_MAINT`.
- [x] UI-3: refresco de estado movido a `scr_modules`: cada1,2 s ejecuta `trazo_ui_status.py` y relee el estado, en cualquier pestaña. Retirados «Actualizar datos» y «Actualizar estado». La captura nativa final de Laboratorio muestra la acción automática recién terminada sin que se pulsara actualizar.
- [x] UI-4: retirados «Regenerar informe local», «Aplicar y renderizar», «Solver restringido», «Cadena de laboratorio», «Ajustar pose 07», «CP2: rígido 07», «CP2 articulado v1», «Fusión RGB + informe», «Wireframe mesh», «R6 pliegue», «Analizar referencias (launcher)», «Perspectiva 07» y «Propuesta forma». En T3-RGB quedan cuatro vistas de evidencia; en Laboratorio quedan «Ver render aplicado» y «Visor de pose 07» y los enlaces de evidencia; en Tamaño quedan cinco controles (incluido «Ver render»).
- [x] UI-5: verificación por código: `screens_modules.c` sólo conserva `plat_start_tool` para (a) generación Perchance explícita del usuario, (b) `aplicar` automático tras guardar, (c) abrir visor HTML externo y (d) `mantenimiento`. Retirados «Autoverificar retícula 3D (local)», «Medir volumen por regiones (local)» y los disparadores CP2/pose07/R6/wireframe/fusión/launcher. No se ejecutan esas investigaciones pesadas solas; la nota de Calibración lo explicita y los scripts siguen como CLI/legado.
- [x] UI-6: conservados pestañas, enlaces de evidencia, sliders, «Guardar cambio», «Base T3», «Cargar S0b sintético», «Abrir estado JSON», «Ver render», controles de vista y edición/generación Perchance. En `tab_tamano`, «Guardar cambio» ahora llama a `trazo_laboratorio_acciones.py aplicar` en segundo plano y muestra aviso; la conexión se verificó por compilación y revisión de código, no se lanzó un render Blender durante esta prueba de UI. Se retiró el botón separado «Aplicar y renderizar».
- [x] UI-7: app final `dist/AvatarTrainingSuite.exe` SHA `da87fc78bd0aba6d4537f0357c06419a29d17bd264de5cdcb730b351271ef9a3`; backup `build/AvatarTrainingSuite_pre_limpieza_botones_20261224.exe` SHA `4e5e9316…d246`; selftest **OK, 54 fotogramas**. Prueba CUA real: abierta la app final, se pulsó Módulos→Centro de módulos; sin pulsar ningún botón de mantenimiento, `LAB_ESTADO.json` pasó de inicio automático `01:37:48` a `01:40:45` UTC y de fin `01:37:51` a `01:40:47`; `auto_mantenimiento=TERMINADO_OK`, origen `app_modulos`, código0, hijas todas0. Se abrieron además Calibración, Perchance y Laboratorio con CUA (reactivando la ventana tras cada captura de escritorio) y se revisaron las pantallas sin los botones retirados. Capturas: `docs/media/ui/20261224_modules_resumen_mantenimiento_auto.png`, `20261224_modules_lab_mantenimiento_auto.png`, `20261224_modules_cal_sin_botones.png`, `20261224_modules_perchance_sin_actualizar.png`, y previews finales `20261224_modules_t3rgb_sin_botones.png`, `20261224_modules_tamano_sin_botones.png`, `20261224_modules_lab_sin_botones.png`. La instancia de prueba se cerró.

## Resultado y decisión

- **Porcentaje de éxito medido:** 7/7 técnicos =100%.
- **Lectura:** el mantenimiento derivado se actualiza en segundo plano (estado, simetría, progreso de forma, forward, propuesta, informe y revisión) y ya no necesita botones. La edición y las decisiones de contenido siguen en manos del usuario. No se validó precisión ni se modificó la malla; T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Pendiente verificado:** la conexión Guardar→aplicar está compilada pero no se ejecutó un render Blender desde el botón en esta prueba; queda para una prueba de render real cuando corresponda.

## Registro de alcance

- Capa `BASE_ANATOMICA`: cambio de interfaz y orquestación de tareas derivadas; no modifica malla, no aplica dosis, no valida el activo.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
