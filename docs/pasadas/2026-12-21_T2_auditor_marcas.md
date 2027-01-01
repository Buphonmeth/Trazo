# Reporte de pasada — 2026-12-21 — T2 Estudio de Marcas 2D/R7: auditor de cobertura

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — Estudio de Marcas 2D/R7; primera versión del auditor de cobertura.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa (marcas 2D prioritarias).
- **Historia de usuario / objetivo anatómico:** «Como operador de la base, quiero medir si TODAS las marcas de la capa R7 están presentes en un render alineado de la base y ver en un overlay cuáles faltan, para no dar por aplicadas marcas que desaparecieron.»
- **Entrega verificable:** `tools/trazo_marks2d.py` (subcomando `audit`), reporte JSON con porcentaje de cobertura y overlay de presentes/faltantes; probado contra la capa R7 y el render frontal alineado `ref04_relief_v3_front.png`.
- **Prueba de aceptación:** carga layer RGBA exacta; recorta el render en la misma zona; cuenta todos los píxeles de foreground de la capa; cobertura = presentes / total; genera overlay; registra que no hay aplicador automático ni base 3D válida alineada (si aplica).
- **Herramientas existentes que reutilizo:** capa `ref04_lower_marks_r7` (368 233 px), render `ref04_relief_v3_front.png`, métricas TEST_ONLY previas, `TrazoCompare`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** Sí: capa de marcas R7 y render alineado de ref04; es la línea activa.
- **Integración en el generador (obligatoria):** el auditor podrá llamarse desde la Mesa de Base 3D/Estudio de Marcas para verificar cobertura por render; salida JSON/overlay para biblioteca de activos. No sustituye al aplicador.
- **Marcas 2D — prioridad y estado:** capa R7 completa preparada; 368 233 px de foreground; esta pasada audita presencia en el render TEST_ONLY alineado, no aplica marcas nuevas ni cambia el hull; sigue pendiente el aplicador sobre la base 3D real (pose distinta).
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 5 casos:
  C1 capa RGBA cargada e idéntica a la guardada;
  C2 render alineado recortado a la misma zona (920×521);
  C3 cobertura de marcas presentes ≥98 % en el render alineado (TEST_ONLY);
  C4 overlay de presentes/faltantes generado;
  C5 cobertura sobre la base 3D real actual (`_uvfront_`) ≥98 % con R7 aplicada.
  Éxito alto ≥90% (≥5/5 en la práctica: 4/5=80 no es alto). Se espera C5 falso por pose distinta; **si no es alto se pasa a T3**.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`BASE_ANATOMICA / T2 NO SUFICIENTE` — auditor R7 v0.1: 98,94 % presente en render alineado; 4/5 = 80 %; C5 falso; siguiente T3.

## Pedido literal

> «creo que no tienes muestras suficientes del video y ademas tienes que seguir con el plan»

## Cambio único

- Crear auditor de cobertura R7 (no modifica mallas) y probarlo sobre la capa y render TEST_ONLY alineado; registrar cobertura y si falta el aplicador sobre la base 3D real.

## Resultado

- Implementado `tools/trazo_marks2d.py audit`; reporte `docs/references/t2_mark_audit.json`; overlay `docs/references/t2_mark_audit_overlay.png` (verde presente, rojo faltante).
- Sobre el render alineado `ref04_relief_v3_front.png` (TEST_ONLY), zona y≥850: **368 233 px** de foreground en la capa; **364 314 presentes** (dentro de tolerancia media RGB ≤2), **3 919 faltantes**; cobertura **98,94 %**. C1 capa RGBA true; C2 render alineado true; C3 cobertura ≥98 % true; C4 overlay true; **C5 cobertura en la base 3D real ≥98 % = false** (no hay aplicador ni base alineada; base actual `_uvfront_` es otra pose/ropa).
- **4/5 = 80 % <90**: T2 v0.1 no es suficiente para considerar R7 aplicada a la base real. Deja auditor útil y cuantificación de 3 919 px perdidos aun en el render alineado. Seguir con **T3 · Integrador de Cuerpo Editable** según la cola; no se pulirá T2 por ahora.
- No se modificó ninguna malla. R7 sigue preparada y **no aplicada** al hull; la capa del video frontal aplicada en `_uvfront_` no sustituye R7. `ESTADO_ACTUAL.md` y `ORDEN_HERRAMIENTAS.md` actualizados.
