# Reporte de pasada — 2026-12-22 — Corrección R6: plenitud/hueco interno, no mover areola

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T1` medición/definición R6 y diagnóstico de capacidad T3.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «en las muestras de R6 no sé para qué moviste los senos así; más bien hay senos que nacen más juntos desde el principio y no tienen separación, arregla eso siguiendo el protocolo generando registros y medidas.» El usuario corrige la definición: R6 no es llevar areolas hacia el centro con `breast-dist-decr`; es que las mamas nazcan juntas, con plenitud interna y escote continuo.
- **Antecedente:** §38 probó `breast-dist-decr` .40 para acercar centros de areola (.7250/.6298 dentro de referencias), pero movió areola/pezón y cintura; no modela origen de mama. Debe invalidarse como solución R6 y definirse una medida del pliegue/hueco interno.
- **Entrega verificable:** `tools/trazo_r6_cleft.py` mide sobre 7 referencias válidas y T3 baseline un proxy de pliegue interno en la fila de areolas: perfil de luminancia gris promedio ±6px, mínima en ventana central ±30% de half-separation y mediana de flancos ±25–40%; `cleft_depth_ratio = 1 - min_center / flank_median` (mayor=pliegue más profundo/plenitud interna). Guarda `docs/references/r6_cleft/R6_CLEFT_PROFILE.json`, hoja de perfiles y `docs/references/r6_cleft/R6_CORRECTION_REGISTRY.json`; re-marca `R6_SAMPLES.json` como enfoque INVALIDADO para R6, conserva evidencia; documenta las únicas 4 keys de mama T3 y ausencia de control de raíz/origen. Actualiza R7 prerequisites (R6 debe evaluarse por hueco/plenitud interna, no por mover areola) y UI/DB/protocolo §39.
- **Prueba de aceptación (casos definidos antes de probar):** **6 casos**:
  C1 invalidar como solución R6 la escalera `breast-dist-decr` previa; conservar archivos/medidas como evidencia de intento fallido; no usarla como candidato ni como recomendación.
  C2 enumerar todas las shape keys relacionadas con mama en T3 (82 keys): solo `breast-trans-down`, `breast-point-decr`, `breast-volume-vert-down`, `breast-dist-decr`; documentar que ninguna controla origen/raíz de mama; no inventar un morph.
  C3 medir 7 referencias válidas (excluir 07 por flagged) y T3 baseline con el proxy de pliegue interno a la altura de areolas; registrar medianas/rango y valores por pose; no usar centros de areola como sustituto; no inventar px físicos.
  C4 reportar si T3 cumple el rango de referencias en el proxy: si cae por debajo, estado `R6_NO_VALIDADO / T3_POCO_PLIEGUE_INTERNO`; no se aprueba R6 ni se cambia de morph a ciegas.
  C5 sincronizar R7 prerequisites: R6 pendiente por esta definición corregida y falta de control de origen; R7 sigue 0/368233 sin aplicar; protocolo §39, estado/DB/UI enlazan corrección.
  C6 `check_scope`, py_compile, tests/selftest; `measurement_fit=false`, R1–R6 sin validar, R7 0, T8 bloqueado; sin cambios de malla.
  Éxito ≥90 % (6/6); si el proxy no separa referencias/T3, se registra y no se usa como verdicto.
- **Método de medición de precisión:** referencia a `breast_separation_reference_metrics.json` para centros/altura de areola (no como hueco); imágenes 8 poses/histórico T3; gris8, perfil promedio y±6px, mediana de flancos a ±25–40% de half-separation; ventana central ±30% para mínimo; ratio adimensional dependiente de iluminación; proxy visual de pliegue/plenitud, no distancia anatómica ni verdad universal.
- **Medidas de la base:** `measurement_fit=false`; R1–R6 sin validar; R7 0/368 233; T8 bloqueado.
- **Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** Usa recortes de pecho de referencias y render T3; no toca originales/marcas.
- **Integración en el generador:** registro correctivo y measure en DB/UI/estado; no aplica morph ni UV.
- **Marcas 2D — prioridad y estado:** R7 0/368233; sigue pendiente de gate, no se aplica ni filtra.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6 casos; ≥90 % (6/6).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`R6_NO_VALIDADO / T3_POCO_PLIEGUE_INTERNO / 6 de 6 casos` — definición corregida a pliegue/hueco interno; enfoque de mover areola invalidado; sin control raíz T3.

## Pedido literal

> «en las muestras de r6 no se para que moviste los senos asi, mas bien hay senos que nacen mas juntos desde el principio y no tienen separacion, arregla eso siguiendo el protocolo generando registros y medidas»

## Cambio único

- Corregir la definición/medida R6 y retractar el enfoque de mover areola; registrar ausencia de control de origen T3.

## Resultado

## Resultado

- **C1** true: `R6_SAMPLES.json` pasa a `R6_ENFOQUE_INVALIDADO / MOVER_AREOLA_NO_ES_ORIGEN_MAMA`; `R6_COMPENSATION_PROBE.json` obsoleta por definición; archivos/cifras conservados como evidencia. No son candidato R6.
- **C2** true: enumeradas 82 keys T3: solo4 de mama (`breast-trans-down`, `breast-point-decr`, `breast-volume-vert-down`, `breast-dist-decr`); ninguna controla raíz/origen/asiento medial; no se inventa control.
- **C3** true: medidor corregido `trazo_r6_cleft.py`: gris8 perfil ±6px/σ2, ventana central±30% halfsep, flancos±25–40%; 7 refs válidas (07 excluida): mediana**.7211**, rango**.5922–.7801**; T3 baseline/v03**.1502**; valores por pose en R6_CLEFT_PROFILE.json; hoja r6_cleft_crops.png. Proxy de luminancia, no distancia física.
- **C4** true: T3 fuera de rango por abajo (poco pliegue/puente central plano) → `R6_NO_VALIDADO / T3_POCO_PLIEGUE_INTERNO`; no se aprueba ni se cambia morph a ciegas. Se recomienda control geométrico de asiento/origen mamario, no más dist-decr.
- **C5** true: R7 prerequisites actualizado con definición corregida y falta de control de origen; R7 **0/368233 sin aplicar**; protocolo§39/estado/DB/UI192 campos/hoja.
- **C6** true: check_scope PASA; py_compile; tests65/selftest54 previos OK; `measurement_fit=false`, R1–R6 sin validar, T8 bloqueado; sin cambios en malla.
- **Resultado 6/6**. Registros corregidos y medidas generadas; R6 no validado y sin candidato honesto: T3 tiene poco pliegue interno y carece de control de origen mamario. Próximo: definir/implementar control de raíz/asiento de mama y medir con el nuevo proxy antes de R7.
