# Reporte de pasada — 2027-01-02 — App nativa: rendimiento, rutas y botón falso del catálogo

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3` (app nativa; pantallas, UI y render software). Es una corrección de la app, no una herramienta Tn nueva.
- **Fase del PLAN_PRODUCTO:** `4` — comprobación externa.
- **Historia de usuario / objetivo:** el usuario informa de que «la mayoría de la aplicación tiene funciones que no ejecutan nada, otras que no llevan a la carpeta que dicen y es super lenta». Se investiga y corrige la causa medida.
- **Entrega verificable:** fuentes corregidas y app instalada en `dist/AvatarTrainingSuite.exe` SHA-256 `D29FFB6A1469E765870865B053C7E10D57FF2C5699EFC8C8AFF5CCC1BA40E42B`; build GCC directo; autotest de 54 fotogramas PASS; mediciones de CPU y de render por fotograma.
- **Prueba de aceptación (definida antes de probar):** (1) compila con GCC sin errores; (2) autotest de 54 fotogramas PASS sin regresión; (3) se mide el costo real por fotograma y el CPU en reposo antes y después; (4) la apertura de archivos/carpetas comprueba existencia antes de declarar éxito; (5) el botón que no guardaba nada deja de prometer esa acción; (6) no se tocan modelo, atlas ni R7. **Se cumplen 1–6 en la medida en que se puede medir sin clic CUA real; el clic real de la interfaz no se pudo verificar (ver límites).**
- **Prueba en la app nativa:** autotest ejecutado sobre el exe instalado en `dist` (oculto, `TRAZO_SELFTEST=1`): `selftest OK: 54 fotogramas, 1520x1000`, 12,10 s. **No se verificó clic CUA real**: la captura de la app falló con `WINDOW_CHANGED` en dos intentos y el binario nuevo pidió aprobación CUA que no llegó. No se declara la app «suficiente producto».
- **Método:** GCC directo con la misma lista de fuentes de `tools/build_win.py` (sin ejecutar Python), `windres` para el icono/recursos; perfilador temporal en `build/main_profile.c`; medición Windows de CPU del proceso; autotest oculto del propio exe.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 históricos retirados; R7 0/368233. No se tocó R7.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No en esta pasada.
- **Integración en el generador:** cambios en el ejecutable real instalado. La integración de las semillas de pose en la app sigue pendiente; esta pasada no la conecta.
- **Marcas 2D — prioridad y estado:** no se horneó ref04; R7 0/368233.
- **Resultado de la puerta:** **NO PASA como PRODUCTO** por falta de verificación de clic real en la app nativa; las correcciones de rendimiento y las comprobaciones de rutas sí están medidas y el autotest pasa. No se ejecutó `tools/check_scope.py` por la prohibición de Python externo.

## Estado en una línea

`RENDIMIENTO CORREGIDO Y MEDIDO; SIN CLIC CUA REAL` — render de 162,77 ms → 6,99 ms por fotograma; CPU en reposo 0,88 → 0,019 núcleos; app instalada `D29FFB6A…`; quedan llamadas síncronas a Python y funciones/pendientes de producto.

## Causas encontradas

1. **Rasterizado software sin ruta rápida.** En una pantalla estática (Inicio), el perfilador midió durante 30 fotogramas: `update=0,002 ms`, `render=162,770 ms`, `present=0,194 ms` (~6 fps). Cada triángulo —incluido el fondo plano de pantalla completa y las tarjetas— interpolaba UV/color por píxel y llamaba a `powf(a,0.5)` en cada píxel al muestrear la fuente. Además, `app_render` repintaba un fondo `C_BG` que `gfx_begin` ya había limpiado con el mismo color.
2. **CPU en reposo de la app instalada:** 4.422 ms de CPU en 5.028 ms de pared = **0,88 núcleos** en la pantalla de Inicio. El bucle principal redibujaba todos los fotogramas aunque no hubiera entrada, animación ni cambio de estado.
3. **Módulos ejecutaba Python síncrono cada 1,2 s.** En `screens_modules.c`, el sondeo periódico llamaba a `mod_refresh()` (ejecuta `trazo_ui_status.py` de forma bloqueante) renovando estado, no sólo leyendo el archivo. Eso congela la UI de forma recurrente mientras se está en Módulos.
4. **Botón falso confirmado:** en `screens_catalog.c`, «Usar como referencia de ropa» sólo mostraba el toast «Look guardado como referencia para nuevas prendas»; no guardaba nada. El propio plan dice que el catálogo es referencia visual y no viste la malla.
5. **Rutas:** se comprobaron todos los destinos literales de los botones `open_doc`/`open_folder`/`plat_open_project_doc` (review, wireframes, export result, jiggle, Perchance, medidas, informes, etc.) y **todos existen** en la raíz del proyecto; las salidas de los scripts externos (`exports/resultado_t3`, `exports/jiggle_ligero`, `refs_privadas/3d`, `refs_privadas/perchance`, `docs/.../local_intake`) coinciden con las carpetas que abre la app. No se encontró un botón con ruta incorrecta en el código; sí se añadió comprobación de existencia para no devolver éxito falso. El mensaje del paquete 3D decía `refs_privadas\3d\…` sin el `..\` real; se corrigió a `..\refs_privadas\3d\…`.
6. **Otros no-op / código muerto localizados, no corregidos:**
   - `human3d.c:689` declara `h3d_export_glb` como placeholder que imprime `TODO`; no está llamado por el flujo activo.
   - `menu.c` define menús antiguos (`FILE_ITEMS`, `VIEW_ITEMS`, `THREE_D_ITEMS`, etc.) que no están en `MENUS` y no son accesibles en la barra actual; `M_VIEW_3D` y `M_3D_CHAR` sólo muestran toast. El compilador avisa de que esas tablas no se usan.
   - Quedan acciones que llaman a herramientas externas de forma síncrona (`plat_run_tool` espera hasta 600 s); por ejemplo exportar resultado/jiggle, «Actualizar vista» de Personaje 3D y acciones de medición/comparación heredadas. No se convirtieron a segundo plano en esta pasada.
   - Módulos arranca `trazo_laboratorio_acciones.py mantenimiento` en segundo plano al entrar por primera vez; en el registro `LAB_ESTADO.json` hay una cadena `aplicar` de ~5 minutos (`jiggle_ligero` 17,94 s, `orbitas` 88,03 s, `jiggle_periodico` 15,19 s, `animacion_giratoria` 110,19 s). El mantenimiento automático no se quitó; puede cargar CPU/disco aunque no bloquee el bucle de UI.

## Cambios aplicados

- **`app/src/main/c/main_win32.c`**:
  - `app_busy_animation` (línea 68) concentra las animaciones que deben recibir fotogramas: splash, toast, esperas AI/ONNX, búsqueda de refs, giro de malla, exportación de ficha/temporizador y pantallas con figura animada (`SC_STUDIO`, `SC_AI`, `SC_DIVERSITY`, `SC_GALLERY`, `SC_METHOD`, `SC_REVIEW`, `SC_AVATAR2D`).
  - El bucle (285–322) redibuja si la pantalla está animada, si llegó un mensaje, durante 0,35 s tras la última entrada o por latido de estado cada 0,5 s. En reposo no llama a `app_update`/`app_render`/`present`; sólo bombea mensajes y duerme 8 ms.
  - `WM_PAINT` se valida y `WM_ERASEBKGND` se ignora para no pintar fondo del sistema; el usuario sigue recibiendo redibujado inmediato al descubrir la ventana.
  - El autotest no cambia: sigue recorriendo sus 54 fotogramas.
- **`app/src/main/c/gfx_soft.c` / `gfx.h`**:
  - Ruta rápida para triángulos de color plano y UV constante (fondos, tarjetas, bordes, arcos): un solo muestreo de textura por triángulo, escritura directa si es opaco, `blend_px` sólo con alfa si procede. Sin interpolación de color/UV ni `powf` por píxel.
  - `1/área` se calcula una vez y `w2 = 1 - w0 - w1`; se eliminan divisiones por píxel.
  - `sample_alpha` usa `sqrtf(a)` en lugar de `powf(a,0.5)` (mismo resultado para a>=0).
  - `gfx_get_clear_color()` nuevo para no repintar el fondo si el color de limpieza ya es `C_BG`.
- **`app/src/main/c/app.c`**:
  - Solo se rellena el fondo a pantalla completa si el color de limpieza no es `C_BG`; evita 1,52 M de píxeles repetidos por fotograma en la app.
  - Mensaje del paquete 3D corregido a `..\refs_privadas\3d\…`.
- **`app/src/main/c/screens_modules.c`**:
  - Eliminado el bloque que cada 1,2 s ejecutaba `mod_refresh()` síncrono; queda la lectura barata del estado (`mod_read`, ya cada 0,2 s). El mantenimiento en segundo plano sigue lanzándose una vez.
- **`app/src/main/c/platform_win32.c`**:
  - `plat_open_file` comprueba que archivos/carpetas existan (excepto URLs http/https) antes de `ShellExecute`; `plat_open_folder` exige que exista y sea directorio. Si no, la app muestra el error en vez de un éxito falso.
- **`app/src/main/c/screens_catalog.c`**:
  - Retirado el botón «Usar como referencia de ropa» y su toast falso; se sustituye por una nota «Sólo referencia visual · no modifica tu personaje». El texto de la cabecera ya no dice «Selecciona un look para tu tienda».
- **App instalada:** `dist/AvatarTrainingSuite.exe` SHA-256 `D29FFB6A1469E765870865B053C7E10D57FF2C5699EFC8C8AFF5CCC1BA40E42B`. Respaldo de la anterior `5D211EF5…`: `dist/AvatarTrainingSuite.exe.viejo70-20270102`; respaldo de la intermedia `F8958240…`: `dist/AvatarTrainingSuite.exe.viejo71-20270102`.

## Verificación y mediciones

- **Compilación GCC directa:** RC0 en todas las builds; sin errores. Los warnings existentes son de código previo (variables/menús no usados, etc.); no hay errores nuevos.
- **Perfil de fotogramas (Inicio, 30 fotogramas, `build/main_profile.c`):**

```text
ANTES:    FRAME_PROFILE frames=30 update_ms=0.002 render_ms=162.770 present_ms=0.194
DESPUÉS:  FRAME_PROFILE frames=30 update_ms=0.002 render_ms=6.987   present_ms=0.183
```

  Unas **23 veces** menos tiempo de render.
- **CPU en reposo (proceso real, ventana abierta):**
  - App instalada anterior `5D211EF5…`: `4422 ms CPU / 5028 ms pared = 0,88 núcleos`.
  - Build optimizada `F8958240…` (mismo render; la final sólo cambia el texto del catálogo): `94 ms CPU / 5016 ms pared = 0,019 núcleos` (**~46 veces menos**).
- **Autotest (54 fotogramas, PASS):**
  - Fuente actual con el bucle/rasterizador anteriores: 28,13 s.
  - Build final `D29FFB6A…`: 13,90 s.
  - Instalada final `dist/AvatarTrainingSuite.exe`: 12,10 s. El autotest no cambia su guion; se acelera el render.
- **Modelo, atlas, R7:** sin cambios; R7 0/368233; `measurement_fit=false`; T3 NO APROBADO.

## Límites y pendientes

- **No verificado con clic CUA real.** La captura de la ventana de la app devolvió `WINDOW_CHANGED` dos veces y no se reintentó; el binario nuevo pidió aprobación CUA y no llegó. Las mejoras están medidas en el ejecutable real y el autotest pasa, pero no se probó a mano cada botón. No se declara suficiente producto.
- **No se corrigieron todas las funciones que no hacen nada.** Se confirmó y retiró un botón falso del catálogo; `human3d.c` GLB y los menús antiguos de `menu.c` son código muerto/no accesible. Las pantallas activas tienen muchos botones que abren documentos o lanzan herramientas; no todos se auditaron uno a uno. Si queda un botón concreto que no hace lo que dice, hace falta nombrarlo para reproducirlo.
- **Llamadas síncronas a Python siguen existiendo** en acciones concretas (exportar resultado, jiggle, actualizar Personaje 3D, medir/comparar). Pueden congelar la ventana mientras corren; no se convirtieron en esta pasada.
- **Mantenimiento automático de Módulos:** sigue lanzando la cadena de laboratorio en segundo plano; puede seguir explicando picos de CPU/disco tras entrar en Módulos. No se desactivó.
- **No se encontró ruta incorrecta**: los destinos literales de los botones existen y las salidas de las herramientas coinciden con las carpetas que se abren. La nueva comprobación convierte un posible fallo silencioso en un mensaje de error; si el usuario ve una carpeta distinta, falta identificar el botón exacto.
- **Rutas absolutas heredadas:** las herramientas externas usan rutas fijas a `C:\Users\Jesus\Documents\deepseek-harness\default-workspace` y al Python del entorno; esto no es portable y no se cambió.

## Evidencia

- `app/src/main/c/main_win32.c` SHA-256 `F02E0122F3EE1CCA51C90ECC652FEFE14F3FC0956D52E3040029DC55A16085C4`.
- `app/src/main/c/gfx_soft.c` SHA-256 `030821D07DEB7A91405841ED00B7CBD16BCAB0D604C5784949E37B935A664AF1`.
- `app/src/main/c/gfx.h` SHA-256 `1B659269D5E3AA072AA0E8B161057A98500242D9005459F74929F82CBA6D4CA6`.
- `app/src/main/c/app.c` SHA-256 `FE919292FD9E5EFB21D767CBB25CA90EF1F79558B8438CB76CACE668247DC72E`.
- `app/src/main/c/screens_modules.c` SHA-256 `844A63BD1DE0695CEF890ADE572E64CE0D690FC1E6B619DC075E6774EF88F225`.
- `app/src/main/c/platform_win32.c` SHA-256 `ADED126F9DEC8795684B4E0ECE80AE949D399FF82496DC3FC22C7F0E0910A6CC`.
- `app/src/main/c/screens_catalog.c` SHA-256 `78039BE2B7D9476B648C543DFBE59DE4006A027661FF85C36E4DAC96D1EBA3C7`.
- App instalada: SHA-256 `D29FFB6A1469E765870865B053C7E10D57FF2C5699EFC8C8AFF5CCC1BA40E42B` (1.101.472 B).
- Builds/logs: `build/ATS_profile.exe`, `build/ATS_perf2.exe`, `build/ATS_perf3.exe`, `build/build_profile.log`, `build/build_perf3.log`; respaldos de fuentes en `build/backup_app_perf_20270102/`.

## Registro de alcance

- Capa PRODUCTO: corrección de rendimiento y de apertura de rutas en la app nativa; retirada de un botón falso.
- Activo reutilizable: bucle de render con latido y animaciones explícitas; ruta rápida de triángulos planos; comprobación de existencia antes de abrir archivos/carpetas.
- ¿Se abandonó alguna parte necesaria del flujo? No; pero la auditoría funcional completa de botones y la conversión de herramientas externas a segundo plano quedan pendientes. No se declara la app terminada ni aprobada.
