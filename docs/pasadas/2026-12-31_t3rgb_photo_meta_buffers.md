# Reporte — 2026-12-31 — photo_load_meta y buffers de photo.c

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — persistencia y utilidades de la foto; corrección de parseo y buffers en `photo.c`.
- **Fase del PLAN_PRODUCTO:** `4` — pose, export y comprobación externa.
- **Historia de usuario:** el usuario revisó `platform_host.c`, `photo.c` e `image.c` y encontró que `photo_load_meta` usa `line + 3` para `p10..p14`, devolviendo 0.0, y que hay `snprintf` con `sizeof(buf) - (size_t)len` sin comprobar el truncamiento en `photo_rebuild_model`, `photo_save_pose` y `photo_save_correction`.
- **Entrega verificable:** `photo_load_meta` parsea por `=` y `,` con índice acotado; todos los agregados de texto usan un helper acotado que no resta tamaños bajo cero ni escribe fuera del buffer; prueba de ida y vuelta `p10..p14`.
- **Prueba de aceptación:** (1) prueba nueva `photo_save_meta`→`photo_load_meta` conserva `p0..p14` (especialmente `p10..p14`); (2) `--selftest`, `--tests` y app RC0; (3) la cadena real de 4 clics conserva el estado T3 0,910380 / B 97.825 / extra 5.020; (4) no hay restos de `snprintf` con resta sin guarda en `photo.c`; (5) 0 flips/0 bad/0 invalid en la cadena; (6) no se toca candidato canónico, estado ni `.bin`; (7) reporte/estado/hashes. 7/7 definidos antes de editar.
- **Prueba en la app nativa:** harness headless para la cadena T3; prueba C directa para el meta; sin CUA.
- **Método de medición:** comparación de los 15 pares de `p->joint` tras guardar y recargar; estado de la cadena T3 con el diagnóstico existente; `--selftest`/`--tests`; hashes.
- **Diseño de la prueba:** un caso de ida y vuelta con 15 coordenadas distintas (incluidas `p10..p14`), 4 clics reales de la cadena T3, y las suites existentes. Denominador: 7/7 comprobaciones.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; no se toca el candidato canónico `68704706…` ni el estado `35d29a8a…`.
- **Herramientas existentes que reutilizo:** `photo.c`, `photo.h`, `platform_host.c`, `build_win.py`, harness `host_click_photo.c`, suites `--selftest`/`--tests`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No aplica: PRODUCTO.
- **Integración en el generador (obligatoria si BASE_ANATOMICA):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si BASE_ANATOMICA):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO`

## Pedido literal del usuario

> Cómo corregir photo_load_meta en photo.c: Sustituye el bloque de lectura de p%d= para usar la posición del = en lugar de un offset fijo + 3.

## Cambio único

- **Qué se cambia:** `photo_load_meta` usa `strchr(line, '=')` y `strchr(eq + 1, ',')`, valida `idx >= 0 && idx < PH_COUNT` y lee `atof(eq + 1)`/`atof(comma + 1)`. Se añade `photo_appendf` (va_list/vsnprintf) y se usa en `photo_rebuild_model`, `photo_save_pose`, `photo_save_correction` (auto y fix) y `photo_save_meta`; si no cabe, el texto se trunca de forma controlada sin restar un tamaño ya agotado. En `photo_save_correction` además se rechaza `snprintf` de `line[1600]` si devuelve truncamiento.
- **Qué no se toca:** el formato de los archivos, los valores de las claves, el umbral 0,91, el modelo, la máscara, la pose ni el flujo de inferencia. `photo_load_meta` no se llama desde `photo_load`; este cambio no explica el `0xC0000374`.
- **Copia de seguridad:** `build/backup_photo_meta_buffers_20261231/` antes de editar.

## Verificación

### Bugs corregidos

- `photo_load_meta` (actual línea 1399): antes leía `p->joint[idx][0] = atof(line + 3)`. Para `p10..p14`, `line + 3` apunta al `=`, devolviendo 0.0. Ahora busca el `=` y la `,` y lee `atof(eq + 1)` y `atof(comma + 1)`, con `idx` acotado a `[0, PH_COUNT)`.
- `photo_appendf` sustituye los seis `len += snprintf` / `n += snprintf` que restaban `sizeof(buf) - (size_t)len` sin verificar que `len` siguiera siendo menor que el buffer. Si el texto no cabe, deja el buffer terminado en NUL y fija `len` a `cap-1`; no hay resta bajo cero ni escritura fuera del stack.
- `photo_save_correction` además valida que el `snprintf` de `line[1600]` no devuelva truncamiento antes de calcular `total` y hacer `memcpy`.

### Prueba de ida y vuelta

`photo_save_meta` → `photo_load_meta` con 15 coordenadas distintas:

```
PHOTO_META_ROUNDTRIP_PASS points=15 p10=0.2000,0.4000 p14=0.2400,0.4800
```

- Se recorren `p0..p14`; el test compara todos los pares y falla si alguno difiere más de 0,001.
- La prueba compila con `photo.c`, `image.c`, `char.c` y `platform_host.c` y se ejecutó con RC0.

### Compilación y regresión T3

- `--selftest`: RC0; `MOTOR_T3_PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_MEDIDA_TRIANGULOS_PASS`, `MOTOR_INFERENCIA_MORFOS_PASS`, `MOTOR_AJUSTE_SILUETA_PASS`, `selftest OK: 54`.
- `--tests`: RC0, `TODO OK`.
- Cadena real de 4 clics: **sin cambios** en el estado final: B=97.825, T3=98.648, inter=93.628, B_out=4.197, T3 extra=5.020, IoU=0,910380, cobertura=0,755271, `pose_rms`=13,062456, `shadow_rescued`=16.926; 0 flips/0 bad/0 invalid.
- App: build RC0 con selftest; instalada en `dist/AvatarTrainingSuite.exe` SHA-256 `a3f639c2…` (1.020.189 bytes). La anterior `d75631b3…` queda en `.viejo45-20261231`.
- No quedan patrones `snprintf(... + len)` con resta de tamaño sin guardar en `photo.c`.

### Qué NO se ha arreglado aquí

- `photo_load_meta` se llama solo desde `screens_photo.c` (al cargar una referencia), **no desde `photo_load`**. `photo_rebuild_model`, `photo_save_pose` y `photo_save_correction` no se llaman en el arranque antes de `PHOTO`. Por tanto, estos bugs **no explican el `0xC0000374`** observado en el harness.
- `plat_load_image` en `platform_host.c` sigue decodificando solo BMP, mientras `plat_list_images` acepta JPG/PNG/BMP; es una limitación del harness, no una corrupción de heap.
- El `0xC0000374` de arranque sigue abierto. El foco es `app_load`/`photo_load`/`photo_analyze` o el propio `host_click_photo`; no se localizó en esta pasada.

## Evidencia

- Resultado estructurado: `docs/references/motor_proporciones/t3_rgb_v2/photo_meta_buffers_R1/RESULTADO_PHOTO_META_BUFFERS.json`
- Prueba C: `.../test_photo_meta.c` y `.../test_photo_meta.log`
- Selftest: `.../selftest_photo_meta_20261231.log`
- Tests: `.../tests_photo_meta_20261231.log`
- Cadena T3: `.../host_photo_fix.log`
- Build de app: `.../build_app_photo_meta_20261231.log`

## Resultado y decisión

- **Corregidos** `photo_load_meta` (p10..p14) y los agregados con `snprintf` sin guarda en `photo.c`; prueba de ida y vuelta PASS. La app instalada es `a3f639c2…`.
- **El `0xC0000374` de arranque no está corregido** y no se atribuye a estos bugs. La T3 sigue en 0,910380 y **NO APROBADA**; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.
- **Comprobaciones de la pasada:** 7/7 definidas. El arranque queda como bloqueo abierto, independiente de estas correcciones.
- `docs/ESTADO_ACTUAL.md` actualizado: sí, fila tras MEJORA DE SOMBRAS RGBA ANTES DE BUILD_MASK.

## Registro de alcance

- Capa PRODUCTO: parseo y buffers de persistencia de la foto; no cambia la base canónica ni valida T3.
- No se abandona ninguna parte del flujo; no se añaden referencias ni se cambia la base canónica.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
