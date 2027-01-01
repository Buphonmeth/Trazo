# Reporte de pasada — 2026-12-25 — Actualización automática de la UI tras medir en segundo plano

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — acabado del editor T3 dentro de la app nativa.
- **Fase del PLAN_PRODUCTO:** `3` — cuerpo editable.
- **Historia de usuario / objetivo anatómico:** «continúa con la actualización automática» tras verificar que el pipeline sí corre dentro de la app pero la ventana abierta no reflejó el resultado al terminar.
- **Entrega verificable:** lectura de estado sin ventanas vacías/parciales; no relanzar el generador repetidamente mientras el pipeline de foto está activo; la ventana nativa debe pasar por sí sola de estado limpio→mientras mide→plan listo/calidad sin clic ni reinicio; ignorar escrituras transitorias; no afectar estado del modelo.
- **Prueba de aceptación (RA-1–RA-6):**
  - RA-1: `mod_read` lee en búfer temporal y sólo sustituye g_status si obtuvo contenido completo con sello `generated_at`; un fallo transitorio conserva el último estado válido y no pinta ceros.
  - RA-2: durante `MIDIENDO_FOTO` o `APLICANDO`, el sondeo de la UI no lanza otro `trazo_ui_status.py` en cada ciclo; sólo relee el archivo que el pipeline publica de forma atómica. Fuera de ese estado se conserva el refresco habitual.
  - RA-3: `trazo_ui_status.py` conserva escritura atómica; el pipeline sigue refrescando al inicio, en fases y al finalizar; no tocar el modelo para probar.
  - RA-4: compilar app con las correcciones y selftest OK; validar previews no rotas.
  - RA-5: prueba real nativa con CUA: abrir la app final, pulsar Elegir foto y medir, elegir la foto T3, observar sin clic ni cambiar pestaña que aparece el estado de trabajo y luego el plan listo con calidad ámbar y botones; opcionalmente comprobar que al quitar el plan de prueba se limpia la vista sola. Evidencia capturas reales.
  - RA-6: retirar plan sintético activo, dejar UI final SIN_TRADUCIR, app abierta si es posible; registrar lo no cubierto: aplicar R2 desde UI no se prueba aquí, no validación humana. T3 NO APROBADO, measurement_fit=false, R1–R6/R7 sin validar. Actualizar estado/reportes.
- **Prueba en la app nativa:** obligatoria; CUA reparado y autorizado para la app; no forzar avisos de seguridad, si launch falla comprobar si el proceso arrancó, no repetir a ciegas.
- **Método de medición:** observación nativa por capturas CUA y archivo de estado; sin nuevas métricas antropométricas.
- **Medidas de la base:** T3 NO APROBADO; measurement_fit=false; R1–R6 no validados; R7 0/368233.
- **Porcentaje esperado y fallos críticos:**6/6 técnicos; falla si la UI sigue estancada o muestra ceros, si se modifica el estado/modelo, si se rompe selftest.
- **Herramientas reutilizadas:** `screens_modules.c`, `platform_win32.c`, `trazo_ui_status.py`, pipeline foto R2/simetría/calidad ya real; `cua` para clic y comprobación nativa.
- **¿Usa relieve/hull/marcas de la elfa?** No. **Marcas2D:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`REFRESCO_AUTOMATICO_NATIVO_VERIFICADO_EN_VIVO`

## Verificación

