# Reporte — 2026-12-28 — T3-RGB: comienza la resolución de pose, rig y cámara general

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3` — de la rama T3-RGB, atender el cuello de botella de pose/cámara general que impide contrastar silueta completa; no se abre T4 ni se declara base aprobada.
- **Fase del PLAN_PRODUCTO:** `4` — núcleo de pose/cámara de la variante experimental, con T3 aún NO APROBADO.
- **Historia de usuario / objetivo anatómico:** usuario ordena «entonces comienza con pose rig y camara general» tras comprobar que el render de reposo con brazos abiertos no coincide con las referencias. Se inicia un rig de trabajo articulado y una cámara calibrada para la referencia frontal/lateral, sin tocar el candidato aplicado ni aplicar morphs nuevos.
- **Entrega verificable:** diagnóstico reproducible del rig T3 (huesos, pivotes, grupos deformados, patrón de rest); un blend de trabajo **sólo en build** con pose articulada hipótesis, parámetros de rotación y cámara; renders privados y métricas de articulaciones/silueta antes-después. Se distingue pose hipótesis de pose validada.
- **Prueba de aceptación técnica predeterminada:** (1) leer T3 real en Blender headless sin guardar fuente; (2) registrar huesos que mueven correctamente sus vértices y restricciones/pivotes anómalos sin ocultarlos; (3) construir al menos una pose articulada real de brazos en copia de trabajo y comprobar cambios de vértices y render; (4) proyectar/comparar contra las referencias privadas con cámara explícita y publicar error de articulaciones y solapamiento de máscara antes/después; (5) hashes de T3 base, candidato aplicado y estado intactos; (6) registrar límites y siguiente ajuste. La aceptación no exige que la pose ya coincida ni que sea anatómicamente aprobada.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** no se modifica la app ni se afirma clic CUA. El rig de trabajo es prototipo experimental externo en build; no se cuenta como suficiencia nativa.
- **Método de medición de precisión:** landmarks RTMW23 locales ya existentes en `build/pruebas_multivista/privadas/rtmw_frontal.json` y `rtmw_lateral_izquierdo.json` (scores completos), máscaras Sapiens2 privadas existentes, geometría evaluada de Blender5.3 y render RGBA/alfa privado con cámara ortográfica explícita. Las referencias son señales 2D/pose, no verdad anatómica. No se descargan pesos ni se entrena IA.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. Ninguna métrica de pose desbloquea esas puertas.
- **Porcentaje esperado y casos definidos antes de probar:** 6/6 controles técnicos de ejecución y registro. Se mide además cuánto mejora la pose/silueta; un mal ajuste se reporta como hipótesis no suficiente. No es porcentaje de exactitud anatómica.
- **Herramientas existentes que reutilizo:** `blender_t3_validar_pareto.py`, `blender_t3_render_contraste_pareto.py`, `Mujer_Base_MPFB.rig` de la copia aplicada, `RIG_JOINTS_MAP.json`, `rtmw_frontal.json`, `rtmw_lateral_izquierdo.json`, máscaras privadas, cámara ortográfica registrada de la pasada de render. Los intentos CP2 de otra referencia se conservan como antecedente, no se reutiliza su resultado como si fuera esta pose.
- **¿Usa relieve/hull/marcas/referencias de la elfa?** No. Usa T3 de desarrollo, sus referencias privadas de esta rama y landmarks ya detectados; no copia rasgos ni textura.
- **Marcas 2D — estado:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA` tras verificar con `tools/check_scope.py`.

## Estado en una línea
`EN_CURSO_PRODUCTO / RIG_Y_CAMARA_GENERAL_EN_DIAGNOSTICO / SIN_APLICAR`

## Punto de partida y límites declarados antes de editar
- La pasada anterior confirmó que el RGBA completo de la pose de reposo T3 no encaja con la silueta de referencia: brazos abiertos/adelantados y anchura frontal media323.2px frente a189.1px de referencia. Eso impide usar la silueta completa como validación de la forma.
- El diagnóstico inicial de articulaciones en esta pasada detectó que los huesos `upperarm01.*`, `lowerarm01.*`, etc. tienen cabezas/colas de reposo que no coinciden con la coordenada de sus vértices; algunas rotaciones producen desplazamientos enormes. No se rotarán esos huesos a ciegas. Se investigará el pivote de los segmentos `02` y se dejará explícito cualquier defecto del rig.
- La referencia frontal es adulta, de pie, brazos aproximadamente hacia abajo y piernas juntas; la lateral es un perfil izquierdo con brazos hacia abajo/atrás. No se asume que sean la misma pose exacta; la coherencia entre vistas se reporta.
- Los landmarks laterales son más ruidosos que los frontales (medias~0.60 vs~0.88 y varios bajo0.50). No se inventan articulaciones ocultas. Se usan visibles y puntuadas; los pies frontales caen fuera de imagen y no se usan como verdad.
- Ninguna pose se guarda sobre el candidato aplicado ni se aplica al editor. El blend de trabajo, si se crea, queda en build y no se presenta como activo aprobado.

