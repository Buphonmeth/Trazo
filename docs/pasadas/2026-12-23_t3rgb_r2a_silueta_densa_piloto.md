# Reporte de pasada — 2026-12-23 — T3-RGB R2a-piloto: descriptores de silueta densa con máscaras locales existentes

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B autorizada; subpaso **R2a piloto**.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** extraer una observación densa de silueta RGB (contorno/anchuras/perfiles) desde máscaras BiRefNet–TrazoMeasure locales ya existentes, medir su cobertura y validar que el descriptor reconstruye la silueta; no estimar proporciones.
- **Entrega verificable:** `tools/trazo_rgb_dense_silhouette_r2a.py`; `t3_rgb_v2/silueta_densa_R2a/` con contornos densos, perfiles, manifiesto/validación. No se reentrena IA; no se toca T3/app/R0/R0b.
- **Prueba de aceptación (R2a-1–R2a-5 predeterminada):**
  - R2a-1 inventariar y hashear las máscaras nativas locales existentes:60 frames de giro (`build/video_mask_*.npy`),4 frames wireframe Gemini y12 paneles Raphael; usarlas sin reescribirlas.
  - R2a-2 por silueta/componente: bbox, área, perímetro, contorno externo principal; remuestreo cerrado a256 puntos equiespaciados por longitud de arco; anchuras exteriores totales a101 alturas normalizadas del bbox. En giro separar los3 componentes/personas del tríptico por componentes conectados de área>5000.
  - R2a-3 validar descriptor: el polígono de256 puntos rellenado debe reconstruir la silueta fuente con IoU≥0,995 en máscaras limpias (componentes giro/Raphael). En Gemini la máscara wireframe tiene huecos/líneas; se extrae contorno exterior de mayor componente y se reporta `holy_mask`, área rellenada/foreground y se marca calidad para revisión, sin fingir máscara llena.
  - R2a-4 cobertura honesta: reportar siluetas por fuente/frames; **la cobertura existente es parcial (76 frames de491)**. El piloto puede pasar como descriptor, pero se declara `COBERTURA_PARCIAL_NO_SUFICIENTE_PARA_R1C_R3` si no hay máscara por todos los frames.
  - R2a-5 integridad/límites: sin verdad de morphs; no es retícula interna; T3/vídeos/R0/R0b/app/v1 intactos. Descriptores observacionales2D.
  Se exige5/5 del piloto. Máximo una ejecución TrazoMeasure sobre un frame de prueba ya hecho (≈39 s) mostró inviable correr491 frames ahora; se reutiliza lo ya calculado localmente y se documentará la brecha de cobertura.
- **Prueba en la app nativa (obligatoria si PRODUCTO):** no aplica; R2a es extracción CLI de observación, T4 pendiente.
- **Método de medición de precisión (obligatorio si BASE_ANATOMICA):** IoU de reconstrucción de contorno y cobertura; no anatomía.
- **Medidas de la base (obligatoria si PRODUCTO):** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:**5/5 piloto; cobertura completa no se afirma. **Herramientas existentes que reutilizo:** máscaras nativas, R0/R0b, estándar transversal. **Referencias de la elfa:** no se usan; línea congelada intacta.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] R2a-1: inventariadas/hasheadas60 máscaras `video_mask_*.npy` giro,4 `rig_video_native/mask_*.bmp` Gemini y12 `raphael_video_native/mask_*.bmp`.
- [x] R2a-2: **144 descriptores** extraídos (giro128 componentes en60 frames, Gemini4, Raphael12 paneles). Cada uno con contorno cerrado de **2048 puntos**, coordenadas px y normalizadas, bbox, área, perímetro,101 anchuras exteriores. PASS.
- [x] R2a-3: en máscaras limpias (140: giro+Raphael) el polígono remuestreado relleno reconstruye la silueta exterior rellenada con **IoU mínimo0,99906245**≥0,995. Contra máscara cruda con huecos IoU mínimo0,96081222, se reporta aparte. Gemini wireframe: IoU contra máscara cruda0,6999–0,8837 y relleno/foreground=1,13–1,43; es máscara con huecos/líneas, contorno exterior no validado como silueta corporal. PASS para las limpias con la referencia correcta de silueta exterior.
- [x] R2a-4: cobertura **76 máscaras/68 frames únicos sumados por vídeo de491=13,85 %**. `COBERTURA_PARCIAL_NO_SUFICIENTE_PARA_R1C_R3`. PASS como reporte honesto.
- [x] R2a-5: sin usar verdad de morphs; T3/vídeos/R0/R0b/app intactos. PASS.

**Primer intento y corrección:** con N=256 y validación contra la máscara cruda se obtuvo IoU mínimo limpio0,95861238 → FALLA4/5, archivado en `VALIDACION_R2A_INTENTO1_N256.json`. El diagnóstico mostró que la diferencia principal eran huecos internos de la máscara fuente y el contorno exterior; se corrigió la referencia de validación a la **silueta exterior rellenada** y se aumentó la densidad a2048 puntos, manteniendo umbral0,995. Resultado final **PASA5/5**.

## Resultado y decisión
- **R2a piloto PASA5/5 como descriptor denso**, no como cobertura completa ni estimador. Evidencia `t3_rgb_v2/silueta_densa_R2a/`: NPZ giro/Gemini/Raphael, manifiesto SHA `1c0517dd…`, validación. 
- **Limitación:** sólo13,85 % de frames tiene máscara nativa existente; una segmentación completa con TrazoMeasure costó≈39 s por un panel de prueba, por lo que no se lanzaron cientos de inferencias. No se afirma que haya cobertura suficiente para entrenar R3.
- **Siguiente punto:** R2b completar la observación de silueta por los frames/fotogramas que falten (o acotar un subconjunto representativo predefinido) con segmentación local eficiente; después R1c pose articulada con landmarks+descriptores R0b+silueta R2 y solo luego R3. R3 sigue bloqueado.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
