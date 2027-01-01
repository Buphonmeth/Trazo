# Reporte de pasada — 2026-12-23 — T2 v2 A2: retícula interna visible del T3 rigado actual

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — T2 v2 paso A2 del [`PLAN_ACCION_T2V2.md`](../PLAN_ACCION_T2V2.md): generar retícula interna visible (caras frontales, profundidad y aristas visibles) para las72 vistas del banco T3 rigado actual.
- **Fase del PLAN_PRODUCTO:** `0`.
- **Historia de usuario / objetivo:** «Quiero que el futuro estimador pueda observar la retícula interna visible del modelo 3D —no solo el contorno— con caras frontales, oclusión y profundidad, usando el T3 rigado actual y sin apoyarme en anotaciones antiguas de otro checkpoint.»
- **Entrega verificable:** `tools/trazo_build_visible_reticle_v2.py`; `docs/references/motor_proporciones/observaciones_v2/internal_reticle/` con72 NPZ de retícula visible (buffer de triángulos visibles, triángulos frontales, aristas visibles/internas, fracciones de visibilidad y máscaras), `RETICLE_MANIFEST.json`, `VALIDACION_RETICULA.json`, demo visual. Actualización de `PLAN_ACCION_T2V2.md`, estado/progreso.
- **Prueba de aceptación (definida antes de ejecutar; R1–R6, se exige6/6):**
  - R1: las72 vistas del banco actual tienen proyección/topología/geometría válidas y finitas, resolución512×768 y todos los vértices en cuadro; no se usan CSV de `checkpoint_008`.
  - R2: el buffer de triángulos visibles cubre la silueta GT: recall de píxeles id>0 dentro de la máscara GT≥0,99; ningún píxel visible fuera de la máscara dilatada1px; IoU≥0,97. (Rasterizado a1× puede diferir medio píxel del alfa; el umbral queda fijado antes.)
  - R3: la oclusión/filtrado es efectiva en las72: hay triángulos frontales y traseros, triángulos visibles<total y aristas visibles entre0 y el total; cada vista tiene>0 aristas internas visibles.
  - R4: las aristas clasificadas como internas se muestrean dentro de la máscara GT y su máscara de píxeles no invade fuera de la silueta; ≥99 % de sus píxeles quedan dentro de GT y no hay píxeles fuera de GT+1px.
  - R5: no se confunde retícula con silueta: el número de aristas internas visibles es>0 y menor que el número de aristas visibles totales en cada vista (debe quedar retícula interna real, no solo contorno).
  - R6: manifiesto completo con hashes de72 NPZ; T3, banco, app, v1 y observaciones previas intactos.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** No aplica: capa de observación en CLI/archivos, sin UI ni capacidad de usuario nueva.
