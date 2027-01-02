# Contrato de herramienta — T3-RGB C (medición por foto)

- **Fecha:** 2027-01-02
- **Versión:** 1.11 (semilla conectada al solver 3D; criterios sin cambio)
- **Estado:** **APROBADO** por instrucción del usuario: «pues a separar y aprobar los dos contratos». Nota 1.3: R1–R6 anatómicos son históricos retirados; no son metas de esta herramienta de foto. Nota 1.4: integración del motor C ordenada por el usuario el 2027-01-02; no cambia umbrales ni criterios. Nota 1.5: canal bidireccional de vista previa con Blender. Nota 1.6: relieve foto→vértices. Nota 1.7: exportador C8/C9 estructural. Nota 1.8: horneador UV R7. Nota 1.9: relleno UV por simetría 3D. Nota 1.10: DT2D y semillas de pose con rig real. Nota 1.11: semilla conectada al solver 3D; no cambia umbrales ni criterios. R7 sigue separado.
- **Ámbito:** rama **T3-RGB C** de medición por foto con 15 puntos manuales. **No redefine el T3 oficial de vídeo real** del `PLAN_INICIAL_MOTOR_PROPORCIONES.md` ni la integración nativa T4.
- **Regla de separación:** este contrato fija las **metas de la herramienta**. Los targets anatómicos R1–R6 quedan como histórico retirado en `CONTRATO_TARGETS_R1_R6.md`; **R7** y la redefinición de la puerta de base son separados.

## 1. Versión de referencia al aprobar

- App: `dist/AvatarTrainingSuite.exe`, SHA `BD526709…`.
- Modelo: `assets/models/motor/t3_modelo_motor_v1.bin`, SHA `9BA9C4E4…`; manifiesto `77883319…`.
- Registro: `assets/models/motor/reticula_modelo_registro.bin`, SHA `44802A0A…`.
- Candidato de medición: `assets/models/candidates/t3_inferencia_R2/trazo_t3_inferencia_R2.blend`, SHA `B299A498…`.
- Add-on de Blender: `tools/trazo_blender_sync.py`, SHA `9DC6D216…`, instalado y habilitado.
- Una versión posterior del motor, del modelo o de los umbrales exige revisar este contrato.

## 2. Entradas

- Foto local (RGBA/RGB) y **15 puntos manuales normalizados** (cabeza, barbilla, cuello, hombros, codos, muñecas, caderas, rodillas, tobillos).
- Bin T3 con malla, 92 shape keys, 163 huesos y máscara `body`; registro v3 de retícula.
- Sin Internet ni IA remota en esta ruta. La ruta automática de landmarks no forma parte de esta versión del contrato.

## 3. Salidas

- Pose y cámara: `ok`, RMS, máximo, `quality`, `depth_ambiguity`, motivo de rechazo.
- Máscara/reticula observada, cobertura, pares y silueta T3; IoU global `mask_iou` (puerta) y `mask_iou_vis` (diagnóstico de la parte visible) y por 17 regiones.
- Medida por triángulo, inferencia de morphs y resultado de `apply_validate` (aplicado, rollback o abstención).
- Propuesta JSON/CSV con `mask_iou_vis`, `occluded_side`, `inferred_by_symmetry` y `sym_delta_max`, y, si se aplica, candidato derivado con rig/UV/morphs y bin/manifiesto/registro coherentes.
- Canal bidireccional en `Local\TrazoBlenderSync`: la app publica la vista previa (`origin=1`); el add-on la lee y publica cambios locales de shape keys (`origin=2`). C aplica los cambios de Blender solo a `g_preview_keys`, sin tocar `g_motor.key_values` ni la retícula observada hasta promover.
- Relieve foto→vértices: la app exporta `build/trazo_relieve_foto_deltas.bin`, `build/trazo_relieve_foto_kept.bin` y `build/trazo_relieve_foto_meta.json`; `trazo_relieve_bridge.dll` + wrapper crean/actualizan el Shape Key `trazo_relieve_foto` (0..1) en Blender.
- Exportador C8/C9: `trazo_uv_export_bridge.dll` + wrapper escriben el atlas UV por loop (`trazo_uv_atlas_t3.bin`, 36.972 triángulos) y el manifiesto con grupos, límites UV, FNV del orden de triángulos y SHA-256.
- Horneador UV: `trazo_r7_bake_uv.h` proyecta la capa RGBA recortada al atlas TZUV con z-buffer de oclusión y devuelve estadísticas direct/seam/strict/unattended y cobertura de texels del cuerpo.
- Relleno por simetría: `trazo_r7_sym_uv.h` rellena texels UV vacíos por simetría sagital 3D (-X↔+X) y los marca con `mask=2`, separados de los texels directos (`mask=1`).
- DT2D y semillas de pose: `trazo_pose_chamfer_seed.h` calcula la DT euclidiana exacta 2D y evalúa 6 semillas con el rig real T3 (huesos de cadera/rodilla y silueta renderizada) devolviendo la ganadora y escala/traslación; no modifica `motor_t3.c` ni está incluida en la app.
- Semilla en el solver 3D: `motor_t3_pose_fit_3d_from_seed` parte de `p->pose_rot`, reconstruye `p->bone_mats` y refina con el LM existente; `motor_t3_pose_fit_3d` sin semilla conserva su comportamiento. La sentada queda rechazada por el gate de profundidad 0.75 rad; la app no lo llama todavía.

