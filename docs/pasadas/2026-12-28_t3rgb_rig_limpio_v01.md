# Reporte — 2026-12-28 — T3-RGB: rig limpio v01 de brazos y nueva pose

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3` — rama T3-RGB; construir el rig limpio que el usuario pidió tras diagnosticar los pivotes incoherentes del rig existente. Núcleo experimental, no se abre T4.
- **Fase del PLAN_PRODUCTO:** `4` — pose/cámara de la variante experimental; T3 sigue NO APROBADO.
- **Historia de usuario / objetivo anatómico:** el usuario preguntó cuál de reparar o rehacer el rig recomendaba, se recomendó rig limpio y ahora ordena «entonces cominza con el rig limpio». Se construye una nueva armadura de trabajo desde pesos reales de malla y se prueba su pose/cadena.
- **Entrega verificable:** script nuevo que crea `TrazoRigLimpio_v01` en copia, con pivotes de hombro/codo/muñeca derivados de transiciones de pesos de T3, reemplaza el modificador/parent en la copia y conserva la fuente; `.blend` limpio en reposo y `.blend` con primera pose, ambos sólo en build; manifiesto con pivotes, pruebas de reposo/aislamiento de cadena, renders privados y evaluación de cámara/silueta. No se escribe en el candidato aplicado.
- **Prueba de aceptación técnica:** (1) nueva armadura distinta de la fuente y copia de trabajo reabrible; (2) con nueva armadura en reposo las19 158 posiciones coinciden con la malla de la fuente dentro de redondeo; (3) girar sólo `upperarm01.L` mueve la cadena del brazo izquierdo y deja el brazo derecho sin movimiento; análogamente el derecho; (4) girar `lowerarm01.L` mueve antebrazo/mano izquierdo y no el brazo derecho; (5) la pose de brazos produce render real y reduce residuo de silueta en ambos ojos/vistas respecto a reposo según medición cruda y ajustada, si así ocurre; si no, se reporta; (6) fuente/estado no cambian. Controles técnicos1–4y6 obligatorios;5 es resultado científico no condición de aprobación.
- **Prueba en la app nativa:** no se modifica ni prueba la UI. El rig limpio es prototipo en build; no es activo aprobado ni suficiencia de producto.
- **Método de medición de precisión:** pesos reales de los grupos de vértices T3, armadura Blender5.3, vértices evaluados antes/después, máscaras foreground privadas ya existentes y similitud ortográfica global2D. No nueva segmentación ni IA. Los centros de articulación se estiman por centroides ponderados de transición de pesos y son aproximados, no verdad anatómica.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. Ninguna mejora de IoU cambia esas etiquetas.
- **Porcentaje esperado y casos definidos antes de probar:** 5 controles técnicos obligatorios /5: nueva armadura, reposo, cadenaL, cadenaR, fuentes intactas; y se reportan por separado los resultados de silhouette en ambas vistas. No se mide porcentaje de aprobación anatómica.
- **Herramientas existentes que reutilizo:** `Mujer_Base_MPFB` y grupos reales de pesos, `blender_t3_pose_camara_trabajo.py` como antecedente de pose fallida, `blender_t3_render_contraste_pareto.py`/manifest de cámara, `trazo_evaluar_pose_camara_general.py` y máscaras privadas. El rig original y sus .blend no se borran.
- **¿Usa relieve/hull/marcas/referencias de la elfa?** No. Usa geometría/pesos T3 y referencias privadas ya registradas; no copia textura ni marcas.
- **Marcas 2D — estado:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA` tras ejecutar `tools/check_scope.py`.

## Estado en una línea
`EN_CURSO_PRODUCTO / RIG_LIMPIO_DE_BRAZOS_EN_COPIA / NO_APROBADO`