## Registro de alcance
- `PRODUCTO` en desarrollo: atiende el bloqueo expresamente identificado y pedido. No sustituye validación anatómica, R1–R6/R7, prueba nativa ni aprobación estética.

## Diagnóstico del rig real T3
- La fuente aplicada es la copia `assets/models/candidates/t3_editor_state/trazo_t3_editor_custom_candidate.blend`, SHA `6246ee2c…d82c`; contiene el rig `Mujer_Base_MPFB.rig` de163 huesos, la malla `Mujer_Base_MPFB` de19 158 vértices y shape keys. Se leyó en Blender5.3 headless; no se modificó la fuente ni el estado `8c2a3dba…14bec`.
- **Defecto de rest importante:** la cabeza de hueso en reposo no coincide con los vértices que deforma. Distancia cabeza→centroide del grupo real (peso>0.5): `upperarm01.L` **0.8311m**, `lowerarm01.L` **0.8176m**, `wrist.L` **0.8570m**, `clavicle.L` **0.8533m**, `shoulder01.L` **0.8066m**; en cambio `upperarm02.L` **0.0795m** y `lowerarm02.L` **0.1190m** son los únicos segmentos usables de forma plausible. Las cabezas/colas de varios huesos01 alternan z0.5–1.2 sin corresponder a la malla. Al rotar `upperarm01.L` apenas0.2rad se movían2393vértices con desplazamiento máximo173mm y distorsión de brazo; no se usó. Los huesos01 no se tocan a ciegas.
- Con la pose de trabajo, la cabeza de `wrist.L` del rig acaba en x=−0.306m, lado contralateral y z0.461m, mientras el grupo real de vértices de muñeca queda en x≈+0.424m,z0.904m. El rig no sirve aún como cadena articular fiable para muñeca/hombro. Es un bloqueo real de rig, no sólo de parámetros de cámara.

## Primera hipótesis de pose: brazos abajo en copia de build
- Nuevo `tools/blender_t3_pose_camara_trabajo.py` SHA-256 `d5c5657ef3a781b63a861a628bdba83b77c02a7b767cf69303d5f54ccce475d2`; `py_compile` OK. Usa matrices absolutas en los segmentos `upperarm02`/`lowerarm02`, simétricas L/R, con pivote en su cabeza actual: giro de hombro alrededor de Y±15°, giro adicional de antebrazo hasta Y±55° total y retroceso alrededor de X+35°. No usa huesos01, no toca morphs ni escribe en la fuente.
- Primera copia de trabajo **sólo en build:** `build/pose_camara_general_R1/t3_pose_brazos_hipotesis_v01.blend`, SHA `142f4ddc2a679f91fb81e77f1bdd3e36448edcd68124917707e8ad2c1a132f56`. Reabierta por Blender: conserva canales no identidad en los cuatro huesos `upperarm02/lowerarm02 L/R` y la malla posada; no es activo aprobado. Manifiesto `POSE_RIG_TRABAJO_V01.json` SHA `abfb9ecc42f196aa0bb8f99001f35118fdd3e2abd4c9f794e69894ad8ad75953`. Se movieron5436vértices>1mm, desplazamiento máximo359.65mm. El bbox visible frontal pasó de x≈[−0.491,0.491] a[−0.442,0.442]m.
- Renders privados posados: `build/pose_camara_general_R1/pose_brazos_v01_front.png` SHA`141c9ffe…63eb6`; `pose_brazos_v01_lateral.png` SHA`c998f1d2…a2385`. Hoja privada de comparación `comparacion_reposo_vs_v01_privada.png`. Visualmente los brazos bajan y en lateral quedan próximos al torso; en frontal aún hay codos abiertos y manos demasiado separadas. No se declara naturalidad ni corrección anatómica.
- Segunda hipótesis exploratoria con giro de hombro±65° y antebrazo total±65°, mismo retrocesoX35°: copia `build/pose_camara_general_R1_prueba65/t3_pose_brazos_hipotesis_v01.blend` SHA`0d7b2925…9adf67`, manifiesto SHA`b29ee03c…3ff7a`. Es un contraste de rig, no el candidato elegido. Visualmente acerca más las muñecas al objetivo frontal, pero acentúa la deformación en codo; no se aplica.