## 4. Criterios de aceptación de la herramienta

### A. Integridad mecánica

- El modelo carga con 19.158 vértices, 36.972 triángulos, 92 shape keys, 163 huesos y 13.380 vértices `kept`.
- `motor_t3_autotest`/selftest: `MOTOR_T3_PASS`; selftest completo de 54 fotogramas; `test_core`: TODO OK.
- No se corrompe ni se sobrescribe el `.blend` fuente; el bin/manifiesto/registro conservan sus hashes y coherencia.

### B. Pose y cámara

- `pose.ok=1` y **RMS ≤ 15 px** en los 15 puntos (umbral provisional del motor; actual 9,585262 px en la foto de prueba).
- Deben reportarse RMS máximo, `quality`, `depth_ambiguity` y motivo de rechazo. Si la pose se rechaza, **no se aplica** propuesta.
- La cámara es ortográfica y la profundidad sigue siendo ambigua; esto se declara como límite, no como pose 3D validada.

### C. Retícula, máscara y cobertura

- Cobertura observada **≥ 0,75**.
- IoU de máscara **≥ 0,70** para entrar en la ruta `complexion_fine`; **≥ 0,91** para la ruta por defecto.
- Se publican IoU global y las 17 regiones; una región mala no se oculta ni se promedia como si fuera válida.
- Si no se alcanza la puerta, la salida correcta es **abstención**, no forzar una propuesta.

### D. Inferencia y aplicación

- `apply_validate` debe aceptar la propuesta: mejora del RMS de contorno y sin regresión de IoU más allá de la regla vigente (0,002 en la pasada fina).
- Si empeora, hay rollback o abstención sin modificar el modelo.
- Se registran la dosis propuesta, el antes/después de contorno, `applied`, `rolled_back` y el motivo.
- La propuesta no puede presentarse como validación de targets anatómicos retirados ni de R7.

### E. Validación de la herramienta (no del modelo)

- Antes de probar se fija la matriz de casos y el denominador; no se cambia después de ver resultados.
- La matriz debe incluir al menos un caso retenido (otra foto o pose) no usado para ajustar o elegir dosis.
- Por caso:
  - si la entrada cumple pose/cobertura/IoU de entrada, debe producir una propuesta validada o una abstención motivada cuando no haya señal;
  - si la entrada es un control negativo, debe abstenerse o rechazar sin aplicar;
  - fallo crítico: aplicar sin validación, peor contorno, corrupción del modelo/fuente, pérdida de rig/UV/morphs o presentar el resultado como validación anatómica R1–R6 o R7.
- Criterio de suficiencia: **≥ 90 % de casos definidos sin fallo crítico**, salvo umbral distinto fijado por el usuario antes de probar.

### F. Salida y exportación

- Candidato derivado de T3 con malla, rig, UV y morphs conservados.
- Exportación oficial `tools/blender_motor_t3_export.py`; bin, manifiesto y registro coherentes; `.glb` exportado y reimportado conservando malla, rig, morphs y UV.
- Fuente T3 intacta; guardar/reabrir y verificar el candidato.
- El exportador debe invocarse con `--blend`, `--out` y `--manifest` explícitos; si se omite `--blend`, no se acepta el manifiesto.

