# Reporte de pasada — 2026-12-22 — antropometría 3D sobre malla de checkpoint008

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo:** T1–T2 medición de la base anatómica.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «incorpora lo mejor y tu recomendación». Adoptar medición sobre la malla 3D real: perímetros por secciones,área,volumen y altura en `checkpoint_008` vs `checkpoint_000`,en vez de solo métricas de render2D.
- **Entrega verificable:** `tools/blender_mesh_anthropometry.py`; JSON/CSV con área de superficie,volumen,bbox,perímetros de secciones a alturas T3 conocidas(waist,hip,thigh,calf,bust),área de triángulos y comparación entre ckpt000/008; no modifica mallas.
- **Prueba de aceptación (6 casos):** C1 gate; C2 cargar geometría evaluada de ambos checkpoints; C3 medir área/volumen y secciones con coordenadas3D reales; C4 comparar contra baseline; C5 no afirmar R1–R7 validados; C6 registrar protocolo/estado/auditoría,sin cambiar T3.
- **Método de medición de precisión:** geometría evaluada de Blender;área de superficie suma de triángulos;volumen con `bmesh.calc_volume`;perímetros por intersección exacta de aristas de triángulos con planos Z a alturas predefinidas(cadenas cerradas);comparación mismo método en dos checkpoints. No es validación anatómica ni R6; `measurement_fit=false`.
- **Medidas de la base:** R6/R7 no validados; R7 0/368233; `measurement_fit=false`; T8 bloqueado.
- **Integración en el generador:** instrumento de medición3D reutilizable para futuros candidatos; no modifica activos.
- **Usa relieve/hull/marcas de las referencias o no:** usa malla T3 editada existente; no textura ni marcas. R7 0/368233.
- **Marcas 2D:** sin cambios; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6 casos,≥90%; cifras reales publicadas.
- **Resultado de la puerta:** `PASA`.

## Resultado

## Resultado ejecutado

`tools/blender_mesh_anthropometry.py` ejecutó Blender sobre `checkpoint_000` y `checkpoint_008` (geometría EVALUADA,13.380 vértices/26.756 triángulos). Resultados en `docs/references/mesh_anthropometry/`.

- Área de superficie:1.47510008→1.48913665m² (**+.01403657m²,+.95%**).
- Volumen:0.051434094→0.051713194m³ (**+.000279100m³=+.2791L,+.54%**).
- Altura/bbox sin cambio1.558902m.
- Perímetro de sección a altura de busto(total,incluye dos bucles de brazos de.239916m y el tronco):1.461717→1.589040m. **Bucle mayor del tronco .981885→1.109208m(+.127323m,+12.97%)**. Los dos bucles de brazos no cambian.
- Cintura .950026m, cadera1.001642m, muslo1.277264m, pantorrilla .647855m: **sin cambio**. Confirma 3D que el efecto del ckpt008 está localizado en busto y no en cintura/cadera.
- No valida R6/R1–R7; no es malla nueva ni modifica T3. R7 0/368233,measurement_fit=false.
