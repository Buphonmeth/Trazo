# Reporte de pasada — 2026-12-23 — Parte 2: cotejador cuantitativo 3D↔2D

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T1` — Cotejo 3D↔2D, Parte 2: cotejador cuantitativo sobre el banco sintético validado de la Parte 1. No se construye aún el estimador de proporciones (T2/Parte 3) ni la UI nativa (T4/Parte 5).
- **Fase del PLAN_PRODUCTO:** `0` — instrumento verificable del motor de proporciones bajo el plan aprobado el 2026-12-23.
- **Historia de usuario / objetivo:** «Como responsable del motor necesito una llamada reproducible que compare la malla 3D proyectada de un estado contra la referencia 2D observada y me devuelva métricas, overlay y un dictamen; debe aceptar el mismo estado y rechazar proporciones o vistas distintas.»
- **Entrega verificable:** `tools/trazo_proportion_compare.py` (modos `single` y `suite`) y resultados en `docs/references/motor_proporciones/cotejador_v01/`: JSON de resultado por comparación, CSV/JSON de suite, contadores y overlays representativos. El informe de cierre quedará en este mismo archivo.
- **Prueba de aceptación (casos definidos antes de implementar/probar):** **108 casos**:
  - **72 positivos:** cada una de las 72 vistas del banco, proyectando el estado correcto contra su propio render/alfa → `COINCIDE`.
  - **30 negativos de proporción:** a az=0, cada uno de los 6 estados proyectados contra el render de cada uno de los otros 5 estados → `NO_COINCIDE`.
  - **6 negativos de vista/pose observada:** cada estado proyectado a az=0 contra su propio render a az=30 → `NO_COINCIDE`.
  - Umbral de dictamen fijado antes: `COINCIDE` solo si IoU de silueta ≥0,995 **y** borde simétrico mediano ≤2 px **y** p95 ≤6 px. En caso contrario `NO_COINCIDE`. Se cuenta un caso como correcto si el dictamen coincide con su clase. Éxito esperado alto ≥90 % (108/108) y **sin fallo crítico**: ningún falso negativo ni falso positivo. No se cambia el denominador: positivos=72, negativos=36.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** No aplica todavía. Es un instrumento de núcleo en CLI requerido por la Parte 2; no se declara una capacidad de usuario en la app. La prueba de clic real se exigirá en T4.
- **Método de medición de precisión (obligatorio si `BASE_ANATOMICA`):** No aplica. Se mide correspondencia de silueta sintética (IoU y borde), regiones/bandas verticales de la silueta y cobertura; no se presentan como landmarks anatómicos ni como verdades R1–R6/R7.
- **Medidas de la base (obligatoria si `PRODUCTO`):** T3 rigado es activo de desarrollo **NO APROBADO**; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. El cotejador no cambia esos gates.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** **108/108 = 100 %** con 0 falsos positivos y 0 falsos negativos; fallo crítico permitido 0. Cualquier fallo crítico invalida la suficiencia aunque el porcentaje global fuera ≥90 %.
- **Herramientas existentes que reutilizo:** banco validado `docs/references/motor_proporciones/benchmark_v01/` (72 proyecciones, topología evaluada real por estado, renders alfa y máscaras), `tools/trazo_proportion_benchmark_validate.py` como referencia del método de rasterizado subpíxel ×8, convenciones de comparación de silueta de TrazoCompare/protocolo (IoU, borde mediano/p95) y Python con numpy/cv2/Pillow.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No. Usa exclusivamente el banco sintético aprobado del activo T3 de desarrollo; no toca la línea congelada.
- **Integración en el generador (obligatoria si `BASE_ANATOMICA`):** No aplica. El comparador es el instrumento que T2/T3 usarán en las siguientes partes.
- **Marcas 2D — prioridad y estado (obligatorio si `BASE_ANATOMICA`):** No aplica. R7 sigue 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO` — Parte 2: cotejador cuantitativo 3D↔2D; activo de desarrollo T3 NO APROBADO; sin estimación de proporciones todavía.

## Pedido literal del usuario

> apruebo pero dame pruebas de lo que  lograste

