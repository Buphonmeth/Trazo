# Contrato de herramienta — T3-RGB C (medición por foto)

- **Fecha:** 2027-01-02
- **Versión:** 1.2 (retirada R4–R6 del contrato vigente)
- **Estado:** **APROBADO** por instrucción del usuario: «pues a separar y aprobar los dos contratos». Nota 1.2: R4–R6 anatómicos son reglas históricas de curvas multi-región, retiradas del contrato vigente y no evaluables con esta herramienta de foto.
- **Ámbito:** rama **T3-RGB C** de medición por foto con 15 puntos manuales. **No redefine el T3 oficial de vídeo real** del `PLAN_INICIAL_MOTOR_PROPORCIONES.md` ni la integración nativa T4.
- **Regla de separación:** este contrato fija las **metas de la herramienta**. Los targets anatómicos vigentes R1–R3 están en `CONTRATO_TARGETS_R1_R6.md`; R4–R6 quedan como histórico retirado; R7 y la puerta de base son separados.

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
- Máscara/reticula observada, cobertura, pares y silueta T3; IoU global y por 17 regiones.
- Medida por triángulo, inferencia de morphs y resultado de `apply_validate` (aplicado, rollback o abstención).
- Propuesta JSON/CSV y, si se aplica, candidato derivado con rig/UV/morphs y bin/manifiesto/registro coherentes.
- Publicación de claves en `Local\TrazoBlenderSync`; el add-on de Blender las lee.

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
- La propuesta no puede presentarse como validación R1–R3 ni R7.

### E. Validación de la herramienta (no del modelo)

- Antes de probar se fija la matriz de casos y el denominador; no se cambia después de ver resultados.
- La matriz debe incluir al menos un caso retenido (otra foto o pose) no usado para ajustar o elegir dosis.
- Por caso:
  - si la entrada cumple pose/cobertura/IoU de entrada, debe producir una propuesta validada o una abstención motivada cuando no haya señal;
  - si la entrada es un control negativo, debe abstenerse o rechazar sin aplicar;
  - fallo crítico: aplicar sin validación, peor contorno, corrupción del modelo/fuente, pérdida de rig/UV/morphs o presentar el resultado como R1–R3/R7.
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
- **R4–R6 anatómicos retirados del contrato vigente:** eran reglas de la línea de curvas multi-región; una foto frontal con 15 puntos no permite evaluarlas. Quedan como histórico, no se usan como PASS/FAIL ni como bloqueo en esta versión; R7 sigue separado.

## 5. Estado al aprobar este contrato

- **Cumplido en la versión de referencia:** integridad del modelo; selftest de 54 fotogramas; `test_core`; carga/pose/reticula/inferencia/aplicación en memoria; exportación de bin/manifiesto; registro verificado contra el bin; canal de memoria compartida C→Blender y poll del add-on.
- **Medición de la foto de prueba:** `pose.ok=1`, RMS 9,585262 px, máximo 22,230721, `quality=0,945970`, `depth=0,689340`; IoU global 0,868890; BRAZO_SUP_L 0,662966; BRAZO_SUP_R 0,720468. Es un **caso de desarrollo**, no la validación de la matriz.
- **Pendiente para dar por suficiente la herramienta:** matriz de casos independientes con holdout y ≥ 90 %; exportación/reimportación GLB del candidato; prueba nativa con slider/ventana y cadencia de 60 FPS; cierre de la procedencia de anotación del registro; decisión sobre la geometría final.
- **R4–R6:** retirados del contrato vigente por decisión del usuario (reglas de curvas multi-región); no son PASS/FAIL ni bloqueo en esta versión. **R1–R3** siguen pendientes y **R7** sigue en 0/368233.
- **Aprobar este contrato no aprueba la herramienta ni la base.** T3 sigue **NO APROBADO**; `measurement_fit=false`; R1–R3 no validados; R7 0/368233.

## 6. Versionado y aprobación

- Versión 1.0 aprobada por el usuario el 2027-01-02; enmienda 1.2 registrada el mismo día por la retirada de R4–R6. Cambiar umbrales, entradas, salidas o la propia herramienta exige una nueva versión aprobada **antes** de medir.
- No se cambian umbrales después de ver resultados.
- La aprobación la registra el usuario; los agentes no se autoprueban la suficiencia.

**Aprobación del usuario:** «pues a separar y aprobar los dos contratos».
