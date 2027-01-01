# Reporte — 2026-12-28 — T3-RGB: rig limpio v02, extensión a piernas

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama T3-RGB; continuar el rig limpio iniciado en v01 ampliándolo a las cadenas de piernas y verificando el objetivo de reposo/articulaciones.
- **Fase del PLAN_PRODUCTO:** `4` — prototipo de pose/cámara en build, T3 NO APROBADO.
- **Historia de usuario / objetivo:** la ronda automática pide continuar el objetivo del rig limpio; v01 sólo cubrió brazos. Se agregan pivotes de cadera/rodilla/tobillo derivados de pesos reales T3 en nueva copia v02 y se prueban aislamiento de cadenas. No se toca el candidato aplicado ni el estado.
- **Entrega verificable:** `tools/blender_t3_rig_limpio_v02.py`, blends `build/rig_limpio_v02/t3_rig_limpio_v02_rest.blend` y `_pose.blend`, manifiesto `RIG_LIMPIO_V02.json` con pivotes, test de reposo y8pruebas de cadena (4brazos+4piernas); render de pose de brazos con rig extendido y reapertura.
- **Prueba de aceptación:** (1) nueva armadura v02 y modificador/parent apuntan a ella; (2) reposo conserva19 158vértices (Δ≤0.005mm); (3) girar `upperarm01`/`lowerarm01` L/R mueve su nube exclusiva y deja nube opuesta0mm; (4) girar `upperleg01`/`lowerleg01` L/R mueve su nube exclusiva y deja pierna opuesta0mm; (5) blends reabren con pose persistente; (6) fuente/estado sin cambios. La aceptación es técnica, no anatómica.
- **Prueba en la app nativa:** no se toca ni se declara prueba de interfaz; es prototipo externo en build y no suficiente producto.
- **Método de medición de precisión:** pesos/grupos reales T3, geometría evaluada Blender, pivotes por centroides de transición de pesos. Sin nueva segmentación/IA. Referencias privadas no se modifican.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; la UI de producto sigue bloqueada.
- **Porcentaje y casos:** 5controles técnicos de aceptación (armadura,reposo,cadenas brazos,cadenas piernas,integridad); se mide cualquier efecto de silueta sin convertirlo en aprobación. No se cambia el denominador.
- **Reutiliza:** `blender_t3_rig_limpio_v01.py`, pesos reales de `Mujer_Base_MPFB`, cámara y poses privadas existentes. El rig limpio v01 y su evidencia se conservan.
- **¿Usa relieve/hull/marcas de la elfa?** No. **Marcas2D:** R7 0/368233 sin tocar.
- **Resultado de la puerta:** `PASA` tras `tools/check_scope.py`.

## Estado en una línea
`EN_CURSO_PRODUCTO / RIG_LIMPIO_V02_PIERNAS_EN_BUILD / NO_APLICADO`

## Límites declarados
- v02 amplía brazos a piernas; torso/cabeza/faciales conservan la estructura heredada y no se presentan como rig completo validado.
- Los pivotes se estiman por transición de pesos (cadera≈±0.0855,−0.0133,0.8384m; rodilla≈±0.1598,−0.0218,0.4368; tobillo≈±0.2196,−0.0136,0.1104). No son landmarks radiográficos.
- La pose renderizada de v02 sigue siendo la hipótesis de hombros; piernas en reposo. La siguiente ronda podrá ajustar brazos/piernas/cámara con las referencias.
- Todo blend nuevo queda en build; no se aplica al editor ni se exporta GLB.

## Registro de alcance
- `PRODUCTO` en desarrollo: rig experimental en copia. No cierra las puertas de validación anatómica ni de app nativa.

