# Reporte de pasada — 2026-12-22 — Más referencias sin ropa con areola/pezón (Perchance app, cuarentena)

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T1` — referencias/insumos para detalles anatómicos; `T2` sin cambios.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «usa la aplicación para generar más referencias sin ropa ya que están faltando opciones de pezón con areola». Tras la paleta real (14 usables) y el lote previo q009–q013 (mayormente vestido+2 macros), se necesitan más candidatos sin ropa con areola/pezón visibles, distintos entre sí.
- **Antecedente:** §22/§36: Perchance solo en cuarentena sintética; q013 generó dos macros de areola; q009–q012 figuras vestidas. `tools/trazo_perchance.py add/run`; el generador admite prompts descriptivos adultos; IA externa por Internet solo para candidatos no canónicos.
- **Entrega verificable:** añadir 5 consultas adultas descriptivas q014–q018 a la app conservando las 13 existentes; ejecutarlas con el adaptador Chrome normal; ouputs en `refs_privadas/perchance/q014…q018/<stamp>/`; revisar el contenido, clasificar cuántas muestran areola/pezón visible, inventario con hashes/dimensiones y hoja de contacto en `docs/media/references/perchance_20261222_sin_ropa/`; registrar protocolo §37/estado/DB/UI. Nada se copia a referencias canónicas, paleta real, UV/malla ni a medición/R1–R6/R7.
- **Prueba de aceptación (casos definidos antes de probar):** **6 casos**:
  C1 conservar las 13 consultas previas; añadir 5 consultas nuevas con «adult only», sin ropa, encuadre clínico/anatómico neutro y variación de areola/pezón (tamaño/formas/pigmentación); la app muestra 18.
  C2 ejecutar q014–q018 con la app; registrar OK/fallo real por consulta, imágenes producidas (esperado hasta2×5=10) y no ocultar errores.
  C3 cada resultado conserva synthetic:true, canonical:false, eligible_for_measurement:false en manifiesto cuarentena; ninguna copia a canónicas/paleta/UV/medición.
  C4 inventario de nuevos resultados con ruta, SHA-256, bytes, dimensiones; hoja de contacto; revisión visual indicando cuántas muestran areola/pezón visible y cuántas son adultas/útiles como insumo, y qué fallos/oclusiones hay; sin filtrar imágenes del inventario.
  C5 protocolo §37: referencias sin ropa sintéticas en cuarentena; no sustituyen la paleta real ni validan R1–R6/R7; etiquetado separado; las consultas originales se conservan.
  C6 `check_scope`, py_compile, tests/selftest; `measurement_fit=false`, R7 0, T8 bloqueado; sin cambios en malla/paleta real.
  Éxito ≥90 % (6/6) de ejecución; los resultados reales se informan tal cual.
- **Método de medición de precisión:** no es medición anatómica; Perchance vía Chrome normal de la app, settings Professional Photo/Portrait/count2/timeout240; se registran dimensiones/hashes, manifiesto y auditoría visual preliminar. Sin IA local para medición/admisión; imágenes sintéticas externas en cuarentena.
- **Medidas de la base:** `measurement_fit=false`; R1–R6 sin validar; R7 0/368 233; T8 bloqueado.
- **Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No modifica referencias reales; añade solo candidatos sintéticos en cuarentena.
- **Integración en el generador:** ampliar el lote de cuarentena Perchance enlazado a DB/UI/estado; no se promueve a referencias canónicas.
- **Marcas 2D — prioridad y estado:** R7 sin cambios: 368 233 px inventariados, 0 aplicadas.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6 casos; ≥90 % (6/6).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`APP_GENERATED_SYNTHETIC_QUARANTINE / q014–q018 5/5 OK, 10 imágenes / 6 de 6 casos` — 10/10 adultas con areola/pezón visible; no canónicas.

## Pedido literal

> «usa la aplicacion para generar mas referencias sin ropa ya que estan faltando opciones pezon con areola»

## Cambio único

- Añadir/ejecutar consultas adultas sin ropa para areola/pezón en el generador Perchance de la app, solo cuarentena.

## Resultado

## Resultado

- **C1** true: 13 consultas previas conservadas; añadidas q014–q018 adult-only descriptivas sin ropa/encuadre clínico con variación de tamaño/forma/pigmentación de areola/pezón; list muestra 18 consultas/18 activas.
- **C2** true: `run` q014..q018: **5/5 OK**, 2 imágenes512×768 por consulta = **10**; manifiestos actualizados; sin fallos.
- **C3** true: 10/10 registros `synthetic:true,canonical:false,eligible_for_measurement:false`; en `refs_privadas/perchance/`; ninguna copia a referencias canónicas/paleta real/UV/malla/medición.
- **C4** true: inventario `docs/references/perchance_batches/20261222_nude_areola_app_generated.json` con qid/texto, ruta, SHA (coincide), bytes, dimensiones; hoja `docs/media/references/perchance_20261222_sin_ropa/contact_sheet.png`. Revisión visual: **10/10 adultas aparentes y 10/10 con areola/pezón visible al menos en una mama**; 6 torso desnudo (q014,q015,q018), 4 macros (q016,q017); artefacto q017_1 marco blanco/texto ilegible; poses/encuadres variables; no verdad.
- **C5** true: protocolo §37, AGENTS, reporte, estado/cola, DB/UI nuevas variables batch enlazan 10 imágenes/canonical0/no métrica; paleta real no tocada.
- **C6** true: check_scope PASA, py_compile; tests65/selftest54 previos OK; `measurement_fit=false`, R7 0, T8 bloqueado; sin cambios de malla.
- **Resultado 6/6**: 10 imágenes nuevas sin ropa con areola/pezón, en cuarentena y con auditoría preliminar. Próximo: revisar como material de variantes sintéticas; si se usa alguna, etiquetarlo sintético y decidir aparte de la paleta real.
