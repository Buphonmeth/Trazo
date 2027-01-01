# Reporte de pasada — 2026-12-21 — Capa de marcas R7 (zona inferior) como activo base

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa (marcas 2D prioritarias).
- **Historia de usuario / objetivo anatómico:** «Esta pasada prepara la capa 2D completa de todas las marcas desde debajo de los senos hasta abajo de la referencia 04, sin filtrar ninguna, para usarla como activo de transferencia a la base femenina.»
- **Entrega verificable:** capa RGBA y máscara de la zona inferior + JSON de inventario (dimensiones, píxeles, hashes, grupos visuales) en `docs/references/`; render de la capa. No se declara aplicada a la malla.
- **Prueba de aceptación:** la capa conserva exactamente los píxeles de la referencia dentro de la zona y la máscara nativa; no hay recorte selectivo ni filtros; el JSON permite auditar total/mascara/hashes; se registra que aplicar al hull requiere alineación de pose.
- **Herramientas existentes que reutilizo:** `build/native_mask_ref04.npy` (TrazoMeasure nativo), referencia original 04, `TEST_ONLY_ref04_marks_uv.blend` como antecedente de transferencia UV, `RASGOS_DUROS.md`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** Sí: las marcas 2D de ref04 son la entrada de la línea base; la capa es un activo reutilizable, no un personaje final.
- **Integración en el generador (obligatoria):** la capa se guarda como activo de referencia anatómica para la biblioteca de la base; se aplicará a la malla cuando la geometría/pose de la base coincida (R7). Esta pasada no dice que ya esté aplicada.
- **Marcas 2D — prioridad y estado:** zona y≥850 hasta abajo (debajo de los senos, revisión visual); se incluyen TODAS las marcas de la zona: ombligo, línea alba, pliegues del abdomen, cintura/caderas, pubis, muslos y contornos; 0 filtradas. Estado: capa 2D preparada; aplicadas al hull actual: 0 (pose/vestimenta incompatibles); pendientes de alineación para aplicación.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_BASE_ANATOMICA` — capa 2D completa de marcas R7 preparada como activo; **no aplicada a la malla**; integración UV pendiente de pose/geometría.

## Pedido literal

> «continua con el proyecto siguiendo el protocolo»

## Cambio único

- Extraer de la referencia 04 el recorte y≥850..1370 (920×521) usando la máscara nativa; conservar RGB original en todos los píxeles (incluido todo lo visible dentro de la máscara), alpha = máscara; guardar PNG RGBA y máscara PNG.
- Generar `ref04_lower_marks_inventory.json` con hashes, tamaño, foreground_px, filas, grupos visuales y estado de aplicación.
- No se modifica ninguna malla ni se cambia la base actual.

## Verificación

- [ ] La capa RGBA contiene exactamente los píxeles del original dentro de la zona/máscara, sin filtros.
- [ ] Máscara nativa completa; foreground_px registrado.
- [ ] Hashes de original, capa, máscara y JSON.
- [ ] No se declara aplicada a la base; motivo de pose registrado.
- [ ] Integración: activo reutilizable para transferencia UV cuando se alinee la base; no aprobado por usuario.


## Resultado

- Activo: `docs/references/ref04_lower_marks_r7/ref04_lower_marks_r7_rgba.png` (920×521 RGBA), `ref04_lower_marks_r7_mask.png` e inventario `ref04_lower_marks_r7_inventory.json`.
- Zona y≥850..1370. **368 233 píxeles** de foreground en la máscara nativa; todas las marcas/píxeles visibles se conservan. RGB comprobado idéntico al original dentro de la capa; alpha = máscara. Sin filtros, sin selección por contraste/tamaño. SHA-256 RGBA: `87882324…1bc50`; máscara: `e6d5123e…2296c8` (completos en el JSON).
- Es un **activo reutilizable de transferencia**, no una aplicación a la malla. Estado real: **0 marcas de esta capa aplicadas al hull actual**; se requiere que la base coincida en pose/geometría con ref04 o deformarla para aplicar por UV sin estirar. Las marcas del frente del frame0 ya aplicadas en `_uvfront_` son otra fuente y no sustituyen R7.
- Integración: biblioteca de activos anatómicos para la base femenina. Prueba de aceptación de esta pasada: capa completa/inventario/hashes; no se declara R7 aplicada ni base aprobada. `ESTADO_ACTUAL.md` actualizado; scope guard PASA.
