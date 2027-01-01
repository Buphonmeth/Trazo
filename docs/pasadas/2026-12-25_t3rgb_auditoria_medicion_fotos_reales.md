# Reporte de pasada — 2026-12-25 — Auditoría con fotos reales del repositorio privado y corrección del gate de aptitud

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — calidad y abstención del medidor de foto antes de proponer cambios T3.
- **Fase del PLAN_PRODUCTO:** `3` — cuerpo editable.
- **Historia de usuario / objetivo anatómico:** «la aplicación tiene un buscador de imágenes que generaba un repositorio de referencias, ahí están muchas fotos para probar» y corrección posterior: el repositorio real está en `C:\Users\Jesus\Documents\deepseek-harness\default-workspace\refs_privadas\imagenes`, no en las ocho poses de `trazo/docs`. Se auditó ese repositorio para probar el medidor con fotos reales.
- **Entrega verificable:** inventario y preclasificación local de las80 imágenes reales del repositorio privado; medición completa de seis mejores candidatas de una sola persona; detección de falsos positivos antes del gate; corrección de abstención por múltiples personas y por pose/landmarks insuficientes; re-medición que demuestra 0/6 propuestas no confiables y rechazo explícito de collage; estado del usuario intacto.
- **Prueba de aceptación (REF-1–REF-7):**
  - REF-1: identificar fuente privada real, SHA, licencias/LEEME, excluir `.style`; no publicar ni copiar imágenes crudas en el informe. 
  - REF-2: preclasificar las80 imágenes con RTMW local, sólo metadatos de cobertura/detección; seleccionar de forma explícita seis de una sola persona con mayor cobertura para estrés.
  - REF-3: correr en ellas el mismo `trazo_medir_foto.py` de la app y archivar antes/después por foto, estados, errores, tiempos y planes.
  - REF-4: revisar también el caso de colecciones/collages con varias personas; documentar si el pipeline elige una o se abstiene.
  - REF-5: corregir el gate si una foto claramente no apta produce propuesta: varias detecciones no elige; pose no simétrica o <23/23 puntos fuertes no traduce; pruebas unitarias actualizadas.
  - REF-6: repetir las seis de una persona y el collage crítico; demostrar que no hay planes no confiables y que no se tocó el estado; retirar plan activo y UI final limpia.
  - REF-7: actualizar estado/reporte; límites claros: repositorio es adultas en lencería/boudoir de Wikimedia, no un banco antropométrico controlado; abstención no es precisión; T3 NO APROBADO; measurement_fit=false; R1–R6 no validados; R7 0/368233.
- **Prueba en la app nativa:** el pipeline CLI probado es el mismo que la app lanza en background; flujo nativo UI↔carpeta ya se verificó con render T3 en pasadas previas. Esta auditoría no abre ni muestra las imágenes privadas dentro de la UI; el gate Python actualiza el estado que la app lee y muestra el mensaje de no apto/sin señal. No se aplicó nada.
- **Método de medición de precisión:** Sapiens2/RTMW/BODY2 R2 local; cobertura de landmarks y pose SIMPL para aptitud; validez geométrica y fiabilidad de inferencias R2; no se declara exactitud humana.
- **Medidas de la base:** T3 NO APROBADO; measurement_fit=false; R1–R6 no validados; R7 0/368233.
- **Porcentaje esperado y fallos críticos:**7/7 técnicos; hallazgo de falsos positivos se corrige y revalida; no se presenta abstensión como validación anatómica.
- **Herramientas reutilizadas:** `refs_privadas/LEEME.md`,`manifiesto.csv`,`pose_auto.jsonl`, `trazo_medir_foto.py`,`trazo_simetria_foto.py`,`test_simetria_foto.py`.
- **¿Usa relieve/hull/marcas de la elfa?** No. **Marcas2D:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`AUDITORIA_FOTOS_REALES_COMPLETADA_GATE_NO_APTA_CORREGIDO_SIN_VALIDACION_HUMANA`

## Verificación

