# Reporte de pasada — 2026-12-23 — T3-RGB: contrato CP0 v02 y S0b con pantorrilla aislada

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; tras S0a rechazado:actualizar el contrato del primer corte a **pantorrilla sola** (parámetro limpio comprobado) y cerrar S0b con un morph conocido sin regresión de cadera.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Haz el paso siguiente»:si el muslo está acoplado a cadera,empezar por un parámetro limpio y completar el bucle aplicar→render→exportar.
- **Entrega verificable:** `docs/CONTRATO_CANDIDATO_T3_V02.md`;ejecución de `tools/blender_t3_s0_known_legs.py --profile calf`; `t3_rgb_v2/s0_calf_loop/{S0_CALF_LOOP.json,VALIDACION_S0B.json}`; candidato `assets/models/candidates/t3_s0_known_calf/…blend/.glb`; renders bajo `docs/media/3d/candidates/t3_s0_known_calf/`.
- **Prueba de aceptación (S0B-1–S0B-5):**
  - S0B-1: registrar evidencia del acoplamiento de muslo y del aislado de pantorrilla;contrato v02 reduce el primer candidato a `measure-calf-circ-incr` con base .143333→.7,manteniendo las otras tres claves de pierna en baseline. No cambiar gates retroactivamente:el contrato v01 y S0a quedan archivados como intento fallido.
  - S0B-2: ejecutar perfil calf sobre T3 rigado;verificar que sólo cambia `measure-calf-circ-incr`;T3 fuente intacto.
  - S0B-3: medir deltas mesh-guided;esperado pantorrilla positiva,cintura/busto/cadera/muslo Δ≤0.1mm;candidato `.blend`/`.glb` y renders.
  - S0B-4: reabrir `.blend`,verificar19158v/82keys/163bones/1UV;GLB importable;si algún punto falla,no declarar S0b logrado.
  - S0B-5: resultado etiquetado `SINTETICO_NO_APROBADO_NO_T3_REAL`;no infiere desde imagen,no abre R3,T3/app intactos. S0b completa el peldaño sintético,no CP2.
  Se exige5/5 de ejecución para S0b. Si falla la guarda,también se reporta.
- **Prueba en la app nativa:** no aplica;S0b núcleo CLI/Blender.
- **Método de medición de precisión:** delta geométrico T3 mesh-guided;no anatomía real.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**5/5. **Reutiliza:** T3 rigado,guía de morphs,script S0a generalizado a perfil calf. **Referencias de la elfa:** no se usan en S0b.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] S0B-1: registrado el acoplamiento de muslo→cadera del S0a;creado `CONTRATO_CANDIDATO_T3_V02.md` con pantorrilla como único parámetro objetivo;v01/S0a se conservan. PASS.
- [x] S0B-2: ejecutado el perfil `calf` sobre T3 rigado;cambió **exactamente** `measure-calf-circ-incr` de0,143333 a0,70;las otras claves de pierna quedaron en baseline. SHA fuente antes/después `d2d1d05d…`. PASS.
- [x] S0B-3: geometría mesh-guided:pantorrilla **+9,853 mm**;cadera0,muslo0,cintura(bien/depth)0,busto0. Candidato `.blend`+`.glb` y renders antes/después generados. PASS.
- [x] S0B-4: al reabrir el `.blend` se verifican19158vértices,82 shape keys,163 huesos,1 UV;GLB importó OK(5mallas,1armadura,82 claves en mesh principal). PASS.
- [x] S0B-5: etiqueta `SINTETICO_NO_APROBADO_NO_T3_REAL`;sin inferencia real ni apertura de R3;T3 y app intactos. PASS.

### Evidencia

| Comprobación | Resultado |
|---|---|
| Válido de validación | **PASA6/6** en `VALIDACION_S0B.json` (mismos checks CPS heredados;perfil calf) |
| `.blend` candidato | `assets/models/candidates/t3_s0_known_calf/trazo_t3_s0_known_calf_candidate.blend`,SHA `e4746c2c…` |
| `.glb` candidato | `.../trazo_t3_s0_known_calf_candidate.glb`,SHA `4eeded3b…`,importable |
| Render antes | `docs/media/3d/candidates/t3_s0_known_calf/s0_baseline_front.png` |
| Render después | `.../s0_candidate_front.png` |
| Deltas mm | pantorrilla+9,853;resto0 |

S0b **cierra el peldaño sintético**: aplicar un morph conocido a una copia T3 rigada,renderizar antes/después y exportar conservando estructura. **No estima desde imagen y no acredita T3 real**;CP2 sigue siendo el siguiente bloqueo.

## Resultado
- **S0B PASA5/5 de ejecución.** El bucle aplicar→render→exportar→reabrir funciona con pantorrilla limpia. Evidencia `t3_rgb_v2/s0_calf_loop/{S0_CALF_LOOP.json,VALIDACION_S0B.json}` y candidato/renders en `assets/models/candidates/t3_s0_known_calf/` y `docs/media/3d/candidates/t3_s0_known_calf/`. S0a queda rechazado por cadera+13,52mm;el primer parámetro real será pantorrilla. T3 fuente SHA intacto;sin T3 real todavía.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
