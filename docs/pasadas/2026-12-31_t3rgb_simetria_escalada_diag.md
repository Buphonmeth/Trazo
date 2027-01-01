# Reporte — 2026-12-31 — simetría bilateral L/R escalada a la diagonal de H

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — regularización de simetría bilateral L/R en la inferencia de morfos.
- **Fase del PLAN_PRODUCTO:** `4` — pose, export y comprobación externa.
- **Historia de usuario:** la pasada anterior dejó `sym_w=18.0` fijo; en la foto real la diferencia L/R de `lowerleg-muscle` seguía en 0,4036. El usuario pide escalar `sym_w` a la curvatura real de cada par con `sym_alpha=0.35` en la pasada fina (`min_entry_iou>=0.70`) y `0.15` en las demás, usando la media aritmética de `diag_orig[j]` y `diag_orig[l]` con piso 18,0, y restaurar el signo del RHS `g[j] -= w*diff0`, `g[l] += w*diff0`.
- **Entrega verificable:** bloque de simetría escalado y con signo correcto en `motor_inferencia_morfos.c`; medición en la foto real de la diferencia L/R, la mejora de contorno y el IoU; autotests y app.
- **Prueba de aceptación:** (1) compilación/selftest/`--tests`/app RC0; (2) la diferencia L/R de `lowerleg-muscle` baja de 0,4036 y se reporta; (3) la mejora de la fina (~7,7 % propuesta / ~16 % aplicada) y el IoU ~0,76 se mantienen; (4) la primera pasada y el refiner no cambian; (5) se conserva el criterio de parada del solver; (6) candidato canónico, estado, `.bin` y app anterior preservados; (7) reporte/estado y hashes. 7/7 definidos antes de editar.
- **Prueba en la app nativa:** selftest, tests C y harness headless de la app; sin CUA.
- **Método de medición:** foto real 512×768/507×760, retícula y pares actuales, motor C, JSON de inferencia y capturas de la app.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; no se toca el candidato canónico `68704706…` ni el estado `35d29a8a…`.
- **Herramientas existentes que reutilizo:** `motor_inferencia_morfos`, `motor_reticula`, `screens_photo`, autotests, harness headless, `build_win.py`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No aplica: PRODUCTO.
- **Integración en el generador (obligatoria si BASE_ANATOMICA):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si BASE_ANATOMICA):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO`

## Pedido literal del usuario

> Escalar el acoplamiento de simetría bilateral L/R a la curvatura real de cada par de claves en `motor_inferencia_morfos.c`: `sym_w = alpha * 0.5*(diag_orig[j]+diag_orig[l])`, con piso 18,0; `alpha=0.35` en fina (`min_entry_iou>=0.70`) y 0.15 en otras; RHS `g[j] -= w*diff0`, `g[l] += w*diff0`; mantener `maxchg < 1e-12`; medir en `time_huge_titis` cuánto baja la diferencia L/R (antes 0,4036 en `lowerleg-muscle`) y si se mantiene la mejora (~7,7 % propuesta / ~16 % aplicada) con IoU ~0,76.

## Punto de partida

- `sym_w=18.0` constante; `diag_orig` se calcula antes de aplicar lambda y antes del bloque de simetría.
- En la foto real con L/R solo en la fina: 27 claves, 984 pares, mejora propuesta 7,7731 %, aplicar net 16,27 %, IoU 0,755041→0,759912, cobertura 0,807757, `pose_rms` 14,888176.
- Diferencia L/R de `lowerleg-muscle`: `l=-0.278896`, `r=+0.124662`, |diff|=0,403558 (con `sym_w=18`).
- El solver resuelve `H δ = g` con `s = g[j] - Σ_{l≠j} H[j][l]δ[l]`, `x = s/H[j][j]` y `if (maxchg < 1e-12) break;` (500 iteraciones).
- **Corrección de signo:** en la pasada anterior se había invertido el signo del RHS con el argumento erróneo de que el borrador separaba los lados. La derivación correcta con el solver real (`Hδ=g`, penalización sobre `current+delta`) es la del usuario: `g[j] -= w*diff0`, `g[l] += w*diff0`. En esta pasada se restaura; además los `current` de los 7 pares son iguales en el modelo, por lo que `diff0=0` y el cambio de signo no alteró estos números, pero sí importa para estados asimétricos futuros.

## Cambios aplicados

- Se restaura el signo del RHS del usuario: `g[j] -= sym_w*diff0; g[l] += sym_w*diff0`.
- `sym_alpha = (min_entry_iou >= 0.70f) ? 0.35 : 0.15`; `diag_avg = 0.5*(diag_orig[j]+diag_orig[l])`; `sym_w = sym_alpha*diag_avg`, con piso 18,0.
- Se conserva el acoplamiento en H (`+w` diagonal, `-w` fuera) y el criterio de parada `maxchg < 1e-12` con 500 iteraciones (línea 497 verificada).
- Texto de `limits` del JSON actualizado: peso escalado a `diag_orig`, `alpha 0.35` en la fina y `0.15` en otras, piso 18,0.

## Verificación

### Si PRODUCTO
- [x] Compilación RC0: `--selftest` RC0 (`MOTOR_T3_PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_REFINA_POSE_PASS`, `MOTOR_INFERENCIA_MORFOS_PASS`, `selftest OK: 54 fotogramas, 1520x1000, 1520.0 dp`); `--tests` `TODO OK`; app `--app --app-name AvatarTrainingSuite_nuevo.exe --selftest` RC0. Dosis sintética 0,50/0,30: 0,46435/0,26523, mejora 39,8 %.
- [x] Diferencia L/R en la fina con `alpha=0.35` (27 claves, 984 pares):

| Par | ΔL−ΔR con `sym_w=18` | ΔL−ΔR con `alpha=0.35` |
|---|---:|---:|
| `upperleg-scale-horiz-incr` | −0,133903 | **−0,084498** |
| `upperleg-scale-depth-incr` | −0,050924 | **−0,008056** |
| `lowerleg-scale-horiz-incr` | −0,035492 | −0,048268 |
| `lowerleg-scale-depth-incr` | −0,044039 | −0,052633 |
| `upperleg-muscle-incr` | 0,000000 | −0,077130 |
| `lowerleg-muscle-incr` | **−0,403558** | **−0,256657** |
| `upperarm-muscle-incr` | 0,000000 | 0,000000 |

  La asimetría máxima baja de 0,4036 a **0,2567**; los otros seis pares quedan en ≤0,0845 (salvo `upperleg-muscle` 0,0771, `lowerleg-scale-horiz` 0,0483 y `lowerleg-scale-depth` 0,0526). No se alcanza el rango 0,08–0,12 anticipado para `lowerleg-muscle`.
- [x] Comparación con `alpha=0.60` (variante temporal, no instalada): `lowerleg-muscle` −0,1994, `upperleg-scale-horiz` −0,0699, `upperleg-scale-depth` −0,0034, `upperleg-muscle` −0,0864; la mejora propuesta es 7,7295 % (frente a 7,7480 % con 0,35 y 7,7731 % con 18 fijo). Tampoco llega a <0,04 en `lowerleg-muscle`; haría falta un peso bastante mayor.
- [x] Mejora de contorno e IoU con `alpha=0.35`: propuesta `status=1`, `pose_rms=14.888176`, cobertura 0,787521, IoU 0,755041, contorno 3,544904→3,270243 px, mejora **7,7480 %** (variación −0,0251 pp / −0,32 % relativo frente a 7,7731 %); aplicar fina aceptado; pantalla «Aplicado y validado solo en memoria: contorno 5.01→4.20 px, IoU 0.755→0.760, mejora 16.3 %»; estado final cobertura **0,807757**, IoU **0,760383**, `pose_rms=14.888176`, `pose.ok=1`; re-inferencia fina 0,5015 % (<2 %) y se abstiene. La primera pasada y el refiner no cambian (medición inicial idéntica, refiner 14,888176/0,755041).
- [x] Criterio de parada del solver: `if (maxchg < 1e-12) break;` presente, 500 iteraciones; sin cambios en la estructura de H/g salvo el peso y el RHS.
- [x] Integridad/copias: candidato canónico `68704706…`, estado `35d29a8a…`, `.bin` `819a98fa…` (24.130.544 bytes), manifiesto `fd7e8f05…` y candidato calibrado `b10558a6…` intactos; backup previo en `build/backup_simetria_escalada_20261231/`.
- [x] App final instalada `83e3b7cd4b39deb6d04d173c8ce57f3f4ce139e34cd9b2964c8dd3c162332a64` (963.392 bytes); anteriores `04786170…` en `.viejo37-20261231` y `820343c3…` en `.viejo36-20261231`.
- [x] Reporte y `docs/ESTADO_ACTUAL.md` actualizados; fila nueva tras la de PASO FINO, PUERTA FOTO REAL 0,72.

## Resultado y decisión

- **Aplicado:** `sym_w = alpha * media aritmética de diag_orig[j] y diag_orig[l]`, piso 18,0; `alpha=0.35` en fina y `0.15` en otras (solo hay pares L/R en la fina); RHS con el signo correcto del usuario; texto de `limits` actualizado.
- **Resultado en la foto real:** la asimetría máxima (`lowerleg-muscle`) baja de 0,4036 a **0,2567**; el resto de pares queda en ≤0,0845. La mejora propuesta pasa de 7,7731 % a **7,7480 %** (−0,025 pp), la aplicada se mantiene en **16,3 %** (pantalla) y el estado final mejora el IoU a **0,760383** (cobertura 0,807757, `pose.ok=1`, RMS 14,888176). Re-inferencia 0,5015 % se abstiene.
- **Límite:** el `lowerleg-muscle` no alcanza el 0,08–0,12 esperado con 0,35 (ni 0,04 con 0,60; queda 0,1994). La penalización escala bien a `diag_orig` y reduce la asimetría, pero el término de datos sigue dominando en ese par; si se necesita simetría casi estricta habría que subir `alpha` bastante por encima de 0,60 o reforzar el par de forma específica, con su coste de encaje. Se deja `alpha=0.35` como pidió el usuario.
- **Porcentaje de éxito de la pasada:** 7/7 comprobaciones definidas. T3 sigue NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; el IoU 0,760 sigue por debajo del 0,91 estricto del motor (la puerta de foto real de 0,72 no se toca).
- `docs/ESTADO_ACTUAL.md` actualizado: sí, fila final tras la de PASO FINO, PUERTA FOTO REAL 0,72, TAUBIN Y SIMETRÍA.

## Registro de alcance

- Capa PRODUCTO: regularización de simetría L/R escalada a la diagonal del Hessiano; no se cambia la base canónica.
- No se abandona ninguna parte del flujo; no se añaden referencias ni se cambia la base canónica.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
