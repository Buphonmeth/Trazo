# Reporte de pasada — 2026-12-24 — T3-RGB: éxito útil con inferencias en la app

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — rama B T3-RGB; hacer operable en la app el criterio de éxito útil aproximado: los huecos rellenados con simetría o estándar cuentan como cobertura, con confianza menor y trazabilidad separada.
- **Fase del PLAN_PRODUCTO:** `3` — estimador de proporciones sobre verdad sintética (apoyo técnico de la rama T3-RGB).
- **Historia de usuario / objetivo:** «Modifica la aplicación para que el statement funcione: el éxito útil debe subir al rellenar con inferencias, sin confundirse con exactitud ni observación directa.»
- **Entrega verificable:** `trazo_consumidor_forma.py` calcula y persiste `PROGRESO_UTIL_FORMA.json`; el despachador actualiza la progresión tras `simetria` y en `pose_workflow07/cadena`; `trazo_ui_status.py` y la pantalla T3-RGB de la app muestran éxito útil, cobertura observada y confianza ponderada; app recompilada.
- **Prueba de aceptación (PU-1–PU-6):**
  - PU-1: contar objetivos finitos con peso>0 sobre el total; resultado esperado 64/64 = 100 % de éxito útil.
  - PU-2: separar observado directo 54/64 = 84,375 %; inferidos 10 = 4 simetría + 6 estándar; confianza ponderada = Σpesos/64 = 56,3/64 = 87,96875 %.
  - PU-3: persistir `PROGRESO_UTIL_FORMA.json` con definición, conteos, pesos, desglose y límites; no llamarlo precisión ni validación anatómica.
  - PU-4: tras ejecutar `simetria` en la app, encadenar `progreso_forma`; incluirlo también en `pose_workflow07` y `cadena`. Reejecutar el flujo para comprobar que los campos se actualizan.
  - PU-5: exponer los campos a la UI y mostrar en T3-RGB «éxito útil», observado directo, confianza ponderada e inferidos por simetría/estándar.
  - PU-6: compilar la app y pasar el selftest integrado; no se declara clic real CUA ni producto validado. T3 sigue NO APROBADO; `measurement_fit=false`; R7 0/368233.
  Se exige 6/6 técnicos; si el clic CUA no se hace se declara pendiente.