### G. Fuera de este contrato de herramienta

- La integración nativa «Generar desde vídeo» y su clic real son **T4**.
- La prueba con slider real en la ventana, el guardado/reapertura nativo y la cadencia de 60 FPS del add-on se registran como integración de producto, no como validación anatómica.
- El T3 oficial de **vídeo real** (T2 v2 real → T3) sigue su propio contrato del plan; este documento no lo sustituye.
- **R1–R6 anatómicos retirados del contrato vigente:** son reglas históricas (R1–R3 de la línea de referencia anterior al motor C; R4–R6 de curvas multi-región). Una foto frontal con 15 puntos no las evalúa. No se usan como PASS/FAIL ni como bloqueo; **R7** sigue separado.

## 4.b Nota de versión 1.4 — integración del motor C (2027-01-02)

- Por instrucción del usuario se integraron en el motor C: detección de lado oculto por `cam_forward` (umbral 0,35), `mask_iou_vis` (IoU diagnóstico contra la silueta T3 sin triángulos del lado oculto), campos `occluded_side`, `inferred_by_symmetry` y `sym_delta_max`, y refuerzo del acoplamiento de simetría L/R cuando hay lado oculto (alpha ×2 y piso 25,0 en la pasada fina; 0,30 y piso 25,0 en otras).
- **`mask_iou` global, cobertura, pose, IoU de entrada y todos los umbrales quedan sin cambio.** `mask_iou_vis` es diagnóstico y no sustituye la puerta; la app sigue decidiendo por `mask_iou`.
- La simetría inferida es un prior L/R etiquetado, no evidencia de la parte oculta ni validación anatómica; la inferencia sigue siendo de una foto. La validación de perfiles/3-4 y la matriz con holdout siguen pendientes.
- App recompilada: `dist/AvatarTrainingSuite.exe`, SHA `E9270BB4…`.
- Estado: T3 **NO APROBADO**, `measurement_fit=false`, R7 0/368233.

## 4.c Nota de versión 1.5 — sincronización bidireccional C↔Blender (2027-01-02)

- Por instrucción del usuario se añadió lectura en C de paquetes nuevos de Blender y escritura en Blender de cambios locales de shape keys, con `origin` (1 = app C, 2 = Blender), `seq` con seqlock, `magic`, `names_hash`, `Basis=0` y recorte `[-3,3]`.
- **Aislamiento:** los cambios que vuelven de Blender se aplican únicamente a `g_preview_keys`; no tocan `g_motor.key_values` ni la retícula observada. `g_preview_dirty=1` y el overlay se actualizan; la promoción sigue siendo una acción explícita.
- **Anti-eco:** C fija el `seq` que publica; Blender guarda `last_vals` y el `seq` que publica; un paquete `origin=1` no se aplica como cambio de Blender y viceversa.
- Se conserva el bloque real de 512 B `Local\TrazoBlenderSync` (`magic 0x545A4B31`) y las firmas existentes; el wrapper aportado con otro nombre/layout de 536 B se adaptó a este bloque.
- App recompilada: `EDE3DEF1…`; add-on `trazo_blender_sync.py` v1.2.0 SHA `40AA36CA…`, copia idéntica instalada en Blender 5.3.
- Estado: T3 **NO APROBADO**, `measurement_fit=false`, R7 0/368233. Sin cambios en modelo, manifiesto, registro ni candidato.

## 4.d Nota de versión 1.6 — relieve foto 2D→vértices y Shape Key (2027-01-02)

- Por instrucción del usuario se integró el pipeline de relieve local: la app alinea la pose T3 con la foto, muestrea contraste de luminancia (anillo de 14 px, ganancia 6) solo en vértices visibles y dentro de la máscara observada, suaviza en malla y escribe deltas normales acotados a ±4,5 mm. Exporta `build/trazo_relieve_foto_deltas.bin`, `build/trazo_relieve_foto_kept.bin` y `build/trazo_relieve_foto_meta.json`.
- `tools/trazo_relieve_bridge.c` (DLL `build/trazo_relieve_bridge.dll`) aplica los deltas sobre el buffer de coordenadas; `tools/trazo_relieve_wrapper.py` crea/actualiza en Blender el Shape Key `trazo_relieve_foto` (valor 0..1), sin abrir archivos ni recorrer vértices en Python.
- **Aislamiento:** no modifica `g_motor.key_values`, la malla base, UV, R7 ni los umbrales. El add-on de sync excluye de su hash las claves `trazo_relieve_*` para conservar las 92 claves sincronizadas.
- Prueba de la foto de prueba: 13.380 kept / 19.158 vértices, 10.441 deltas no nulos, máximo 4,497 mm; DLL y wrapper pasan; la app compila y el selftest de 54 fotogramas pasa.
- App recompilada: `5D211EF5…`. **R7 sigue 0/368233**: el relieve no sustituye la aplicación/verificación de las 368.233 marcas; T3 NO APROBADO y `measurement_fit=false`.