- [x] REF-1: fuente correcta `refs_privadas/imagenes`, LEEME: adultas, lencería/boudoir, descargadas de Wikimedia Commons con licencias libres; `manifiesto.csv` aporta autor/licencia/página. Hay **80 imágenes válidas** (más6 `.style` y configuraciones). No están en `trazo/docs/references/imagenes`; esa ruta contiene las8 poses internas y se descartó como sustituto. No se copiaron imágenes crudas al informe/build de auditoría; sólo rasgos numéricos/logs.
- [x] REF-2: preclasificación RTMW Wholebody local de las80 (`build/triage_refs_privadas.json` SHA `92cfe672…a7e`; 51s): **53 con una detección**, **27 con tres detecciones**, ninguna con otra cuenta. De las53 de una persona:2 con23 puntos fuertes,3 con≥20,6 con≥18,13 con≥15,17 con≥14,38 con≥8; sólo5 pasan simetría de pose y **ninguna cumple a la vez≥20 fuertes y pose simétrica**. Se eligieron las seis de una detección con mayor cobertura: r_a080(23),r_d70(23),ref_002(20),ref_030(19),ref_031(19),r_be58(18). Es piloto de estrés no muestra representativa.
- [x] REF-3: antes del gate, seis mediciones reales completas (`build/auditoria_refs_privadas_persona_unica_pre_gate_20261225/AUDITORIA_REFS_PRIVADAS.json` SHA `3f0550c5…4792`) tardaron44–47s cada una. **Tres generaron propuestas pese a no ser aptas:** r_a080 pose no simétrica,directas8,14 controles; r_d70 pose no simétrica,directas6,14 controles; ref_002 pose no simétrica,sólo20/23 fuertes,directas2,13 controles. ref_030(19fuertes,0directas),ref_031(19,0) y r_be58(18,0,pose simétrica) quedaron sin señal. Éste fue un falso positivo de producto, no una validación.
- [x] REF-4: las seis con más puntos de toda la tanda eran **collages de tres personas**: 3a4ac…,452rwer,4543etre,big_165c…,combat poses back,file. Antes del gate el pipeline tomaba la detección de mayor confianza y generaba planes (4–5 directas,12–14 controles) en las seis. Evidencia `build/auditoria_refs_privadas_multipersona_20261225/AUDITORIA_REFS_PRIVADAS.json` SHA `0be316b1…e5d8`. Se conserva como caso de fallo corregido.
- [x] REF-5: `trazo_simetria_foto.py` SHA `a5413a8e…e946` añade `NO_APTA_PARA_PROPONER` cuando pose no simétrica/sin anclas fuertes o puntos fuertes<23; `trazo_medir_foto.py` SHA `a168adb5…b168` rechaza detecciones≠1 y no llama al traductor si calidad no es BUENA_COBERTURA/LIMITADA. Pruebas `tests/test_simetria_foto.py` SHA `c093e724…87b0` actualizadas a dato RTMW sintético archivado estable: **6/6 OK**. El flujo sintético T3(pose simétrica,23fuertes,directas8) sigue siendo LIMITADA con propuesta válida; no se rompió el caso bueno conocido.
- [x] REF-6: re-medición real posterior al gate `build/auditoria_refs_privadas_persona_unica_20261225/AUDITORIA_REFS_PRIVADAS.json` SHA `c040bfe9…b30e`: **0/6 planes**, todas `FOTO_SIN_SENAL` con calidad `NO_APTA_PARA_PROPONER` en r_a080,r_d70,ref_002 (44–46s) e `INSUFICIENTE` en ref_030,ref_031,r_be58; ninguna creó siquiera borrador de plan. Collage crítico 3a4ac… re-medido: salida3,`ERROR_MEDICION_FOTO`,mensaje «Se detectaron3personas…no se elige ni se promedia una al azar»,43.03s,sin plan; progreso archivado `build/auditoria_refs_privadas_multipersona_post_gate/3a4ac969/progreso.json` SHA `2c782d15…a858`. Plan activo retirado; UI final `SIN_TRADUCIR/NO_INFORMADA`,jiggle ACTUALIZADO.
- [x] REF-7: estado usuario `bbd161fc…ab4fd` y candidato estático `9725ecb5…f63e` intactos; app final compilada sigue `0c73391b…13cc` (esta corrección es Python, sin recompilar C). `docs/ESTADO_ACTUAL.md` actualizado. El repositorio privado sirvió para encontrar y corregir un falso positivo; **no contiene en la muestra una foto de prueba neutral de cuerpo completo que pase el gate**, así que no valida aún exactitud R2 ni recuperación de medidas en humanos reales. T3 NO APROBADO; measurement_fit=false; R1–R6 no validados; R7 0/368233.

## Resultado y decisión

- **Porcentaje técnico:**7/7(100%). **Estado de producto:** `GATE_DE_FOTO_REAL_CORREGIDO / AUDITORIA_ABSTENCION_OK / PRECISION_HUMANA_NO_VALIDADA`.
- **Hallazgo:** el pipeline era demasiado permisivo con collages y poses no simétricas; se corrigió para no proponer cambios en esas condiciones. Las seis reales de una persona ahora se rechazan de forma trazable, con 0 propuestas.
- **Siguiente paso válido:** usar una foto humana autorizada, una sola persona, cuerpo completo, frontal y brazos/piernas visibles; o mejorar la captura/gate para verificar pose3D. El repositorio privado real es útil como casos negativos de calidad, no como verdad anatómica ni como muestra poblacional. No se modificaron el buscador ni su nombre actual; esta pasada usó el repositorio directamente.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
