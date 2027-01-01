# Reporte de pasada — 2026-12-23 — T3-RGB: integración de módulos recientes en el informe local

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; deuda de integración: el generador de informe local no incluye los módulos recientes de observación,fusión,solver,proporciones,Sapiens2 y pointmap.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «¿En qué momento vas a usar el launcher y el script que manda reportes? Hay que saber si hay que actualizar e integrar esos módulos.»
- **Entrega verificable:** actualizar `tools/trazo_rgb_informe_local.py` para descubrir/integrar las validaciones recientes con hashes;regenerar `docs/INFORME_LOCAL_T3_RGB.md` y `docs/references/motor_proporciones/t3_rgb_v2/informe_local/INFORME_LOCAL_T3_RGB.json`. No se toca el launcher todavía si no hay barrido real que ejecutar.
- **Prueba de aceptación (INFRA-1–INFRA-4):**
  - INFRA-1: el informe incluye todas las etapas previas y las recientes: Anny probe/identificabilidad1–2vistas,Multi-HMR probes/pose-silueta/landmarks,raphael_extension1/2,estado unificado,fusión,solver,PROP,EST,Sapiens2 seg(probe y sin ropa),BODY1,BODY2,pointmap.
  - INFRA-2: por cada etapa recalcula SHA del manifiesto/JSON fuente contra el campo SHA de su validación;verifica checks_passed/total/result.
  - INFRA-3: añade una sección legible con los números clave de la cadena reciente y actualiza la lectura consolidada para distinguir PASA de ejecución vs capacidad validada;no declarar medición anatómica/T3.
  - INFRA-4: regenerar y comprobar exit0,all_hashes_ok/all_validations_consistent,t3_hash_ok,measurement_fit=false;dejar explícito que el launcher de barridos **no se usó** porque estas pasadas fueron sondas deterministas sin sweep,y que su siguiente uso será un barrido real con config/worker predeclarados.
  Se exige4/4.
- **Prueba en la app nativa:** no aplica;es el generador de informe/infra local,no UI.
- **Método de medición de precisión:** no aplica;auditoría de metadata/hashes.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**4/4. **Reutiliza:** validaciones recientes ya escritas. **Referencias de la elfa:** no se tocan.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] INFRA-1: el generador incluye ahora **33 etapas**: las16 previas y17 recientes (Anny,Multi-HMR,láminas,estado unificado,fusión,solver,PROP,EST,Sapiens2 probe/sin ropa,BODY1,BODY2,pointmap). PASS.
- [x] INFRA-2: regenerado; **33/33 hashes OK** y **33/33 validaciones consistentes**. PASS.
- [x] INFRA-3: añadida sección “Cadena reciente T3-RGB” con cifras clave y aclaración PASA de ejecución≠capacidad validada;lectura de cuerpo primero. PASS.
- [x] INFRA-4: script terminó exit0;T3 hash OK;`measurement_fit=false`;el launcher queda declarado como disponible pero **no usado en T3 real**. PASS.

### Salida

`docs/INFORME_LOCAL_T3_RGB.md` y `docs/references/motor_proporciones/t3_rgb_v2/informe_local/INFORME_LOCAL_T3_RGB.json`:

- `stage_count=33`
- `all_hashes_ok=true`
- `all_validations_consistent=true`
- `t3_hash_ok=true`
- `measurement_fit=false`

La sección nueva resume estado unificado (887/186/186/701),fusión A/B/C53/701/133,solver IoU0,678936→0,722029 y landmarks25,0653→17,3933,PROP/EST,Sapiens2 SNU8/8,BODY2 cobertura55,pointmap2 poses. No convierte ningún PASA de ejecución en validación de pose o forma.

## Resultado
- **INFRA PASA4/4.** El generador de informe local ya integra y audita los módulos recientes;se regeneraron el informe y su índice. **No se usó el launcher** porque estas pasadas fueron sondas deterministas sin barrido;su uso queda reservado para el próximo sweep real con config/worker predeclarados. Los scripts de estos módulos siguen siendo CLI locales;no están todavía integrados como botones/flujo de la app nativa.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