(Aprobación a continuar con la Parte 2 y petición de evidencia verificable de lo ya logrado; las pruebas de la Parte 1 se entregaron en `pruebas_trazo_parte1/`.)

## Qué herramienta/producto mejora esta pasada

- **Capacidad que se prepara:** T1 cotejador cuantitativo; convierte la proyección y la referencia 2D en métricas reproducibles y en una decisión `COINCIDE/NO_COINCIDE` comprobada con controles positivos y negativos.
- **Opciones presentadas:** la ruta aprobada en la Parte 0 fija T1→T10; no hay una ampliación de app que decidir aquí. No se agrega UI ni otra línea experimental.

## Punto de partida

- **Fase, capa y archivos afectados:** nueva herramienta CLI y carpeta de resultados del cotejador; este reporte y estado. No se edita el banco de la Parte 1 ni ninguna malla/app.
- **Escena/archivo base y versión:** banco `docs/references/motor_proporciones/benchmark_v01/`, manifiesto SHA-256 `64eca90bf0a95a4913b03542bb9c8b82ea03b32e06f39cd5eea3dc2d6c9ba4ae`; T3 fuente SHA-256 `d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6`.
- **Estado en `docs/ESTADO_ACTUAL.md`:** Partes 0 y 1 ejecutadas; Parte 2 pendiente de ejecución tras aprobación del usuario.
- **Bloqueo o intento anterior conocido que se evita:** no se reabre escultura/R6; no se confía en una métrica aislada tipo IoU sin controles; no se escribe aún un optimizador. El cotejo se prueba primero contra verdad sintética con pares correctos e incorrectos.

## Cambio único

- **Qué se cambia:** se añade el cotejador `trazo_proportion_compare.py` y se ejecuta la suite predefinida de108 casos, con resultados, overlays y contadores; se actualiza el estado.
- **Qué no se toca y por qué:** ni banco, ni `.blend`, ni app, ni tests existentes, ni documentos históricos; no se implementa estimador ni vídeo real. El cotejador lee el banco validado y escribe resultados en carpeta nueva `cotejador_v01/`.
- **Parámetros o valores concretos:** rasterizado de la malla proyectada con cobertura subpíxel ×8 y umbral0,5; alfa render GT con umbral127; IoU; borde simétrico por distancia a lo largo de contornos de ambas máscaras (mediana y p95); centroide y bbox en px; regiones = cinco bandas verticales iguales de la altura de la silueta GT. Sin landmarks semánticos en este banco: campo `landmarks` = NO_SUMINISTRADO, no se inventan. Dictamen con umbrales predichos: IoU≥0,995, borde mediano≤2,0px, borde p95≤6,0px. Se guardará JSON por caso y suite completa; overlay verde coincide/rojo solo GT/cian solo proyección.
- **Copia de seguridad/rollback:** banco y activos intactos; resultados nuevos en carpeta propia; el código nuevo no sobrescribe outputs de Partes anteriores. Copia de rescate y manifiestos previos permanecen.

## Verificación

### Si `PRODUCTO`

- [x] Crear/elegir personaje: no aplica; sin UI nueva.
- [x] Editar la propiedad objetivo: no aplica; solo comparación.
- [x] Guardar, cerrar y reabrir: no aplica.
- [x] Exportar/comprobar fuera: no aplica todavía.
- [x] No se ha perdido otra propiedad del personaje: no aplica; T3 y banco de Parte 1 no se modificaron.
- [x] Pruebas automáticas ejecutadas: `tools/trazo_proportion_compare.py suite` sobre 108 casos, exit 0, 14 s; `single` de comprobación previa; huella del banco de Parte 1 intacta.

### Si `BASE_ANATOMICA`

No aplica.

Capturas, rutas y valores medidos:

