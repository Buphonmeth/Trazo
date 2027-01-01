# Reporte de pasada — 2026-12-21 — T1 con muestreo de video ampliado

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T1` — Mesa de Base 3D; segunda prueba con más muestras del video solicitadas por el usuario.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «Como operador de la base 3D, quiero comprobar la calibración de más fotogramas del video —no solo 9 triptychs— para ver si aparecen vistas angulares fiables que permitan completar/limpiar el hull.»
- **Entrega verificable:** muestreo ampliado (máscaras nativas y componentes) + repetición de `tools/trazo_base3d.py calibrate` con todos los triptychs disponibles + JSON/overlays actualizados y decisión T1/T2.
- **Prueba de aceptación:** procesar nuevos fotogramas con TrazoMeasure nativo; clasificar cuántos son triptych; calibrar los paneles frontales de todos los triptychs con ángulo/escala/dx; comprobar si aparece al menos una vista rotada extra con IoU ≥0,97; registrar porcentaje de éxito y decidir. Si no aparece, T1 sigue insuficiente y se pasa a T2.
- **Herramientas existentes que reutilizo:** `dist/measure/TrazoMeasure.exe` y BiRefNet, `tools/trazo_base3d.py`, `TrazoCompare`, hull frame0, máscaras previas.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** Sí, la línea activa de base anatómica.
- **Integración en el generador (obligatoria):** un resultado T1 suficiente permitiría construir/limpiar una base candidata; si no, el muestreo y calibración quedan como evidencia para T2 y para no repetir trabajo.
- **Marcas 2D — prioridad y estado:** capa R7 preparada (368 233 px) sin aplicar al hull; esta pasada no aplica marcas nuevas; no se filtran.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** **6 casos**: C1 control frame0 ≥0,96; C2 ocupación generada; C3 todos los triptychs muestreados evaluados; C4 overlay por vista; C5 al menos una vista rotada (frame≥16) ≥0,97; C6 veredicto y decisión registrados. Éxito alto ≥90 % (6/6) sin fallo crítico. Si C5 sigue falso, se registra AVANZA_T2.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`BASE_ANATOMICA / T1 NO SUFICIENTE` — muestreo ampliado a 60 máscaras y 34 triptychs; T1 sigue 5/6 = 83,3 %; siguiente T2.

## Pedido literal

> «creo que no tienes muestras suficientes del video y ademas tienes que seguir con el plan»

## Cambio único

- Ampliar el muestreo de fotogramas del video (zona triptych cada 2 frames desde 0 hasta ~64; resto cada 4 frames hasta el final), obtener máscaras con TrazoMeasure nativo, clasificar paneles y repetir la calibración T1 sin cambiar la malla. Si T1 no es suficiente, pasar a T2.

## Resultado

- Muestreo final: **60 máscaras** nativas/conjunto, **34 triptychs** (frames 0–58, paso2 en zona triptych) y 26 vistas únicas. Máscaras nuevas con `TrazoMeasure.exe` nativo (~15 s/frame); guardadas en `build/video_mask_*.npy`; componentes en `build/video_masks_multiframe_components.json`.
- T1 repetido con `--targets 0,1,2,4,6,8,10,12,14,16,18,20,22,24,25,26,28,30,32,34,36,38,40,42,44,46,48,49,50,52,54,56,57,58`; reporte `docs/references/t1_calibration_more.json`, overlays `docs/references/t1_calibration_overlays_more/`.
- Control frame0 **0,9849**; frames1–8 .972–.984 (frente); mejor fuera de frente: frame44 0,8868 (az15°), frame46 0,8848 (az55°), frame48/49 0,8600 (az70°); frames 50–58 bajan a .739–.834. **Ninguna vista rotada (≥frame16) alcanza .97.**
- Casos: C1 true, C2 true, C3 true (34 vistas evaluadas), C4 true, **C5 false**, C6 true → **5/6 = 83,3 %** <90. No se culpa al tamaño de muestra: con 34 triptychs la conclusión no cambia.
- **Decisión:** T1 insuficiente; por regla de porcentaje no se pule más: **siguiente T2 · Estudio de Marcas 2D/R7**. No se cambió la malla; la capa R7 sigue preparada y sin aplicar al hull; no se tocaron texturas.
- `ESTADO_ACTUAL.md` y `ORDEN_HERRAMIENTAS.md` actualizados con el resultado ampliado.
