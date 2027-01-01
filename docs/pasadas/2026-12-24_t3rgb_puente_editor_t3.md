# Reporte de pasada — 2026-12-24 — T3-RGB: puente editor de sliders → T3 aplicado y renderizado

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; puente que lleva el estado editable de la pestaña Tamaño a una copia del T3 rigado en Blender,aplica los morphs elegidos,soporta escala global uniforme,renderiza antes/después y exporta candidato.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Convertir la interfaz de sliders en una edición visible de T3: leer el estado editable local,aplicarlo a una copia,guardar .blend/.glb y renderizar antes/después.»
- **Entrega verificable:** `tools/blender_t3_editor_apply.py`; candidato en `assets/models/candidates/t3_editor_state/`; renders en `docs/media/3d/candidates/t3_editor_state/`; manifiesto/validación en `docs/references/motor_proporciones/t3_rgb_v2/editor_aplicar_R1/{EDITOR_APPLY_STATE.json,VALIDACION_EDITORAPPLY.json}`.
- **Prueba de aceptación (BRIDGE-1–BRIDGE-7):**
  - BRIDGE-1: leer el estado JSON recibido por `--state` y el baseline de morphs T3;aplicar **sólo** las claves cuyo valor difiera del baseline de forma controlada;registrar cambiadas y valores antes/después;si una clave no existe,abortar limpiamente.
  - BRIDGE-2: soportar `global_scale` uniforme en rango0,80–1,20;si≠1,aplicarlo coherentemente a la representación exportada/renderizada sin deformar sólo una pieza. Probar1,02 en una prueba aparte además de1,0 del estado personalizado.
  - BRIDGE-3: usar como fuente T3 rigado SHA `d2d1d05d…` y comprobar SHA antes/después sin modificar;no tocar el estado JSON de entrada ni app/src.
  - BRIDGE-4: probar con el estado personalizado guardado (pantorrilla incr=0,70):render antes/después debe cambiar realmente;medir deltas geométricos de malla y diferencia de imagen;registrar evidencia.
  - BRIDGE-5: guardar copia `.blend` y exportar `.glb` con skins/morphs;reabrir `.blend` y verificar estructura(19158vértices,82 shape keys,163 huesos,1 UV o explicar si escala altera solo transform);importar GLB y reportar resultado real.
  - BRIDGE-6: validar honestamente;si algo falla(documento o script)se documenta error real y no se declara candidato logrado. Candidato etiquetado `CANDIDATO_EDITABLE_PERSONALIZADO_NO_VALIDADO`;no aprobar base,no cambiar gates,no instalar binario.
  - BRIDGE-7: no modificar `docs/ESTADO_ACTUAL.md`,`PLAN_ACCION_T3_RGB.md`,`tools/trazo_rgb_informe_local.py`,informe local,estado JSON de sliders,ni app/src C. Sólo archivos nuevos de esta rama y este reporte.
  Se exige7/7 de ejecución.
- **Prueba en la app nativa:** no aplica;puente Blender/CLI. La app conserva los sliders;estamigración muestra el resultado fuera de la UI hasta que el coordinador lo integre.
- **Método de medición de precisión:** delta geométrico de T3 evaluada+hash/diff de renders;no validación anatómica.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados,R7 0/368233.
- **Porcentaje esperado:**7/7 ejecución. **Reutiliza:** estado local de sliders,script S0 `tools/blender_t3_s0_known_legs.py`,guía mesh de `T3_MORPH_TESTS.json`,Blender5.3 local. **Referencias de la elfa:** no se tocan.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] BRIDGE-1: el script lee el estado JSON;de sus14 morphs aplica sólo **`measure-calf-circ-incr`:0,143333→0,70**;las otras13 quedan en baseline. PASS.
- [x] BRIDGE-2: escala global1,0 en candidato personalizado y prueba aparte1,02 sobre baseline. Con1,02 las extensiones mundo X/Y/Z crecen **1,020000×/1,02×/1,02×** y las medidas de forma normalizadas por escala tienen delta≈0mm. PASS.
- [x] BRIDGE-3: T3 fuente SHA antes/después `d2d1d05d…` sin cambios;estado de entrada personalizado intacto SHA `2429b777…`. PASS.
- [x] BRIDGE-4: render antes/después cambia realmente:pantorrilla **+9,853 mm**,resto de bandas0;3 832 píxeles con diferencia>10 niveles,localizados en zona de piernas `(x277–622,y802–1010)`;dos renders “antes” independientes fueron pixel-idénticos. PASS.
- [x] BRIDGE-5: `.blend` reabierto:19158v,82 shape keys,163 huesos,1 UV,1 armadura;`.glb` importa:5mallas,1armadura,82claves en malla principal. PASS en ambos candidatos.
- [x] BRIDGE-6: etiqueta `CANDIDATO_EDITABLE_PERSONALIZADO_NO_VALIDADO`;no es candidato aprobado ni validación anatómica. PASS.
- [x] BRIDGE-7: no se modificaron app/src,estado de sliders,ESTADO_ACTUAL,PLAN_ACCION,informe local ni se instaló binario. PASS. Sólo se añadieron los archivos nuevos de esta rama y este reporte.

