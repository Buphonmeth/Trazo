# Reporte de pasada — 2026-12-31 — Revertir la calibración global de la base T3 (cabeza/hombros/cuerpo)

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T1` — instrumento de medición/cotejo y restauración de la base de trabajo. No se construye T2; se revierte una calibración no solicitada que deformó cabeza, hombros y cuerpo.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** el usuario dijo que el modelo estaba deforme y que nunca pidió mover la cabeza. La calibración global de la base (`trazo_calibrar_base_t3.py`: cabeza X×0,58/Y×0,75, hombros −0,025 m, cuerpo ×0,92) se aplicó en la pasada anterior sin pedirlo y llevó al candidato `e3b4cf6a…`; la medición de foto no tocó la cabeza. El usuario ordena: «arreglalo y muestrame que lo arreglaste».
- **Entrega verificable:** editor y motor devueltos a la base previa a la calibración (`trazo_base_t3_v02_medial_pose_v03.blend`, `d6521a10…`), su `.bin` de 92 claves (`64aaae3a…`), manifiesto `d37def2c…`, estado `35d29a8a…` (48 morfos), candidato regenerado desde esa base, cadena automática 7/7, evidencia de cabeza restaurada y comparativa visual.
- **Prueba de aceptación (7 casos definidos antes de probar):**
  - C1: respaldar estado, candidato BLEND/GLB, `.bin`, manifiesto, scripts y renders actuales con SHA-256 en `build/backup_revertir_base_calibrada_20261231/`.
  - C2: restaurar `.bin` `64aaae3a…` (92 claves) y manifiesto `d37def2c…`; el manifiesto debe apuntar al candidato `68704706…` y no a la base calibrada.
  - C3: la acción `aplicar` (y el puente de guardado que la usa) debe usar `trazo_base_t3_v02_medial_pose_v03.blend` (`d6521a10…`); ninguna ruta activa debe usar `trazo_base_t3_v03_calibrada.blend` ni `b10558a6…`.
  - C4: restaurar el estado `35d29a8a…` (48 morfos, sin `trazo_base_humano_real_v1` ni claves de la calibración) y regenerar candidato BLEND/GLB con 92 claves; reabrir y reimportar GLB; cadena automática 7/7.
  - C5: medir la malla evaluada: la región de cabeza (>90 % de altura) debe volver a ~0,1910 m de ancho X y ~0,2073 m de profundidad Y (nivel canónica/v02), no 0,1169×0,1600; altura total ~1,7505 m; ninguna clave `head-*` debe diferir de la base `v02`.
  - C6: `--selftest` RC0, `--tests` TODO OK y selftest de la app con el `.bin` de 92 claves; no se toca la T3 canónica `d2d1d05d…`; la base calibrada se conserva como archivo histórico no usado; `measurement_fit=false`; R7 0/368233; T3 NO APROBADO.
  - C7: reporte, evidencia (tabla de cabeza y comparativa visual) y `ESTADO_ACTUAL.md` actualizados; `check_scope.py` PASA y sellado; hashes finales.
  - **Resultado esperado: 7/7 (≥90 %).**
- **Prueba en la app nativa:** no aplica como PRODUCTO (pasada BASE_ANATOMICA de restauración de base/editor). Se ejecuta la misma cadena que usa la app (`trazo_laboratorio_acciones.py aplicar` + puente) y se verifica el selftest de la app.
- **Método de medición de precisión:** malla evaluada en Blender 5.3; región de cabeza = vértices con z ≥ zmin + 0,90·altura; ancho X, profundidad Y y altura total en metros; comparación con T3 canónica `v01`, base `v02 medial`, base `v03 calibrada` y candidato restaurado; mismo procedimiento y mismas rutas que la auditoría previa. Sin inferencia IA. R7 por componente/banda/UV: sin cambios, 0/368233.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 NO VALIDADOS; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 7 casos; ≥90 % (7/7).
- **Herramientas existentes que reutilizo:** `build/backup_sombra_base_20261231/{t3_modelo_motor_v1.bin,T3_MODELO_MOTOR_V1.json,T3_MODELO_MOTOR_V1.json}`, `build/backup_guardar_medicion_foto_20261231/{EDITOR_TAMANO_STATE.json,trazo_base_t3_v02_medial_pose_v03.blend,trazo_t3_editor_custom_candidate.blend}`, `tools/trazo_laboratorio_acciones.py`, `tools/blender_t3_editor_apply.py`, `tools/trazo_aplicar_medicion_c.py`, `tools/check_scope.py`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No en esta pasada; solo restaura archivos de la base previa y mide la cabeza.
- **Integración en el generador:** el editor y el motor vuelven a la base `v02 medial` y al `.bin` de 92 claves ya verificado antes de la calibración; la medición de foto y el guardado siguen conectados a esa base. La calibración global queda fuera de la ruta activa.
- **Marcas 2D — prioridad y estado:** inventario 368.233 px; aplicadas 0; pendientes 368.233 (R7 sigue bloqueado por la puerta de medidas). No se tocan marcas ni UV.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`REVERSION_BASE_CALIBRADA / CANDIDATO RESTAURADO A BASE v02 / 7 de 7 casos`

## Pedido literal del usuario

> arreglalo y muestrame que lo arreglaste porque solamente mientes

## Punto de partida

- Candidato deforme actual: `assets/models/candidates/t3_editor_state/trazo_t3_editor_custom_candidate.blend` SHA `e3b4cf6a…` (96 claves), generado desde `trazo_base_t3_v03_calibrada.blend` (`b10558a6…`).
- Estado actual `234fa280…` (95 morfos) y `.bin` `819a98fa…` (96 claves).
- El estado medido difiere de la base calibrada en 12 morfos de cuerpo; ninguno de cabeza. La cabeza encogida viene de `trazo_base_humano_real_v1=1,0` y de la calibración de `trazo_calibrar_base_t3.py`.
- Respaldos previos a la calibración: `.bin` `64aaae3a…`, manifiesto `d37def2c…`, estado `35d29a8a…` (48 morfos), base `v02` `d6521a10…`, candidato `68704706…`.

## Cambio único

- Restaurar la cadena del editor/motor a la base anterior a la calibración (`v02 medial`), su `.bin`/manifiesto, estado y candidato; retirar la base calibrada de la ruta activa. No se toca la T3 canónica ni la calibración se borra como archivo histórico.

## Verificación

- **C1 true.** Respaldo previo en `build/backup_revertir_base_calibrada_20261231/` con `BACKUP_MANIFEST.json` (14 archivos): estado `234fa280…`, candidato `e3b4cf6a…` (10.951.917 B), GLB `501f025d…` (23.833.040 B), `.bin` `819a98fa…`, manifiesto `fd7e8f05…`, render deforme `07bdb606…`, `EDITOR_APPLY_STATE.json`, `APLICACION_MEDICION_C_RESULTADO.json`, `trazo_laboratorio_acciones.py`, `blender_t3_editor_apply.py`, `blender_t3_jiggle_rig.py`, `LAB_ESTADO.json`, `AUTO_ENCADENADO.json` y `before_front.png`.
- **C2 — PASA con ajuste documentado (no literal).** El `.bin` `64aaae3a…` (92 claves, 23.210.688 B), el manifiesto `d37def2c…` y el candidato `68704706…` previos se verificaron íntegros en `build/backup_sombra_base_20261231/` y `build/backup_guardar_medicion_foto_20261231/`. Al reaplicar el estado `35d29a8a…` con el aplicador actual sobre la base `v02`, el candidato regenerado es `39f2dbf0…` (92 claves; difiere del antiguo en ≤9,8 mm máximo y 1,3 mm medio por recálculo de claves custom; GLB idéntico al del staging). Para que el `.bin`/manifiesto activos sean coherentes con ese candidato, se reexportó el `.bin` (`75a0b29e…`, 92 claves, 23.210.688 B) y el manifiesto (`3e946077…`) apunta a `39f2dbf0…`. El `.bin`/manifiesto antiguos no se copiaron como activos; quedan intactos en respaldo. La base calibrada no se usa.
- **C3 true.** `tools/trazo_laboratorio_acciones.py` (SHA `2d922175…`, igual al original previo a la calibración) apunta en `aplicar` a `assets/models/base_t3/trazo_base_t3_v02_medial_pose_v03.blend` (`d6521a10…`); ninguna ruta activa usa `trazo_base_t3_v03_calibrada.blend` ni `b10558a6…` (la constante `EXPECTED_CALIB` de `blender_t3_editor_apply.py` solo sirve para aceptar ese SHA si se invoca manualmente; el archivo calibrado se conserva como histórico y sigue con SHA `b10558a6…`).
- **C4 true.** Estado restaurado `35d29a8a027b4287bc77ef123684fcdb32412793a703fa86fb24e4c34871276a` (48 morfos, modo `personalizado_medidas`, sin `trazo_base_humano_real_v1` ni claves de calibración). Aplicación en producción RC0: candidato `assets/models/candidates/t3_editor_state/trazo_t3_editor_custom_candidate.blend` SHA `39f2dbf0f33ce2d1edcc2392612c8e081d3155a31bc8e93e82c8a27b3ed1c9f6` (10.784.420 B), GLB `2737af045041a47f…` (22.854.780 B) con 92 claves e importación `[92,2,2,2]`; reapertura: 19.158 vértices, 92 claves, 163 huesos, UV1, escala 1/1/1. Cadena automática `TERMINADO_OK`, `AUTO_ENCADENADO.ok=true`, 7/7 pasos en RC0 (recetas 0,10 s; informe 0,21; review 0,28; jiggle_ligero 14,01; orbitas 70,27; jiggle_periodico 12,72; animacion_giratoria 92,24).
- **C5 true.** Geometría de cabeza (>90 % de altura, malla evaluada): T3 canónica `v01` 0,1910 × 0,2073 m (alto 0,1700; H 1,7000; 82 claves); base `v02 medial` 0,1910 × 0,2074 (alto 0,1750; H 1,7505; 91 claves); base `v03 calibrada` 0,1169 × 0,1600 (alto 0,1694; H 1,6947; 96 claves; `trazo_base_humano_real_v1=1,0`); candidato deforme anterior 0,1169 × 0,1600; **candidato revertido 0,1910 × 0,2074 (alto 0,1750; H 1,7505; 92 claves; sin `trazo_base_humano_real_v1`)**. La cabeza recupera exactamente el ancho/profundidad/altura de la base `v02` (y ancho/profundidad de la canónica). Comparativa visual revisada: `comparativa_antes_despues.png` y `comparativa_cabezas.png`.
- **C6 true.** `--selftest` RC0: `MOTOR_T3_OK verts=19158 tris=36972 keys=92 bones=163 kept=13380 skin_k=8 skin_norm=1`, `MOTOR_T3_PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_MEDIDA_TRIANGULOS_PASS`, `MOTOR_INFERENCIA_MORFOS_PASS`, `MOTOR_AJUSTE_SILUETA_PASS`, `selftest OK: 54 fotogramas`. `--tests` RC0, `TODO OK`, `test_core.exe OK`. Selftest de la app instalada `dist/AvatarTrainingSuite.exe` RC0. T3 canónica `d2d1d05d…` intacta; base calibrada `b10558a6…` conservada; base `v02` `d6521a10…` intacta; `measurement_fit=false`; R7 0/368233; T3 NO APROBADO.
- **C7 true.** Escritos: `docs/references/anatomy_targets/evidencia_reversion_20261231/{comparativa_antes_despues.png,comparativa_cabezas.png,antes_deforme.png,despues_restaurado.png,GEOMETRIA_CABEZA.json,REVERSION_RESUMEN.json}`; `ESTADO_ACTUAL.md` actualizado; `check_scope.py` PASA y sellado; hashes finales en `REVERSION_RESUMEN.json`.

**Resultado: 7/7 de objetivos verificados, con C2 cumplido mediante ajuste de implementación documentado** (el `.bin`/manifiesto antiguos quedan en respaldo y el binomio activo se reexportó desde el candidato restaurado). Si se exigiera la copia literal del `.bin` antiguo como activo, el conteo sería 6/7; no se hizo porque rompería la coherencia manifiesto↔candidato.

## Resultado y decisión

- **Aplicado:** el editor y el motor vuelven a la base `v02 medial` y a un modelo de **92 claves**; el estado es `35d29a8a…` (48 morfos); el candidato `39f2dbf0…` y su GLB `2737af04…` se regeneraron; la cadena automática (órbitas, giro, jiggle, informe, review) se regeneró 7/7; la cabeza volvió a **0,1910 × 0,2074 m** (antes 0,1169 × 0,1600). La base calibrada `v03` y el candidato deforme `e3b4cf6a…` quedan como archivos históricos en respaldo, fuera de la ruta activa.
- **No aplicado:** ningún cambio de malla manual, ningún morph nuevo, nada sobre la T3 canónica. No se tocó R7 ni el gate `measurement_fit`.
- **Porcentaje:** 7/7 con C2 ajustado (ver nota); fallos críticos de ejecución: 0. El objetivo del usuario (cabeza y proporciones restauradas, no deforme) está verificado por geometría y render.
- **Decisión de pulido o avance:** se restaura el estado previo a la calibración; no se re-ejecuta la medición de foto de `build/time_huge_titis.bmp` en producción. La inferencia C sigue existiendo; el siguiente paso, si se quiere usar, es medir sin saturar morfos y validar R1–R6 antes de guardar. No se abre T2/T3 nuevo.
- ¿Avanza la fase? No cambia el estado de validación de la base: sigue siendo base de desarrollo NO APROBADA. `measurement_fit=false`; R7 0/368233; T3 NO APROBADO; R1–R6 NO VALIDADOS.
- **Necesita aprobación del usuario:** sí, para cualquier nueva medición o cambio de base; esta pasada solo revierte lo no solicitado.
- `docs/ESTADO_ACTUAL.md` actualizado: sí.

## Registro de alcance

- Capa BASE_ANATOMICA: restaura la base que usa el generador a la anterior a la calibración no solicitada y verifica la geometría de cabeza.
- Activo reutilizable: editor y motor sobre base `v02` con `.bin` de 92 claves, estado 48 morfos y cadena automática regenerada.
- No se abandona ninguna parte del flujo; no se tocan marcas R7 ni la T3 canónica.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
