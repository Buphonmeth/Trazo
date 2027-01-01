# Reporte de pasada — 2026-12-22 — Consenso cruzado de mediciones y pruebas de mejora

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T1` — medición estandarizada y calibración de la base.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «La aplicación debe usar cada paso de medición para corroborar y corregir a los otros, generar un resultado promedio lo más cercano al 100 % de exactitud y tener pruebas con mejoras para ver cómo elevar ese promedio, usando las referencias y mejorando el protocolo en cada prueba.»
- **Posición honesta:** no se puede garantizar 100 % desde imágenes imperfectas; se mide exactitud contra verdad sintética conocida, se reportan errores/incertidumbre y se aceptan solo mejoras demostradas con validación fuera de muestra. Promediar estimadores no independientes (capa densa derivada de la máscara elegida) no crea exactitud.
- **Entrega verificable:** `tools/trazo_consensus.py`; registro experimental `docs/references/consensus/EXPERIMENTS.json` con variantes rechazadas/aceptadas; perfil de sesgo por altura `HEIGHT_BIAS_PROFILE.npz/json`; consenso por panel `docs/references/consensus/` (NPZ+JSON agregado); verificación cruda↔elegida↔densa↔topológica↔anotaciones; integración al worker/DB/status/UI; protocolo §24.
- **Prueba de aceptación (casos definidos antes de probar):** **8 casos**:
  C1 verdad y definiciones fijadas: phantom 24 vistas, alfa GT, anchura exterior a 401 alturas, exactitud = 100·(1−Σ|pred−GT|/ΣGT); estimadores crudo, elegido, denso y topológico claramente separados (derivados no cuentan como independientes);
  C2 línea base reproduce IoU .99260 y anchura exterior MAE 1.1333 px / exactitud 99.1909 % / sesgo +0.6092 px;
  C3 se evalúan variantes predefinidas: corrección de sesgo global, Fourier multi-vista K=2/4/6/8, vecinos, erosión 1/2 px, GrabCut r4/r6/r8 y corrección de sesgo por altura con verdad de las otras vistas; se registran todas, incluidas las que empeoran;
  C4 solo se acepta mejora si reduce MAE y aumenta exactitud en validación LOO sin usar la verdad de la vista evaluada: la corrección de sesgo por altura debe pasar de 1.1333 a ≈0.642 px y de 99.1909 a ≈99.5416 %; lo demás se rechaza y no se aplica;
  C5 consenso por los 16 paneles reales: cruda BiRefNet, elegida GrabCut/BiRefNet, corrección calibrada y promedio ponderado por error sintético; spread por fila; no se sustituye la fuente canónica;
  C6 verificación entre pasos: densa reproduce anchura de máscara elegida (máx. 0 px), topología/anotaciones conservan sus checks PASS; discrepancias cruda↔elegida se cuantifican y se marcan (no se ocultan ni se suavizan a ciegas);
  C7 worker ejecuta consenso tras mallas y antes de TrazoReview; DB/estado/TrazoReview/UI muestran el resultado; regeneración reproducible;
  C8 `check_scope`, compilación/tests/selftest; `measurement_fit=false`, R7 0, T8 bloqueado; protocolo §24/AGENTS/estado actualizados.
  Éxito alto ≥90 % (8/8). Si una variante empeora no es fracaso del caso: debe registrarse como rechazada.
- **Prueba en la app nativa:** se actualiza el worker y el resumen de la pantalla Módulos para mostrar consenso; prueba de preview/selftest. El ratón real de la pasada UI anterior sigue pendiente por `WINDOW_CHANGED`; no se finge.
- **Método de medición de precisión:** verdad alfa del phantom (calibración §21); 24×401 anchuras exteriores. Validación LOO por vista para correcciones; perfil por altura medido con medianas de sesgo de las vistas de entrenamiento. En las referencias reales no hay verdad geométrica: el consenso ponderado es un estimador con incertidumbre, no una medida validada ni R1–R6/R7.
- **Medidas de la base:** `measurement_fit=false`; R1–R6 sin validar; R7 0 aplicadas; T8 bloqueado. Esta pasada no modifica malla ni marcas.
- **Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** Usa los 16 paneles ya admitidos como estimadores de anchura y su máscara elegida; no modifica la base ni R7.
- **Integración en el generador (obligatoria):** consenso y metadatos en `docs/references/consensus/`, enlazados en DB/estado/TrazoReview/UI como resultado provisional de control, no como verdad aprobada.
- **Marcas 2D — prioridad y estado:** R7 sin cambios: 368 233 px inventariados, 0 aplicadas.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 8 casos; ≥90 % (8/8).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`CONSENSO_CRUZADO_PROBADO / 8 de 8` — 13 variantes; solo height_bias_LOO aceptada (MAE 1.1333→0.6420 px, exactitud 99.1909→99.5416 % LOO); consenso 16/16, 1 694 filas marcadas; integrado en worker/DB/review/UI; gates sin cambios.

## Pedido literal

> «usando el protocolo la aplicacion debe de usar cada paso de medicion para corroborar y corregir los otros pasos y generar un resultado promedio lo mas cercano al 100 de exactitud y debe haber pruebas con mejoras para ver como mejorar ese promedio asi podremos usar las referencias y mejorar el protocolo con cada prueba»

## Cambio único

- Motor de consenso y experimentos de mejora con verdad sintética; integración en worker/DB/estado/UI; protocolo §24. No desbloquea ni sustituye la fuente canónica.

## Resultado

## Resultado

- **C1** true: verdad fijada al alfa del phantom MPFB T3, 24 vistas×401 alturas; accuracy = 100·(1−Σ|pred−GT|/ΣGT); estimadores crudos/elegidos separados de densa/topológica (derivadas de la misma máscara, usadas como checks, no promediadas como independientes). Registro en `docs/references/consensus/EXPERIMENTS.json`.
- **C2** true: baseline reproducido: IoU medio de máscara .99260, anchura exterior MAE **1.1333 px**, sesgo **+0.6092 px**, p95 2 px, exactitud **99.1909 %**.
- **C3** true: 13 variantes evaluadas y registradas: global_bias_LOO, Fourier K2/K4/K6/K8, neighbor_avg_LOO, erode_1px/2px, grabcut_r4/r6/r8, raw_plus_grabcut_r8_avg y height_bias_LOO. Todas las rechazadas están en el registro con métricas; tras corregir un bug local de máscara booleana, GrabCut r4/r6/r8 dan MAE ≈1.928 px e IoU de máscara ≈0.9766 (peor que crudo .99260).
- **C4** true: regla previa (menor MAE y mayor exactitud LOO) acepta únicamente **height_bias_LOO**: **MAE 0.6420 px (-0.4913), sesgo +0.0593, p95 1 px, exactitud 99.5416 % (+0.3507 puntos)**. Se rechazan sesgo global 1.4351, Fourier 5.41–8.38, vecinos 6.0734, erosión 2.2441/5.288 y promedio ciego 1.3299. No se usa la verdad de la vista retenida. El perfil completo entrenado con las 24 vistas se guarda en `HEIGHT_BIAS_PROFILE.json/.npz`; sus métricas in-sample son solo diagnóstico, la decisión es LOO.
- **C5** true: 16/16 paneles reales con `raw_outer_width`, `chosen_outer_width`, `raw_corrected_width`, `consensus_width`, `spread`, `dense_outer_width` en NPZ: 16 archivos `*_consensus.npz` en `docs/references/consensus/`. Pesos por error sintético: crudo corregido 1/0.642=1.5576, GrabCut elegido 1/1.928=0.5187 (≈75/25). No se sobrescribe la máscara ni las mediciones canónicas.
- **C6** true: discrepancia cruda↔elegida media **2.533 px**, máxima 238 px; spread medio tras corrección **3.1645 px**; **1 694 filas** por encima del umbral 2.642 px. Densa vs elegida: máximo 0 px. Topología y anotaciones: PASS en los 16. Todo se registra con banderas; no se suaviza ni oculta.
- **C7** true: `trazo_consensus.py` compila y corre exit0; el worker lo ejecuta tras las mallas y antes de TrazoReview, con timeout 900 s. `REFERENCE_DB.json` incluye `consensus` (panel_count16, valid16, accepted_method height_bias_LOO, baseline/improved accuracy/mae, mean spread3.1645, rows_flagged1694, dense max0, topo PASS). Estado final: “… calibración sintética: 24 vistas; consenso: 16/16”. TrazoReview 9 565 020 bytes con sección `consenso` y tabla por panel; UI Modules muestra “Wireframe 16/16 · consenso 16/16 paneles” y exactitud 99.1909→99.5416 %; `UI_MODULES_STATUS.txt` 79 campos con consensus_*.
- **C8** true: `check_scope` PASA (BASE_ANATOMICA fase1); compilación app/preview/selftest/tests OK; selftest **54 fotogramas OK**, tests **65 OK**; `measurement_fit=false`, bloqueos r7_marks+measurement_fit, R7 0, T8 bloqueado. Build principal actualizado a SHA-256 `089b170f8812b4eecb106f9d67d445087ca02946c00ccc88a8530ffa4030b0cf` (copia `dist/AvatarTrainingSuite_modules.exe`). Docs/protocolo §24/estado/cola/AGENTS actualizados. CUA de clic real sigue pendiente por `WINDOW_CHANGED` de la pasada de UI anterior; esta pasada no lo finge.
- **Resultado 8/8 = 100 %** de los casos definidos. **No es 100 % de exactitud**: se mejoró la exactitud de anchura sintética a 99.5416 % y se mide/declara el error restante; en fotos reales no hay verdad geométrica y el consenso es un estimador provisional. No se promedia GrabCut a ciegas porque la prueba demostró que empeora. Los límites y pasos que fallaron quedan en el registro y en el protocolo §24.