## Cámara general y solapamiento medido
- Nuevo `tools/trazo_evaluar_pose_camara_general.py` SHA-256 `5107163275d3510efcbbe773ee81605aecc9dbd90bc9869cead61050c41e45e8`; `py_compile` OK. Resultado `build/pose_camara_general_R1/EVALUACION_POSE_CAMARA_V01.json` SHA-256 `0365a4658d1d36ea02d3ab96caa51d5c5e6ba29c7ea28ad5d5284fcbc755bb29`. Compara el alfa RGBA completo con las máscaras foreground privadas existentes (sin nueva segmentación) y optimiza una similitud ortográfica global2D por vista mediante evolución diferencial: escala relativa a la cámara registrada [0.55,1.65], traslaciones±160/±100px, rotación±15°.
- La similitud general es una **hipótesis de encaje de silueta completa** (incluye pelo/auxiliares y diferencias de forma); no es una cámara3D ni se aplica al candidato. La cámara registrada base es447.4225px/m frontal,611.669px/m lateral.

| Caso | Frontal IoU cruda→mejor similitud | Escala frontal óptima (px/m; factor) | Lateral IoU cruda→mejor similitud | Escala lateral óptima (px/m; factor) |
|---|---:|---:|---:|---:|
| Reposo | 0.4792→0.5576 | 564.17 (×1.2609) | 0.7374→0.7937 | 704.91 (×1.1524) |
| Hipótesis v01 (15/40/35) | 0.4659→0.5423 | 571.76 (×1.2779) | 0.7598→0.8249 | 709.39 (×1.1598) |
| Hipótesis v02 fuerte (65/0/35) | 0.4826→0.5545 | 527.74 (×1.1795) | 0.7599→0.8191 | 705.43 (×1.1533) |

- **Lectura:** v01 mejora el perfil lateral (IoU crudo+0.0224, ajustado+0.0311) pero empeora el frontal (crudo−0.0133, ajustado−0.0154). v02 fuerte apenas cambia frontal crudo(+0.0035) y empeora el ajustado(−0.0031), con lateral similar a v01. Ninguna es una pose validada ni supera un umbral; el experimento sirve para localizar el rig/proporción.
- Los mejores ajustes de cámara completa piden aumentar la escala del modelo respecto al registro mamario local: ×1.26–1.28 en frontal y ×1.15–1.16 en lateral, además de rotaciones≈5.5° frontal y≈1.3° lateral. Esas compensaciones no coinciden con la escala que calibra el relieve mamario; indican que la silueta completa no se arregla con una sola cámara: hay diferencias de pose/rig y proporciones que la compensación global sólo esconde parcialmente. No se aplican.
- **Proxy de pose de muñeca** (centroide del grupo de vértices de superficie, no articulación anatómica) contra RTMW frontal, proyectado con la cámara registrada: v01 queda a **98.17px(L)/96.36px(R)** del landmark; v02 fuerte a **17.73px(L)/18.87px(R)**. v02 acerca la superficie de muñeca al objetivo frontal, pero el codo se deforma hacia fuera y el IoU no mejora de forma consistente. Esto cuantifica que se necesita reparar la cadena/pivotes del rig, no sólo seguir girando `upperarm02`.
- **Límites y siguiente:** sólo se probaron brazos; piernas, torso, cabeza y manos permanecen en reposo. La referencia frontal está de pie con piernas juntas y la lateral es un perfil; el encaje de silueta completa sigue bajo (máximo medido~0.825 lateral,~0.558 frontal) y no se usa para validar mama. No se modifica la app nativa, ni el estado, ni la fuente. T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.

## Resultado
- **Iniciado y ejecutado:** diagnóstico de rig, copia poseada real en build, dos hipótesis articuladas de brazos, renders privados, evaluación de cámaras globales y proxy de muñeca contra RTMW existente. Se confirma que la pose es un cuello real y que el rig contiene pivotes defectuosos.
- **No resuelto:** pose general correcta, piernas/torso/manos, cámara general validada, reparación de los huesos de hombro/codo/muñeca, holdout independiente y aplicación al candidato. El siguiente paso técnico es una reparación controlada de pivotes/rest del rig en copia (o re-rig limpio desde la base T3), con test de que rotar una articulación mueve sólo su cadena esperada y conserva la forma de reposo; después repetir el encaje de pose/cámara.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
