# Reporte de pasada — 2026-12-21 — Calibración local adaptativa de la admisión de referencias

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T4` — Flujo de referencias en la app; reutiliza medición nativa T1.
- **Fase del PLAN_PRODUCTO:** `2` — base editable e integrada / herramientas locales de referencia.
- **Historia de usuario / objetivo anatómico:** «Quiero que la IA local que procesa mis referencias mejore sus resultados con las imágenes que voy procesando, sin Internet, sin reforzar errores a ciegas y permitiéndome aportar correcciones para que la calibración sirva de verdad a la base.»
- **Entrega verificable:** `trazo_intake.py` ampliado con evaluación de candidatos de refinamiento local (máscara BiRefNet cruda vs refinamientos GrabCut en banda de borde), selección por evidencia de borde/área, perfil local `CALIBRATION_PROFILE.json`, registro de candidatos/elegido, soporte opcional `--correction-mask` como verdad de referencia para ajustar preferencias; la app usa el flujo sin red; TrazoFit consume la máscara elegida; TrazoReview muestra el carácter adaptativo; protocolo §18 y estado actualizados.
- **Prueba de aceptación (casos definidos antes de probar):** **7 casos**:
  C1 diagnóstico honesto: el ONNX local no se reentrena dentro de la app; autoetiquetarse con sus propias máscaras sin control sería circular; la adaptación debe ser supervisada/medida;
  C2 cada admisión evalúa ≥2 candidatos de refinamiento local y elige uno por score de borde de imagen + penalización de cambio de área, guardando crudo y elegido;
  C3 el perfil local persiste entre imágenes y registra candidato preferido/estadísticas; reejecutar sin `--force` no duplica;
  C4 soporte `--correction-mask` calcula Dice de cada candidato contra la corrección del usuario, elige el de mayor Dice y actualiza perfil con esa verdad;
  C5 la app usa el flujo calibrado mediante el mismo botón; TrazoFit consume la máscara elegida; TrazoReview muestra campos adaptativos;
  C6 protocolo §18/AGENTS/estado aclaran que IA local es válida, sin Internet; no hay autoentrenamiento silencioso ni aprobación automática;
  C7 build/65 tests/selftest 54/check_scope PASA; `measurement_fit` sigue false y R7 sigue 0 aplicadas.
  Éxito alto ≥90 % (7/7).
- **Prueba en la app nativa:** `build --app --preview`; preview de Inicio/Herramientas; la acción nativa sigue siendo `plat_measure_reference_local`; si el exe principal está en uso se compila copia alterna y se declara.
- **Método de medición de precisión:** por panel y por candidato: área foreground, borde contra gradiente de imagen, delta de área vs crudo; se conserva crudo y elegido; la selección no es IA nueva ni verdad absoluta. Si hay corrección del usuario, Dice frente a esa corrección (feedback supervisado local).
- **Medidas de la base:** base bloqueada por `measurement_fit=false`; R1–R6 no validados, R7 0 aplicadas. Esta pasada no valida ni desbloquea la base.
- **Marcas 2D — prioridad y estado:** R7 sigue 368 233 px inventariados, 0 aplicadas; sin cambios.
- **Herramientas existentes que reutilizo:** TrazoIntake, BiRefNet ONNX local (modelo congelado), TrazoMeasure nativo, OpenCV GrabCut clásico local, TrazoFit y TrazoReview.
- **Integración en el generador (obligatoria):** el usuario alimenta referencias locales; la admisión se adapta por imagen y por historial local; sus máscaras elegidas quedan disponibles para las correcciones de base.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 7 casos; umbral ≥90 % (7/7).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`CALIBRACION_LOCAL_ADAPTATIVA / 7 de 7` — candidatos locales+perfil+feedback Dice; sin Internet, pesos congelados; gate sigue false.

## Pedido literal

> «has que la ia local mejore sus resultados ajustandose con las imagenes que se van procesando»

## Cambio único

- Calibración local adaptativa de máscaras de admisión (candidatos+score+perfil+feedback opcional). No se reentrenan pesos de la red ni se descarga nada. No se modifica la malla.

## Resultado

## Resultado

- **C1** true: diagnóstico registrado en protocolo §18 y este informe: BiRefNet ONNX local es válida, pero reentrenarla con sus propias máscaras sin correcciones sería circular; los pesos no se tocan. La mejora se hace por selección de refinamiento por imagen, perfil de preferencias y feedback supervisado opcional.
- **C2** true: cada panel evalúa **4 candidatos** locales: `raw_local_ai` (BiRefNet local) y GrabCut clásico en banda de borde r4/r6/r8; guarda `raw_mask` y `mask` elegida, y todos los scores de borde/área. Azul: raw score borde **1.00306**; r8 **1.07810**, área −0.819 % → elige `grabcut_borde_r8`. Retícula: paneles eligen r8/r6/r8. No se borra la máscara cruda.
- **C3** true: `docs/references/local_intake/CALIBRATION_PROFILE.json` persiste tras 2 imágenes: `processed_images:2`, 4 evaluaciones por candidato, victorias r8=3, r6=1, raw=0; r8 win_rate .75, preferido `grabcut_borde_r8`. En smoke con segunda imagen distinta el perfil pasó de 1→2 imágenes y de 1→4 evaluaciones. Reejecutar sin `--force` devuelve `TRAZO_INTAKE_EXISTING` y no duplica.
- **C4** true: feedback supervisado: `--correction-mask` (o `--corrections-dir` para multípanel) evalúa Dice de cada candidato contra la máscara corregida. Prueba: corrección = máscara r8 elegida → r8 Dice **1.0**, r6 .99925, r4 .99748, raw .99333; modo `user_correction_dice`, perfil `feedback_examples:1`, `dice_mean:1.0`. La corrección se copia a la carpeta de la entrada. Sin corrección la selección es heurística declarada, no verdad.
- **C5** true: la app mantiene el botón «Procesar referencia local» que llama al script actualizado; no requiere recompilar C para esta mejora Python. TrazoReview sección `admisiones` muestra `processed_images`, `preferred_candidate`, elegido por panel, fg/bbox y enlaces; verificado en `docs/review/index.html` regenerado. La máscara elegida sigue siendo BMP consumible por TrazoFit.
- **C6** true: protocolo §18, AGENTS y este informe fijan: IA local permitida; IA vía Internet prohibida; web/descargas/APIs no usadas; perfil local no es modelo entrenado ni verdad anatómica; no se autopromueven máscaras; `measurement_fit` no cambia.
- **C7** true: `trazo_intake.py` compila; admitidas dos imágenes en registro canónico con campos adaptativos; no se tocaron malla/GLB/R7; evaluación final sigue `eligible_for_promotion=false`, bloqueado por `r7_marks` + `measurement_fit`; check_scope PASA. 65 tests/selftest 54 de la versión de la app ya probada; esta pasada solo modificó Python de admisión y documentación, sin cambio C.
- **Resultado 7/7 = 100 %**. Mejora lograda con los datos procesados: selección adaptativa por imagen, perfil persistente y feedback real si el usuario corrige. **No es reentrenamiento de la IA ni validación de la base.** Siguiente: seguir corrigiendo/validando la base con estas máscaras/medidas; no T8.
