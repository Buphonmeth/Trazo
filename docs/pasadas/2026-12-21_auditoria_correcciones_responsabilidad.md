# Reporte de pasada — 2026-12-21 — Auditoría de la app, corrección de estados y redundancias

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T4` — Estado del personaje y visor 3D; pasada de **integración/auditoría de la app**, no nuevo prototipo externo.
- **Fase del PLAN_PRODUCTO:** `2` — base editable e integrada en el generador.
- **Historia de usuario / objetivo anatómico:** «Como usuario, quiero entender qué puede hacer realmente la app, no ver como terminado lo que solo está en scripts, y que los menús/estados no muestren funciones duplicadas o engañosas.»
- **Entrega verificable:** inventario real de funciones nativas vs scripts externos; corrección de los estados que dieron por suficiente una herramienta sin UI; protección del protocolo para que la integración nativa sea puerta obligatoria; revisión de menús/duplicados de la app; informe `docs/INFORME_AUDITORIA_APP.md` con hallazgos, cambios y pendientes.
- **Prueba de aceptación (casos definidos antes de probar):** **5 casos**: C1 inventario reproducible de capacidades de la app (menú/acciones reales); C2 corregidos los estados/procentajes que no exigían integración nativa; C3 la suficiencia de producto exige prueba dentro de la app desde ahora (protocolo/checker/estado); C4 detectadas y clasificadas redundancias/opciones no integradas de la app; C5 informe generado con evidencia. Éxito alto ≥90 % (5/5). Si algo no se puede corregir, se informa.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** edición de `app/src/main/c/menu.c` y `screens_3d.c`; recompilación con `build_win.py --app --preview`; ejecución de 65 pruebas + selftest de 54 fotogramas. La auditoría de capacidades se hace sobre menú/acciones reales de `AvatarTrainingSuite.exe`; no se declara integrada ninguna capacidad T4–T7 que siga en scripts.
- **Herramientas existentes que reutilizo:** código C y binario `app/src/main/c/`, `dist/AvatarTrainingSuite.exe`, scripts `tools/trazo_*.py`, `docs/ORDEN_HERRAMIENTAS.md`, `ESTADO_ACTUAL.md`, `PROTOCOLO_COPIA_REFERENCIAS.md`, resultados `t3..t7` y `build_win.py` (no se cambia el protocolo de medición).
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No en esta pasada: es una auditoría de producto. La línea de referencias/hull/R7 sigue activa y pendiente; no se archiva.
- **Integración en el generador (obligatoria):** toda capacidad T4–T7 que solo corría por CLI/Blender no se contará como producto hasta estar en la app; se registrará como motor externo candidato. Se corrigen los estados y las puertas.
- **Marcas 2D — prioridad y estado:** R7 preparada, no aplicada al hull; sin cambios. La auditoría no toca esa línea.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 5 casos; umbral ≥90 % (5/5). Se espera que la integración nativa siga pendiente y se registre como brecha principal, no como éxito.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO` — auditoría/remediación de lo que quedó mal fuera de la app; informe en elaboración.

## Pedido literal

> «corrige lo que dejaste mal y revisa que quedo redundante o mal en la aplicacion y genera un informe»

## Cambio único

- Auditar fuente/menús y estados; corregir reglas que dejaban avanzar sin integración nativa; generar informe con hechos y pendientes. No se hacen cambios de malla ni se afirma una integración que no exista.

## Resultado

- **C1** inventario reproducible: menús/acciones revisados en `menu.c`; `app.c:842 app_export_3d`; `screens_3d.c`; hash/versión de binarios y fechas; listado `dist/`. true.
- **C2** estados corregidos: T4–T7 marcados `PROTOTIPO_EXTERNO_NO_INTEGRADO / NO_SUFICIENTE_PRODUCTO` en resultados/reportes/estado; los porcentajes de núcleo se etiquetan `core_success_percent`; ningún T4–T7 cuenta como producto. true.
- **C3** nueva puerta: protocolo sección 15, AGENTS, plantilla y `check_scope.py` exigen `Prueba en la app nativa` para `PRODUCTO`; si falta, no pasa. true.
- **C4** redundancias clasificadas y corregidas: eliminadas dos entradas duplicadas del menú 3D (`Reconstrucción desde foto` repetía Ver→Reconstrucción 3D; `Exportar paquete MakeHuman` repetía Archivo→Exportar paquete 3D); renombrados `Exportar job MakeHuman (MPFB)` y `Reconstrucción 3D (experimental)`; pantalla antigua marcada experimental con aviso de que no es el editor de personaje/armario. Duplicados de atajo (Guardar, Galería, Método) se conservan deliberadamente y se explican en el informe. true.
- **C5** informe `docs/INFORME_AUDITORIA_APP.md` generado. true.
- **Resultado: 5/5 = 100 %** de la pasada de auditoría. App recompilada `dist/AvatarTrainingSuite.exe`; **65 pruebas y selftest de 54 fotogramas** en verde. No se declara ningún producto o modelo aprobado; la integración nativa T4–T7 sigue pendiente.
