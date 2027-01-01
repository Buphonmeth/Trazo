# Reporte de pasada — 2026-12-24 — T3-RGB: auditoría de las 70 medidas BODY2

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — rama B T3-RGB, forward de medidas; comprobar sensibilidad, ruido y utilidad de las 70 mediciones BODY2 antes de construir la jacobiana.
- **Fase del PLAN_PRODUCTO:** `3` — estimador de proporciones sobre verdad sintética (apoyo técnico de la rama T3-RGB).
- **Historia de usuario / objetivo anatómico:** «Comprueba las medidas» producidas por el lote BODY2.
- **Entrega verificable:** `tools/trazo_forward_t3_auditar_body2.py`; `forward_R1/auditoria_BODY2_R1/AUDITORIA_BODY2.json`, resumen Markdown y validación. Lee las 70 mediciones, no repite modelos ni toca activos.
- **Prueba de aceptación (AMB-1–AMB-7):**
  - AMB-1: leer 70 mediciones, ocho anchos por muestra y comprobar cobertura 70/70; registrar cualquier faltante como faltante, nunca cero.
  - AMB-2: cuantizar la asimetría L/R del baseline en los cuatro pares y reportar sesgo de medición (la T3 es de trabajo bilateral; se contrasta con el proxy bilateral L/R).
  - AMB-3: para los morphs directos (`measure-thigh-circ-incr/decr`→muslo; `measure-calf-circ-incr/decr`→pierna inferior) calcular Spearman(dosis, ancho) y R² de regresión lineal por lado. Criterio de sensibilidad directa: signo correcto, |rho|=1 y R²≥0.90 en las dos familias (incr y decr) del lado.
  - AMB-4: estimar variabilidad de fondo en las 8 secciones usando las 49 muestras de morphs sin objetivo directo en las ocho secciones (excluidos los cuatro morphs directos): mediana de |Δ|, p95, máximo y % de |Δ|>0.01. Reportar como inestabilidad empírica, no como ruido anatómico puro.
  - AMB-5: clasificar cada sección: `SENSIBILIDAD_DIRECTA_VERIFICADA_EN_CRIBA` si AMB-3 pasa y la mediana de fondo≤0.005; `NO_CONFIABLE_PARA_J_LINEAL` si falla AMB-3 o el fondo es alto; `SIN_SENSIBILIDAD_DIRECTA_EN_EL_PROTOCOLO` para brazos, con su sesgo/ruido. No declarar ninguna sección validada.
  - AMB-6: emitir veredicto global y restricción: si menos de 8 secciones tienen señal directa, no construir J de 8×14 todavía; conservar las secciones que pasan sólo como candidatas a un J parcial que aún requiere holdout.
  - AMB-7: integridad: no modificar los 70 JSON, sus mapas/RTMW, T3 ni el proxy; hashes antes/después; T3 NO APROBADO y gates intactos.
  Se exige 7/7 de ejecución/reporte; un resultado que descalifique secciones es un resultado válido.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** no aplica; auditoría CLI de mediciones.
