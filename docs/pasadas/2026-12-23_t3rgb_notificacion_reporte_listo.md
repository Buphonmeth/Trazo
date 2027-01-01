# Reporte de pasada — 2026-12-23 — T3-RGB: aviso automático cuando el proceso termina y hay informe

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; mejora de infraestructura de ejecución local: notificar al usuario al terminar un proceso y quedar un informe disponible,sin exigir monitorización en vivo.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Debería avisar al usuario cuando el proceso termina y ya hay un reporte,para que avise sin estar monitoreando en vivo.»
- **Entrega verificable:** `tools/trazo_notificacion.py`; integración en `tools/trazo_rgb_informe_local.py` y `tools/trazo_local_sweep.py`; registro `docs/references/motor_proporciones/t3_rgb_v2/notificaciones/NOTIFICACIONES_T3.jsonl`; `VALIDACION_NTF.json`. Aviso Windows toast best-effort usando `winotify` vendorizado + registro persistente aun si el toast falla.
- **Prueba de aceptación (NTF-1–NTF-5):**
  - NTF-1: cada evento guarda timestamp,kind (`informe_listo`/`barrido_listo`),status,title,message,ruta relativa del informe,SHA-256,exit_code y resumen breve;SQLite no necesario.
  - NTF-2: al terminar `trazo_rgb_informe_local.py` (éxito o fallo con informe escrito) emite evento con ruta al MD y JSON,estado de hashes/consistencia y `measurement_fit`.
  - NTF-3: al terminar `trazo_local_sweep.py` emite **un único** evento final (no por trial) con run_id,verdict,selected/final y ruta SWEEP_REPORT;si no hay finalista también avisa.
  - NTF-4: integración no cambia exit code ni evidencia;si toast falla,se registra error del toast y el evento local sigue existiendo;`TRAZO_NO_DESKTOP_NOTIFY=1` permite pruebas sin popup.
  - NTF-5: probar generación de evento + invocar toast real best-effort;límites:notificación de sistema depende de sesión/focus assist,no es prueba de producto nativo;los scripts CLI largos aún no integrados no notifican automáticamente (se puede invocar el módulo).
  Se exige5/5 de ejecución. No se declara capacidad de estimación nueva.
- **Prueba en la app nativa:** no aplica;notificación del escritorio/infra local.
- **Método de medición de precisión:** no aplica.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**5/5. **Reutiliza:** informe local,launcher,Python y PowerShell/winotify local. **Referencias de la elfa:** no.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] NTF-1: `NOTIFICACIONES_T3.jsonl` contiene eventos con timestamp,kind,status,title,message,ruta,SHA-256,exit_code,summary y resultado del toast. PASS.
- [x] NTF-2: al regenerar el informe se añadió un evento `informe_listo` con `docs/INFORME_LOCAL_T3_RGB.md`,SHA actual,33 etapas,hashes/consistencia OK y `measurement_fit=false`. PASS.
- [x] NTF-3: selftest del launcher (`ntf_selftest_20261224T021456Z`) generó **exactamente un evento** `barrido_listo` al final,con ruta/SHA de su SWEEP_REPORT y resumen del finalista. PASS.
- [x] NTF-4: el informe terminó exit0 y el flujo del selftest no alteró sus trials;con `TRAZO_NO_DESKTOP_NOTIFY=1` el evento persiste aunque no haya popup;errores del toast se capturan sin tumbar el proceso. PASS de implementación;no se simuló un fallo del ejecutable PowerShell.
- [x] NTF-5: toast del informe solicitado/enviado vía winotify vendorizado;no se verificó visualmente la ventana;otros scripts CLI no lo emiten automáticamente. PASS con límite declarado.

### Evidencia y comportamiento

- Módulo: `tools/trazo_notificacion.py`.
- Registro: `docs/references/motor_proporciones/t3_rgb_v2/notificaciones/NOTIFICACIONES_T3.jsonl`.
- Validación: `.../notificaciones/VALIDACION_NTF.json` → **5/5**.
- Evento del informe: `ntf-20261224T021449Z-c7eee7dc`,kind `informe_listo`,desktop dispatch `winotify_async_powershell`,exit0.
- Evento del selftest de launcher: `ntf-20261224T021457Z-4716524f`,kind `barrido_listo`,uno solo para`ntf_selftest_20261224T021456Z`.
- Tests previos de infraestructura tras integrar: **6/6 OK**.

El toast es **best-effort**: el módulo registra que solicitó el aviso y que`winotify` lo despachó asíncronamente,pero no confirma visualmente que Windows lo haya mostrado (depende de sesión/focus assist). Aun si el popup falla,el evento persistente con SHA del informe queda escrito.

## Resultado
- **NTF PASA5/5 de ejecución.** `trazo_rgb_informe_local.py` y `trazo_local_sweep.py` avisan al completarse: escriben un evento persistente con la ruta/SHA del informe y lanzan un toast local best-effort. El selftest confirma un único aviso final del launcher,no uno por trial.
- **Límite:** no es notificación push a través de DSH ni prueba de UI nativa;otros scripts CLI largos aún requieren llamar al módulo manualmente. T3/app/R3 intactos;`measurement_fit=false`.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