## 4.e Nota de versión 1.7 — exportador C8/C9 de atlas UV y grupos (2027-01-02)

- Por instrucción del usuario se integró el exportador Blender + DLL C para `Mujer_Base_MPFB`: `tools/trazo_uv_export_bridge.c` escribe `trazo_uv_atlas_t3.bin` (24 B de cabecera + 36.972 registros de 28 B: 3 UV por loop del triángulo, grupo semántico y flags) y un manifiesto con tabla de grupos, límites UV, FNV del orden de triángulos, SHA-256 del binario, `C8_semantic_group_map_available` y `C9_uv_atlas_verified`.
- **Alineación estricta:** el wrapper usa `mesh.calc_loop_triangles()`/`mesh.loop_triangles`, igual que `blender_motor_t3_export.py`; se descartó `bmesh.ops.triangulate` para no cambiar el orden ni las diagonales. Verificado: `m->tris` y atlas comparten 36.972 triángulos y FNV `0x60ed6595373f5501`; 13.380 kept; 26.756 triángulos de cuerpo con UV válida; 0 fuera de [0,1].
- `C8/C9` del manifiesto son **estructurales** (mapa de 142 vertex groups y UV geométricamente válidas). No hay marcas R7 horneadas: `C10_real_base3d_coverage_ge_98=false`, `R7_marks_applied=false`. `tools/trazo_marks_v2.py` no se modificó y sigue exigiendo una imagen de marcas transferida para su C9 de cobertura; R7 continúa 0/368233.
- Las fuentes versionadas son `tools/trazo_uv_export_bridge.c` y `tools/trazo_export_c8_c9_wrapper.py`; DLL/binarios de prueba quedan en `build/` (ignorados). App sin cambio: `5D211EF5…`.

## 4.f Nota de versión 1.8 — horneador UV R7 en C (2027-01-02)

- Por instrucción del usuario se integró `app/src/main/c/trazo_r7_bake_uv.h`: valida el atlas TZUV, construye el z-buffer de la malla poseada y proyecta la capa RGBA recortada al atlas UV con comprobación de cara visible, encuadre, alpha, oclusión y acumulación multi-pose.
- **Correcciones aplicadas:** `motor_t3_pose_project` no devuelve z; se usa `z = dot(posición, cam_forward)` para el z-buffer. Los píxeles `attended_seam_px` (<=2 px de un impacto directo) son solo diagnóstico, no se escriben al atlas y no cuentan como atendidos estrictos; se expone `strict_unattended_px = input_fg_px - attended_direct_px`. `uv_body_coverage_pct` es cobertura de texels del cuerpo completo, no cobertura de las 368.233 marcas.
- **Prueba de humo:** sonda C con `time_huge_titis.bmp` y atlas TZUV del candidato; `rc=0`, `input=385320 direct=110568 seam=21789 unattended=252963 strict_unattended=274752 sum_ok=1`. No usa ref04 ni su recorte; **no valida R7**.
- **Bloqueo real:** falta una pose/cámara T3 alineada con ref04; la capa R7 real (920×521, 368.233 px) y la auditoría de cobertura/UV siguen pendientes. R7 0/368233; T3 NO APROBADO; `measurement_fit=false`. App sin cambio (`5D211EF5…`).

## 4.g Nota de versión 1.9 — relleno UV por simetría 3D (2027-01-02)

