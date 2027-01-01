# Reporte de pasada — 2026-12-22 — Tanda intensiva controlada desde checkpoint_005

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** T2/T1 escultura local s01 §49; medición CLI §59.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «continua» tras pedir expresamente «necesito que lo logremos más rápido». Tanda intensiva acotada desde checkpoint_005 (mejor equilibrio .2095, proyección +7.955 mm), sin iterar mínimamente: Draw ADD 60 px / 0.60, dos trazos mediales; guardar solo si mejora R6 sin pasar +25 mm de proyección total y sin crestas marcadas; si no, rollback a 005.
- **Entrega verificable:** abrir checkpoint_005 en UI, ajustar Draw ADD 60/.60, dos drags mediales, probe de coordenadas y protección, checkpoint_006 (solo si pasa), R6 completo con CLI y comparación; actualizar S01/trials/estado/protocolo; rollback si falla.
- **Prueba de aceptación (antes de probar):** **6 casos**: C1 checkpoint_005 abierto/limpio/Sculpt Mode Basis. C2 brush 60px/.60 ADD/symX off verificado. C3 dos trazos UI reales y captura. C4 areola/resto delta0; si no, rechazo. C5 R6 completo >.2095 y proyección≤+25 mm vs T3, render sin crestas marcadas; si falla, no candidato/rollback. C6 registrar/dejar Blender limpio/auditar; R6 no validado,R7 0,gates false. Éxito≥5/6; C5 parcial es resultado real.
- **Método de medición de precisión:** CUA screenshot real (1764x962)/systemInput aprobado; máscara `.sculpt_mask` FLOAT POINT derivada de SCULPT_EDITABLE_BREAST con 480 desenmascarados/18.678 protegidos y grupos PROTECT_AREOLA/PROTECT_REST; after-stroke/compare contra checkpoint0 por grupos; `trazo_sculpt_session.py measure s01 --checkpoint 6` usa render fijo 900x1200, RTMW Wholebody local offline con scores de hombros y calidad, detección Lab de areolas con prior de centros baseline (radio35px), torso central y cleft_depth_ratio; no hay mapa de profundidad 3D ni UV R7 nueva (R7 0/368233). R6 no validado.
- **Medidas de la base:** measurement_fit=false; R1–R6 sin validar; R7 0/368233; T8 bloqueado.
- **Integración en el generador:** s01 experimental; no candidato/producto.
- **Marcas 2D:** R7 0/368233; sin cambios.
- **Porcentaje de éxito esperado:** 6 casos, ≥90%(6/6).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`ACEPTADA_TANDA_INTENSIVA / R6_NO_VALIDADO / CKPT006 .2482 / MEJOR_EQUILIBRIO_NO_CANDIDATO` — 6/6; proyección+21.863mm≤25, sin crestas marcadas.

## Pedido literal

> «continua»

## Cambio único

- Draw ADD 60px/.60 dos trazos mediales desde 005; un solo veredicto por R6 completo/proyección/crestas.

## Resultado

## Resultado

- C1 PASA: checkpoint_005 real abierto limpio, Sculpt Mode/Basis/Front Local.
- C2 PASA: Draw ADD 60px/unified60/strength.60/symX off; sin remesh/Dyntopo.
- C3 PASA: dos trazos UI reales (699,318→697,350), (735,318→735,352); screenshot aplicado; sin más iteraciones.
- C4 PASA: 114 vértices editables movidos acumulados (>0.1mm111), máx38.510mm; evaluada55>0.1mm max38.280; areola0.0/resto0.0; máscara static18678/480.
- C5 PASA: R6 completo .2482>.2095 (+.0387); areolas tracked382/520,hombros183.819,torso210,sep/h.7507,sep/torso.6571; proyección busto+21.863mm≤25(+13.908 sobre005); cintura width/depth0; R5 cadera/gluteo/muslo/pantorrilla0; render revisado sin crestas marcadas. within_target_tolerances=false (target.7211): R6 no validado, no candidato; aceptado como mejor equilibrio experimental.
- C6 PASA: checkpoint_006.blend SHA412d46… guardado; R6/métricas checkpoint_006_* generados; reabierto en Blender UI, título `checkpoint_006 [...] — Blender 5.3.1` sin *, captura real confirmada; overlay/trials/estado/protocolo§61; snapshot28; audit PASS16/16; test_core65.