## Punto de partida y límites declarados antes de implementar
- El rig existente tiene cabezas de hueso incoherentes con la nube de vértices; los pivotes `upperarm02/lowerarm02` movieron la malla pero deformaron codos con aspecto de acodamiento y la cabeza `wrist` cruzó al lado contrario. No se repara in situ el rig fuente.
- Se crea una nueva armadura copiando la estructura de huesos/pesos para conservar todos los grupos, pero corrigiendo los huesos impulsores de hombro y codo a partir de los centros reales de transición de pesos. Los huesos auxiliares02 conservan sus pesos; no se ofrecen como controles independientes hasta próxima revisión. Esto es un rig limpio **de brazos v01**, no un rig corporal completo validado: piernas/torso/cabeza usarán la misma armadura por ahora sin rediseñar sus pivotes.
- Las articulaciones se estiman desde pesos (hombro≈±0.156,−0.018,1.325m; codo≈±0.300,−0.020,1.184m; muñeca≈±0.427,−0.178,1.063m). Son aproximaciones de desarrollo.
- No se cambia la pose del estado ni se aplica nada al editor; los blends nuevos sólo existen en build. No se declara aprobación estética ni anatómica.

## Registro de alcance
- `PRODUCTO` en desarrollo: nueva armadura reutilizable en copia y first pose hypothesis; no es entrega nativa ni validación de medidas de base.

## Rig limpio construido
- Nuevo `tools/blender_t3_rig_limpio_v01.py` SHA-256 `340ada1e5ce32ba811bd7cffd9d1f2ce6ed7599bab1c1458aa1df107daeed875`; `py_compile` OK, Blender5.3 headless RC0 sobre la copia aplicada SHA`6246ee2c…d82c`. Crea una **nueva armadura** `TrazoRigLimpio_v01` (copia independiente de163 huesos y de los grupos de deformación) y sustituye en la copia el modificador/parent por la nueva; la fuente no se guarda ni se cambia. El rig original se conserva archivado en los originales; dentro de la copia de trabajo sólo queda la nueva armadura.
- Pivotes reales estimados por transición de pesos (centros ponderados): hombro L`[+0.1558,−0.0184,1.3252]m`, codo L`[+0.2999,−0.0202,1.1843]m`, muñeca L`[+0.4267,−0.1775,1.0632]m`; R espejo en X. Se recolocaron los huesos de brazo `upperarm01/02` y `lowerarm01/02` sobre su eje, con `upperarm01.L/R` como impulsores de hombro y `lowerarm01` como pivote de codo; los huesos02 mantienen pesos pero no se exponen como controles independientes. Es un **rig limpio de brazos v01**, no un rig completo de piernas/torso/cabeza.
- **Reposo:** la nueva armadura evalúa los19 158 vértices y la diferencia máxima respecto a la malla fuente es **0.0002666mm** (redondeo float, umbral declarado0.005mm). Se guarda copia en reposo `build/rig_limpio_v01/t3_rig_limpio_v01_rest.blend` SHA-256 `39655cb4d52c13d11f3fa653795f2359f6ebd434a278ff2c5dd8801b4bfd9d95`.
- **Pruebas de aislamiento de cadena** (vértices exclusivos de cada brazo, pesos reales del brazo; medidos en malla completa):

| Hueso girado | Giro | Vértices movidos>0.001mm | Máximo lado propio | Máximo nube contralateral |
|---|---:|---:|---:|---:|
| `upperarm01.L` | Y+12° | 3171 | 98.2804mm | **0.0mm** |
| `upperarm01.R` | Y−12° | 3141 | 98.2800mm | **0.0mm** |
| `lowerarm01.L` | Y+24° | 2284 | 111.6797mm | **0.0mm** |
| `lowerarm01.R` | Y−24° | 2281 | 111.6797mm | **0.0mm** |

  No hay cruce al brazo contrario. La prueba es de cadena geométrica de brazos; no incluye los demás miembros porque sus pivotes aún no se han reconstruido.

