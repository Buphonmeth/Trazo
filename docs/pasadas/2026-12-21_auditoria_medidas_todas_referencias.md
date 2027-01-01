# Reporte de pasada — 2026-12-21 — Auditoría de todas las medidas de todas las referencias

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T1` — Mesa de Base 3D / entrada de medidas; auditoría de los archivos que alimentarán la corrección de la base.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «Quiero que antes de corregir la base estén inventariadas y verificables TODAS las medidas de TODOS los grupos de referencia, en archivos concretos que el siguiente paso use, sin medidas dispersas ni grupos olvidados.»
- **Entrega verificable:** script de auditoría reproducible; registro maestro `docs/references/REFERENCE_MEASUREMENTS_MASTER.json` con grupo, fuente, archivo, SHA-256, conteos y estado; informe `docs/INFORME_MEDIDAS_REFERENCIAS.md` con matriz de cobertura y huecos; enlace de la auditoría `t4_measurement_validation_audit.json` a este registro.
- **Prueba de aceptación (casos definidos antes de probar):** **7 casos**:
  C1 están representados todos los grupos (tres vistas, azul, rosa, video original, ocho poses sin ropa, video wireframe Gemini, marcas R7 y medición nativa de ref04);
  C2 cada archivo listado existe, parsea y su SHA-256 coincide con el registrado;
  C3 cada grupo tiene medidas reales con conteos verificables (no solo nota de propósito);
  C4 el registro maestro enumera todas las fuentes con hashes y es legible por máquina;
  C5 el informe de cobertura y huecos está generado;
  C6 la auditoría de la puerta de medidas enlaza el registro maestro (el registro no implica validar la base);
  C7 no se desbloquea `measurement_fit` ni se declara personaje aprobado.
  Éxito alto ≥90 % (7/7). 
- **Prueba en la app nativa:** no aplica: la pantalla de producto sigue bloqueada por medidas. La salida de esta pasada es un archivo/registro de trabajo para la base, no un producto para usuario.
- **Herramientas existentes que reutilizo:** `reference_measurements.json`, `reference_library.json`, `auto_azul.json`, `auto_rosa.json`, `elfa_poses_auto.json`, `video_measurements.json`, `breast_separation_reference_metrics.json`, `rig_video_wireframe_measurements.json`, `.npz` de perfiles, `rig_video_native/measure_*.json`, `appmeasure_ref04.json`, inventario de marcas R7. 
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** Sí, todas las referencias de la línea anatómica activa; este paso solo audita y consolida sus medidas, no modifica la base ni sustituye referencias.
- **Integración en el generador (obligatoria):** el registro maestro será la entrada verificable de la siguiente corrección de base; `measurement_fit` seguirá false hasta validar R1–R6/R7 sobre la geometría final.
- **Marcas 2D — prioridad y estado:** R7 368 233 px en capa completa =0 aplicada al hull; sigue pendiente; el inventario se incluye en la auditoría pero no equivale a marca aplicada.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 7 casos; umbral ≥90 % (7/7). No se cambia el denominador después.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`MEDIDAS_REFERENCIAS_AUDITADAS / 7 de 7` — 7 grupos, 20 archivos, 12 chequeos true; registro maestro creado; la base sigue bloqueada por validación R1–R6/R7.

## Pedido literal

> «revisa que todas las medidas de todas las referencias estén en los archivos que vas a usar par seguir el protocolo para poder arreglar el modelo actual»

## Cambio único

- Construir el registro maestro de medidas y el informe de cobertura; no se tocan mallas, UI, GLB ni el gate excepto para apuntar a la evidencia inventariada.

## Resultado

## Resultado

- **C1** true: 7 grupos representados: tres vistas, azul, rosa, video original, ocho poses sin ropa, video rig/wireframe Gemini, capa R7; además medición nativa ref04 y auditoría de la puerta.
- **C2** true: los 20 archivos de medidas existen, parsean y todos los SHA-256 se recalcularon y coinciden con el registro; el script `tools/audit_reference_measurements.py` termina con código 0.
- **C3** true: conteos reales verificados: tres vistas 51 key measurements + 155 landmarks + 7 curvas; azul 19 key_rows / 23 pose points; rosa 23 / 23; 8 poses con 23 puntos y 12 huesos cada una; R6 8 poses; video original 6 frames; wireframe 192 frames (131 wireframe, 101 bandas, 4 nativas); ref04 nativo 1371 filas / 21 bandas; R7 368233 px.
- **C4** true: `docs/references/REFERENCE_MEASUREMENTS_MASTER.json` generado con grupo, fuente, archivo, SHA-256, bytes, conteos, esquema, checks y huecos; es legible por máquina.
- **C5** true: `docs/INFORME_MEDIDAS_REFERENCIAS.md` generado con matriz de cobertura, chequeos, huecos y orden de uso para la próxima corrección.
- **C6** true: `t4_measurement_validation_audit.json` enlaza el registro maestro con su SHA-256 y dice explícitamente que la presencia de datos no valida la base; `measurement_fit` sigue false. Corregido el puntero de video de `reference_measurements.json` al canónico tras comprobar SHA-256 idéntico; ninguna medida cambió.
- **C7** true: no se desbloquea `measurement_fit` ni la pantalla Personaje 3D; no se declara personaje aprobado; no se abrió T8.
- **Resultado: 7/7 = 100 %** de la auditoría de referencias. El siguiente trabajo real es corregir la base y validar R1–R6/R7 contra estas medidas; no más inventario.

> **Actualización posterior 2026-12-21:** se añadió la referencia de retícula tres vistas (585025 Dm7) al registro maestro. Estado vigente: **8 grupos, 24 archivos de medidas, 13 checks true**; ver `REFERENCE_MEASUREMENTS_MASTER.json` y `INFORME_MEDIDAS_REFERENCIAS.md`. La base sigue bloqueada por `measurement_fit=false`.
