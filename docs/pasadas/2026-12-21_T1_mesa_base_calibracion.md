# Reporte de pasada — 2026-12-21 — T1 Mesa de Base 3D: calibración de vistas

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T1` — Mesa de Base 3D: primera versión del núcleo de calibración multívista.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «Como operador de la base 3D, puedo cargar vistas medidas del video y calibrar ángulo, escala y desplazamiento contra el hull para saber si una vista extra sirve para recortar los volúmenes fantasma y producir una base más limpia.»
- **Entrega verificable:** núcleo de T1 `tools/trazo_base3d.py` (calibración y residual de silueta), JSON de calibración de los paneles rotados y decisión registrada; si una calibración alcanza ≥0,97, se propone una pasada de carving; si no, T1 se declara insuficiente y se pasa a T2.
- **Prueba de aceptación:** (1) permite cargar/procesar referencias y máscaras; (2) reproduce la calibración base del frame0; (3) busca azimut/escala/desplazamiento para vistas extra; (4) emite métricas/overlay por vista; (5) produce un veredicto reproducible sobre si las vistas extra sirven. No se exige todavía interfaz visual completa.
- **Herramientas existentes que reutilizo:** máscaras BiRefNet de 25 fotogramas ya medidas, `TrazoMeasure`, `TrazoCompare`, hull frame0 remesh v2, scripts de proyección anteriores.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** Sí, es la línea activa de la base anatómica.
- **Integración en el generador (obligatoria):** el núcleo T1 se incorporará como worker de la app (Mesa de Base 3D) si la prueba indica que la calibración es útil; los resultados/overlays podrán mostrarse en el futuro panel. Esta pasada deja el módulo funcional y su evidencia.
- **Marcas 2D — prioridad y estado:** la capa R7 completa (368 233 px) ya está preparada y sigue sin aplicar al hull (pose/geometría); esta pasada no añade marcas a la malla. No se filtra ninguna.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** **6 casos**:
  1. T1 procesa el frame0 y reproduce su calibración de control (IoU ≈0,987);
  2. construye/lee la ocupación del hull frame0 con su rejilla;
  3. evalúa los 8 paneles rotados (frames 1,8,16,25,32,40,49,57) con ángulo/escala/desplazamiento;
  4. genera overlay/residual por cada mejor vista;
  5. devuelve un veredicto automático de suficiencia: hay al menos una vista extra ≥0,97 con transformación válida;
  6. si hay vista válida, deja el plan de carving listo; si no, registra insuficiencia de T1.
  **Umbral de éxito de herramienta:** ≥90 % de los 6 casos (≥6/6) sin fallo crítico. Casos 1–4 y 6 pueden pasar; el 5 solo pasa si existe vista extra suficiente. Esperado inicial: puede quedar en 5/6 = 83 % o menos → por regla, no alto → pasar a T2 (salvo que el resultado sea alto y solo requiera pulido).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_BASE_ANATOMICA` — construyendo/probando T1 Mesa de Base 3D, núcleo de calibración; no aprobado.

## Pedido literal

> «continua con el proyecto siguiendo el protocolo»

## Punto de partida y cambio único

- No se modifica la malla del hull. Se implementa el núcleo mínimo de T1 y se calibran las vistas rotadas con ángulo, escala y desplazamiento (la búsqueda previa solo por ángulo no bastó).
- Se compara la proyección de la ocupación del hull frame0 contra la silueta del panel frontal de cada frame, con máscaras BiRefNet existentes.

## Resultado

- Núcleo T1 implementado en `tools/trazo_base3d.py` (subcomando `calibrate`); reporte `docs/references/t1_calibration.json`; overlays por vista en `docs/references/t1_calibration_overlays/frame_XXX_calibration.png`.
- Resultados de calibración (azimut/escala/dx): frame0 control **0,9849 @0° 1.00 0**; frame1 0,9844; frame8 0,9721; frame16 0,8996; frame25 0,8477; frame32 0,8215; frame40 0,8507; frame49 **0,8600 @70° 1.00 −12**; frame57 0,7576 @65° 0.85 −24.
- Casos: C1 control true; C2 ocupación true; C3 todas las vistas evaluadas true; C4 overlay true; **C5 vista rotada extra ≥0,97 = false**; C6 veredicto true. **5/6 = 83,3 %**, umbral alto 90 %. Fallo crítico: ninguna vista extra calibrada llega al umbral.
- **Decisión:** `AVANZA_T2` (por regla de porcentaje: no alto → no pulir indefinidamente T1). T1 deja útil: núcleo de calibración, overlays y el diagnostico de que las vistas 16–57 no son confiables para recortar el hull. T1 no era suficiente para obtener la base limpia; se intentará T2 (marcas 2D/R7) según la cola.
- No se modificó ninguna malla en esta pasada; R7 sigue preparada y sin aplicar al hull. `ESTADO_ACTUAL.md` actualizado.