## Pose con el rig limpio y comparación de silueta
- Pose hipótesis limpia: `upperarm01.L` rota alrededor de ejes de mundo Y+35° y Xatrás+25°; `upperarm01.R` espejo Y−35° X+25°; no se añadió flexión de codo ni rotación de muñeca/02. Se movieron5988vértices>1mm, máximo385.98mm. Copia poseada `build/rig_limpio_v01/t3_rig_limpio_v01_pose.blend` SHA-256 `577d6b97e6b5546799757afd9471fa90ba60dfb120313063f23c563637238a0b`; ambas copias se reabrieron con Blender: padre/modificador apuntan a `TrazoRigLimpio_v01`, el reposo conserva basis identidad y la pose conserva los dos `matrix_basis` no identidad. Manifiesto `RIG_LIMPIO_V01.json` SHA`fc61e1130cd77600a873a45d497a20220b700ac5f6796321ffc40d38357f7a60`.
- Renders reales privados del rig limpio posado: frontal `rig_limpio_v01_pose_front.png` SHA`b369155587b4dbb1e42557e0bacdc3dea322868cd6591907b8ca4afeef91efa1`; lateral `rig_limpio_v01_pose_lateral.png` SHA`754a9dec87c0560b1ca6b271a0bd33ddede43cb39d92dc7c729cdbffaab9288a`. En frontal los brazos bajan rectos junto al tronco y el bbox de silueta queda x134–377 frente a la referencia139–369, ya sin codos acodados; en lateral la mano queda junto a cadera/muslo. La pose todavía es una hipótesis, no validación estética.
- **Evaluación actualizada:** `tools/trazo_evaluar_pose_camara_general.py` SHA-256 `20ff791486d70dec511ab09ab339e70aeec9adda3286183eac5505b0a138a40e`; resultado nuevo `build/rig_limpio_v01/EVALUACION_POSE_CAMARA_V02.json` SHA-256 `f52c6d1e7c1d99a68886f7f999a3488032238ef9a9a21cf9526eb072e8753671`. Mantiene el JSON V01 anterior y añade la hipótesis limpia a las comparaciones con cámara registrada y similitud ortográfica global:

| Caso | Frontal IoU crudo→mejor similitud | Lateral IoU crudo→mejor similitud |
|---|---:|---:|
| Reposo | 0.4792→0.5576 | 0.7374→0.7937 |
| Rig antiguo v01 | 0.4659→0.5423 | 0.7598→0.8249 |
| Rig antiguo v02 | 0.4826→0.5545 | 0.7599→0.8191 |
| **Rig limpio v01 hombros** | **0.5056→0.5818** | **0.7624→0.8180** |

  El rig limpio mejora el reposo en **ambas vistas y en ambas formas de medición**: frontal crudo+0.0265, ajustado+0.0242; lateral crudo+0.0250, ajustado+0.0243. Supera ampliamente al rig antiguo en frontal (0.5056 vs0.4659/0.4826 crudo) y mantiene el lateral en~0.76 crudo. La escala general óptima ya baja en frontal de×1.2609(reposo) a×1.1811(rig limpio), más cerca del registro local sin igualarlo; lateral sigue×1.1501. La cámara general todavía no se aplica y el IoU sigue bajo para considerar pose/cámara resueltas.
- **Lectura:** rehacer los pivotes de hombro con los pesos reales elimina el acodamiento principal y mejora tanto la silueta frontal como la lateral; no se necesitó forzar el codo ni usar los huesos01 defectuosos. Queda pendiente reconstruir los pivotes de codo en la pose (ya están corregidos en rest) y piernas/torso/cabeza; afinar pose de hombros/codos y cámara con los landmarks, y después repetir la validación del frente morfológico. No se usa el IoU de silueta para aprobar la mama.

## Resultado
- **Aplicado:** sólo artefactos de build. Nuevo rig `TrazoRigLimpio_v01` reabrible en copia en reposo y posada; pruebas de reposo y aislamiento superadas; pose de hombros en dos vistas con mejora simultánea demostrada sobre reposo y mejor frontal que el rig antiguo.
- **No aplicado:** el estado del editor, candidato aplicado en`assets/models`, GLB, app nativa. SHA del estado`8c2a3dba…14bec` y del blend fuente`6246ee2c…d82c` comprobados sin cambios.
- **Límites:** rig limpio de brazos v01, no todo el rig; la pose/cámara general no está validada, la silueta completa sigue~0.58 frontal/0.818 lateral con ajuste global, el frente morfológico y R1–R6/R7 no se aprueban. `measurement_fit=false`; T3 NO APROBADO.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
