# Reporte — 2026-12-31 — lectura sin terminador NUL en `plat_save_read` y arranque

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — persistencia y arranque de recursos; eliminación de una lectura/escritura fuera del buffer de texto en la carga de personaje.
- **Fase del PLAN_PRODUCTO:** `4` — pose, export y comprobación externa.
- **Historia de usuario:** el usuario pidió cazar el `0xC0000374` dentro de `app_load()` y auditó los módulos restantes. Al revisar `char_load`, que carga el personaje justo después de la fuente, se encontró que `platform_host.c::read_file` y `platform_win32.c::read_all` devuelven exactamente `n` bytes sin terminador, mientras `char_load` recorre el buffer con `strchr` y `*line` como si fuera una cadena C.
- **Entrega verificable:** los dos lectores devuelven un buffer de `n+1` bytes con `data[n] = '\\0'`, sin cambiar `*size`; prueba con página protegida que demuestra el acceso fuera de rango con el buffer antiguo; prueba de terminador tras el cambio; app y harness recompilados.
- **Prueba de aceptación:** (1) la prueba de página protegida demuestra el acceso fuera de rango de `char_load` con el buffer sin terminador; (2) tras corregir, `plat_save_read` devuelve `data[size] == 0` para `personaje.txt`, y `char_load` completa sin acceso fuera de rango; (3) `--selftest` y `--tests` RC0; (4) la cadena T3 de 4 clics conserva IoU 0,910380, B 97.825, extra 5.020, 0 flips/0 bad/0 invalid; (5) harness y app recompilados con las fuentes corregidas; (6) app instalada con hash y anterior preservada; (7) candidato canónico, estado, `.bin` y manifiesto intactos. 7/7 definidos antes de editar.
- **Prueba en la app nativa:** selftest y harness headless; sin CUA. La app de producción se compila con `platform_win32.c` corregido.
- **Método de medición:** prueba C con `VirtualAlloc`/`VirtualProtect` y buffer al final de una página legible; prueba C de terminador sobre el lector real del host; cadenas T3 y estrés; hashes SHA-256.
- **Porcentaje de éxito esperado y casos definidos:** 7/7 comprobaciones; se considera suficiente si todas pasan y el estrés no presenta abortos. Umbral ≥90 % sin fallo crítico.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233 px; no se toca el candidato canónico `68704706…` ni el estado `35d29a8a…`.
- **Herramientas existentes que reutilizo:** `char.c`, `platform_host.c`, `platform_win32.c`, `build_win.py`, harness `host_click_photo.c`, suites `--selftest`/`--tests`, GDB de MinGW.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No aplica: PRODUCTO.
- **Integración en el generador (obligatoria si BASE_ANATOMICA):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si BASE_ANATOMICA):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO`

## Pedido literal del usuario

> «Dado que el fallo es sensible al layout de memoria ... puedes cazar la instrucción exacta ...». «En tu lista de llamadas dentro de app_load() ... Quedan sin auditar ... library_init(&a->lib), avatar2d_init(&a->avatar), slot_load(...)». «Siguiente frente: Cierre y validación del motor T3 (R1–R7)».

## Punto de partida

- La auditoría descartó `library_init` y `avatar2d_init`: son `memset` puros. La ruta real de variantes es un bucle de **8** `char_load` en `app_load`, no `slot_load`.
- `char_load` depende de `plat_save_read`; ese lector y el de producción (`platform_win32.c`) reservan `n` bytes y no escriben terminador.
- GDB de MinGW está disponible y conserva símbolos del binario preservado `build/host_click_photo_silueta.exe.fallando_20261231`; 30 cadenas bajo GDB terminaron sin aborto. No hay `gflags`, `cdb`, `drmemory` ni permisos de administrador para PageHeap.

## Cambio único

- **Qué se cambia:** `read_file` de `tests/host/platform_host.c` y `read_all` de `app/src/main/c/platform_win32.c` reservan `n+1`, leen `n` y escriben `((char *)buf)[n] = '\\0'`; `*size` sigue siendo `n`. No se cambia el contenido ni el tamaño declarado de los binarios.
- **Qué no se toca:** `char_load`, `font_load`, `photo.c`, `pose_db.c`, `app_load`, la máscara, el umbral 0,91, el T3, el candidato canónico y el estado. No se cambia `measurement_fit` ni R7.
- **Copia de seguridad:** `build/backup_read_nul_20261231/` con los dos lectores y la app instalada.

## Verificación

### 1. Auditoría de los módulos que faltaban

- `library_init` (`library.c:28`) es `memset(l, 0, sizeof(*l))`; no reserva, libera ni escribe fuera de `Library`.
- `avatar2d_init` (`avatar2d.c:197`) es `memset(av, 0, sizeof(*av))`; no reserva, libera ni escribe fuera de `A2D_Avatar`.
- No existe `slot_load` dentro de `app_load`. `APP_SLOTS` vale **8** y el bucle de `app_load` llama a `char_load(&a->slots[i], "variante_N.txt")`; son 8 `char_load`, no 4 slots.
- Dentro de esa parte de `app_load`, la única lectura de texto que quedaba era `char_load` a través de `plat_save_read`.

### 2. Acceso fuera de rango demostrado

- Antes del cambio, `platform_host.c::read_file` y `platform_win32.c::read_all` hacían `malloc(n)` y devolvían el bloque sin terminador.
- `char_load` recorre el buffer con `while (line && *line)`, `strchr(line, '\\n')` y `strchr(line, '=')`. Con un archivo que termina en `\\n`, tras procesar la última línea `line` apunta a `data + size`.
- Prueba `build/test_char_guard.c`: `"trazo=1\\n"` (8 bytes) se copia al final de una página legible; la página siguiente es `PAGE_NOACCESS`. `char_load` termina con **0xC0000005** (`-1073741819`).
- En la variante con depuración (`-g -O0`), GDB paró en **`char.c:1108`**, instrucción **`movzbl (%rax), %eax`** (`char_load+2416`): una lectura fuera del buffer. El mismo bucle escribe `*nl = 0` o `*eq = 0` si el byte contiguo se interpreta como salto de línea o `=`; ése es el mecanismo que puede convertir el READ en WRITE y corromper el heap.
- El bucle in-process con el lector antiguo (`host_appload_stress_old.exe`, 200 cargas) no abortó. Por tanto, la prueba de página protegida es la que demuestra el defecto; la ausencia de aborto en ese bucle no lo desmiente.

### 3. Corrección y pruebas directas

- `read_file` y `read_all` reservan `n + 1`, leen `n` y escriben `((char *)buf)[n] = '\\0'`. `*size` sigue siendo `n`.
- `platform.h` documenta el contrato: `plat_asset` y `plat_save_read` devuelven `data[*size] = '\\0'` y `*size` no incluye ese byte.
- `test_read_nul`: `SAVE_BUFFER_NUL size=483 byte=0` y `ASSET_BUFFER_NUL size=865631 byte=0`, RC0.
- `test_char_load_host` con el lector real: `CHAR_LOAD_HOST ok=1 name=Kira style=3`, RC0.

### 4. WER, GDB y estrés del arranque

- El registro de eventos conserva el aborto original: **2026-12-31 20:04:34**, `0xC0000374`, módulo `ntdll.dll`, offset `0x0FF489`. El timestamp PE `0x6B370974` corresponde a `build/host_click_photo_silueta.exe.fallando_20261231` (`415ebcb9…`). Report Id `4e1b24c7-7b95-4944-903c-5799b0f9c8f0`.
- El informe WER está en `ProgramData\\...\\WER\\ReportArchive`, pero el ACL del directorio deniega su lectura a este usuario no administrador; no se pudo extraer la pila del minidump como alternativa a GDB.
- GDB sobre el binario preservado: **30/30** cadenas sin aborto con el debug heap por defecto y **40/40** con `_NO_DEBUG_HEAP=1`. GDB no reprodujo el `0xC0000374`.
- `host_click_photo_silueta.exe` corregido: **80/80** cadenas de 4 clics terminaron RC0; las 80 llegaron a `BOOT_5_JOINTS_READY` y tienen exactamente 4 `CLICK`. Cero abortos.
- No hay `gflags`, `cdb`, `drmemory` ni permisos de administrador para activar PageHeap. La prueba equivalente se hizo con página protegida y con las cadenas nativas.
- **Límite de la conclusión:** se ha corregido un defecto real de memoria en la ruta exacta de `app_load`; el `0xC0000374` no se reprodujo tras la corrección en 80 cadenas, pero no se certifica como cerrado al 100 % sin un volcado legible o una reproducción con el lector antiguo en el mismo instante. El aserto de que “la causa era ésta y sólo ésta” no está demostrado.

### 5. App, regresión y puertas

- `--selftest`: RC0; `MOTOR_T3_PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_MEDIDA_TRIANGULOS_PASS`, `MOTOR_INFERENCIA_MORFOS_PASS`, `MOTOR_AJUSTE_SILUETA_PASS`, `selftest OK: 54 fotogramas`.
- `--tests`: RC0, `TODO OK`.
- Cadena T3 de 4 clics: B=97.825, T3=98.648, intersección=93.628, B fuera=4.197, T3 extra=5.020, **IoU=0,910380**, cobertura=0,755271, `pose_rms`=13,062456, `shadow_rescued`=16.926; 0 flips, 0 bad_geom, 0 invalid_inputs.
- App instalada: `dist/AvatarTrainingSuite.exe` SHA-256 `83343dd62551808f62db1f7b0fb9f48ff517150a5c6a51fe2a8c18df94463aa2` (1.021.263 bytes). La anterior `856cf0af…` queda en `.viejo48-20261231`.
- El candidato canónico `68704706…`, el estado `35d29a8a…` y el `.bin` `819a98fa…` se conservan sin cambios. T3 sigue **NO APROBADO**.
- **Puertas R1–R7:** `measurement_fit` es un gate de los manifiestos y no una bandera del motor C; no se activó. R1–R6 siguen no validados (R1–R3 sin target numérico aprobado, R4/R5 con proxies, R6 con discrepancia de normalización y pliegue interno). R7 son **368.233 píxeles foreground** de la capa RGBA de referencia, no 368.233 vértices de malla, y siguen **0 aplicados**; los 8 prerequisitos de `R7_PREREQUISITES_FROM_MEASUREMENTS.json` están en `false`. La revisión está en `.../arranque_read_nul_R1/REVISION_PUERTAS_T3_R1_R7.json`.

## Resultado y decisión

- **7/7 de la corrección:** el acceso fuera de rango está demostrado y corregido en los dos lectores; `char_load` con el lector real pasa; selftest, tests, compilación, instalación y hashes quedan verificados. La cadena T3 no cambia.
- **El `0xC0000374` no se declara cerrado**: el evento WER acota el aborto a `ntdll` (`0xFF489`) y al binario preservado; GDB no lo reprodujo ni hubo volcado legible. La corrección elimina un defecto real de memoria en la ruta de arranque y 80 cadenas corregidas no abortaron, pero falta la prueba de causalidad exacta.
- **No se activó `measurement_fit` ni se desbloqueó R7.** Hacerlo ahora sería declarar en falso: no hay R1–R6 validados sobre la geometría final, ni R7 aplicado/verificado, ni aprobación del usuario.
- `docs/ESTADO_ACTUAL.md` actualizado: sí, fila tras `POSE_DB_LOAD Y LÍMITES DE FONT.C`.

## Registro de alcance

- Capa PRODUCTO: corrección de la lectura de archivos de arranque; no modifica la base anatómica ni valida T3.
- No se abandona ninguna parte del flujo; no se añaden referencias ni se cambia la base canónica.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
