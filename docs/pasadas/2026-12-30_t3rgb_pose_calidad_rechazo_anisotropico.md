# Reporte — 2026-12-30 — T3-RGB: calidad de pose, rechazo y prior anisotrópico en C

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — mejorar y probar la suficiencia del solver de pose/cámara en C dentro de la app; el T2 vigente sigue siendo prototipo y no se aprueba.
- **Fase del PLAN_PRODUCTO:** `4` — pose, export y comprobación externa.
- **Historia de usuario:** «continua con lo que recomiendas» tras revisar `correcion1.txt` y `correcion2.txt`; se integra la mejora de calidad recomendada en la pieza de pose/cámara 3D.
- **Entrega verificable:** `motor_t3.c/.h` con `desc_mask` precalculada, `quality/joint_conf/depth_ambiguity/reject_reason`, prior anisotrópico y umbrales provisionales; ruta 2D y 3D conservadas; abstención por pose/cobertura en inferencia; app con estado de calidad y sin aceptar una pose rechazada para retícula/inferencia. Pruebas en app nativa y en módulos aislados.
- **Prueba de aceptación:** compilación RC0; autotest 2D existente sin regresión; autotest 3D sintético con prior anisotrópico; caso sintético malo rechazado; foto real medida antes/después con cobertura; inferencia sintética y apply/rollback; selftest de la app; evidencia de hashes. No se declara aprobado CP2 ni se validan los umbrales en lote.
- **Prueba en la app nativa (obligatoria si PRODUCTO):** se compila e instala `AvatarTrainingSuite.exe`; el selftest nativo ejecuta los módulos C. La prueba de clic real y la persistencia del candidato no se declaran hechas si no se ejecutan.
- **Método de medición de precisión:** RMS de reproyección sintética y de foto real, número de parámetros, cobertura de retícula, umbrales provisionales y casos definidos; no es validación anatómica ni medición R1–R7.
- **Medidas de la base (obligatoria si PRODUCTO):** T3 sigue NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; ninguna base aprobada; MVP no aprobado. No se tocan candidato ni estado canónicos.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 8 casos que deben pasar / 8 definidos (100 %, sin fallo crítico): (1) autotest 2D, (2) autotest 3D sintético, (3) calidad válida en sintético, (4) rechazo de observación mala, (5) foto real con 2D rechazado y 3D medido, (6) inferencia sintética, (7) apply/rollback, (8) app compilada con selftest. El umbral se fija antes de ver resultados.
- **Herramientas existentes que reutilizo:** solver LM de `motor_t3.c`, `desc_mask` conceptual de `correccion2`, retícula C, inferencia C, apply/rollback, build_win y selftest.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No aplica: pasada PRODUCTO de pose/cámara sobre el T3 de desarrollo; no se usan referencias nuevas.
- **Integración en el generador (obligatoria si BASE_ANATOMICA):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si BASE_ANATOMICA):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Resultados