- Por instrucción del usuario se integró `app/src/main/c/trazo_r7_sym_uv.h`: los texels UV vacíos se rellenan por simetría sagital 3D (`-X <-> +X`) buscando el triángulo de cuerpo más cercano en reposo y copiando la UV exacta del lado opuesto, no mediante espejo 2D de píxeles.
- **Adaptación:** se usa `m->body_rest` (el `kept_xyz` del borrador no existe en `MotorT3`) y `body_index`. Se añadió una rejilla espacial 3D con cajas expandidas por la tolerancia para que la búsqueda del triángulo más cercano sea viable a 2048²; la consulta conserva la equivalencia con la búsqueda completa dentro de `max_mirror_dist_m`.
- **Trazabilidad:** `io_uv_filled_mask`: 0 = vacío, 1 = horneado directo desde foto, 2 = relleno por simetría. La simetría solo copia desde texels con `mask=1`; no encadena copias ni sobrescribe directos. Una pasada directa posterior puede sobrescribir un texel 2 con dato real 1.
- **Prueba de humo:** bake a 256×256 con `time_huge_titis.bmp` y atlas del candidato: `input=385320`, `direct=14070`, cobertura 34,9177 %; simetría rellena **1.350 texels** (`mask=2`), cobertura 38,2307 %, `mask2_matches=1`, 0,093 s con la rejilla. **No es ref04 ni valida R7**.
- **Bloqueo:** falta pose/cámara T3 de ref04; la cobertura de texels del cuerpo (con simetría) no es cobertura de las 368.233 marcas ni autoriza `R7_marks_applied`. R7 0/368233; T3 NO APROBADO; `measurement_fit=false`. App sin cambio (`5D211EF5…`).

## 4.h Nota de versión 1.10 — DT2D exacta y semillas de pose (2027-01-02)

- Por instrucción del usuario se integró `app/src/main/c/trazo_pose_chamfer_seed.h`: DT euclidiana exacta 2D (Felzenszwalb–Huttenlocher en dos pasadas) y banco de 6 semillas (`pie_frontal_neutra`, `sentada_frontal`, `sentada_abierta`, `tres_cuartos_izq`, `tres_cuartos_der`, `perfil_izquierdo`) con evaluación Chamfer/penetración sobre la silueta T3 renderizada.
- **Adaptación:** `MotorT3Pose` no tiene `yaw`, `pitch`, `scale` ni `pose3_params`; `trazo_pose_seed_init` rota los huesos reales de cadera (targets 11/12) y rodilla (13/14) con `c_bone`/`desc_mask`/`bone_rest_head` y fija cámara ortográfica 3D. Se usa skinning y silueta reales, no la simulación cinemática del borrador. El umbral de máscara es `!= 0` para aceptar la máscara 0/1 de la app y 0/255 de PNG. `arm_abd_rad` queda reservado y no se aplica.
- **Prueba:** GCC directo, RC0. DT exacta: cuadrado 5×5 en 16×16 da `center_fg=0`, `center_edge=2`, `corner_fg=8.4853`. Ranking: 6/6 máscaras sintéticas 256×256 generadas con el rig real recuperan la semilla que las generó (`ok=1`); el ejecutable completo tardó ≈0,62 s. Es una prueba en lazo cerrado, no validación sobre ref04 ni foto real.
- **No conectado:** `motor_t3_pose_fit_3d` actual parte del ajuste 2D por 15 landmarks y no acepta semilla ni preserva `p->bone_mats`; la cabecera no está incluida en la app. Conectar la semilla ganadora al refinamiento continuo queda pendiente.
- **Bloqueo:** no hay pose/cámara T3 de ref04 ni máscara completa de persona; R7 0/368233; T3 NO APROBADO; `measurement_fit=false`; App sin cambio (`5D211EF5…`).

## 4.i Nota de versión 1.11 — semilla conectada al solver 3D (2027-01-02)

