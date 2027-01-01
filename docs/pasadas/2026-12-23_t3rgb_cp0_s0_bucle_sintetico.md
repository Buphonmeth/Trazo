# Reporte de pasada — 2026-12-23 — T3-RGB: CP0 contrato del primer candidato y S0 bucle sintético

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; ejecutar el primer paso de la ruta crítica: cerrar CP0 (referencia/targets/gates) y S0 (bucle completo aplicar→render→exportar con un morph de pierna conocido sobre una copia de T3 rigada).
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Haz el paso siguiente» de la ruta crítica: contrato CP0 y bucle sintético S0;no acredita T3 real,pero debe producir un candidato visible/exportable y validar que la tubería no rompe rig/UV/morphs.
- **Entrega verificable:** `docs/CONTRATO_CANDIDATO_T3_V01.md` (CP0) y `t3_rgb_v2/s0_synthetic_loop/{S0_SYNTHETIC_LOOP.json,VALIDACION_S0.json}`,candidato `assets/models/candidates/t3_s0_known_legs/…blend/.glb`,renders antes/después bajo `docs/media/3d/candidates/t3_s0_known_legs/`. Script `tools/blender_t3_s0_known_legs.py`.
- **Prueba de aceptación (CPS-1–CPS-6):**
  - CPS-1 CP0: fijar referencia primaria tentativa `05_sentada_noche`,targets muslo/pantorrilla (`measure-thigh-circ-incr/decr`,cal `measure-calf-circ-incr/decr`),dosis permitidas [0,1],cámaras/pose y gates de CP2/CP3/CP4/CP6 antes de correr el candidato real. Dejar explícito que umbrales son para este corte y no aprueban base.
  - CPS-2 S0: abrir T3 rigado actual (SHA esperado `d2d1d05d…`),comprobar 82 claves/163 huesos/1 UV;fijar SÓLO `measure-thigh-circ-incr` a1.0 y `measure-calf-circ-incr` a0.7 (conocido sintético),sin entrenar ni inferir.
  - CPS-3: guardar copia `.blend` y exportar `.glb` en carpeta candidata nueva;NO guardar ni modificar la fuente SHA T3.
  - CPS-4: renderizar antes (baseline) y después (candidato) en la vista frontal fija;guardar hashes/tamaños. Verificar al reabrir el `.blend` candidato que conserva mesh rigada,82 shape keys,1 UV y163 huesos;verificar que glb existe y es importable si la operación Blender lo permite;documentar error si no.
  - CPS-5: comparar geometría/métricas mesh-guided mínimas o dimensión de malla para confirmar deltas esperados del muslo/pantorrilla y no cambios inesperados en cintura/cadera;no usar esto como validación anatómica ni candidato final.
  - CPS-6: marcar el resultado `SINTETICO_NO_APROBADO_NO_T3_REAL`;S0 sólo demuestra bucle de aplicación/render/export;no escribe estimación real ni abre R3/gates;no sustituye CP2.
  Se exige6/6 de ejecución. Si Blender falla,se reporta el fallo y no se declara S0.
- **Prueba en la app nativa:** no aplica a S0/CP0;el candidato no se promete en UI hasta CP7.
- **Método de medición de precisión:** delta geométrico de malla evaluada T3 para morphs conocidos;no anatomía real.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**6/6 ejecución. **Reutiliza:** T3 rigado,script de medición/guía de morphs,métricas T3 existentes,Blender local. **Referencias de la elfa:** no se usan en S0;se preservan.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] CPS-1: `docs/CONTRATO_CANDIDATO_T3_V01.md` congelado. Se retiró05 como primaria por tobillos débiles y se eligió01_sentada_pierna_arriba (21/23 válidos,6 articulaciones de pierna válidas). PASS.
- [x] CPS-2: T3 rigado leído con19158v,82 claves,163 huesos y1 UV. Se aplicaron en memoria muslo incr1.0 y pantorrilla incr0.7. PASS.
- [x] CPS-3: copia `.blend` y export `.glb` creados;SHA de T3 fuente antes=después=`d2d1d05d…`. PASS.
- [x] CPS-4: render antes/después creado;al reabrir el `.blend` candidato conserva rig163/UV1/82 claves;GLB importado OK(5mallas,1armadura,82 claves en el mesh). PASS.
- [ ] CPS-5: **FALLA guarda de zona no objetivo.** El candidato produce muslo+18,20 mm y pantorrilla+9,85 mm,pero **cadera+13,52 mm**;cintura y bustoΔ0. No supera `hip_width≤0,1 mm`. El intento **S0a queda RECHAZADO como S0 limpio**,aunque el bucle técnico funcionó.
- [x] CPS-6: etiqueta `SINTETICO_NO_APROBADO_NO_T3_REAL`;sin inferencia real,R3/gates intactos. PASS.

### Hallazgo óptimo: el muslo no está aislado en el T3 rigado

Sondeo posterior de acoplamiento,sin guardar malla: `measure-thigh-circ-incr` mueve la anchura de cadera ≈0,70mm por mm de muslo (0,5→cadera+3,12/thigh+4,20;1,0→cadera+13,52/thigh+18,20). `measure-calf-circ-incr/decr` sí mueve **sólo** pantorrilla (incr1.0→+15,16mm;decr1.0→−17,23mm,resto0).

Por tanto **el primer parámetro limpio debe ser pantorrilla**;muslo requiere modelar el acoplamiento con cadera o dejar cadera como segundo parámetro. No se presenta S0a como válido ni se oculta el fallo.

## Resultado
- **CPS 5/6 de ejecución; S0a RECHAZADO por guarda de cadera.** `VALIDACION_S0.json` resultado `FALLA`,candidato etiquetado sintético no aprobado. Los artefactos se conservan como evidencia del acoplamiento;no son candidato T3 ni base. Siguiente paso: S0b con pantorrilla sola,que sí fue limpia,para cerrar el bucle sin regresión de zona no objetivo.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