- [x] RA-1: `screens_modules.c` SHA `535e00c2…f017`. `mod_read` lee en búfer temporal, exige archivo completo terminado en nueva línea y sello `generated_at=`; si falla conserva `g_status` anterior en vez de pintar ceros. Instrumentación temporal con traza confirmó el fallo real: `READ_OK ruta=1` antes de abrir el selector y `READ_MISS ninguna ruta abrio` al elegir la foto. Diagnóstico retirado del código y log temporal eliminado.
- [x] RA-2: causa raíz encontrada: `GetOpenFileNameA` cambió el directorio de trabajo del proceso al seleccionar la imagen; los caminos relativos del estado dejaban de resolver. `platform_win32.c` SHA `09c118a2…38ce` guarda CWD con `GetCurrentDirectoryA` y lo restaura con `SetCurrentDirectoryA` al salir de ambos selectores (imagen y JSON), incluso al cancelar/fallar. Además `mod_read` usa ahora ruta anclada a `GetModuleFileNameA(NULL)` (`<exe>/../docs/references/UI_MODULES_STATUS.txt`) con respaldo. La lectura se limita a cada0.2s (no en cada fotograma) y el sondeo no relanza Python mientras `MIDIENDO_FOTO/APLICANDO`; sólo relee lo que el pipeline ya publica atómicamente. 
- [x] RA-3: `trazo_ui_status.py` SHA `2748decd…edf2` mantiene escritura atómica temporal+reemplazo. Pipeline no modificado en esta pasada; publica progreso/final como antes. Prueba en vivo recorrió MIDIENDO→PROPUESTA_LISTA.
- [x] RA-4: build final exit0; selftest `OK`54 marcos según contrato existente; previews regeneradas. Binario final `dist/AvatarTrainingSuite.exe` SHA `0e7887200634b88fc0fad40bdc756853fdbf29b88149b50cbc51cf6c0cea8e68`,781689B. Respaldo inmediato previo `build/AvatarTrainingSuite_pre_refresco_en_vivo_20261225.exe` SHA `bf323429…35fb`. Se probaron variantes intermedias con instrumentación pero no quedaron en el binario final.
- [x] RA-5: **prueba nativa real final con CUA**. Se abrió el binario corregido y se pulsó físicamente Módulos→Resultado. Clic real en `Elegir foto y medir`, diálogo nativo Open, selección del render T3 sintético y Open. Sin más clics ni cambio de pestaña: a los2.6s la ventana mostró `Midiendo tu foto «after_custom_front.png» · leyendo silueta y puntos en local…` en ámbar y el botón gris `Midiendo foto… espera`. El pipeline terminó en **48.92s**(07:38:24→07:39:13Z). Captura posterior a las07:39:18Z, sin entrada adicional: la misma ventana mostró sola el plan listo, **8 directas+0 inferidas,7 con peso,mejora esperada30.8%,Calidad COBERTURA LIMITADA**,motivos en ámbar y botones `Aplicar propuesta al modelo`/`Elegir otra foto`. Luego se retiró el plan sintético de prueba y a los pocos segundos la ventana volvió sola a `sin foto medida` con botón `Elegir foto y medir`. Evidencias nativas reales: `docs/media/ui/20261225_nativo_refresco_midiendo.png` SHA `4cd70452…8832`; `..._nativo_refresco_plan_listo.png` SHA `6490984d…b9e0`. Estado final archivo/UI `SIN_TRADUCIR/NO_INFORMADA`. La app quedó abierta y respondiendo (PID11812). 
- [x] RA-6: no se tocó estado `bbd161fc…ab4fd` ni candidato estático `9725ecb5…f63e`; no se pulsó Aplicar/Guardar. Siguen pendientes fuera de esta pasada: aplicar un plan R2 de punta a punta desde la UI (no probado) y validar con fotos humanas reales. La actualización automática de la UI tras medición y al limpiar el plan quedó **verificada en vivo en el binario final**. T3 NO APROBADO; measurement_fit=false; R1–R6 no validados; R7 0/368233.

## Resultado y decisión

- **Porcentaje técnico:**6/6(100%). **Estado:** `ACTUALIZACION_AUTOMATICA_NATIVA_VERIFICADA_EN_VIVO`.
- **Entregado:** UI que progresa sola, sin reinicios ni clics extra, desde la selección de foto hasta plan listo con calidad visible, y regresa sola a limpio al retirar el plan. Causa raíz CWD restaurada y lectura robusta.
- **Pendiente:** aplicar plan R2 desde la UI de punta a punta y validar precisión con fotos reales; nada de esto último se autoproclama.

## Registro de alcance

- `PRODUCTO`: acabado de actualización automática visible; no ampliar modelo ni UI funcional.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.

> Actualización posterior: `2026-12-25_t3rgb_aplicar_r2_ui_e2e.md` probó también APLICANDO→APLICADA de punta a punta en la app, con despachador real, render/jiggle y restauración byte-exacta del usuario.
