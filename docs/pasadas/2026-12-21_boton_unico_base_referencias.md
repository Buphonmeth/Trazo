# Reporte de pasada — 2026-12-21 — Un solo botón para alimentar la base de referencias

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T4` — flujo de referencias y entrada de la app; admisión T1.
- **Fase del PLAN_PRODUCTO:** `2` — base editable e integrada / interfaz comprensible.
- **Historia de usuario / objetivo anatómico:** «No entiendo la diferencia entre tres herramientas. Quiero abrir la app, pulsar un solo botón y que ella recoja las imágenes de todas las referencias locales, las procese en local sin Internet y genere la base de datos que usaremos para corregir el modelo.»
- **Entrega verificable:** Inicio con **un único botón primario “Preparar base de referencias”**; eliminadas las tres tarjetas y el menú Herramientas/atajos visibles; `trazo_reference_db.py` escanea todas las imágenes de `docs/references/imagenes`, ejecuta TrazoIntake adaptativo local en cada una, escribe progreso y genera `docs/references/reference_database/REFERENCE_DB.json`, `REFERENCE_DB.sqlite`, estado y reporte; botón nativo `plat_prepare_reference_db` lanza el worker local asíncrono; Inicio muestra progreso/resultado; TrazoReview se regenera.
- **Prueba de aceptación (casos definidos antes de probar):** **8 casos**:
  C1 Inicio tiene un solo botón primario y no muestra las tres herramientas/tarjetas/menú Herramientas;
  C2 el worker descubre **todas** las imágenes de `docs/references/imagenes` (12 actualmente) y las procesa con IA local ONNX + calibración adaptativa, sin Internet;
  C3 genera una base única JSON y SQLite con referencias, paneles, máscaras cruda/elegida, candidatos, layout y estado; 
  C4 escribe progreso legible y estado final; Inicio muestra procesando/completado y total;
  C5 el botón nativo lanza el worker en segundo plano (no bloquea la UI) y evita carreras con lock; 
  C6 reejecutar continúa/reutiliza entradas existentes sin duplicar y registra fallos reales si los hay;
  C7 las 12 referencias quedan medidas; TrazoReview se regenera y las herramientas existentes (TrazoFit) pueden consumir las máscaras; no se toca la malla ni R7;
  C8 build, 65 tests, selftest 54 y `check_scope` PASA; `measurement_fit` sigue false y T8 bloqueado.
  Éxito alto ≥90 % (8/8).
- **Prueba en la app nativa:** build `--app --preview`; captura Inicio con un solo botón; estado leído de archivo real; si principal está ocupado se compila copia alterna; ratón real pendiente por CUA y se declara.
- **Método de medición de precisión:** cada imagen se admite por TrazoIntake adaptativo (BiRefNet ONNX local CPU, candidatos raw/GrabCut r4/r6/r8, elección por borde/área, perfil local compartido); por panel se guardan crudo/elegido, bbox, foreground y 21 bandas. Sin red.
- **Medidas de la base:** base bloqueada por `measurement_fit=false`; R1–R6 no validados y R7 0 aplicadas. La base de datos de referencias no es validación de la malla ni aprobación de producto.
- **Marcas 2D — prioridad y estado:** R7 sin cambios: 368 233 px inventariados, 0 aplicadas. No se aplican marcas en esta pasada.
- **Herramientas existentes que reutilizo:** TrazoIntake adaptativo, BiRefNet ONNX local, TrazoMeasure nativo, `plat_start_tool`, `plat_open_folder`, `plat_open_project_doc`, TrazoReview.
- **Integración en el generador (obligatoria):** un solo botón de usuario alimenta y regenera la base de datos de referencias locales que usarán las siguientes correcciones de base.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 8 casos; umbral ≥90 % (8/8).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`BASE_REFERENCIAS_UN_BOTON / 8 de 8` — Inicio con un solo botón; 12/12 imágenes admitidas; REFERENCE_DB JSON+SQLite generada; TrazoReview regenerada.

## Pedido literal

> «sigue el protocolo para todo la ui esta muy compleja, el usuario pide que la aplicacion se alimente de las imagenes de referencia en un proceso lineal con un solo boton ya que no se entiende cual es la diferencia de las tres herramientas. usa las imagenes de todas las referencias para ir alimentando la base de datos que debe generar la aplicacion y arregla lo que veas que no hace bien»

## Cambio único

- Proceso lineal de un botón que recorre todas las imágenes de referencia, las admite localmente y genera la base de datos persistente de referencias; retirada la elección de herramientas. No se reentrena IA, no se descarga nada, no se toca la malla.

## Resultado

## Resultado

- **C1** true: Inicio final (`docs/media/ui/inicio_un_boton_completado_20261221.png`) solo tiene un botón primario **“Actualizar base de referencias”**; sin tarjetas ni menú Herramientas; barra solo Inicio/Ayuda; TABS solo Inicio. En estado pendiente el botón sería “Preparar base de referencias”. Ya no hay tres herramientas que elegir.
- **C2** true: `tools/trazo_reference_db.py` escaneó recursivamente `docs/references/imagenes`; encontró **12 imágenes**: 8 poses sin ropa, azul, rosa, giro tres vistas, retícula tres vistas. Todas pasaron TrazoIntake adaptativo local (BiRefNet ONNX CPU + GrabCut r4/r6/r8), sin Internet. 0 fallos.
- **C3** true: generados `docs/references/reference_database/REFERENCE_DB.json` y `REFERENCE_DB.sqlite`. JSON: **12/12 admitted, 0 failed, 16 paneles, 64 candidatos**. SQLite: `ref_items=12`, `panels=16`, `candidate_scores=64`; cada panel tiene `chosen_mask` y `raw_mask`. Perfil adaptativo: `processed_images=12`, preferido `grabcut_borde_r8`; elecciones por panel: r8 12, r6 2, crudo IA 2 (donde refinar no mejoró).
- **C4** true: progreso real `DB_BUILD_STATUS.txt/.json`: durante la ejecución Inicio mostró “Preparando...” con barra y `1/12`…`3/12`; al terminar mostró **“Base de referencias lista · 12/12 imágenes admitidas y medidas localmente”** y botón de actualización. Capturas `docs/media/ui/inicio_un_boton_procesando_20261221.png` (running) y `inicio_un_boton_completado_20261221.png`.
- **C5** true: `plat_prepare_reference_db()` añadido a platform.h/platform_win32.c/host; Inicio llama a `plat_start_tool("trazo\\tools\\trazo_reference_db.py")` asíncrono. Worker con lock: segunda ejecución simultánea devolvió `REFERENCE_DB_ALREADY_RUNNING` y exit 3; no duplicó proceso.
- **C6** true: reejecución tras corregir el esquema SQLite detectó las **12 como EXISTING**, no reprocesó máscaras ni duplicó el registro; luego reconstruyó DB y review correctamente. Primer intento falló al crear tabla SQLite `references` (palabra reservada); se corrigió a `ref_items` y se verificó con consultas reales. El error quedó detectado por el propio estado; no se ocultó.
- **C7** true: TrazoReview se regeneró dos veces; la sección `admisiones` muestra las 12 entradas con candidatos elegidos y enlace relativo correcto. Las máscaras son BMP consumibles por TrazoFit (prueba previa de autocontrol con admisión azul: IoU 1.0, calidad ALTA). No se tocaron malla/GLB/R7. 
- **C8** true: build `dist/AvatarTrainingSuite_boton_unico.exe` **OK** (661 KiB) y `dist/AvatarTrainingSuite.exe` reemplazado por esa copia (SHA-256 `f0d673f1…`); **65 tests OK**, **selftest 54 OK**, `trazo_intake`/`trazo_reference_db`/review compilan, `check_scope` PASA. `measurement_fit` sigue false; R7 0 aplicadas; T8 bloqueado. La prueba con clic real en ventana sigue pendiente por CUA y se declara.
- **Resultado 8/8 = 100 %** de la pasada. La app ya genera la base de datos de todas las imágenes locales con un botón y sin Internet. La siguiente tarea es usar esa base para corregir/validar la malla (R1–R6/R7), no seguir ampliando UI.
