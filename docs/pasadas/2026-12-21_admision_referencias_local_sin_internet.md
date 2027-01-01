# Reporte de pasada — 2026-12-21 — Admisión local de referencias (IA local, sin Internet) e integración en la app

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T4` — Estado del personaje/visor y flujo de referencias en la app; reutiliza medición T1 nativa.
- **Fase del PLAN_PRODUCTO:** `2` — base editable e integrada / interfaz comprensible.
- **Historia de usuario / objetivo anatómico:** «Quiero alimentar la aplicación con una imagen de referencia local y que la procese en mi PC (IA local permitida, nunca IA por Internet), guarde la imagen, la máscara y las medidas en un registro reutilizable, separando paneles si es un triptych, para usar esos datos después en la corrección de la base.»
- **Entrega verificable:** `tools/trazo_intake.py` (admisión local: copia intacta + hash, máscara local BiRefNet ONNX vía TrazoMeasure, detección/separación de paneles, medidas bbox/altura/ancho/foreground/21 bandas, JSON y registro `docs/references/local_intake/INTAKE_REGISTRY.json`); botón nativo “Procesar referencia local” en Inicio y Herramientas; `plat_measure_reference_local` (selecciona imagen local, ejecuta el script sin red y abre carpeta de resultados); TrazoReview muestra las admisiones; documentación de lo que faltaba y de que IA local≠Internet.
- **Prueba de aceptación (casos definidos antes de probar):** **8 casos**:
  C1 diagnóstico del flujo viejo documentado (sobrescribe last_mask/last_measure, no archiva/hash/registro, no separa triptych, llamada IA local actual no persiste);
  C2 `trazo_intake.py` procesa una imagen local de una figura y una de tres figuras, usando solo BinRefNet ONNX local y utilidades Python locales; cero llamadas de red;
  C3 autodetección/separación de paneles correcta (1 panel vs 3 paneles) y mediciones por panel guardadas;
  C4 salida persistente: original intacto + hash, máscaras, JSON de medidas, registro; reejecución no duplica entradas;
  C5 la app nativa muestra el botón y el menú actualizado; `plat_measure_reference_local` conecta selector local→script→carpeta, con preview/build;
  C6 los datos son consumibles por las herramientas locales posteriores (TrazoFit/TrazoCompare pueden leer la máscara; TrazoReview lista la admisión);
  C7 protocolo/estado/documentación reflejan IA local permitida y cero Internet; no se desbloquea `measurement_fit` ni R7;
  C8 build, 65 tests, selftest 54 y `check_scope` PASA; ratón real pendiente por CUA.
  Éxito alto ≥90 % (8/8).
- **Prueba en la app nativa:** `build_win.py --app --preview` (copia alterna si el exe principal está en uso); `preview.exe home` y `preview.exe menu_tools`; pruebas/selftest. Ratón real en ventana sigue pendiente por falta de consentimiento CUA y se declara.
- **Método de medición de precisión:** por panel: segmentación local BiRefNet ONNX (CPU) vía TrazoMeasure con parámetros fijos; se guarda fuente+máscara+SHA; se miden foreground, bbox, altura, ancho, centroide, fila de ancho máximo y 21 bandas; no se promete 3D. IA local, sin descargas ni servicios online.
- **Medidas de la base:** base actual sigue `BLOQUEADO_POR_MEDIDAS`; `measurement_fit=false`, R1–R6 no validados, R7 0 aplicadas. Esta pasada no la valida ni la desbloquea; sus entradas quedarán como referencias locales para las siguientes correcciones.
- **Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** La admisión puede procesar nuevas imágenes del usuario y las que ya estén en `docs/references/imagenes`; no cambia la base ni sustituye R7.
- **Integración en el generador (obligatoria):** la app incorpora el flujo de alimentación de referencias y deja los datos en un registro local reutilizable por TrazoFit/TrazoReview.
- **Marcas 2D — prioridad y estado:** R7 sin cambios: 368 233 px inventariados, 0 aplicadas. La admisión no aplica marcas.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 8 casos; umbral ≥90 % (8/8).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`ADMISION_LOCAL_INTEGRADA / 8 de 8` — imagen local→máscara IA local ONNX→paneles/medidas→registro persistente; app conectada; sin Internet; `dist/AvatarTrainingSuite.exe` reemplazado y verificado.

## Pedido literal

> «al usar la aplicacion para medir las referencias analiza lo que carece y arregalo o añade lo que le falte siguiendo el protocolo, despues con los datos recabados de las pruebas arregla las aplicaciones locales para que el usuario pueda alimentar la aplicacion con referencias y la aplicacion las pueda procesar sin necesidad de usar IA y puedas usar los datos despues para hacer mas correciones»

Aclaración posterior del usuario:

> «me equivoque, si la ia es local es valido, lo que no debe hacer es usar ia atravez de internet»

## Cambio único

- Flujo de admisión local persistente (imagen→máscara/medidas→registro) integrado en la app, con IA local ONNX y sin red; no se modifica la malla.

## Resultado

## Resultado

- **C1** true: diagnóstico documentado y corregido: el flujo anterior `plat_measure_native` guardaba solo `dist/measure_output/last_mask.bmp` y `last_measure.json`, sobrescribía cada imagen, no archivaba original/hash, no tenía registro ni separación de paneles; compare volvía a usar BiRefNet para referencias. La nueva admisión conserva todo y archiva.
- **C2** true: `tools/trazo_intake.py` procesa en local con **BiRefNet-general-lite ONNX en CPU vía TrazoMeasure.exe local**; no importa librerías de red ni descarga modelos. Azul (single) fg 201 503, bbox 376×815; retícula (auto) → triptych 154 021 / 110 862 / 153 702 px. `network_used:false`, `ai_local:true` en registro.
- **C3** true: detección automática de columnas: azul → **1 panel / single**; retícula → **3 paneles / triptych**; cada panel guarda imagen recortada, máscara BMP y JSON de medidas (foreground, bbox, ancho/alto, centroide, máximo ancho, 21 bandas). Layout manual `single|triptych|auto` soportado.
- **C4** true: `docs/references/local_intake/<id>/` guarda `source` intacto verificado por SHA, `full_mask.bmp`, `full_measure.json`, `panel_*.png`, `panel_*_mask.bmp`, `panel_*_measure.json` y `measurements.json`; registro `INTAKE_REGISTRY.json` se actualiza de forma idempotente (segunda ejecución de azul → `TRAZO_INTAKE_EXISTING`, sin duplicar). Registro actual: 2 entradas (azul y retícula).
- **C5** true: Inicio y Herramientas muestran “Procesar referencia local (IA local, sin Internet)”. `plat_measure_reference_local` abre selector local, ejecuta `trazo_intake.py --image "<ruta>"` vía `plat_run_tool`, retorna éxito solo si exit=0 y abre `docs/references/local_intake`. Capturas `docs/media/ui/inicio_admision_referencia_20261221.png` y `menu_herramientas_admision_referencia_20261221.png`. Se probó `dist/AvatarTrainingSuite_admision_local.exe` mientras `AvatarTrainingSuite.exe` estaba ocupado por la ventana PID 9104; cuando la ventana se cerró, se reemplazó `dist/AvatarTrainingSuite.exe` por la copia nueva (ambos SHA-256 `b43c9e43…`).
- **C6** true: `TrazoFit` consumió la máscara de admisión del azul (`--ref-mask panel_1_mask.bmp`): autocontrol IoU **1.0**, borde p95 0, landmarks calidad **ALTA**, error p95 0, `PASA_CAPA_2D_DIAGNOSTICA`; informe `build/trazo_fit/intake_consumption/…` y `docs/review/index.html` incluye sección `admisiones` con las dos entradas (imagen/hash/medidas) enlazadas.
- **C7** true: protocolo/estado/auditoría: **IA local es válida; no se permite IA vía Internet**. No se descargó modelo ni se llamó a API; todo es ONNX CPU local. `measurement_fit` sigue false; R7 sin cambios (0 aplicadas); no se tocaron mallas.
- **C8** true: build `--app --preview --app-name AvatarTrainingSuite_admision_local.exe` **OK** (659 KiB); 65 tests `TODO OK`; selftest 54 frames OK; scripts compilados; `check_scope` PASA. La prueba con ratón real en ventana sigue pendiente por CUA y se declara.
- **Resultado 8/8 = 100 %** de la pasada. El usuario ya puede alimentar la app con referencias locales; los datos quedan en un registro reutilizable para la corrección de la base y para TrazoFit. La base sigue `BLOQUEADO_POR_MEDIDAS`; no se abre T8.

> **Actualización 2026-12-21 (calibración adaptativa):** las admisiones canónicas fueron reprocesadas; ahora incluyen máscara cruda y elegida, candidatos evaluados, perfil `CALIBRATION_PROFILE.json` y feedback opcional por Dice. Ver `2026-12-21_calibracion_local_admisiones.md`. Azul y retícula cambiaron de máscara cruda a refinada r8/r6/r8; el registro conserva ambos caminos.