- **Antes:** banco sintético de 72 pares con IoU de proyección ya medido; no existía una herramienta de comparación con decisión ni controles negativos de proporción/vista.
- **Después:** `tools/trazo_proportion_compare.py` con modos `single` (un caso, JSON y overlay opcionales) y `suite`. Resultados en `docs/references/motor_proporciones/cotejador_v01/`: `RESULTADO_COTEJADOR.json`, `CASOS_SUITE.csv` y cuatro overlays representativos. Cada resultado incluye IoU, borde simétrico mediano/p95/máximo/medio, píxeles GT/proyección/unión/XOR, centroide y delta, bbox y delta, cinco bandas verticales de silueta, landmarks=`NO_SUMINISTRADO`, criterios y dictamen.
- **Evidencia positiva (72/72):** todas las vistas del banco proyectadas contra su propio render dieron `COINCIDE`. IoU medio **0,99682652**, mínimo **0,99647040**, máximo **0,99714030**; borde mediano máximo **0,0 px**; p95 máximo **1,0 px**. Peor vista: `S03_piernas_llenas__az030`, IoU 0,9964704, borde mediano0, p95 1 px.
- **Evidencia negativa de proporción (30/30):** los 30 cruces de estado a az=0 dieron `NO_COINCIDE`. El más parecido fue proyectar `S00_base__az000` contra el render de `S01_cintura_ancha__az000`: IoU **0,99176614** (<0,995) y queda rechazado. Media de IoU de los 36 negativos: 0,91505797; máximo global de negativos 0,99176614.
- **Evidencia negativa de vista/pose observada (6/6):** `S00_base__az000` proyectado contra `S00_base__az030` dio IoU **0,68698372**, borde mediano **9,196899 px**, p95 **37,0 px**, `NO_COINCIDE`. Los otros cinco estados también fueron rechazados.
- **Contadores finales:** TP=72, TN=36, FP=0, FN=0, fallos críticos=0; **108/108 correctos = 100 %**. El criterio de pase predefinido se cumple.
- **Overlays representativos:** positivo base az000, positivo con peor IoU, negativo de proporción más parecido y negativo de vista base. En verde coincidencia, rojo solo GT, cian solo proyección; quedan en `docs/references/motor_proporciones/cotejador_v01/overlays/` y enlazados desde el JSON.
- **Regresión o fallo residual:** ninguno en la suite de 108. El banco de la Parte 1 permanece intacto (`BENCHMARK_MANIFEST.json` SHA-256 `64eca90b…`, T3 `d2d1d05d…`). No se modificó app ni malla. Sigue sin existir estimador de proporciones, prueba con vídeo real, integración nativa de este flujo ni validación anatómica; `measurement_fit=false`.

## Resultado y decisión

- **Qué queda realmente aplicado y qué queda pendiente:** aplicado el cotejador cuantitativo 3D↔2D en CLI y su suite de contraste; T1 queda suficiente como instrumento de cotejo sintético con su banco. Pendientes el estimador de proporciones (Parte 3/T2), la prueba con vídeo real (Parte 4/T3), la integración nativa (Parte 5/T4) y la continuación del generador. No existe capacidad de usuario nueva ni modelo 3D estimado.
- **Porcentaje de éxito medido:** **108 / 108 = 100 %** de los casos definidos antes de probar; 0 falsos positivos, 0 falsos negativos, 0 fallos críticos.
- **Decisión de pulido o avance:** suficiente para cerrar T1/Partes 1–2 y **detenerse**. La Parte 3 no comienza sin nuevo visto bueno del usuario. No se añaden métricas o pulidos no solicitados.
- **¿Avanza la fase?** sí: T1 cotejador queda verificado como instrumento sintético; no valida R1–R6/R7 ni measurement_fit y no es producto aprobado.
- **Siguiente paso del PLAN_PRODUCTO:** Parte 3 — estimador de proporciones sobre verdad sintética, solo con nuevo visto bueno.
- **¿Necesita revisión/aprobación del usuario?** sí.
- **`docs/ESTADO_ACTUAL.md` actualizado:** sí.

## Registro de alcance

- **Capa usada y por qué no es una desviación:** `PRODUCTO`, T1, Fase 0 del plan aprobado: cotejador cuantitativo del motor de proporciones.
- **Activo reutilizable o capacidad de usuario que queda disponible:** comparador CLI reutilizable y suite de 108 casos con resultados auditables; sirve para que T2/T3 midan hipótesis de proporción sin confundir cercanía con coincidencia. No es todavía capacidad de usuario final.
- **¿Se abandonó alguna parte necesaria del flujo?** No; se mide correspondencia antes de pretender inferir proporciones.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