- **Método de medición de precisión (obligatorio si `BASE_ANATOMICA`):** No aplica como validación anatómica. Se mide cobertura geométrica de la retícula contra la silueta falsa-binaria GT y propiedades de visibilidad; no es R1–R6/R7.
- **Medidas de la base (obligatoria si `PRODUCTO`):** T3 sigue siendo activo de desarrollo NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:**6/6 R1–R6. No se modifica ningún umbral de capacidad de T2 v1; este éxito mide la capa de observación, no al estimador.
- **Herramientas existentes que reutilizo:** `benchmark_v01` (geometría verdadera, proyecciones xy/depth, topología por estado, cámaras), `observaciones_v2` (máscaras/contornos/demo), idea de profundidad+front-facing de `blender_t3_triangle_annotations.py` adaptada al T3 rigado actual; Python con numpy/cv2.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No; usa T3 de desarrollo y su verdad sintética3D para construir una observación sintética de retícula; no toca la línea congelada.
- **Integración en el generador (obligatoria si `BASE_ANATOMICA`):** No aplica todavía. Será una entrada de observación del estimador v2; no se conecta a la app en esta pasada.
- **Marcas 2D — prioridad y estado (obligatorio si `BASE_ANATOMICA`):** No aplica. R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO` — T2 v2 A2: construyendo retícula interna visible para las72 vistas.

## Pedido literal del usuario

> continua

(Continuación del plan de acción T2 v2; A1 cerrado y A2 es el siguiente paso activo.)

## Qué herramienta/producto mejora esta pasada

- **Capacidad que se prepara:** observación de retícula interna visible con caras frontales, profundidad/oclusión y aristas internas; completa la parte de C1 que sigue pendiente tras A1 (landmark semántico) y refuerza la entrada multi-señal.
- **Opciones presentadas:** ninguna nueva; se ejecuta A2 tal como está registrado en el plan. No se abren objetivo/arquitectura ni app en esta pasada.

## Punto de partida

- **Fase, capa y archivos afectados:** nuevo script y carpeta `internal_reticle/` dentro de `observaciones_v2`; reporte/estado/plan. No se modifica banco, T3, app ni estimador v1.
- **Estado en `docs/ESTADO_ACTUAL.md`:** A1 CERRADO6/6; A2 PENDIENTE; T2 v1 cerrado; no existe v2.
- **Bloqueo o intento anterior que se evita:** no reutilizar CSV de checkpoint008 ni presentar una retícula ilustrativa2D como geometría3D; no incluir todas las aristas traseras sin oclusión.

## Cambio único

- **Qué se cambia:** se añade la capa derivada de retícula visible calculada desde la geometría T3 verdadera y las cámaras/proyecciones del banco. No se cambia aún el estimador ni su objetivo.
- **Qué no se toca y por qué:** T3, banco, observaciones previas, app y v1 intactos. La retícula es una observación sintética verdadera (del mismo modelo que observa) con procedencia registrada; no se afirma que sea extraíble sin más de cualquier vídeo real.
- **Parámetros/valores concretos:** z-buffer por triángulos proyectados con pintado de lejos a cerca; frente/atrás por producto del normal de mundo con dirección a cámara; se preserva el índice de triángulo visible por píxel. Aristas de la malla evaluada real por estado; se muestrean interiormente (muestras por arista) y se marcan visibles si la mayoría de muestras caen en la silueta y su píxel de z-buffer pertenece a un triángulo incidente; las internas excluyen las cercanas al contorno (se define por máscara erosionada/distance). Se guardarán conteos, fracciones y máscaras, más demo sobre renders reales. La implementación exacta de muestreo y umbral de fracción se documenta en el código y resultados.
- **Copia de seguridad/rollback:** carpeta nueva `internal_reticle`; ningún original modificado; si falla validación no se promueve.

## Verificación

- [x] **R1 — cobertura de datos:** 72/72 vistas del banco actual; 26 756 triángulos y 26 756 aristas por estado; proyecciones/topologías/geometría finitas; todo a512×768; sin CSV de checkpoint008. PASS.
- [x] **R2 — z-buffer frente a silueta GT:** recall mínimo **0,99841079** (umbral0,99); IoU mínimo **0,98307816** (umbral0,97); **0 píxeles visibles** fuera de la máscara GT dilatada1px; media IoU0,98505658. PASS.
- [x] **R3 — oclusión efectiva:** todas las vistas tienen triángulos frontales y traseros; triángulos visibles<total; aristas visibles entre0 y total; mínimo de aristas internas visibles **3 636** (máximo6 868). PASS.
- [x] **R4 — aristas internas dentro de la silueta:** fracción mínima de píxeles internos dentro de GT **0,99958343** (umbral0,99); **0 píxeles** fuera de GT dilatada1px en las72. PASS.
- [x] **R5 — retícula interna real, no solo contorno:** en las72, `0 < aristas_internas_visibles < aristas_visibles`; media aristas visibles totales7 041,58; media internas5 119,58. PASS.
- [x] **R6 — manifiesto e integridad:** 72 NPZ con hashes verificados; T3 `d2d1d05d…`, banco `64eca90b…`, manifiesto padre `9e074ca8…`, sin cambios en app/v1/mallas. PASS.
- **Corrección durante la construcción:** con umbral inicial de distancia al contorno≥1,5px, una vista (`S03_piernas_llenas__az000`) tenía un píxel de una arista interna fuera de GT+1px y R4 falló. Se mantuvo el umbral R4 sin cambios; se endureció la clasificación interna a distancia≥3px para no incluir aristas que rozan el borde; se regeneró todo y quedó **6/6**. No se cambió el criterio de aceptación.

## Resultado y decisión

- **Qué queda realmente aplicado y qué queda pendiente:** aplicada la capa `observaciones_v2/internal_reticle/`:72 NPZ con caras frontales/visibles, z-buffer por ids a2×, aristas visibles, internas y de borde, fracciones de visibilidad, máscaras y manifiesto/validación; demo con cuatro vistas. **C1 interno parcial cubierto** como observación sintética; no es extracción directa de retícula en vídeo real. Queda pendiente B objetivo alineado×8, C arquitectura, D incertidumbre, E corpus.
- **Porcentaje de éxito medido:** **6/6 R1–R6=100 %**, fallos críticos0. Este éxito mide cobertura y consistencia geométrica de la capa de observación; no es capacidad del estimador.
- **Decisión:** A2 se marca CERRADO en `PLAN_ACCION_T2V2.md`. No se abre B en esta pasada; el estimador v2 no existe aún.
- **Siguiente paso:** B — reemplazar el objetivo grueso×4 por una función alineada con la evaluación fina×8/cobertura usando las observaciones enriquecidas. Después C.
- **`docs/ESTADO_ACTUAL.md` actualizado:** sí.

## Registro de alcance

- **Capa usada y por qué no es una desviación:** `PRODUCTO`, T2 v2 A2, Fase0: observación de retícula interna del motor.
- **Activo reutilizable o capacidad de usuario que queda disponible:** observación de retícula interna visible reutilizable por el futuro estimador (`observaciones_v2/internal_reticle/`): 72 arrays de visibilidad/depth-index y demo; no es capacidad de usuario final.
- **¿Se abandonó alguna parte necesaria del flujo?** No; completa la señal geométrica interna antes de cambiar objetivo/arquitectura.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
