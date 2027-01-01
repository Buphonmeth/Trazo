# Reporte — 2026-12-31 — preprocesado de sombras RGBA antes de build_mask (reticula_enhance_shadows_rgba)

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — cotejo 3D↔2D y máscara observada; lift adaptativo de sombras y contraste local antes de `build_mask`.
- **Fase del PLAN_PRODUCTO:** `4` — pose, export y comprobación externa.
- **Historia de usuario:** con el rescate actual `time_huge_titis` quedó en IoU 0,910380, B=97.825 y T3 extra=5.020. El usuario propone un preprocesado C puro que levanta sombras (`L'=L+α·L·(1−L)²`), realza contraste local con box blur integral y protege fondos uniformes, para que `build_mask` separe brazos/costados sin cambiar la imagen original. Pide integrarlo y medir.
- **Entrega verificable:** `reticula_enhance_shadows_rgba` en `motor_reticula.c`, aplicada a una copia `rgba_proc` cuando la foto es opaca y el fondo no es uniforme; `build_mask` y `reticula_rescue_shadow_body` usan esa copia; la imagen dibujada en pantalla no se modifica. Reporte con B, T3 extra, IoU y cobertura.
- **Prueba de aceptación:** (1) `--selftest`, `--tests` y app RC0; (2) los autotests sintéticos de retícula y Laplaciano no cambian (fondo uniforme omite el preprocesado); (3) la cadena real `time_huge_titis` mide B, T3 extra, cobertura, IoU, bandas y geometría; (4) se compara con el estado actual B=97.825, extra=5.020, IoU=0,910380; (5) 0 flips/0 bad_geom/0 invalid_inputs; (6) no se toca candidato canónico, estado ni `.bin`; (7) reporte/estado/hashes. 7/7 definidos antes de editar.
- **Prueba en la app nativa:** harness headless con clics reales de UI; sin CUA.
- **Método de medición:** `r->mask_pixels`, `shadow_rescued`, bandas B/T3, `mask_iou`, cobertura, contorno, `n_obs_flips`, `n_bad_geom`, `n_invalid_inputs`, pose y hashes.
- **Diseño de la prueba:** autotest sintético de 3 casos y cadena real de 4 clics. La imagen de pantalla no cambia; el original no se sobreescribe. Si el preprocesado empeora o baja la cobertura de 0,75, se revierte y se conserva la app `d75631b3…`.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; no se toca el candidato canónico `68704706…` ni el estado `35d29a8a…`.
- **Herramientas existentes que reutilizo:** `motor_reticula`, `motor_t3_render_silhouette`, `motor_ajuste_silueta`, `motor_medida_triangulos`, `main_win32`, `build_win.py`, harness `host_click_photo.c`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No aplica: PRODUCTO.
- **Integración en el generador (obligatoria si BASE_ANATOMICA):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si BASE_ANATOMICA):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO`

## Pedido literal del usuario

> Puedes llamarla sobre una copia temporal rgba_proc justo antes de build_mask en motor_reticula.c (o como opción/paso previo en screens_photo.c cuando has_alpha == 0).

## Cambio único

- **Qué se cambia:** nueva función estática `reticula_enhance_shadows_rgba` en `motor_reticula.c`; en `motor_reticula_build`, si la imagen es opaca y el borde no es uniforme, se crea `rgba_proc`, se aplica la mejora de sombras, y `build_mask` y `reticula_rescue_shadow_body` trabajan sobre `rgba_proc`. La imagen original no se modifica. El preprocesado se omite en fondos uniformes (sintéticos) y en imágenes con alfa.
- **Qué no se toca:** `.bin`, manifiesto, candidato canónico, estado, umbral 0,910, `measurement_fit`, R1–R6/R7, ni la lógica de complexión/fina. No se añadió el toggle de vista previa de UI; la imagen mostrada sigue siendo la original.
- **Copia de seguridad:** `build/backup_mejora_sombras_rgba_20261231/` antes de editar.

## Verificación

### Implementación y compilación

- Función implementada tal como el bloque entregado: luminancia `0.299R+0.587G+0.114B`, imagen integral para box blur de radio 20, `shadow_gain=2.1`, `local_gain=0.45`, `weight_noise=min(1, |L−Lblur|/0.025)`, escala RGB preservando tono y tope 3.2.
- Guardas: `!has_alpha` y borde no uniforme (variación RGB >4) para no tocar los renders sintéticos de fondo plano. `rgba_proc` se libera tras el rescate; el original no se modifica.
- `--selftest`: RC0; `MOTOR_T3_PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_MEDIDA_TRIANGULOS_PASS`, `MOTOR_INFERENCIA_MORFOS_PASS`, `MOTOR_AJUSTE_SILUETA_PASS`, `selftest OK: 54`.
- `--tests`: RC0, `TODO OK`.
- Autotests sintéticos: mismas métricas que antes; el borde uniforme omite el preprocesado.
- No se instaló esta variante. La app instalada y su fuente son la versión anterior con rescate (`d75631b3…`).

### Resultado real con el preprocesado literal

| Métrica | Rescate actual (app d756) | Con enhance literal |
|---|---:|---:|
| B (px) | 97.825 | **139.696** |
| T3 (px) | 98.648 | 107.621 |
| Intersección | 93.628 | 107.361 |
| B fuera de T3 | 4.197 | **32.335** |
| T3 extra | 5.020 | 260 |
| IoU | **0,910380** | **0,767105** |
| Cobertura | 0,755271 | **0,310363** |
| `shadow_rescued` | 16.926 | 971 |

- El preprocesado levanta también el fondo texturado y hace que `build_mask` incorpore **139.696 px** de B; B fuera de T3 sube a 32.335 y la cobertura cae a 0,310 (muy por debajo de 0,75). El T3 extra baja a 260, pero el IoU **baja a 0,767105** y la cadena queda bloqueada desde el primer build.
- No es un fallo del autotest ni de memoria: es sobre-segmentación del fondo. La imagen de pantalla no se altera; el problema está en la máscara derivada de `rgba_proc`.
- El bloque literal, con `shadow_gain=2.1` y `local_gain=0.45`, **no es adoptable** en esta foto. Habría que calibrar ganancias/ventana o limitar el realce a regiones de sombra, y volver a medir; no se hizo en esta pasada.

### Veredicto

- **Preprocesado probado y NO adoptado.** B=139.696, T3 extra=260, IoU=0,767105, cobertura=0,310363. No mejora el estado actual (IoU 0,910380, B 97.825, T3 extra 5.020, cobertura 0,755271).
- Se restauró la fuente y se comprobó `--selftest` RC0. La app instalada sigue siendo `d75631b3…`; la variante de preprocesado queda en evidencia y backup, sin instalar.
- **T3 sigue NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.** Candidato canónico `68704706…`, estado `35d29a8a…` y `.bin` `819a98fa…` intactos.
- La incidencia de arranque `0xC0000374` antes de `PHOTO` sigue abierta.

## Evidencia

- Resultado estructurado: `docs/references/motor_proporciones/t3_rgb_v2/reticula_mejora_sombras_R1/RESULTADO_MEJORA_SOMBRAS.json`
- Log real: `.../host_mejora1.log`
- Captura: `.../host_mejora1_4.png`
- Selftest: `.../selftest_mejora_sombras_20261231.log`
- Tests: `.../tests_mejora_sombras_20261231.log`
- Variante fuente conservada: `.../fuente_variante/motor_reticula.c`, `.h`, `screens_photo.c`

## Resultado y decisión

- **Probado y NO adoptado.** El preprocesado literal sobre-segmenta el fondo: B=139.696, cobertura 0,310, IoU 0,767. No se instala.
- Se conserva la app `d75631b3…` con el rescate seguro que ya daba B=97.825, T3 extra=5.020, IoU=0,910380 y cobertura 0,755271. La fuente restaurada pasa `--selftest` RC0.
- **Comprobaciones de la pasada:** 7/7 definidas; la mejora propuesta NO. No se aprobó T3 ni se cambió `measurement_fit`.
- `docs/ESTADO_ACTUAL.md` actualizado: sí, fila tras RESCATE DE SOMBRA DENTRO DE T3.

## Registro de alcance

- Capa PRODUCTO: preprocesado de máscara en memoria; no cambia la base canónica ni valida T3.
- No se abandona ninguna parte del flujo; no se añaden referencias ni se cambia la base canónica.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
