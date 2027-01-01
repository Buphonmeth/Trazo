# Reporte de pasada — 2026-12-23 — T3-RGB R1c-a: mapa de articulaciones del rig T3 a landmarks23

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; subpaso **R1c-a** hacia pose articulada.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Usa el rig articulado real de T3 como modelo de pose: extrae sus centros de articulación reales y mapéalos a los landmarks corporales RTMW, sin modificar la malla ni inventar correspondencias.»
- **Entrega verificable:** `tools/blender_t3_rgb_rig_ref_r1c.py`; `t3_rgb_v2/pose_articulada_R1c/RIG_JOINTS_MAP.json` con posiciones world/head reales de articulaciones, cadena padre, longitudes de huesos normalizadas y hashes. No es aún ajuste de pose por frame.
- **Prueba de aceptación (R1c-a1–R1c-a5):**
  - R1c-a1: abrir T3 real en Blender lectura, verificar armature163 huesos y SHA; no cambiar pose keys/guardar.
  - R1c-a2: extraer posiciones world de cabezas de huesos reales para hombros5/6,codos7/8,muñecas9/10,caderas11/12,rodillas13/14,tobillos15/16;12 puntos finitos.
  - R1c-a3: verificar lado anatómico por signo X (L posiciones≥0,R≤0 para la cámara/base) y cadena padre; longitudes hombro-codo, codo-muñeca,cadera-rodilla,rodilla-tobillo y anchuras hombros/caderas; normalizar por altura de malla real.
  - R1c-a4: simetría espejo derecha/izquierda de longitudes de huesos: diferencia relativa≤1e-4 (la malla/rig es bilateral); si no, marcar para revisión.
  - R1c-a5: sin pose por frame todavía, sin estimar morphs, sin tocar T3/app/banco/R0/R0b/R2. Todo se guarda fuera del blend; hash T3 intacto.
  Se exige5/5. **R1c sigue EN CURSO**: este subpaso sólo construye el mapa real rig↔landmarks; el ajuste pose2D/3D por frame y su validación silueta quedan pendientes.
- **Prueba en la app nativa (obligatoria si PRODUCTO):** no aplica; subpaso de estructura del rig en Blender/Python, T4 pendiente.
- **Método de medición de precisión (obligatorio si BASE_ANATOMICA):** geometría del rig en mm/coordenadas normalizadas; no mide anatomía real.
- **Medidas de la base (obligatoria si PRODUCTO):** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**5/5 de subpaso estructural. **Reutiliza:** T3 armature/malla, R0b esqueleto observado. **Referencias de la elfa:** no se tocan.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] R1c-a1: T3 SHA intacto; armature `Mujer_Base_MPFB.rig`163 huesos,pose_positionPOSE,0 canales no-rest,sin guardar. PASS.
- [x] R1c-a2:12 cabezas de huesos reales finitas, índices RTMW5–16 (hombros,codos,muñecas,caderas,rodillas,tobillos). PASS.
- [x] R1c-a3: signos X L≥0/R≤0 correctos; cadena padre conservada; longitudes de malla normalizadas por altura real1,70002219 m. PASS.
- [x] R1c-a4: simetría bilateral exacta: diferencias relativas0,0 en upperarm,forearm,thigh,shin. PASS.
- [x] R1c-a5: no se ajustó pose por frame ni se estimaron morphs; T3/app/R0/R0b/R2 intactos. PASS.

Longitudes reales de hueso: upperarm242,15 mm; forearm238,61; thigh394,44; shin407,60 por lado; shoulder width340,08 mm, hip width202,76 mm. Normalizadas por altura:0,142439/0,140358/0,232021/0,239763; anchuras hombros0,200044,cadera0,119271.

## Resultado
- **R1c-a CERRADO5/5:** mapa estructural real `pose_articulada_R1c/RIG_JOINTS_MAP.json` (SHA `e74d8c2e…`), validación `VALIDACION_R1C_A.json`. Es la referencia real del rig para corresponder a12 landmarks; no es aún pose.
- **R1c sigue EN CURSO.** Siguiente subpaso **R1c-b:** ajustar rotaciones articuladas por frame/panel con el rig T3 (empezando por orientación/pose global y cadenas de brazos/piernas), usando R0b como observación y R2 como comprobación de silueta; medir error por landmark y abstención. T3/app no se modifican; no se estiman proporciones R3.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