- **Método de medición de precisión (obligatorio si `BASE_ANATOMICA`):** las 70 mediciones BODY2 ya obtenidas (Sapiens2 seg + RTMW, ancho perpendicular con salto al núcleo, normalización por sqrt(área T3 torso en píxeles)). La auditoría usa dosis conocida de las muestras OFAT como verdad de control, no anatomía. No hay repeticiones exactas del mismo estado en las 70; se usa variación en secciones no objetivo como estimación empírica de fondo y se declara la limitación.
- **Medidas de la base (obligatoria si `PRODUCTO`):** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. No cambia ningún gate.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 7/7 de ejecución/reporte; fallo crítico: inventar valores, convertir faltantes en cero o afirmar sensibilidad/equivalencia sin números.
- **Herramientas existentes que reutilizo:** `trazo_forward_t3_medir_body2_lote.py` y sus 70 JSON; `COLA_MUESTREO.jsonl` para dosis/morph; `trazo_forward_t3_equivalencia_body2.py` para la definición BODY2; `trazo_forward_t3_medir_lote.py` para la evidencia de simetría del proxy.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No.
- **Integración en el generador (obligatoria si `BASE_ANATOMICA`):** la auditoría determina qué secciones pueden alimentar un forward lineal y cuáles requieren corregir medición; no se construye aún la jacobiana ni un personaje.
- **Marcas 2D — prioridad y estado (obligatorio si `BASE_ANATOMICA`):** no se tocan marcas 2D; R7 sigue 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_BASE_ANATOMICA`

Solo el usuario puede marcar `APROBADO_POR_USUARIO`. No usar «terminado/completo»
si el flujo de usuario o el activo de base no está probado.

## Pedido literal del usuario

> comprueba las medisas

## Qué herramienta/producto mejora esta pasada

- Capacidades que faltan: saber si las 70 anchuras BODY2 tienen señal real y estabilidad antes de usarlas como salida del forward.
- Opciones presentadas al usuario (beneficio/coste/riesgo/recomendación) y su decisión: el usuario pidió comprobar las medidas; no se amplía a corregir el medidor todavía.

## Punto de partida

- Fase, capa y archivos afectados: forward de medidas; nueva auditoría en `forward_R1/auditoria_BODY2_R1/`.
- Escena/archivo base y versión: `medicion_BODY2_R1/MEDICION_BODY2_INDICE.json` SHA `8eb32a93…a559`, 70 JSON `BODY2_MEDIDO`.
- Estado en `docs/ESTADO_ACTUAL.md`: cobertura BODY2 70/70 completada; sensibilidad y ruido pendientes.
- Bloqueo o intento anterior conocido que se evita: cobertura no es sensibilidad; no convertir esto en «BODY2 validado».

## Cambio único

- Qué se cambia: se añade un script de auditoría de sólo lectura que calcula asimetría basal, tendencia dosis–respuesta en morphs directos, fondo de variación en no objetivo y clasificación por sección.
- Qué **no** se toca y por qué: las 70 mediciones, mapas/RTMW, T3, proxy previo, app y gates. No se inventan réplicas.
- Parámetros o valores concretos: α de linealidad R²≥0.90; |rho|=1; fondo mediano≤0.005; umbral descriptivo |Δ|>0.01; 8 secciones ×70 muestras.
- Copia de seguridad/rollback: todo en `auditoria_BODY2_R1/`; rollback: borrar ese directorio y script de auditoría. Insumos de sólo lectura.

## Verificación

### Si `BASE_ANATOMICA`
- [x] Activo que deja esta pasada (malla/textura/marcas/morphs/base): informe auditable por sección; no cambia malla.
- [x] Prueba de forma/calidad y comparación con referencias aplicables: sensibilidad a dosis conocidas y variación de fondo; no verdad anatómica.
- [x] Todas las marcas pedidas localizadas y aplicadas a la malla (R7 si aplica): no aplica; R7 sigue 0/368233.
- [x] Inventario de marcas 2D actualizado: sin cambios; no se tocan marcas.
- [x] Cómo se integra en el generador y qué falta para que sea base editable/vestible: define qué secciones pueden usarse en un J lineal; faltan medición más estable, J y pose.
- [x] Limitaciones o fallos residuales: no hay réplicas exactas del mismo estado; la variación de fondo no es ruido puro; no se declara J ni validación anatómica.

Capturas, rutas y valores medidos (no solo impresiones):

- Antes: 70 medidas BODY2 con cobertura completa; sin auditoría de sensibilidad.
- Después: `tools/trazo_forward_t3_auditar_body2.py` ejecutado; `AUDITORIA_BODY2.json` (SHA `696260c9709a5eaa30dc87a041cd59c262d8e15343e993dd5fa1bd4c14849b55`), `VALIDACION_AUDITORIA_BODY2.json` (SHA `ff387032f4373783e7b55da83652110bec91a685ed41e526160a9c99d9ef80a5`) con `PASA` 7/7, y resumen Markdown. Insumos sin cambios.
- Veredicto: **`BODY2_PARCIALMENTE_UTIL_NO_APTA_PARA_J_COMPLETO`**. Solo **3/8** secciones pasan el cribado de sensibilidad directa: `upper_leg:left`, `upper_leg:right`, `lower_leg:left`. `lower_leg:right` falla R² y monotonía; los cuatro brazos no tienen sensibilidad directa en el protocolo y muestran sesgo/ruido.
- Muslos: incr L/R rho +1, R² 0,996/0,994, 0 violaciones; decr L/R rho −1, R² 0,995/0,998, 0 violaciones. `lower_leg:left`: incr rho +1/R² 0,962, decr rho −1/R² 0,988. `lower_leg:right`: incr rho 0,2/R² 0,332 con una violación; decr R² 0,737. El detalle completo está en el JSON y su resumen.
- Ruido de fondo (mediana |Δ|, 49 muestras sin objetivo directo): brazos superiores L/R 0,00697/0,00165; antebrazos L/R 0,00367/0,00753; muslos L/R 0,00125/0,00188; piernas inferiores L/R 0,00124/0,00081. La asimetría L/R del baseline fue brazos superiores 73,0 %, antebrazos 18,2 %, muslos 0,0 %, piernas inferiores 0,8 %.
- Regresión o fallo residual: no usar las ocho secciones como salida de una J lineal. Como máximo las tres secciones verificadas son candidatas a un J parcial, todavía sin holdout combinado; la medición de brazos y pierna inferior derecha requiere corrección antes de usarse.

| Sección | Clase | Fondo med. abs. Δ | p95 abs. Δ | Candidata a J parcial |
|---|---|---:|---:|---|
| `upper_arm:left` | `SIN_SENSIBILIDAD_DIRECTA_EN_EL_PROTOCOLO` | 0,00697 | 0,06604 | no |
| `upper_arm:right` | `SIN_SENSIBILIDAD_DIRECTA_EN_EL_PROTOCOLO` | 0,00165 | 0,00444 | no |
| `lower_arm:left` | `SIN_SENSIBILIDAD_DIRECTA_EN_EL_PROTOCOLO` | 0,00367 | 0,06104 | no |
| `lower_arm:right` | `SIN_SENSIBILIDAD_DIRECTA_EN_EL_PROTOCOLO` | 0,00753 | 0,09021 | no |
| `upper_leg:left` | `SENSIBILIDAD_DIRECTA_VERIFICADA_EN_CRIBA` | 0,00125 | 0,01558 | sí |
| `upper_leg:right` | `SENSIBILIDAD_DIRECTA_VERIFICADA_EN_CRIBA` | 0,00188 | 0,01037 | sí |
| `lower_leg:left` | `SENSIBILIDAD_DIRECTA_VERIFICADA_EN_CRIBA` | 0,00124 | 0,00562 | sí |
| `lower_leg:right` | `NO_CONFIABLE_PARA_J_LINEAL` | 0,00081 | 0,00729 | no |

## Resultado y decisión

- Qué queda **realmente** aplicado y qué queda pendiente: auditoría reproducible aplicada; 3/8 secciones con sensibilidad directa verificada en criba y 5/8 no aptas para J lineal de ocho. Queda corregir el medidor/segmentación de las no fiables, decidir J parcial con holdout, y resolver pose/cámara.
- **Porcentaje de éxito medido:** 7/7 casos de ejecución/reporte = 100 %; sensibilidad directa 3/8 secciones; fallos críticos: 0 de integridad, pero resultados que descalifican cinco secciones.
- **Decisión de pulido o avance:** no construir J de 8×14 con estas medidas. Si se avanza, usar sólo las tres secciones que pasan y declararlo J parcial; antes o en paralelo, corregir la medición de brazos y `lower_leg:right` (segmentación/landmarks/salto al núcleo) y repetir la auditoría.
- ¿Avanza la fase? sí, como control de calidad: evita construir una jacobiana con cinco secciones no confiables.
- Siguiente paso del PLAN_PRODUCTO: decidir si se construye un J parcial de las tres secciones verificadas con estados combinados retenidos o si se corrige primero la medición de las cinco restantes. La pose real sigue pendiente.
- ¿Necesita revisión/aprobación del usuario? No para esta auditoría; activo NO APROBADO.
- `docs/ESTADO_ACTUAL.md` actualizado: sí.

## Registro de alcance

- Capa usada (BASE_ANATOMICA/PRODUCTO) y por qué no es una desviación: `BASE_ANATOMICA`; control de calidad de mediciones del activo T3 de desarrollo.
- Activo reutilizable o capacidad de usuario que queda disponible: informe por sección que decide qué salida BODY2 puede alimentar el forward.
- ¿Se abandonó alguna parte necesaria del flujo (relieve/hull/marcas, integración, ropa, entrada del usuario)? No; no se toca ninguna y se preservan R7 y gates.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
