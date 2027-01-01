# Informe de medidas de todas las referencias — 2026-12-21

**Objetivo:** verificar que todas las medidas disponibles por grupo estén en
archivos concretos, íntegros y con hashes, antes de corregir la base anatómica.
**Resultado:** datos completos y verificables para el siguiente paso; la base
sigue **sin validar** (`measurement_fit=false`). Tener las medidas no es haber
corregido la malla.

Registro maestro que debe consumirse: [`REFERENCE_MEASUREMENTS_MASTER.json`](references/REFERENCE_MEASUREMENTS_MASTER.json).
Script reproducible: `python tools/audit_reference_measurements.py`.
Bitácora: [`docs/pasadas/2026-12-21_auditoria_medidas_todas_referencias.md`](pasadas/2026-12-21_auditoria_medidas_todas_referencias.md).

## Matriz de cobertura

| Grupo | Archivo(s) de medidas | Qué contiene (conteos verificados) | Estado / huecos |
|---|---|---|---|
| **Tres vistas vestido** | `reference_measurements.json` | **51** key measurements; **155** landmarks (65 front + 47 side + 43 back); **7** curvas; 6 restricciones estéticas; incertidumbre por zona | Completo para proseguir. Landmarks tapados por ropa son estimados ±2–15 px. Puntero de video corregido al canónico tras comprobar SHA-256 idéntico; no se alteraron medidas |
| **Azul vestida** | `auto_azul.json`, `reference_library.json`, `reference_library_derived.json` | **19** key_rows; **23** pose points; 12 longitudes; 4 modelos/máscaras; curvas persona/piel (815 / 749) | Completo. Medidas de silueta/depth con ropa; no reemplazan anatomía directa |
| **Rosa de combate** | `auto_rosa.json`, `reference_library*.json` | **23** key_rows; **23** pose points; 12 longitudes; 4 modelos/máscaras; curvas (1036 / 891) | Completo. Pose dinámica + ropa; no reemplaza anatomía directa |
| **Ocho poses sin ropa** | `elfa_poses_auto.json`, `breast_separation_reference_metrics.json`, `appmeasure_ref04.json` | **8 poses**, cada una con **23** puntos y **12** huesos; **13 602** puntos de curva personal en total; **8** poses para R6; median R6 sep/shoulder **0.759** (rango .707–.843, excl. 07); ref04 nativo **1 371 filas / 21 bandas** | Completo. Pose 07 con `quality_flags` se conserva y se excluye solo de la mediana R6. No incluye R7 aplicado |
| **Video original** | `video_measurements.json` | **6 frames clave** (`f001,f025,f049,f097,f145,f191`), 12 paneles; 5 observaciones; derivados de perfil (p. ej. busto/cintura/glúteo) | Parcialidad declarada: no hay barrido de medidas por-frame de los 192; el contacto denso de 25 frames está revisado. Zonas ocultas marcadas |
| **Video rig/wireframe Gemini** | `rig_video_wireframe_measurements.json`, `rig_video_wireframe_profiles.npz`, `rig_video_native/measure_{096,128,152,184}.json` | **192** frames analizados; **131** wireframe × **101** bandas; 6 frames clave; 4 mediciones nativas; bbox, foreground, alturas | Completo en lo visible. **Corte a media pierna: sin pies/pantorrillas completas ni huesos de rig**; malla femenina similar, no la elfa. Wireframe cian |
| **Marcas R7 (ref04)** | `ref04_lower_marks_r7/ref04_lower_marks_r7_inventory.json`, capa RGBA y máscara | **368 233 px** de foreground, 920×521, RGB original exacto, alpha=máscara, 0 filtrados | Capa/inventario listo; **0 marcas aplicadas** al hull/MPFB actual. No es validación de R7 sobre malla |
| **Retícula tres vistas (Gemini, 585025 Dm7)** | `reticula_tresvistas_gemini_measurements.json`, `reticula_gemini_native/measure_{0,1,2}.json` | **3 paneles** (341×1024 c/u); foreground 154 004 / 110 766 / 153 464 px; altura 970 / 966 / 967 px; ancho máximo 283 / 161 / 281 px; 21 bandas c/5 % por panel; overlay y recortes en `docs/media/3d/reticula_gemini/` | Imagen **generada por IA** (Google AI), retícula ilustrativa sobre ropa/pelo. **No es malla 3D, no tiene escala/calibración/profundidad y no da coordenadas 3D exactas**; no valida R1–R6/R7. Solo referencia estructural aproximada |
| **Video Raphael tres posiciones** | `raphael_video_measurements.json`, `raphael_video_native/measure_f*.json` | **107 frames** auditados (MAD paneles); **12 paneles nativos** clave; repetibilidad foreground CV: frente **0.464%**, perfil **1.567%**, espalda **0.808%**; ancho bbox CV: .706/5.334/10.317% | Figura **estilizada/animada**; triptych inicial 0–36, luego tercios convergen a frente ~44–54, perfil ~60–75, espalda ~85–106 (±2 frames); sin escala/profundidad/rig, no giro limpio de una malla. Solo insumo adicional; no valida R1–R6/R7 |
| **Puerta de medidas** | `t4_measurement_validation_audit.json`; `REFERENCE_MEASUREMENTS_MASTER.json` | Evidencia disponible y huecos; `measurement_fit` requerido = **false** | **Bloqueado**: falta validar R1–R6 sobre geometría final + R7 aplicado + alineación + aprobación |

