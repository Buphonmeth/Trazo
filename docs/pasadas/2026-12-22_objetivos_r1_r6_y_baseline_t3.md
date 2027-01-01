# Reporte de pasada — 2026-12-22 — Contrato de objetivos R1–R6 y medición basal T3

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T1` — medición estandarizada de la base; antes de `T2`–`T4` de morphs/validación.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «sigue la ruta recomendada usando el protocolo y sin hacer trampas o mentir». La ruta: cerrar objetivos R1–R6, medir la T3 actual y calibrar morphs uno por vez.
- **Antecedente:** el ajuste geométrico sobre video caminando quedó invalidado; la pose local mejoró captura pero la fase sigue sin validar. Se pasa a objetivos y morphs T3 con evidencia R1–R6 ya existente.
- **Entrega verificable:** `tools/trazo_anatomy_targets.py` + `docs/references/anatomy_targets/R1_R6_TARGETS.json` (contrato de objetivos: cualitativos, proxy numérico, fuente, SHA, rango, estado y límites) + `docs/references/anatomy_targets/T3_BASELINE_AUDIT.json` (medición basal de la T3 curva10 contra esos proxies, sin aplicar morphs); protocolo §29 y estado/UI.
- **Prueba de aceptación (casos definidos antes de probar):** **6 casos**:
  C1 registrar R1–R6 con la definición ya existente y clasificar cada una (cualitativa sin target numérico / proxy numérico / evidencia parcial); no inventar objetivos faltantes.
  C2 calcular y registrar proxy R4/R5 desde `elfa_poses_auto.json`: poses válidas excluyendo 07 con flag, mediana y rango de `shoulder_hip_ratio`; aclarar que es proxy, no independencia directa de cintura.
  C3 calcular y registrar R6 desde `breast_separation_reference_metrics.json` (medianas/rangos sep/shoulder y sep/torso, excluyendo 07); contrastar T3 v4/curva10 y curvas v4.
  C4 contrastar T3 actual con los proxies: hip/shoulder .738 dentro del rango pero >mediana .687; curva12 .787 fuera del rango; R6 sep/torso .656 >máximo de referencia .637 y sep/shoulder del candidato no disponible; declarar que ningún morph se aplica hasta cerrar R1–R3/R6.
  C5 protocolo §29/AGENTS + estado/UI; `measurement_fit=false`, R7 0, T8 bloqueado; no se sobrescribe blend.
  C6 `check_scope`, compilación, tests/selftest; hashes de archivos fuente; registro reproducible.
  Éxito ≥90 % = 6/6. Si faltan objetivos, se reporta bloqueo de calibración, no se rellena con números inventados.
- **Método de medición de precisión:** estadística robusta (mediana, rango) de archivos existentes verificados: `breast_separation_reference_metrics.json`, `elfa_poses_auto.json`, `mpfb_base_fit_metrics_v4.json`, `mpfb_R5v4_R6_breast_separation_metrics.json`, `t3_body_integrator.json`; SHA-256 de cada fuente; sin nueva inferencia ni IA; medidas 2D de render/pose, no circunferencias 3D ni R1–R6 validados.
- **Medidas de la base:** `measurement_fit=false`; R1–R6 sin validar; R7 0 aplicadas de 368 233 px inventariados; T8 bloqueado.
- **Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** Usa métricas R1–R6 existentes y el manifiesto T3; no modifica mallas, marcas ni originales.
- **Integración en el generador:** estado de targets/baseline en DB/UI/estado; futuros morphs no pueden validarse hasta completar target contract.
- **Marcas 2D — prioridad y estado:** R7 sin cambios: 368 233 px inventariados, 0 aplicadas.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6 casos; ≥90 % (6/6).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`CONTRATO_R1_R6_PARCIAL / CALIBRACION_MORPHS_BLOQUEADA / 6 de 6 casos` — medición basal T3 y objetivos documentados; R1–R3 sin target numérico, R6 con discrepancia de normalización; ningún morph aplicado.

## Pedido literal

> «sigue la ruta recomendada usando el protocolo y sin hacer tampas o mentir»

## Cambio único

- Registro de objetivos R1–R6 existentes y auditoría basal T3 frente a proxies. No se modifica el blend, no se aplica ningún morph.

## Resultado

## Resultado

- **C1** true: `R1_R6_TARGETS.json` registra definiciones R1–R6 y su estado; R1/R2/R3 = `CUALITATIVO_SIN_TARGET_NUMERICO`, R4/R5 = proxy disponible, R6 = evidencia parcial; sin objetivos inventados. Hash de todas las fuentes.
- **C2** true: poses válidas n=7 (07 excluida por flag), `shoulder_hip_ratio` (leído como cadera/hombro) mediana **.687**, rango **.588–.745**; explícito que es proxy y no independencia funcional de cintura.
- **C3** true: referencias R6 válidas n=7 (07 excluida): sep/shoulder mediana **.759**, rango **.707–.843**; sep/torso mediana **.560**, rango **.394–.637**. T3 v4/curva10 sep/torso **.656** (>máx .637) pero sep/shoulder derivado .7813 (centros R6 / hombros v4_fit; curvas 6/8/10/12: .774/.781/.781/.770) dentro del rango. Discrepancia de normalización registrada; derivación cruza dos artefactos y no valida R6. `t4` previo citaba .774→.758 no reproducible exactamente con el archivo actual; se indica.
- **C4** true: T3 basal: hip/shoulder .738 dentro del rango pero por encima de la mediana .687 (gap .051); curva12 .787 fuera del rango. T3 19.158 verts/18.486 caras/82 shape keys/1 UV, rig; fuente SHA 48455da3… coincide con manifiesto. **No se aplicó ningún morph**; targets R1–R3 y inconsistencia R6 bloquean calibración. No se tocó el blend ni R7.
- **C5** true: protocolo §29, AGENTS, RASGOS_DUROS, estado/cola, DB y UI (104 campos) con `targets_status`, `targets_r1_r6_validated=0`, proxies y `targets_morph_calibration_allowed=0`. `measurement_fit=false`, R7 0, T8 bloqueado.
- **C6** true: `check_scope` PASA; py_compile OK; tests/selftest previos OK; `trazo_anatomy_targets.py` reproducible; hashes actuales verificados.
- **Resultado 6/6** de contrato/medición basal; **ninguna regla R1–R6 validada y ningún morph aplicado**. Próximo paso: decisión/medición de usuario para R1–R3 y tolerancias, y medir R6 homogéneo en T3 para resolver discrepancia; solo entonces calibrar un morph por pasada. No es un fracaso de la ruta, es la compuerta que evita calibrar a ciegas.
