# Reporte de pasada — 2026-12-22 — Opción 1: prototipo de volumen mamario real nuevo sobre v03

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` nuevo volumen/malla experimental + T1 medición; no canónica.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «opción 1 que contenga las mejoras que llevamos y lo aprendido antes siguiendo el protocolo». Usuario elige nueva malla/volumen mamario real como siguiente camino, conservando mejoras medidas (v03 piernas, targets pose04/04_1, corrección R6 por pliegue interno, guard R4 y lecciones: no más campos de piel).
- **Entrega verificable:** `tools/blender_t3_new_breast_volume.py` parte del candidato experimental v03 legs (piernas aplicadas, sin rig; no canónica), evalúa la malla visible, y construye un prototipo de volumen mamario real: dos lóbulos elipsoidales internos bilaterales cerca del esternón unidos a la base mediante boolean UNION sólido, en build/prototype. Se conservan 3 dosis (radio/desplazamiento) y se renderiza/medirán R6, R4/R5 si es viable. Registros `docs/references/breast_volume_new/*`, GLB/build solo prototipo. Si algún prototipo cumple targets/guards, se reporta como experimental no aprobado; si no, no se promueve. No se pierde el v03 original ni shape keys del archivo original: el prototipo union es derivado destructivo y debe declarar pérdida de shape keys/UV si ocurre.
- **Prueba de aceptación (definida antes de probar):** **8 casos**:
  C1 conservar v03/T3 originales; prototipo en build; registrar SHA base v03, tipo de operación boolean, estados success/manifold, vértices/caras resultantes; declarar si pierde shape keys/UV (esperado: malla derivada).
  C2 construir 3 configuraciones de lóbulos reales (dosis `suave`, `media`, `amplia`) variando radio/centro interno de forma monótona; registrar parámetros exactos en metros; cada una es una malla nueva real (no shape key de piel).
  C3 render front900×1200 de cada prototipo (si boolean lo permite) y medir R6 corregido: Lab-a* areolas, RTMW hombros, torso, cleft_depth_ratio; targets pose04 .777/.637/.7211 con tolerancias .03/.03/.05.
  C4 medir malla R4/R5 del prototipo con cotas §30 (cintura ancho/depth≤.1mm, cadera no mayor, glúteo/muslo/pantorrilla no bajar>.1mm) y registrar deltas frente a T3 baseline; si boolean impide medir o malla no es manejable, fallar y reportar.
  C5 si una dosis cumple C3+C4, guardar GLB/BLEND prototipo experimental y reporte de mejora; si no, no candidato. Nunca aprobar; R6 no validado mientras no revisión usuario.
  C6 conservar lo aprendido: piernas v03 ya en base; no usar breast-dist-decr; R7 0/368233 sin aplicar; no UV/R7.
  C7 protocolo§47/estado/cola/AGENTS/DB/UI/overlay; no romper auditoría/snapshot.
  C8 check_scope,py_compile,tests/selftest; gates false; registrar fallos reales.
  Éxito≥90%(8/8) con fallos reportados.
- **Método de medición de precisión:** Blender headless, base v03 fuente; lóbulos UV spheres subdiv2, radio Rx/Ry/Rz y centro x,z,y; Boolean EXACT UNION; render front900×1200 Cycles; mediciones §34/§39/§41; mesh metrics §30; no truth clínica.
- **Medidas de la base:** `measurement_fit=false`; R1–R6 sin validar; R7 0/368233; T8 bloqueado.
- **Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** Usa v03/referencias; no originales.
- **Integración en el generador:** prototipo experimental derivado; no canónica; si funciona sería base de nueva vía, no producto.
- **Marcas 2D — prioridad y estado:** R7 0/368233; no aplica/filtra.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 8 casos; ≥90%(8/8).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`PROTOTIPO_VOLUMEN_REAL_NUEVO_SIN_DOSIS_VALIDA / NO_APROBADO / 8 de 8 casos` — boolean manifold OK; suave no asoma, media/amplia deforman con bultos; sin v04/v05.

## Pedido literal

> «opcion 1 que contenga las mejoras que llevamos y lo aprendido antes siguiendo el protocolo»

## Cambio único

- Prototipo experimental de volumen mamario real nuevo (lóbulos/uníón) sobre v03 en build/registro; no canónica.

## Resultado

## Resultado

- **C1** true: v03/T3 originales intactos; prototipo derivado build; SHA/source; boolean3/3 EXACT success; boundary0/nonmanifold0; prototype shape keys0 (pérdida declarada), uv layer1.
- **C2** true: dosis suave/media/amplia con radios/centros registrados; malla nueva real cada una; vértices13460/13510/13626.
- **C3** false: suave .7615/.6667/.1486; media .3161/.2864/.0387; amplia .4896/.4206/.0195; target .777/.637/.7211; ninguna cumple.
- **C4** true: R4/R5/deltas malla 0 (lóbulos no tocan cintura/cadera/piemas); no compensa fallo R6. Visual media/amplia bultos/costura/areola tapada; no utilizables.
- **C5** true(no procede): no candidato v04/v05; blends crudos en build no promovidos.
- **C6** true: v03 piernas en base; no breast-dist-decr; R7 0/368233 sin aplicar; no UV/R7.
- **C7** true: §47/estado/cola/AGENTS/DB/UI/overlay19; auditoría al cierre.
- **C8** true: check_scope,py_compile,tests/selftest/evaluate; fallo real reportado. Startup error mío (seed equivocado) se detuvo sin salida y se reejecutó con base v03 correcta; no afectó registros.
- Resultado8/8 ejecución, C3 fallido: volumen real crudo no resuelve R6; prototipo fallido, no candidato. Próximo: esculpido/reto­pología real o decisión de alcance; no más esferas a ciegas.