- **Código final:** `motor_t3.c` `6ad4fb09…` (50.502 bytes), `motor_t3.h` `bda33ef1…` (8.971); `motor_reticula.c` `1805b340…` (61.166), `.h` `53b6e500…` (3.926); `motor_inferencia_morfos.c` `fa8703d5…` (32.474), `.h` `62358259…` (5.719); `motor_medida_triangulos.c` `d20ae462…` (31.321); `screens_photo.c` `61b25ae2…` (58.378). App `dist/AvatarTrainingSuite.exe` `41226ec9…` (896.406 bytes); anterior `ef698c2e…` en `.viejo23-20261230`.
- **Motor:** `desc_mask` se precalcula una vez al cargar (`calloc(n_bones²)`) y sustituye el recorrido de padres en los giros 2D/3D; `pose_evaluate_quality` calcula confianza, motivo y `ok=0` ante torso pequeño, RMS 2D/3D alto o profundidad fuera de plano. `depth_ambiguity` es el **máximo** fuera de plano (cámara o hueso), no la suma acumulada. El prior anisotrópico usa cámara X/Z 4,5, yaw 1,5, escala 4,0, traslación 0,05, huesos X/Z 3,2 y Y 1,0. Se conservan la memoria dinámica y las anotaciones; no se añadió `bone_world_head` (campo muerto de la corrección).
- **Autotest 2D:** `MOTOR_T3_POSE_OK rms_px=0.0000 max_px=0.0001 cam_scale=420.000 cam_rot_deg=11.459 cam_err=2.126e-05 arm_angle_deg=20.054`; calidad `ok=1 quality=1.000 depth=0.000`; `MOTOR_T3_POSE_PASS`.
- **Autotest 3D sintético:** `MOTOR_T3_POSE3_OK rms2_px=3.0361 rms3_px=0.0654 cam3d=1 max3_px=0.1482`; calidad `ok2=1 ok3=1 quality3=1.000 depth3=0.275`; `MOTOR_T3_POSE3_PASS`. El prior anisotrópico baja el 3D de 0,4965 a 0,0654 px y conserva la ruta 2D.
- **Rechazo sintético malo:** `MOTOR_T3_QUALITY_REJECT ok_fit=1 ok=0 quality=0.055 reason=torso demasiado pequeño (9.9 px)`; `MOTOR_T3_QUALITY_PASS`.
- **Foto real 512×768:** 2D `rms=52.846 max=122.130 ok=0 quality=0.262`; 3D `rms=11.997 max=30.771 ok=0 quality=0.417 depth=1.528`; ambas retículas se construyen (1.837 vértices, 1.814 triángulos) con cobertura 87,75 % (2D) y 83,34 % (3D), pero la inferencia se abstiene en ambos modos por `pose_rechazada`.
- **Inferencia y rollback:** identidad `status=0 reason=ya_alineado`; dosis `status=1`, 0,55634/0,35108, contorno 1,266→0,604 px (52,3 %); `APPLY` 1,791→0,826 px (53,9 %), rollback forzado `applied=0 rollback=1 restored=1`; nueva puerta `MOTOR_INFERENCIA_GATE applied=0 rollback=0 reason=pose_rechazada_sin_aplicar result=PASS`.
- **Cobertura:** se probó el umbral 85 % y se rechazó por bloquear la dosis sintética válida con cobertura 79,8 %; queda 75 % como mínimo de seguridad provisional. No se declara gate de silueta: la cobertura sola no distingue el 3D real 83,34 % de un caso aceptable.
- **App:** `selftest OK: 54 fotogramas, 1520x1000, 1520.0 dp`; `MOTOR_T3_PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_MEDIDA_TRIANGULOS_PASS`, `MOTOR_INFERENCIA_MORFOS_PASS`. Sin advertencias nuevas en los archivos modificados. No hubo clic real.
- **Límites:** umbrales heurísticos (torso/RMS/profundidad/cobertura) sin calibrar en lote; la confianza no es probabilidad; falta perspectiva/distorsión, oclusión, datos 3D de articulaciones, gate de silueta/IoU, CP2 y validación real. T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; candidato `68704706…` y estado `35d29a8a…` intactos.

## Estado en una línea

`EN_CURSO_PRODUCTO`

## Pedido literal del usuario

> continua con lo que recomiendas

## Qué herramienta/producto mejora esta pasada

- Capacidades que faltan: el ajuste 3D puede bajar el RMS de articulaciones sin mejorar la silueta; no había confianza, rechazo, regularización anisotrópica ni abstención en consumidores.
- Opciones presentadas: integración controlada (recomendada), sustitución ciega de archivos (rechazada por truncamiento y heurísticas) o dejar solo revisión (no avanza). El usuario ordenó continuar con la recomendación de integración controlada.
- Se elige integrar y probar, no sustituir el solver completo.

## Punto de partida

- Fase 4; archivos `motor_t3.c/.h`, `screens_photo.c`, `motor_inferencia_morfos.c/.h`, `motor_reticula.h` mínimo.
- T3 de desarrollo; binario `assets/models/motor/t3_modelo_motor_v1.bin` sin cambios.
- Estado: pose 2D y 3D implementadas; app `f40efed2…`; inferencia acotada.
- Bloqueo anterior: `correcion2.txt` truncado (757 líneas) y sin compilar; `bone_world_head` muerto; `depth_ambiguity` sumada sin normalizar; `p->ok` podía aceptar aunque hubiera motivo de rechazo.

## Cambio único