## Chequeos automáticos (14/14)

`python tools/audit_reference_measurements.py` → `audit_exit=0`:

- 9 grupos presentes; 37 archivos de medidas existen, parsean y **todos sus SHA-256 coinciden** con el registro;
- tres vistas: ≥51 key, ≥155 landmarks, ≥7 curvas;
- azul: ≥19 key_rows; rosa: ≥23 key_rows;
- 8 poses: 23 puntos y 12 huesos cada una; 8 poses de R6;
- video original: 6 frames medidos;
- wireframe Gemini: 192 frames totales, 131 wireframe, 101 bandas; 4 medidas nativas;
- ref04 nativo: 1 371 filas y 21 bandas;
- R7: 368 233 px;
- retícula tres vistas: 3 paneles nativos con foreground y bboxes guardados;
- video Raphael: 107 frames auditados y 12 paneles nativos clave con repetibilidad.

## Huecos y límites que siguen abiertos

1. **Video original:** solo 6 frames clave con medidas por-frame, no los 192; contacto denso de 25 revisado, zonas ocultas marcadas. No se afirma barrido exhaustivo por-frame.
2. **Video wireframe Gemini:** corta a media pierna; no se ven pies, pantorrillas completas ni huesos de rig; malla femenina similar, no la elfa.
3. **R7:** inventario/capa 2D completo pero **0 marcas aplicadas** a la malla; no se confunde inventario con aplicación.
4. **Base:** MPFB R5v4 no validó R1–R6 sobre la geometría final. `measurement_fit` está requerido y false; la UI “Personaje 3D” está bloqueada.
5. **Retícula tres vistas Gemini:** imagen generada por IA, retícula dibujada sobre ropa/pelo; sin spacing/escala/calibración ni profundidad; perfil ilustrativo no garantiza ortografía 3D; no permite calcular coordenadas 3D exactas. Solo referencia estructural/proporcional.
6. **Video Raphael:** figura estilizada/animada, triptych mutante, sin escala/profundidad/rig; los paneles repetidos varían entre sí; no es malla calibrada.
7. **Comparación pendiente:** ya están todas las medidas de referencia en archivos; falta el trabajo real de corregir la base y registrar R1–R6/R7 contra ellos, no más inventario.

## Cómo usar este registro en la siguiente pasada

1. Leer `REFERENCE_MEASUREMENTS_MASTER.json` (9 grupos / 37 archivos / 14 checks) y su lista `groups`/`next_model_fix.read_order`.
2. Usar las medidas de tres vistas/azul/rosa/video para forma y proporciones; las ocho poses sin ropa solo para detalles anatómicos faltantes; el wireframe Gemini como control estructural (sin inventar piernas/pies).
3. Corregir la base: R1–R6 medidos sobre la geometría final, R7 aplicado y verificado (inventario entrada=atendidas), alineación con referencias/video.
4. Solo cuando todo esté validado y el usuario apruebe, actualizar `measurement_fit` a true y reactivar la pantalla Personaje 3D. T8 no se abre antes.
