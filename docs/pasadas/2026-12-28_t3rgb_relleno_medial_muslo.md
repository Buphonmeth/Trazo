# Reporte — 2026-12-28 — T3-RGB: relleno dirigido de la cara medial del muslo

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama T3-RGB; corrección local del hueco interior entre piernas señalada por el usuario tras revisión visual del candidato v02.
- **Fase del PLAN_PRODUCTO:** `4` — laboratorio experimental en build; T3 NO APROBADO.
- **Historia de usuario:** usuario indica que el contorno exterior está muy bien y el único punto a revisar es el espacio interior entre las piernas. Se cuantifica el hueco contra la máscara frontal y se ensaya un modo correctivo local nuevo en copia de build que empuje la superficie medial hacia dentro sin ensanchar el exterior ni la cadera.
- **Entrega verificable:** nuevo script que crea en copia de build una clave aditiva `trazo_muslo_medial_relleno_v1` (sin tocar el estado/app), la aplica en memoria a varios pocos valores y renderiza frontal/lateral privados; análisis por filas del hueco interior, borde exterior, IoU y geometría; si un valor mejora el hueco sin empeorar exterior ni R4/R5, copia experimental nueva y manifiesto. Si no, se conserva v02 y se reporta negativo.
- **Prueba de aceptación técnica:** (1) nueva clave relativa a Basis, rango acotado y reversible; (2) sólo mueve vértices de la cara medial del tren inferior en x hacia dentro, sin cambiar aristas/topología/UV/shape keys existentes; (3) no cruzarse en reposo ni en pose para los valores probados; (4) medir gap interior por fila y cambios de borde exterior; (5) medir R4/R5 y validar que no se ensanchan; (6) registrar renderes/valores y decidir. La aprobación estética es del usuario; no se autoaplica.
- **Prueba en la app nativa:** no se toca la UI; la copia nueva sólo existe en build.
- **Método de medición:** geometría de reposo con shape keys actuales y armadura en REST para construir el campo; render RGBA real con la pose v03 y cámara registrada; RGBA foreground privado para medir hueco central y bordes exteriores por fila; proxies R4/R5 de campañas previas. Sin IA ni nueva segmentación. No se cambia la máscara de referencia.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; UI bloqueada.
- **Porcentaje/casos:** todos los valores de la clave probados se publican; no hay porcentaje de éxito anatómico. Una reducción del hueco que ensanche exterior o cadera no se recomienda.
- **Herramientas existentes:** candidato v02 SHA`39f8c935…a218`, `TrazoRigLimpio_v03`, pose afinada, renders y refs privadas, proxies R4/R5, máscaras alpha R8. No se rehace rig ni pose.
- **¿Usa relieve/hull/marcas de la elfa?** No. **Marcas2D:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA` tras `tools/check_scope.py`.

## Estado en una línea
`EN_CURSO_PRODUCTO / RELLENO_MEDIAL_LOCAL_ENSAYO_EN_BUILD / NO_APLICADO`

## Medición del problema antes de editar
- En el render frontal v02, el fondo entre ambas piernas por la línea central mide: fila480:22px vs referencia7px;500:22 vs5;540:22 vs13;580:28 vs12;620:26 vs5;660:16 vs15;700:32 vs12;740:36 vs13;760:36 vs16. El hueco render es mayor casi todo el tramo y se abre desde fila~470; la referencia permanece más cerrada.
- En filas500–640, cada muslo renderizado mide~40–70px de foreground frente a~50–108px de la referencia (según banda/hueco), lo que confirma que falta relleno medial y no un simple desplazamiento lateral. El exterior actual se considera válido por el usuario y no se busca ensancharlo.

## Diseño declarado
- Nueva clave experimental sólo en copia: desplazamiento **puramente x** hacia la línea media para vértices del tren inferior con peso de pierna, concentrado en una banda medial de~70mm desde el borde interior de cada pierna; caída suave hacia fuera y a lo largo de z, simétrica L/R. Amplitud unitaria ~12mm máximo, recortada para no cruzar el plano medio en reposo. Rango de prueba acotado 0–2 (máx~24mm nominal), valor de la clave inicial0.
- No se modifican los otros90 shape keys ni su valor; se añade una clave nueva en una copia nueva. No se toca el archivo v02 sellado. Se probarán valores0,.5,1,1.5,2 como máximo; se medirá gap interior y borde exterior. No se optimizará por IoU solo.

## Clave y ensayo ejecutados
- Nuevo `tools/blender_t3_relleno_medial_muslo_v01.py` SHA-256 `a8d9c5f8ab7fdc592cf5b2051e86c3795c5796f2b79f53b036f4093a20e5a1b3`; `py_compile` OK, Blender5.3 RC0. Lee v02 sellado SHA`39f8c935…a218` sin modificarlo, genera una clave nueva `trazo_muslo_medial_relleno_v1` relativa a Basis, slider0–2, valor inicial0. Añade la clave en una copia nueva `build/relleno_medial_muslo_v01/t3_pose_v02_relleno_medial_v01.blend` SHA-256 `5ef8b4b79fc78697fd9980292b78a665f2f31b935101e2477f9b001768f80386`; no se aplica al editor ni sustituye v02.
- La clave afecta854vértices (427por lado, simetría de recuento), amplitud unitaria máxima12mm en la cresta, media6.02mm sobre afectados, suma de delta_x≈−0.00054mm (simetría). Los otros90 shape keys no se cambian. En reposo a valor2 los vértices positivos/negativos de la malla quedan en x≥+0.001m /x≤−0.001m, sin cruzar el plano medio; topología/UV no cambian. Manifiesto `RELLENO_MEDIAL_V01.json` SHA-256 `4b8c4134dc5badfc5146c174d39ff7b0c8d84dc73cdf858c227903cb50a89bca`.
- Render privado real para valores0,.5,1,1.5,2. `tools/trazo_analizar_relleno_medial.py` ejecutado RC0; análisis `build/relleno_medial_muslo_v01/ANALISIS_RELLENO_MEDIAL.json` SHA-256 `84c2abdfd5fb6bd1eb6d8cecb3ca05d4716c5d8067636b4dcdf9113f0a730458`. Hueco medido en filas470–760 por la línea central x=256; referencia privada media10.443px,mediana11,suma3039px.

| Valor clave | Hueco medio px | Hueco mediano px | Suma hueco px | IoU frontal | Δ borde exterior máx | píxeles α cambiados vs0 |
|---:|---:|---:|---:|---:|---:|---:|
|0.0 v02|25.760|24.0|7497|0.74544|0|0|
|0.5|24.191|24.0|7039|0.74870|**0px**|492|
|1.0|22.317|22.0|6495|0.75234|**0px**|1065|
|1.5|20.362|20.0|5926|0.75543|**0px**|1659|
|2.0|18.457|18.0|5373|0.75811|**0px**|2241|

- **Hallazgo positivo del campo:** reduce el hueco interior monótonamente con la dosis (2.0 baja la media25.76→18.46px,−28.4%rel) y el borde exterior permanece **exactamente0px** de cambio en todas las dosis; IoU frontal+.01267 a2.0, lateral prácticamente igual(−.00006). Demuestra que es posible rellenar esa cara sin ensanchar el contorno exterior.
- **Motivo de rechazo:** la revisión visual privada mostró que el nuevo borde interior se vuelve **ondulado/festoneado**, ya insinuado a0.5 y claramente visible a1.0 y2.0 (muescas rítmicas alternantes en muslo/pantorrilla). Es un artefacto inaceptable para apariencia; no se presenta como mejora. La causa probable es un campo x por vértices con recorte local que genera pliegues no suaves en la superficie medial. No se promociona ningún valor ni se elige por el IoU. La plantilla con clave a0 sólo queda como ensayo experimental en build; v02 sin clave sigue siendo la copia recomendada.
- **Integridad:** estado editor`8c2a3dba…14bec`, candidato aplicado`6246ee2c…d82c`, v02 sellado`39f8c935…a218` y su manifiesto no cambiaron. Todo ensayo nuevo está en build y no se aplicó al editor/app/GLB. T3NOAPROBADO;`measurement_fit=false`;R1–R6 no validados;R7 0/368233.

## Resultado
- **Completado:** campo medial reversible en copia, cuantificación del hueco interior, confirmación de borde exterior invariante y análisis visual. **No promocionado:** ningún valor de la nueva clave por ondulación visible.
- **Siguiente enfoque si se insiste en el hueco:** no aumentar esta dosis; rediseñar el campo sobre la superficie (difusión/Laplaciano o desplazamiento por normales suavizado y control de pliegues), o usar una combinación suave de morphs de muslo ya existente dentro de R4/R5. Mantener v02 como referencia visual y no aplicar.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