- Se integra calidad/rechazo, `desc_mask` y prior anisotrópico en la versión actual anotada.
- No se toca el candidato, estado canónico, binario del modelo, inferencia de dosis ni persistencia.
- Parámetros: umbrales provisionales 28 px (2D), 18 px (3D), torso 24 px, profundidad 0,75 rad; confianza relativa al 12 % del torso; cobertura mínima de inferencia 75 % como mínimo de seguridad (se probó 85 % y se rechazó porque bloqueaba una dosis sintética válida).
- Copia de seguridad/rollback: se conservan binario anterior y fuentes en control de versiones si existe; no se sobrescribe candidato aprobado.

## Verificación

### Si PRODUCTO
- [x] Elegir foto/manual: caso sintético y foto real de prueba (`build/test_real_calidad.exe`).
- [x] Editar la propiedad objetivo: pose 2D/3D, retícula e inferencia; la retícula/inferencia se bloquean si la pose está rechazada.
- [ ] Guardar, cerrar y reabrir: no aplica a esta pasada; no se guarda el blend.
- [ ] Exportar/comprobar fuera si aplica: no aplica.
- [x] No se ha perdido otra propiedad del personaje: T3 base y binario del modelo sin cambios.
- [x] Pruebas automáticas ejecutadas: selftest nativo y arneses aislados; resultados abajo. No hubo clic real en la app.

### Si BASE_ANATOMICA
- No aplica.

Capturas, rutas y valores medidos (no solo impresiones):

- Antes: `rms2=3.0361`, `rms3=0.4965`; foto real `rms2=52.846`, `rms3=9.231` (sin prior anisotrópico); cobertura real 3D 83,07 %.
- Después: `rms2=3.0361`, `rms3=0.0654`; foto real 2D `rms=52.846`, `max=122.130`, `ok=0`, `quality=0.262`, motivo RMS 2D alto; foto real 3D `rms=11.997`, `max=30.771`, `ok=0`, `quality=0.417`, `depth=1.528 rad`, motivo ambigüedad de profundidad; cobertura real 3D 83,34 %.
- Cobertura de retícula: 2D real 87,75 %; 3D real 83,34 %; dosis sintética válida 79,8 %. El umbral del 85 % habría bloqueado esa dosis sintética; se probó y se rebajó a 75 % como mínimo de seguridad, no como gate de silueta validado.
- Regresión o fallo residual: la ruta 2D sintética sigue pasando; la inferencia real se abstiene por pose rechazada; el 3D real no se declara válido aunque baje el RMS. La cobertura sola no separa el 3D real malo de un caso bueno; falta un gate de silueta/IoU y calibración en lote.

## Resultado y decisión

- Qué queda realmente aplicado y qué queda pendiente: integrados `desc_mask`, campos de calidad (`joint_conf`, `quality`, `depth_ambiguity`, `reject_reason`), rechazo coherente en `p->ok`, prior anisotrópico y la abstención en retícula/inferencia/aplicar. Queda pendiente calibrar los umbrales con un lote real, añadir un gate de silueta/IoU, validar CP2 y hacer clic real.
- **Porcentaje de éxito medido:** 8 casos aprobados / 8 definidos = 100 % de las comprobaciones planeadas; 0 fallos críticos de compilación o de los casos sintéticos. No mide precisión anatómica ni valida la pose 3D real.
- **Decisión de pulido o avance:** no se declara aprobado el gate. Se conserva lo válido (ruta 2D, 3D refinado, abstención) y se pasa a validar umbrales con más poses/vistas y a un gate de silueta; no se amplía la inferencia ni se toca el candidato.
- ¿Avanza la fase? No se cierra CP2. La pieza de pose gana calidad y rechazo, pero la validación real sigue pendiente.
- Siguiente paso del PLAN_PRODUCTO: recolectar un lote de poses sintéticas/real con verdad y medir RMS, profundidad, cobertura/IoU; fijar umbrales antes de test; después holdout/CP6.
- ¿Necesita revisión/aprobación del usuario? Sí para fijar umbrales, el gate CP2 y el siguiente lote de validación.
- `docs/ESTADO_ACTUAL.md` actualizado: sí.

## Registro de alcance

- Capa PRODUCTO: mejora del motor de pose que usa la app; no es desviación.
- Capacidad disponible: pose/cámara con diagnóstico y abstención; sin validación real aprobada.
- No se abandona ninguna parte del flujo; no se añaden referencias ni se cambia la base.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