### Artefactos

**Candidato personalizado (pantorrilla incr0,70,escala1):**

- `assets/models/candidates/t3_editor_state/trazo_t3_editor_custom_candidate.blend` —10 581 752 bytes,SHA `87feb6ee…`.
- `.../trazo_t3_editor_custom_candidate.glb` —21 899 552 bytes,SHA `4eeded3b…`;importado OK.
- Render antes:`docs/media/3d/candidates/t3_editor_state/before_front.png`.
- Render después:`docs/media/3d/candidates/t3_editor_state/after_custom_front.png`.
- Manifiesto:`t3_rgb_v2/editor_aplicar_R1/EDITOR_APPLY_STATE.json`.

**Prueba uniforme1,02 sobre baseline:**

- `assets/models/candidates/t3_editor_state/scale_test/trazo_t3_editor_scale102_candidate.blend` —SHA `fb55db8d…`.
- `.../trazo_t3_editor_scale102_candidate.glb` —SHA `64259d53…`;importado OK.
- Renders en `docs/media/3d/candidates/t3_editor_state/scale_test/{before_front.png,after_scale102_front.png}`.
- Manifiesto:`t3_rgb_v2/editor_aplicar_R1/EDITOR_APPLY_STATE_scale1p02.json`.
- Estado de prueba de escala (archivo nuevo):`t3_rgb_v2/editor_aplicar_R1/TEST_STATE_scale_1p02.json`.

**Validación:** `t3_rgb_v2/editor_aplicar_R1/VALIDACION_EDITORAPPLY.json` → **PASA7/7**.

### Observación de render

- Dos renders de baseline independientes coincidieron píxel a píxel,por lo que la diferencia no es ruido entre corridas.
- En el candidato personalizado,3 832 píxeles cambiaron >10 niveles de intensidad;la caja de esos cambios está localizada en la zona de pantorrillas. El total de píxeles con cualquier cambio es42 186 (3,91 % de la imagen),incluyendo cambios mínimos de sombreado.
- En la prueba1,02,92631 píxeles cambiaron >10 niveles en todo el cuerpo,coherente con escala uniforme.

### Límites

- El candidato personalizado fue aplicado correctamente desde el estado de sliders;no fue estimado desde una imagen real ni validado R1–R6/R7.
- La escala global se aplica como escala uniforme del objeto armadura raíz;todos los meshes son hijos. No es un shape key. La exportación GLB conserva rig/morphs al importar;el consumidor deberá respetar la transformación de escala.
- Render frontal fijo Cycles CPU8 muestras;es evidencia funcional,no evaluación estética.
- La app no se modificó en esta rama;la pestaña Tamaño sigue mostrando sliders y guarda estado;la UI aún no carga automáticamente el .blend renderizado.

## Resultado
- **BRIDGE PASA7/7.** `tools/blender_t3_editor_apply.py` convirtió el estado editable guardado en un candidato T3 visible y exportable:aplicó sólo pantorrilla+0,70,conservó rig/UV/82claves,exportó `.blend/.glb` reimportables y renderizó un cambio real localizado en pantorrillas. También comprobó escala global uniforme1,02. Candidato etiquetado `CANDIDATO_EDITABLE_PERSONALIZADO_NO_VALIDADO`;T3 fuente,gates,app y estado de sliders intactos;`measurement_fit=false`.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
