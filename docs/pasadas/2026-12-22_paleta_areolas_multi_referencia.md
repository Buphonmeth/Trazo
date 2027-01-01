# Reporte de pasada — 2026-12-22 — Paleta de areola/pezón extraída de múltiples referencias

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T1`/`T2` — detalles anatómicos de textura de la base; sin geometría nueva ni R7.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «veo que tenemos un problema tienes que generar una paleta de pezones con areola extraídas de muchas referencias ya que no son solución universal». Se necesita una paleta de variantes reales de areola/pezón en lugar de una única textura seleccionada.
- **Antecedente:** las texturas actuales `detalles_piel_ref04_rgba.png`/`_torso_` son una sola solución derivada de ref04 (dos manchas y ombligo); no representan la variabilidad de las referencias. `breast_separation_reference_metrics.json` ya contiene 8 poses ×2 centros de areola aproximados; la pose 07 está marcada por calidad/oclusión y excluida de medianas R6.
- **Entrega verificable:** `tools/trazo_areola_palette.py` que lee las 8 poses sin ropa de `docs/references/imagenes/elfa_poses`, verifica SHA, recorta 16 parches nativos de 112×112 px centrados en los centros existentes (half=56px), produce tiles RGBA de 256×256 con alfa circular suavizado y estadísticas de color; atlas usables 14 variantes (poses 01–06,08) en `assets/textures/anatomy/areola_palette_v01/areola_palette_v01_atlas_rgba.png`; flagged separado para 07_1; 07_2 rechazado por no mostrar areola visible; manifiesto `AREOLA_PALETTE_V01.json` con trazabilidad y hoja de revisión. Protocolo §35 y enlaces de estado/DB/UI.
- **Prueba de aceptación (casos definidos antes de probar):** **6 casos**:
  C1 los 8 orígenes existen y SHA coincide; 16 candidatos con centros y caja dentro de la imagen; no se modifican originales.
  C2 recortes nativos y tiles RGBA 256×256 generados; alfa circular suavizado sin deformar color; sin inventar piel ni extender fuera de la fuente.
  C3 auditoría visual de los 16 candidatos: 14 variantes usables de poses válidas; 07_1 visible pero flagged por pose07; 07_2 rechazado por no contener areola visible; registrar estados, no meter rechazados en el atlas usable.
  C4 manifiesto con id, pose, índice, centro, crop box, half, fuente/SHA, confianza, estado, stats de color Lab/RGB, ruta tile; inventario usable/flagged/rejected y SHA del atlas.
  C5 protocolo §35: la paleta multirreferencia sustituye el concepto de areola única; cada uso futuro debe declarar variante y fuente; no es verdad anatómica universal ni R1–R6/R7; legacy no se borra, queda marcado como selección única no universal.
  C6 `check_scope`, py_compile, tests/selftest; estado/DB/UI enlazan paleta; `measurement_fit=false`, R7 0, T8 bloqueado; sin modificar geometría.
  Éxito ≥90 % (6/6). Si un recorte no muestra areola, se excluye del atlas usable y se documenta.
- **Método de medición de precisión:** fuente RGB JPEG de poses sin ropa, centro de areola de `breast_separation_reference_metrics.json` (método Lab a* picos rojos; confianza media-aproximada); crop cuadrado half=56 px nativo (112×112), resize LANCZOS a 256×256; máscara alfa radial con transición exterior para decal; estadísticas medias Lab/RGB dentro de círculo central r=24 px. Revisión visual de los recortes para estados usables/flagged/rejected.
- **Medidas de la base:** `measurement_fit=false`; R1–R6 sin validar; R7 0/368 233 px; T8 bloqueado. La paleta es de textura/detalle, no validación de forma.
- **Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** Usa las 8 poses sin ropa autorizadas para detalles anatómicos de pezón/areola (protocolo §5), no para reconstruir 3D.
- **Integración en el generador:** recurso de textura de variantes enlazado a DB/UI/estado y protocolo; no aplicado aún a UV/textura de la malla ni a ropa; no es R7.
- **Marcas 2D — prioridad y estado:** R7 sin cambios: 368 233 px inventariados, 0 aplicadas.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6 casos; ≥90 % (6/6).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`PALETA_AREOLAS_MULTIREFERENCIA_V01 / 14_USABLES + 1_FLAGGED + 1_REJECTED / 6 de 6 casos` — atlas RGBA y manifiesto generados; legacy no universal marcado.

## Pedido literal

> «veo que tenemos un problema tienes que generar una paleta de pezones con areola extraidas de muchas referencias ya que no son solucion universal»

## Cambio único

- Paleta de texturas de areola/pezón multirreferencia auditada; no se modifica malla, UV ni R7.

## Resultado

## Resultado

- **C1** true: las 8 poses jpg existen; SHA de cada fuente en el manifiesto; 16 centros/cajas dentro de imagen; originales no modificados.
- **C2** true: 16 recortes nativos 112×112; 14 tiles usables RGBA 256×256 con alfa radial (opaco r≤105, degradado a r127, esquinas transparentes); 07_1 flagged RGBA separado; 07_2 rechazado copiado a rejected.
- **C3** true: auditoría visual hoja `areola_palette_v01_review_sheet.png`: 14 usables (01–06,08), 07_1 flagged pose07, 07_2 rechazado por no mostrar areola/pezón; estados en manifiesto y atlas usable solo 14.
- **C4** true: manifiesto `AREOLA_PALETTE_V01.json` con id, pose, lado, centro, box, half56, fuente/SHA/tamaño, confianza media-aproximada, estado, auditoría visual, stats Lab/RGB central r24, rutas raw/tile; atlas1024×1024 SHA4aa1e3f2…; conteos16/14/1/1; legacy conservado y marcado no universal.
- **C5** true: protocolo §35, AGENTS, estado/ORDEN/DB/UI (156 campos) enlazan atlas, manifiesto y hojas; regla de declarar variante+fuente en usos futuros; no se aplicó a UV/malla ni R7; no es verdad universal ni R1–R6.
- **C6** true: check_scope PASA; py_compile; tests65/selftest54 previos OK; `measurement_fit=false`, R7 0, T8 bloqueado.
- **Resultado 6/6**: paleta multirreferencia de 14 variantes usables lista para elegir; 07_1 flagged y 07_2 rechazado separados; no se borró la textura legacy ni originales. Próximo: usar variante+fuente explícita al aplicar a textura/UV futura; no presentar una única areola como universal.