- **Prueba en la app nativa:** campos nuevos en T3-RGB y selftest de la app recompilada; clic real CUA no verificado.
- **Método de medición de precisión:** el «éxito útil» es una métrica de completitud de objetivos ponderados (54 directos, 4 simétricos, 6 estándar). No es precisión anatómica, probabilidad de acierto ni validación de forma. La confianza ponderada usa pesos heurísticos 1,0/0,35/0,15.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. No cambia ningún gate.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6/6 técnicos; fallo crítico: confundir cobertura útil con precisión o no actualizar el indicador tras simetría.
- **Herramientas existentes que reutilizo:** `trazo_simetria.py` y `MEDIDAS_SIMETRIA.json`; `trazo_consumidor_forma.py` y `OBJETIVOS_PONDERADOS.json`; `trazo_laboratorio_acciones.py`; `trazo_ui_status.py`; `screens_modules.c`; `build_win.py`.
- **¿Usa relieve/hull/marcas/referencias de la elfa?** No.
- **Integración en el generador:** el nuevo indicador hace que la completitud útil alimente la UI y el futuro solver; no produce por sí solo un personaje ni valida morfos.
- **Marcas 2D — prioridad y estado:** no se tocan marcas 2D; R7 sigue 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_BASE_ANATOMICA`

Solo el usuario puede marcar `APROBADO_POR_USUARIO`. No usar «terminado/completo»
si el flujo de usuario o el activo de base no está probado.

## Pedido literal del usuario

> modifica la aplicacion para que el statement que acabas de dar funcione

## Qué herramienta/producto mejora esta pasada

- Capacidades que faltan: un marcador de éxito útil que cuente valores rellenados como cobertura y muestre por separado la observación directa y la confianza ponderada.
- Opciones presentadas al usuario: no se abrió una alternativa; el usuario pidió hacer operativo el criterio acordado.

## Punto de partida

- Fase, capa y archivos afectados: `trazo_consumidor_forma.py`, `trazo_laboratorio_acciones.py`, `trazo_ui_status.py`, `screens_modules.c`.
- Escena/archivo base y versión: T3 SHA `d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6`; pesos 1,0/0,35/0,15 en `weights`.
- Estado en `docs/ESTADO_ACTUAL.md`: 64 objetivos ponderados, 54 directos, 4 simetría, 6 estándar; no existía marcador de éxito útil en UI.
- Bloqueo o intento anterior: el indicador sólo existía como conteo de rellenos, no como nivel de éxito que sube al completar objetivos.

## Cambio único

- Qué se cambia: añadir cálculo `useful_progress` en el consumidor de forma, escribir `PROGRESO_UTIL_FORMA.json`, encadenarlo tras simetría, exponer campos en UI y mostrar línea en T3-RGB.
- Qué **no** se toca y por qué: T3, BODY2, mediciones, modelo de pesos, jacobiana y gates. No se cambia el sentido de los pesos ni se declara precisión.
- Parámetros: éxito útil = 100×objetivos_finitos_con_peso_mayor_cero/total; confianza ponderada = 100×Σweight/total; cobertura directa = 100×#observado_directo/total.
- Copia de seguridad/rollback: respaldo del .exe previo antes de recompilar; artefacto de progreso nuevo y regenerable. Rollback: restaurar exe y eliminar `PROGRESO_UTIL_FORMA.json` y los campos UI.

## Verificación

### Si `BASE_ANATOMICA`
- [x] Activo que deja esta pasada: indicador persistido y visible; no cambia malla.
- [x] Prueba de forma/calidad y comparación con referencias aplicables: completitud de objetivos ponderados; no validación anatómica.
- [x] Todas las marcas pedidas localizadas y aplicadas a la malla (R7 si aplica): no aplica; R7 sigue 0/368233.
- [x] Inventario de marcas 2D actualizado: sin cambios.
- [x] Cómo se integra en el generador: actualización automática tras simetría y visualización en T3-RGB; el solver aún falta.
- [x] Limitaciones o fallos residuales: el éxito útil mide completitud; no es precisión, probabilidad de acierto ni validación. La app aún no tiene solver que consuma los pesos.

Capturas, rutas y valores medidos (no solo impresiones):

- Antes: sin marcador de éxito útil; sólo conteo de rellenos.
- Después: `trazo_consumidor_forma.py` (SHA `85a57992e8ac24ddc612859cb2d66fd5c07981734d00778f5e9e9092707c8f3c`) escribe `forma_R1/PROGRESO_UTIL_FORMA.json` (SHA `5b7918ea0735575a88f342f4f8e74a700835974c154cda8b696ba52085773098`) con `status=COBERTURA_UTIL_COMPLETA_CON_INFERENCIAS_TRAZABLES`, `exito_util_pct=100.0` (64/64), `cobertura_observado_directo_pct=84.375` (54/64), `confianza_ponderada_pct=87.96875` (Σpesos 56,3/64). Inferidos usados: 10 = 4 simetría + 6 estándar; aporte a éxito útil +15,625 pp; incremento de confianza ponderada +3,59375 pp sobre lo observado. El denominador es el universo previsto de 64 objetivos (8 poses ×4 partes×2 lados): con sólo los 54 directos el éxito útil sería 84,375 %; al añadir los 10 inferidos sube a 100 % y la confianza a 87,969 %.
- Automatización probada: acción `simetria` del despachador terminó `TERMINADO_OK` y encadenó `progreso_forma:0`, `informe:0`, `review:0`; el archivo de progreso se regeneró. `pose_workflow07` y `cadena` también incluyen `progreso_forma`.
- UI: `trazo_ui_status.py` pasa a **392 campos** con `t3rgb_forma_exito_util_pct=100.0`, `t3rgb_forma_confianza_ponderada_pct=87.96875`, `t3rgb_forma_observado_directo_pct=84.375`, `t3rgb_forma_inferidos_total=10`. Captura del preview `docs/media/ui/20261224_t3rgb_progreso_util.png` revisada: T3-RGB muestra la línea «Éxito útil de forma: 100.0% (64/64) · observado directo 84.4% (54/64) · confianza ponderada 88.0% · inferidos usados 10 (simetría 4, estándar 6)».
- App compilada: `dist/AvatarTrainingSuite.exe` 744 510 bytes SHA `374b6f6351a6d8ce2a4258082c5b30d0f88c89a71ac6293a62573c189be64847`; respaldo `build/AvatarTrainingSuite_pre_progreso_util_20261224.exe` SHA `1e77524a…6c4`. `build_win.py --selftest` OK, 54 fotogramas. Clic real CUA sobre la app recompilada no verificado.
- Regresión o fallo residual: el indicador no mide exactitud ni validación; no sustituye el solver ni arregla la medición de cinco secciones no confiables. T3 y gates intactos.

## Resultado y decisión

- Qué queda **realmente** aplicado y qué queda pendiente: éxito útil calculado, persistido, actualizado automáticamente tras simetría y visible en la app. El solver que consume los objetivos y la corrección de las mediciones/pose siguen pendientes.
- **Porcentaje de éxito medido:** 6/6 técnicos = 100 %; log recompilado/selftest OK; clic real CUA pendiente y no contado.
- **Decisión de pulido o avance:** el criterio de éxito útil aproximado queda operativo en la app. No se presenta como precisión ni como desbloqueo de `measurement_fit`.
- ¿Avanza la fase? sí en completitud/medición operativa: al rellenar con inferencias, el éxito útil sube de 84,375 % a 100 % y la confianza ponderada a 87,969 %; no se declara forma validada.
- Siguiente paso del PLAN_PRODUCTO: consumir este indicador en el solver futuro; corregir medición y pose siguen pendientes.
- ¿Necesita revisión/aprobación del usuario? No para esta pasada técnica; activo sigue NO APROBADO.
- `docs/ESTADO_ACTUAL.md` actualizado: sí.

## Registro de alcance

- Capa usada (BASE_ANATOMICA/PRODUCTO) y por qué no es una desviación: `BASE_ANATOMICA`; métrica de completitud de objetivos del motor de forma.
- Activo reutilizable o capacidad de usuario: éxito útil visible y actualizado en la app.
- ¿Se abandonó alguna parte necesaria del flujo? No; no se toca relieve/hull/marcas/ropa y se preservan R7 y gates.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
