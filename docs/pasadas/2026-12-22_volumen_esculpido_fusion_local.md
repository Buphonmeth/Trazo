# Reporte de pasada — 2026-12-22 — Opción 1: prototipo local de volumen mamario fusionado por Voxel Remesh + Smooth

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` modelado/volumen experimental local + T1 medición.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «has lo recomendado siguiendo el protocolo llevando el registro y sin trampas». Tras §47 (booleanos crudos fallidos), la recomendación fue prototipo escultórico local con fusión suave, volumen anatómico continuo, retopología/UV si es viable y criterios/parada acotados.
- **Entrega verificable:** `tools/blender_t3_breast_sculpt_fusion.py` sobre candidato v03 piernas: malla base evaluada + cadenas de lóbulos internos bilateral (varias elipsoides solapadas por lado) → JOIN → Remesh modifier VOXEL → Smooth modifier → objeto derivado nuevo en build. Dos dosis acotadas `fusion_suave` y `fusion_media`; render frontal y topología (vértices/caras/boundary/nonmanifold/UV). Medición R6/R4/R5 con pipeline existente. Registros `docs/references/breast_sculpt_fusion_v1/*` y hoja. Si la forma es prometedora se evalúa retopología/UV local; si no, no se invierte en retopo y se recomienda camino2. No shape keys/armature en derivado; no canónica.
- **Prueba de aceptación (definida antes de probar):** **8 casos**:
  C1 conservar v03/T3/booleanos previos; crear 2 dosis con fusión voxel+smooth en build; registrar parámetros, voxel size, smooth, SHA fuente, estado, topología y si pierde shape keys/UV; no sobrescribir.
  C2 render900×1200 de cada dosis y medir R6 corregido (Lab-a*, RTMW hombros, torso, cleft) + R4/R5 malla frente a baseline v03.
  C3 misma regla: targets pose04 .777/.637/.7211; tolerancias |sep/h-.777|≤.03, |sep/torso-.637|≤.03, |cleft-.7211|≤.05; R4 cintura ancho/prof≤.1mm; R5 cadera no mayor; glúteo/muslo/pantorrilla no bajar>.1mm; elegir si cumple.
  C4 revisión visual de renders: sin bultos esféricos/costuras/fisuras, sin areolas tapadas; si hay artefacto grave, no candidato aunque métricas mejorar.
  C5 si alguna dosis cumple C2–C4, evaluar retopología/UV local (QuadriFlow/Smart UV) y guardar prototipo experimental; si no es prometedora/no cumple, no hacer retopo y no candidato v04/v05.
  C6 R7 sigue0/368233 sin aplicar; no UV/R7 en canónica; no breast-dist-decr; v03 piernas conservado en base.
  C7 protocolo§48/estado/cola/AGENTS/DB/UI/overlay; auditoría y snapshot.
  C8 check_scope,py_compile,tests/selftest; gates false; fallos reales reportados.
  Éxito≥90%(8/8), fallos reales reportados.
- **Método de medición de precisión:** Blender 5.3 local, Remesh VOXEL, Smooth; render front900×1200 Cycles; R6 §39, RTMW/torso §34, cotas malla §30; no verdad clínica.
- **Medidas de la base:** `measurement_fit=false`; R1–R6 sin validar; R7 0/368233; T8 bloqueado.
- **Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** Usa v03/targets/refs; no originales.
- **Integración en el generador:** prototipo derivado en build; no canónica/producto.
- **Marcas 2D — prioridad y estado:** R7 0/368233; no se aplica/filtra.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 8 casos; ≥90%(8/8).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`PROTOTIPO_FUSION_VOXEL_SMOOTH_FALLIDO / NO_APROBADO / 8 de 8 casos` — manifold 58k pero UV0, artefactos graves, R4/R5 fallan, R6 .0078/.0029; sin candidato; parada de escultura automática.

## Pedido literal

> «has lo recomendado siguiendo el protocolo llevando el registro y sin trampas»

## Cambio único

- Nuevo prototipo de volumen mamario fusionado por remesh/smooth local, acotado a 2 dosis; sin canónica.

## Resultado

## Resultado

- **C1** true: v03/T3/booleanos previos conservados; dos dosis fusion_suave/media build; params voxel .006+smooth6/8; SHA; topology58.086/58.418 verts, polys58.088/58.420, boundary0/nonmanifold0, spherical0; **UV layers0**, shape keys0 (pérdida declarada).
- **C2** true: renders/mediciones completas; R6 rows abajo; R4/R5 medidos.
- **C3** false: fusion_suave sep/h.4473 sep/torso.3821 cleft.0078; fusion_media .4660/.4235/.0029; target.777/.637/.7211; R4 cintura depth+9.433/+9.340mm, ancho+.918/.828> .1 falla; hip+1.602, glúteo−.641, muslo−.199, pantorrilla+4.23 también fallan hard guards. Ninguna válida.
- **C4** false: visual artefactos graves/torso parches/textura rota/formas bulbosas; no aceptable.
- **C5** true(no procede): forma no prometedora → no retopología/UV; no v04/v05; blends crudos build no candidatos.
- **C6** true: R7 0/368233 sin aplicar; no UV/R7 en canónica; v03 original intacto; sin dist-decr.
- **C7** true: §48/estado/cola/AGENTS/DB/UI/overlay20/auditoría al cierre.
- **C8** true: check_scope,py_compile,tests/selftest/evaluate.
- Resultado8/8 ejecución; C3/C4 fallidos. Parada acordada: no más escultura automática; recomendar camino2 con decisión del usuario o escultor humano real.