- Por instrucción del usuario se añadió `motor_t3_pose_fit_3d_from_seed(m,p,obs_px)` en `app/src/main/c/motor_t3.h` y `motor_t3.c`: `pose_prepare_from_seed` reconstruye `p->bone_mats` desde `p->pose_rot`, ajusta la similitud 2D con el torso y calcula el RMS inicial; `pose3_fit_impl(..., use_seed)` reutiliza el LM existente. `motor_t3_pose_fit` y `motor_t3_pose_fit_3d` sin semilla conservan su comportamiento (el segundo sigue reiniciando por el ajuste 2D). Esto **supera** la parte de la nota 1.10 que decía que la semilla no estaba conectada al refinamiento.
- **Acumulación:** en la ruta sembrada los incrementos `x[6+3c+k]` se suman al `p->pose_rot[c][k]` de la semilla; el `depth_ambiguity` usa el `pose_rot` acumulado. Si el LM no mejora, se conserva la semilla (`x=0`) y se evalúa con los gates 3D.
- **Semilla:** `trazo_pose_seed_init` llena `p->pose_rot[c]` por `c_target` real (11/12 muslo, 13/14 tibia) y aplica el skinning. Se conservan los signos `Rx(-hip_flex)`/`Rx(-knee_flex)`: medidos en el rig dan rodillas delante (y=-0.418) y tobillos abajo (z=0.454); los signos positivos las mandan detrás (y=+0.389). `arm_abd_rad` NO se aplica: el reposo de T3 ya tiene brazos abajo (muñecas z=0.919) y girar 1.25 rad en Y las sube a z=1.16–1.23 en los cuatro signos probados; queda reservado.
- **Prueba GCC directa, RC0, sin warnings en los tocados:** semilla `sentada_frontal` → `ok=1 rms=0.0148 max=0.0368 cam3d=1 quality=0.4500 pose_ok=0 depth=1.4307 reason="ambigüedad de profundidad alta (1.43 rad)"`; semilla `pie_frontal_neutra` → `ok=1 rms=0.0000 cam3d=1 quality=1.0000 pose_ok=1 depth=0.0000`. La sonda previa de 6 semillas sigue 6/6 con los mismos scores. La sentada **no** es aceptada por el gate vigente `MOTOR_T3_MAX_DEPTH_TILT=0.75`; no se cambió el umbral.
- **Pendiente:** decisión del gate para poses sentadas/conocidas; llamar a `from_seed` desde `screens_photo.c` (la app sigue en `motor_t3_pose_fit_3d` y no se recompiló); semántica de `arm_abd_rad`; `pose_prepare_from_seed` reajusta cámara 2D y no conserva yaw/pitch de semillas no frontales; ref04 sin pose/cámara/máscara. R7 0/368233; `measurement_fit=false`; T3 NO APROBADO; App sin cambio (`5D211EF5…`).

## 5. Estado al aprobar este contrato

- **Cumplido en la versión de referencia:** integridad del modelo; selftest de 54 fotogramas; `test_core`; carga/pose/reticula/inferencia/aplicación en memoria; exportación de bin/manifiesto; registro verificado contra el bin; canal de memoria compartida C→Blender y poll del add-on.
- **Medición de la foto de prueba:** `pose.ok=1`, RMS 9,585262 px, máximo 22,230721, `quality=0,945970`, `depth=0,689340`; IoU global 0,868890; BRAZO_SUP_L 0,662966; BRAZO_SUP_R 0,720468. Es un **caso de desarrollo**, no la validación de la matriz.
- **Pendiente para dar por suficiente la herramienta:** matriz de casos independientes con holdout y ≥ 90 %; exportación/reimportación GLB del candidato; prueba nativa con slider/ventana y cadencia de 60 FPS; cierre de la procedencia de anotación del registro; decisión sobre la geometría final.
- **R1–R6:** retirados del contrato vigente por decisión del usuario; no son PASS/FAIL ni bloqueo en esta versión. **R7** sigue separado en 0/368233.
- **Aprobar este contrato no aprueba la herramienta ni la base.** T3 sigue **NO APROBADO**; `measurement_fit=false`; R7 0/368233.

## 6. Versionado y aprobación

- Versión 1.0 aprobada por el usuario el 2027-01-02; enmiendas 1.2 (R4–R6), 1.3 (R1–R3), 1.4 (IoU visible y simetría con lado oculto), 1.5 (sincronización bidireccional C↔Blender), 1.6 (relieve foto 2D→vértices y Shape Key), 1.7 (exportador C8/C9), 1.8 (horneador UV R7 en C), 1.9 (relleno UV por simetría 3D), 1.10 (DT2D y semillas de pose) y 1.11 (semilla conectada al solver 3D) registradas el mismo día. Cambiar umbrales, entradas, salidas o la propia herramienta exige una nueva versión aprobada **antes** de medir.
- No se cambian umbrales después de ver resultados.
- La aprobación la registra el usuario; los agentes no se autoprueban la suficiencia.

**Aprobación del usuario:** «pues a separar y aprobar los dos contratos».
