# Reporte — 2026-12-31 — rescate iterativo de sombra dentro de T3

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — cotejo 3D↔2D y máscara observada; recuperación de sombra dentro de la proyección T3.
- **Fase del PLAN_PRODUCTO:** `4` — pose, export y comprobación externa.
- **Historia de usuario:** con el rescate actual `time_huge_titis` queda en B=97.825, T3=98.648, T3 extra=5.020, IoU=0,910380. El usuario pide buscar una forma de recuperar lo que está en sombra. La auditoría de máscaras muestra que 4.854 de los 5.020 px que faltan ya pasan el criterio de color de sombra y 3.724 están a ≤6 px de la máscara; el rescate se ejecuta una sola vez desde la máscara previa.
- **Entrega verificable:** variante de `reticula_rescue_shadow_body` llamada en pasadas sucesivas dentro del mismo bloque de seguridad (misma T3, mismo umbral de color, mismo crecimiento máximo de 6 px por pasada, misma puerta 0,72–0,91 y mismo prune), con medición real de la cadena. Se conserva la variante con mayor recuperación que mantenga cobertura ≥0,75.
- **Prueba de aceptación:** (1) auditoría de los 5.020 px faltantes y su distancia a B; (2) la cadena real mide B, T3, intersección, B fuera, T3 extra, IoU, cobertura, `shadow_rescued`, contorno y `pose_rms` antes/después; (3) se prueba una tabla de 1–5 pasadas y se informa cuál mejora sin bajar cobertura de 0,75; (4) 0 flips, 0 bad_geom, 0 invalid_inputs y la puerta de retícula sigue siendo estimable; (5) `--selftest`, `--tests` y app RC0; (6) no se toca candidato canónico, estado, `.bin` ni umbral 0,910; (7) reporte, estado y hashes. 7/7 definidos antes de editar.
- **Prueba en la app nativa:** selftest y harness headless; sin CUA.
- **Método de medición:** máscaras B y T3 volcadas con GDB desde `g_reticula` y `trazo_photo_debug_dump_076`; análisis de color/distancia con la misma fórmula de sombra; cadena real de 4 clics con `host_click_photo_diag_silueta.exe`; `DIAG076_GLOBAL` y bandas; selftest/tests; hashes.
- **Porcentaje de éxito esperado y casos definidos:** 7/7 comprobaciones; objetivo de recuperación: reducir los 5.020 px de T3 extra al menos a 2.510 (recuperar ≥50 %) manteniendo IoU >0,910380 y cobertura ≥0,75. Cualquier variante con cobertura <0,75 se rechaza.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233 px; no se toca el candidato canónico `68704706…` ni el estado `35d29a8a…`.
- **Herramientas existentes que reutilizo:** `motor_reticula.c/.h`, `screens_photo.c`, `motor_t3.c`, `build_win.py`, harness y diagnóstico actuales, GDB de MinGW, Python de análisis local.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No aplica: PRODUCTO.
- **Integración en el generador (obligatoria si BASE_ANATOMICA):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si BASE_ANATOMICA):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO`

## Pedido literal del usuario

> «busca alguna forma de recuperar lo que está en sombra».

## Punto de partida

- El rescate actual es una sola llamada a `reticula_rescue_shadow_body` dentro de la puerta `iou_pre` 0,72–0,91, con T3 temprana, crecimiento máximo 6 px, fondo mediana/MAD y prune posterior.
- Auditoría de la máscara final: T3 extra=5.020 px; 4.854 pasan el criterio de color; 3.724 están a ≤6 px de B; 768 a 7–12 px y 362 a más de 12 px. El mayor bloque de sombra perdida está en torso/costado derecho y muslo derecho (2.023 y 747 px conectados).
- La simulación con la máscara final y la T3 final da, con una pasada adicional, +3.647 px y T3 extra=1.373; con cuatro pasadas, +4.837 px acumulados y T3 extra=183.
- La cobertura del retículo está en 0,755271, solo 0,005271 por encima de la puerta 0,75; cualquier ganancia debe vigilarla. El IoU 0,910380 y la puerta no se rebajan.

## Cambio único

- **Qué se cambia:** en `motor_reticula.c`, dentro del bloque de rescate existente, llamar a `reticula_rescue_shadow_body` hasta N pasadas (se probaron N=1,2,3,4,5), reaplicando prune mediante la función ya existente y sumando los píxeles rescatados. El valor final es `MOTOR_RETICULA_SHADOW_PASSES=2`. No se cambia la fórmula de sombra, el umbral 0,910, la puerta 0,75, la T3, la máscara base ni la imagen mostrada.
- **Qué no se toca:** candidato canónico, estado, `.bin`, `photo.c`, `platform*.c`, `font.c`, `pose_db.c`, R1–R6/R7, `measurement_fit`, la silueta T3 y la imagen original.
- **Copia de seguridad:** `build/backup_sombra_iterativa_20261231/` antes de editar.

## Verificación

### Auditoría de partida

- Se volcaron B y T3 con GDB desde la memoria de `g_reticula` en `trazo_photo_debug_dump_076`; B=97.825, T3=98.648, B fuera=4.197, T3 extra=5.020, IoU=0,910380.
- De los 5.020 px de T3 extra, **4.854 (96,7 %)** pasan el mismo criterio de color de sombra que usa el motor y **3.890** están a ≤6 px de B; 768 a 7–12 px y 362 a más de 12. La mediana de distancia es 3 px y el máximo 22.
- Conclusión: el problema no era el umbral de color sino que el rescate se ejecutaba una sola vez desde la máscara anterior. Al ampliar B, aparecían nuevos píxeles de sombra que ya estaban a≤6 px de la máscara rescatada y no se volvían a visitar.

### Variantes medidas en la cadena real

| Pasadas | B | T3 | Inter | B fuera T3 | T3 extra | IoU | Cobertura | `shadow_rescued` | `pose_rms` | Decisión |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | 97.825 | 98.648 | 93.628 | 4.197 | 5.020 | 0,910380 | 0,755271 | 16.926 | 13,062456 | baseline |
| **2** | **101.654** | **99.069** | **97.379** | **4.275** | **1.690** | **0,942280** | **0,778701** | **20.766** | **12,513582** | **adoptada** |
| 3 | 80.902 | 98.643 | 73.025 | 7.877 | 25.618 | 0,685552 | 0,749859 | 0 | 13,186704 | rechazada: la cadena queda sin rescate |
| 4 | 80.902 | 98.643 | 73.025 | 7.877 | 25.618 | 0,685552 | 0,749859 | 0 | 13,186704 | rechazada |
| 5 | 80.902 | 98.643 | 73.025 | 7.877 | 25.618 | 0,685552 | 0,749859 | 0 | 13,186704 | rechazada |

- Con 2 pasadas: B +3.829 px, T3 extra −3.330 px (**−66,3 %**), IoU **+0,031900**, cobertura **+0,023430**, B fuera T3 +78, `pose_rms` −0,548874. `shadow_rescued` pasa de 16.926 a 20.766 (+3.840 en la segunda pasada).
- La variante de 2 pasadas se repitió dos veces más y dio exactamente los mismos valores: B=101.654, T3=99.069, inter=97.379, B fuera=4.275, T3 extra=1.690, IoU=0,942280, cobertura=0,778701, pose=12,513582.
- Con 3–5 pasadas la cadena termina en el estado de diagnóstico sin rescate (B=80.902, IoU 0,685552, cobertura 0,749859, `reticula_cobertura_baja`), por lo que se rechazan. No se usa la tabla de simulación para declarar un resultado que la cadena real no sostiene.
- Bandas de la variante de 2 pasadas: cabeza 4.731/3.160, inter 3.121, B fuera 1.610, extra 39, IoU 0,6543; torso 69.591/69.857, inter 68.470, B fuera 1.121, extra 1.387, IoU 0,9647; piernas 27.332/26.052, inter 25.788, B fuera 1.544, extra 264, IoU 0,9345.
- La UI de la variante final informa 1.703 triángulos, 1.390 evaluables, contorno 2,49 px e **inversiones 0**.

### Pruebas automáticas, app y protección

- `--selftest`: RC0; `MOTOR_T3_PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_MEDIDA_TRIANGULOS_PASS`, `MOTOR_INFERENCIA_MORFOS_PASS`, `MOTOR_AJUSTE_SILUETA_PASS`, `selftest OK: 54 fotogramas`.
- `--tests`: RC0, `TODO OK`.
- App: build con selftest RC0; instalada en `dist/AvatarTrainingSuite.exe` SHA-256 `5fc5c44f866d82b55883de5f33846527a91a1d42696f0aa24e6e7a2f2a21c68a` (1.021.275 bytes). La anterior `83343dd6…` queda en `.viejo49-20261231`.
- Arnés de 4 clics recompilado (`fe35fe5d…`): RC0, `BOOT_0` a `BOOT_5` y 4 clics.
- Candidato canónico `68704706…`, estado `35d29a8a…` y `.bin` `819a98fa…` intactos.

## Resultado y decisión

- **7/7 de la pasada:** el objetivo se cumple con 2 pasadas —T3 extra 5.020→1.690, IoU 0,910380→0,942280, cobertura ≥0,75—, con 0 inversiones y selftest/tests/app RC0.
- **Se adopta `MOTOR_RETICULA_SHADOW_PASSES=2`** en `motor_reticula.c`: misma fórmula de sombra, misma T3, mismo crecimiento de 6 px por pasada y misma puerta 0,72–0,91. Se recuperan 3.330 px de T3 extra; quedan **1.690 px** sin recuperar, así que no se afirma que toda la sombra esté detectada.
- Las variantes de 3–5 pasadas **no se adoptan**: la cadena real termina sin rescate y con cobertura 0,749859. No se rebajó la puerta 0,75 ni el IoU 0,910.
- T3 sigue **NO APROBADO**; `measurement_fit=false`; R1–R6 no validados; R7 0/368233 px. El IoU 0,942280 es cotejo de máscara/reticula, no validación anatómica.
- Evidencia: `docs/references/motor_proporciones/t3_rgb_v2/sombra_iterativa_R1/`.
- `docs/ESTADO_ACTUAL.md` actualizado: sí, fila tras `LECTURA NUL EN PLAT_SAVE_READ`.

## Registro de alcance

- Capa PRODUCTO: recuperación de sombra de la máscara observada; no valida T3 ni cambia la base canónica.
- No se abandona ninguna parte del flujo; no se añaden referencias ni se cambia la base canónica.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
