# Reporte de pasada — 2026-12-22 — Opción A intento distinto: inflado normal del volumen interno (no campo axial)

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` morfos/control geométrico experimental; preparación T3/T4.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «has lo recomendado siguiendo el protocolo llevando el registro y sin trampas». Tras §45, se recomendó no seguir escalando el mismo campo gaussiano y probar otro método de volumen/raíz. Se mantiene elección pose04/04_1 y targets .777/.637/.7211.
- **Hipótesis nueva:** en vez de desplazar axialmente X/Y tejido, **inflar el volumen del cuadrante interno a lo largo de las normales de la superficie** (ancho de volumen real), con campo localizado en borde medial (x centro .060 σ.035; z centro1.065 σ.033; frente y; máscara radial de areola .055–.080). Busca profundizar el pliegue interno sin trasladar areolas ni cintura. Es distinto de v01–v03 y de la proyección anterior pura.
- **Entrega verificable:** `tools/blender_t3_breast_normal_inflate.py` sobre T3 fuente: nueva key `breast_inner_volume_inflate_v1`; normales de superficie calculadas desde Vfull/topología; AMP .018m a key1; dosis 0,.25,.50,.75,1.0; renders frontales y métricas malla. `tools/trazo_breast_normal_inflate_samples.py` mide R6 corregido, sep/h, sep/torso y R4/R5. Registros `docs/references/breast_normal_inflate_v1/*` y hoja. Si una dosis cumple, evaluar candidato; si no, no se promueve y se recomienda límite de alcance.
- **Prueba de aceptación (definida antes de probar):** **7 casos**:
  C1 conservar T3/v01–v03/control A editable; nueva key en seed build, normales normalizadas y dirección hacia fuera verificada (producto normal·vector radial/outward >0), documentar activos/pesos/restauración/Basis completa; no canónica.
  C2 grid 0,.25,.50,.75,1.0; render900×1200 y métricas malla/pliegue/ratio homogéneas.
  C3 misma regla sin cambiar tolerancias: target pose04 .777/.637/.7211; |sep/h−.777|≤.03, |sep/torso−.637|≤.03, |cleft−.7211|≤.05; R4 cintura ancho/prof≤.1mm; R5 cadera no mayor; glúteo/muslo/pantorrilla no bajar>.1mm; si alguna cumple elegir menor; si no, sin candidato.
  C4 si hay dosis válida, construir v04 experimental (v03 piernas+normal inflate) con renders/TrazoCompare; si no, no construir.
  C5 registrar toda la serie y conclusión; si falla, no insistir con más dosis del mismo método; R7 sigue0/368233.
  C6 protocolo§46/estado/cola/AGENTS/DB/UI/overlay; auditoría actualizada; no se rompe persistencia.
  C7 check_scope,py_compile,tests/selftest; gates false; no UV/R7/malla canónica.
  Éxito≥90%(7/7), fallos reales reportados.
- **Método de medición de precisión:** Blender headless T3; Vfull=Basis+mezcla actual (19.158); normales por caras de topología sobre Vfull, normalizadas; campo gaussiano local + máscara areola; render900×1200; cleft gris8 §39, RTMW hombros/torso §34; cotas malla §30. Proxy no verdad clínica.
- **Medidas de la base:** `measurement_fit=false`; R1–R6 sin validar; R7 0/368233; T8 bloqueado.
- **Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** Usa T3/pose04; no originales.
- **Integración en el generador:** registros/seed experimental; no canónica.
- **Marcas 2D — prioridad y estado:** R7 0/368233; no se aplica/filtra.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 7 casos; ≥90%(7/7).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`INFLADO_NORMAL_V1_SIN_DOSIS_VALIDA / NO_APROBADO / 7 de 7 casos` — dosis.25 R4-pass cleft .1786; máximo .3087 con R4 fail; no v04.

## Pedido literal

> «has lo recomendado siguiendo el protocolo llevando el registro y sin trampas»

## Cambio único

- Nueva key de inflado normal localizado v1 sobre T3; grid medido y registrado; no canónica.

## Resultado

## Resultado

- **C1** true: T3 intacta; key nueva sobre seed build; normales área-ponderadas; primer run activo outward.81594→se conserva pre-fix y se invierte outward; rerun outward fraction1.0/all1.0; activos527,max.9415,restore0.
- **C2** true: 5 dosis renders+cosas completas; registros v1.
- **C3** false: sep/h≈.769 constante; sep/torso .6619; cleft .1502→.1786 a .25 (R4 pass) y .3087 máximo (R4 fail desde .5); target.7211; ninguna válida, no se relaja.
- **C4** true(no procede): no v04; seed build no candidato.
- **C5** true: intento registrado; no más dosis de este método; R7 0/368233 sin tocar.
- **C6** true: protocolo§46, AGENTS, reporte, estado/cola; overlay18/DB45/UI254; audit/snapshot actualizados.
- **C7** true: check_scope,py_compile,tests/selftest/evaluate al cierre; gates false.
- Resultado7/7 de ejecución, C3 fallido: inflado normal no alcanza; incluir pre-fix orientación demuestra sin trampas que no se ocultó el fallo. Próximo: nueva malla/volumen real o decisión de alcance; R7 bloqueado.
