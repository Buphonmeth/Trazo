# Reporte de pasada — 2026-12-22 — Integración nativa de Módulos en una UI coherente

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T4` — integración nativa de la base y sus módulos en la app (interfaz; sin abrir exportación 3D).
- **Fase del PLAN_PRODUCTO:** `2` — base editable e integrada en el generador.
- **Historia de usuario:** «Ya construimos wireframes, mallas, anotaciones, calibración, prueba 3D y Perchance; falta integrar todos los módulos a la aplicación en una UI coherente. Quiero verlos, abrirlos y operar la configuración de consultas desde la app sin perder el estado bloqueado de la base.»
- **Entrega verificable:** nueva pantalla nativa `SC_MODULES` accesible desde una entrada de navegación "Módulos" (Inicio conserva su único botón primario); hub con pestañas Resumen / Referencias / Mallas / Calibración / Prueba 3D / Perchance; datos reales desde `docs/references/UI_MODULES_STATUS.txt` generado por `tools/trazo_ui_status.py`; botones que abren TrazoReview, planes, overlays, CSV de anotaciones, informe/registro de calibración, preview/GLB/manifiesto del modelo prueba y archivos de Perchance; editor de consultas Perchance dentro de la app (seleccionar, editar texto, guardar, añadir nueva, quitar, activar/desactivar, generar y abrir carpeta) llamando al CLI existente, con refresco de estado. UI con aviso de bloqueo global y etiquetas claras de módulos no aprobados.
- **Prueba de aceptación (casos definidos antes de probar):** **8 casos**:
  C1 existe navegación "Módulos" y `SC_MODULES`; Inicio conserva un solo botón primario;
  C2 el hub muestra 6 pestañas y datos reales (no placeholders) de todos los módulos, con el gate global bloqueado visible;
  C3 Referencias permite abrir TrazoReview y REFERENCE_DB (y muestra 12/12, 16 paneles);
  C4 Mallas/Calibración/Prueba 3D muestran las cifras reales y permiten abrir sus artefactos (planes, overlays, anotaciones, informe, GLB);
  C5 la pestaña Perchance muestra las 8 consultas, el editor y las acciones; la app integra add/edit/remove/enable/disable/run por el CLI existente;
  C6 la edición de consultas desde la app se prueba (al menos un cambio real y restauración) y el estado refresca; sin romper la cuarentena;
  C7 la compilación nativa pasa; selftest 54 fotogramas y preview de las 6 vistas; no hay regresiones de Inicio; el bloqueo de Personaje 3D y export siguen;
  C8 `check_scope`, tests 65; `measurement_fit=false`, R7 0, T8 bloqueado; documentación estado/bitácora/protocolo §19 actualizada.
  Éxito alto ≥90 % (8/8). Si la prueba de ratón real no puede hacerse por CUA, se declara el límite y no se finge.
- **Prueba en la app nativa:** pantalla/menú `SC_MODULES` accesible desde la barra “Módulos” y desde sus controles; acción: cambiar de pestaña, abrir artefactos y editar/añadir/quitar consultas Perchance con controles nativos; cambio: la UI refleja los datos reales y guarda los cambios de consultas; evidencia: capturas nativas de las 6 vistas, selftest y compilación, más prueba de clic real por CUA si está disponible. La app arranca en Inicio con el botón único y el bloqueo de Personaje 3D continúa.
- **Método de medición de precisión:** no mide nuevas imágenes; muestra los registros existentes (DB, wireframe/dense/topo, calibración §21, modelo prueba, Perchance §22). Se validará que las cifras de la UI coincidan con sus JSON de fuente.
- **Medidas de la base:** `measurement_fit=false`; R1–R6 no validados; R7 0 aplicadas; T8 bloqueado. Esta pasada no cambia esos gates ni la base.
- **Herramientas que reutiliza:** `tools/trazo_ui_status.py` nuevo (resumen para la UI), `tools/trazo_perchance.py` existente (consultas), C/Win32 `ui.c`, `widgets.c`, `menu.c`, `platform_win32.c`, `screens_home.c` como referencia de estilo.
- **Integración en el generador:** la pantalla `SC_MODULES` queda dentro de la app nativa y enlaza todos los entregables ya construidos; no es una página externa ni un CLI separado.
- **Marcas 2D — prioridad y estado:** R7 sin cambios: 368 233 px inventariados, 0 aplicadas.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 8 casos; ≥90 % (8/8).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`PROTOTIPO_INTEGRADO_UI_MODULES / 7 de 8` — compilación, selftest y previews OK; prueba de ratón real pendiente por `WINDOW_CHANGED` de CUA; no declarado suficiente PRODUCTO.

## Pedido literal

> «falta integrar todos los modulos a la aplicacion y hacerlo en un UI coherente»

## Cambio único

- Nueva pantalla Módulos y estado de UI; navegación, tarjetas de módulos, enlaces de artefactos y editor de consultas Perchance. No se desbloquea el personaje 3D ni la exportación.

## Resultado

## Resultado

- **C1** true: `SC_MODULES` existe; accesible desde barra superior “Módulos” (menú) y barra de áreas “Módulos”; Atrás vuelve a Inicio. Inicio conserva un único botón primario y se verificó su preview actualizado (`docs/media/ui/20261222_home.png`).
- **C2** true: hub con 6 pestañas y datos reales desde `docs/references/UI_MODULES_STATUS.txt` generado por `tools/trazo_ui_status.py` (68 campos). Resumen muestra gate BLOQUEADO_POR_MEDIDAS, 12/12 imágenes, 16 paneles, 64 candidatos, wireframe 16/16, 84 672 grid, 114 944 vértices/177 642 triángulos, 24 vistas .9926, hull 108 300 triángulos y 8 consultas Perchance.
- **C3** true: Referencias muestra 12/12 imágenes, 16 paneles, 64 candidatos, IA local sin Internet, R1–R6 no validados/R7 0 y tres botones para abrir TrazoReview, REFERENCE_DB.json y carpeta de revisión.
- **C4** true: Mallas tiene tarjetas para v1 (16/16 paneles, 13–23 landmarks, 8–12/12 segmentos, 21 bandas), densa v2 (84 672 grid, 43 336 contorno, 84 348 aristas) y topológica v3.1 (114 944 vértices, 177 642 triángulos, 294 140 aristas, 55 354 borde, 114 944 anotaciones PASS) con botones a overlay/plan/medidas/anotaciones/carpetas. Calibración muestra 24 vistas, IoU .9926, MAE 1.070 px, frontal 2.418 px y sagital 13.148 px NO FIABLE, con botones a preview/informe/registro/CSV. Prueba 3D muestra hull 54 152 v/108 300 triángulos/0 borde/no-manifold, NO APROBADO, con botones a preview/GLB/manifiesto/informe. Cifras verificadas contra JSON fuente durante la generación del resumen.
- **C5** true: pestaña Perchance muestra 8 consultas [ON/OFF], selección y campo de edición nativo; botones Guardar cambio, Añadir nueva, Quitar seleccionada, Desactivar/Activar, Generar en cuarentena, Abrir Perchance, Abrir JSON, Abrir carpeta, Actualizar estado, integrados con `trazo_perchance.py`; `plat_start_tool` se usa para generar. Estado real: 8 activas, 2 candidatos en cuarentena, 0 canónicos, 0 medidos.
- **C6** **NO completado**: las acciones están cableadas y el CLI de consultas fue probado antes (add/edit/remove/enable/disable) sobre copia y `run q003` generó 2 imágenes reales; pero no se pudo ejecutar un clic/cambio real *desde la UI nativa*. CUA falló con `WINDOW_CHANGED` repetido al capturar la ventana; el árbol de accesibilidad solo expone la barra de título; la entrada de sistema está desactivada. Se cerró la instancia de prueba. No se declara verificado el clic real ni se finge la restauración.
- **C7** true: compilación nativa OK (app 691 KiB), selftest **54 fotogramas OK**, tests **TODO OK** (65), previews de las seis vistas más Inicio guardadas como PNG en `docs/media/ui/20261222_modules.png`, `20261222_modules_refs.png`, `20261222_modules_mesh.png`, `20261222_modules_cal.png`, `20261222_modules_3d.png`, `20261222_modules_perchance.png` y `20261222_home.png`. Se corrigieron corte de textos, glifos ausentes (`[ON]/[OFF]`, flechas ASCII) y un `snprintf` inseguro durante la revisión. Personaje 3D/export siguen bloqueados.
- **C8** true: `check_scope` PASA; `trazo_ui_status.py` compila y generó 68 campos; worker actualizado para regenerar el resumen; `measurement_fit=false`, R1–R6 sin validar, R7 0, T8 bloqueado. `dist/AvatarTrainingSuite.exe` reemplazado por la copia del hub (SHA-256 `8dc8c9d400012a8e31c6c51ab06164deccc475737885e9f9d05e9de62099d3c9`, previa comprobación de que no había instancia en uso); copia `dist/AvatarTrainingSuite_modules.exe` idéntica.
- **Resultado 7/8 = 87,5 %**, por debajo del umbral 90 % definido: **PROTOTIPO_INTEGRADO_UI_MODULES / NO SUFICIENTE PRODUCTO** hasta una prueba de interacción real. No es un fallo detectado en la app, es una limitación de verificación CUA; no se oculta.

