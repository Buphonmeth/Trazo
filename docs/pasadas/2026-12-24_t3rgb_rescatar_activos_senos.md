# Reporte de pasada — 2026-12-24 — T3-RGB: rescate práctico de activos mamarios

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; materializar en bibliotecas reutilizables lo rescatable de la revisión de senos y llevar controles nativos T3 al editor de sliders,sin promover candidatos fallidos.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Rescata lo que sirva.»
- **Entrega verificable:** `assets/recipes/salvado_senos_v01/{BREAST_FORM_RECIPES_V01.json,AREOLA_APPEARANCE_RECIPES_V01.json,RESCATE_MANIFEST.json}`; `tools/trazo_recetas_rescate.py` (list/validate/read); extensión de la pestaña Tamaño con4 sliders nativos de busto;estado local actualizado;preview nuevo;validación `t3_rgb_v2/editor_tamano/RESCATE_SENOS_VALIDACION.json` y reporte.
- **Prueba de aceptación (RESCACT-1–RESCACT-6):**
  - RESCACT-1: crear biblioteca de recetas con las7 formas de referencia rescatadas y la elección del usuario como `preferred`;valores normalizados,provenance,estado `design_target_no_validado`,sin convertirlos en morphs ni centímetros.
  - RESCACT-2: indexar la apariencia de areola:14 variantes usables con id,tile RGBA,ruta,sha,color stats/confianza,estado `appearance_reference_no_aplicada`;el atlas se referencia,no se duplica. Excluir flagged/rejected de la lista usable.
  - RESCACT-3: manifiesto de rescate con hashes de fuentes/script/instrumentos reutilizables y lista explícita de intentos no promovidos (origen v01–v03,volumen/inflado/lóbulos/fusión,S01) sin incluirlos como recetas aplicables.
  - RESCACT-4: añadir a la pestaña **Tamaño** cuatro claves nativas T3 de busto (`measure-bust-circ-incr`, `breast-point-decr`, `breast-volume-vert-down`, `breast-dist-decr`) con baseline real,rango[0,1],grupo y aviso de que no resuelven el pliegue/origen R6;NO añadir `breast-trans-down` por su acoplamiento fuerte a cintura.
  - RESCACT-5: extender el estado JSON y la persistencia a14 morphs totales;compilar app/preview,test_core65/65;preview revisado;la lectura de estados antiguos sin las4 nuevas claves debe caer a baseline (mantener compatibilidad). No se aplican morphs a malla.
  - RESCACT-6: no se modifican T3,teselas/atlas ni referencias;los candidatos rechazados siguen fuera de producto;R6 no validado;`measurement_fit=false`;si el preview/validación falla,no instalar binario.
  Se exige6/6 de ejecución. La reutilización de recetas de forma será como objetivos/presets editables,no como controles geométricos ya resueltos.
- **Prueba en la app nativa:** preview real `modules_tamano` con nuevos sliders;compilación/instalación y rendereo. Clic de ratón real CUA si no se prueba,se declara.
- **Método de medición de precisión:** no aplica;rescate de activos/registros y UI.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados,R7 0/368233.
- **Porcentaje esperado:**6/6 ejecución. **Reutiliza:** registros/en la revisión de senos,paleta existente,editor Tamaño y sliders. **Referencias de la elfa:** no se alteran.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] RESCACT-1: biblioteca `assets/recipes/salvado_senos_v01/BREAST_FORM_RECIPES_V01.json` con7 formas,valores normalizados,provenance,estado no validado y `preferred_entry=breast_form_04_sentada_frontal_brazos_abajo`. PASS.
- [x] RESCACT-2: `AREOLA_APPEARANCE_RECIPES_V01.json` indexa14 variantes usables con tiles RGBA,hashes,color stats y estado no aplicado;07_1/07_2 excluidos. PASS.
- [x] RESCACT-3: `RESCATE_MANIFEST.json` con hash de bibliotecas/instrumentos y lista explícita de líneas geométricas no promovidas;`geometry_candidates_rescued=0`. Biblioteca validada7/7 por `tools/trazo_recetas_rescate.py`. PASS.
- [x] RESCACT-4: pestaña Tamaño añade grupo **BUSTO/ESCOTE** con4 claves nativas (`measure-bust-circ-incr`,`breast-point-decr`,`breast-volume-vert-down`,`breast-dist-decr`),avisos de no resolver pliegue R6;`breast-trans-down` excluido por acoplamiento a cintura. PASS.
- [x] RESCACT-5: estado ampliado a14 morphs+escala=15 controles;persistencia S0b reverificada con14 claves;un estado antiguo de10 claves carga sin error usando baseline para las nuevas (diferencia de render2px). App/preview compilan;test_core65/65;preview revisado. PASS.
- [x] RESCACT-6: T3 SHA intacto;atlas SHA intacto;ningún candidato fallido rescatado como activo;R6 no validado;`measurement_fit=false`. PASS.

### Evidencia material

- Formas rescatadas:7 (04 marcada preferida por elección previa del usuario).
- Apariencias de areola:14 variantes RGBA referenciadas.
- Sliders nuevos en Tamaño:4 de busto/escote;total15 controles con escala global.
- Estado: `t3_rgb_v2/editor_tamano/EDITOR_TAMANO_STATE.json`,14 morphs,base T3.
- Captura: `docs/media/ui/20261224_tamano_base_sliders.png`.
- Validación biblioteca: `assets/recipes/salvado_senos_v01/VALIDACION_BIBLIOTECA_RESCATE.json` 7/7.
- Validación rescate: `t3_rgb_v2/editor_tamano/RESCATE_SENOS_VALIDACION.json` 6/6.
- Binario: `dist/AvatarTrainingSuite.exe`,725931 bytes,SHA-256 `83d328ae…`;respaldo `build/AvatarTrainingSuite_pre_rescate_20261224.exe`.
- Informe local:41 etapas,41/41 hashes y validaciones consistentes.

**Límite honesto:** las recetas de forma son objetivos/presets,no morphs. Las areolas son apariencias sin aplicar a UV. Los sliders de busto usan claves nativas existentes,no un control de pliegue validado;guardar sigue sin aplicar a malla/GLB. No se ha probado clic real CUA.

## Resultado
- **RESCACT PASA6/6 de ejecución.** Se rescataron materialmente7 formas,la elección preferida,14 variantes de apariencia y4 controles nativos de busto en la interfaz. Se conservó como laboratorio/no candidato todo lo fallido. T3/R3/gates sin cambios;`measurement_fit=false`.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