## Ejecución y pruebas
- Nuevo `tools/blender_t3_rig_limpio_v02.py` SHA-256 `bf89ea8687821acaea919d23fe2619be5627f37d13ab9e31f5a91f703b2a84bc`, forjado sobre el motor v01 ya probado. Blender5.3 RC0 sobre la copia aplicada SHA`6246ee2c…d82c`. Crea **`TrazoRigLimpio_v02`** en una copia de trabajo, con163 huesos y los grupos/pesos originales de la malla; sustituye parent y modificador Armature de la copia. La fuente original no se guarda.
- Pivotes nuevos estimados por transición de pesos: cadera L`[+0.0855,−0.0133,0.8384]m`, rodilla L`[+0.1598,−0.0218,0.4368]m`, tobillo L`[+0.2196,−0.0136,0.1104]m`; lado R espejo en X. Se colocaron `upperleg01/02`, `lowerleg01/02` y `foot` sobre su eje real; impulsores expuestos `upperleg01.L/R` y `lowerleg01.L/R`. Brazos conservan las correcciones v01 de hombro/codo/muñeca.
- **Reposo:**19 158 vértices evaluados; diferencia vectorial máxima respecto a fuente **0.00026657mm** (redondeo float; umbral previo0.005mm). No se modificó ninguna coordenada de reposo ni shape key.
- **Aislamiento de cadena (8 pruebas):** brazos repetidos idénticos a v01, y piernas nuevas:

| Hueso | Giro | Vértices movidos | Máximo nube propia | Máximo nube pierna contraria |
|---|---:|---:|---:|---:|
| `upperleg01.L` | Y+12° | 3451 |178.1138mm | **0.0mm** |
| `upperleg01.R` | Y−12° | 3450 |178.1138mm | **0.0mm** |
| `lowerleg01.L` | Y+24° | 2314 |184.4846mm | **0.0mm** |
| `lowerleg01.R` | Y−24° | 2317 |184.4846mm | **0.0mm** |

  Los ocho controles devuelven `cruce_contralateral=false`; brazos mantienen3171/3141/2284/2281 vértices movidos y nube opuesta0mm. No hay movimiento contralateral.
- **Blends y reapertura:** `build/rig_limpio_v02/t3_rig_limpio_v02_rest.blend` SHA-256 `a7459aa46a3048de738a17e5b3d4968d5fa43419d3bd5067cca61121233bae64`; `t3_rig_limpio_v02_pose.blend` SHA-256 `80f0d709430dec2b23caa0f3041e4f0f0a13ee5538a1d30d6fdfa1fba1cc7858`. Reabiertos con Blender5.3 RC0: padre y modificador apuntan a`TrazoRigLimpio_v02`, es el único armature de la copia; cabezas de hombros/codos/caderas/rodillas coinciden con pivotes, reposo basis identidad, pose sólo con `upperarm01.L/R` no identidad, piernas en reposo. Manifiesto `RIG_LIMPIO_V02.json` SHA-256 `9f232b23d0a320763e0a20dc53ca8c600219b66d523d3d4fa5bcbc77f063248c`.
- Render limpio v02 con pose de brazos (yaw±35°, retrocesoX25°), piernas rest: frontal `rig_limpio_v02_pose_front.png` SHA`52ced505f1f05a876779813020f46cd3d20e99ee175c6ef79b4ccea5104c6fe3`; lateral `rig_limpio_v02_pose_lateral.png` SHA`20ea384d00a421def2806d52e7ac3e36de5b904381a2365e634be428886a54c6`. La silueta cruda reproduce el resultado v01 (frontalIoU0.5056,lateral0.7624) y la medición de cámara general V02 sigue aplicando: mejor similitud0.5818 frontal/0.8180 lateral. Que las piernas estén en reposo explica que no cambie aún el encaje; el valor es dejar los pivotes listos y aislados.
- **Integridad:** SHA estado editor`8c2a3dba2a506f29b51bdedd4da8133246c59b0bf76ae358b92156b6caf14bec`, blend aplicado`6246ee2c…d82c` sin cambios. Los nuevos `.blend` están sólo en build/ no se aplicaron al editor ni GLB.

## Resultado
- **Aplicado en copia de trabajo:** rig limpio v02 con pivotes reconstruidos de brazos **y piernas**, rest exacto, ocho pruebas de aislamiento correctas, dos blends reabiertos y manifiesto.
- **Pendiente:** torso/cabeza/faciales no reconstruidos; no es aún rig corporal completo; la pose de brazos está medida pero piernas no se posaron hacia la referencia; cámara general no validada y silueta completa sigue~0.58/0.82. Nada se aplica al candidato/app. T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
