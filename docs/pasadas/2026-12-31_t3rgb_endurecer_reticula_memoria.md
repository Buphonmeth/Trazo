# Reporte — 2026-12-31 — endurecimiento de memoria en motor_reticula.c

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — retícula observada en C; endurecimiento de accesos al heap.
- **Fase del PLAN_PRODUCTO:** `4` — pose, export y comprobación externa.
- **Historia de usuario:** tras la incidencia intermitente 0xC0000374, el usuario señala tres puntos concretos de `motor_reticula.c`: puntos medios sin validar al filtrar triángulos Delaunay, índices `m->tris`/`body_index` sin validar en `raster_t3` y en `motor_reticula_build`, y reserva de Moore de `w*h` floats que conviene reducir a `4*(w+h)+256` con crecimiento.
- **Entrega verificable:** guardas de límites en los tres puntos medios de `motor_reticula_build` (con acceso `size_t`), validación de `m->tris`/`body_index` en `raster_t3`, en el bloque de pares tipo 3 y en el autotest, y reserva dinámica de la traza de Moore con `realloc` acotado por `w*h`.
- **Prueba de aceptación:** (1) compilación/selftest/`--tests`/app RC0; (2) la retícula sintética y la foto real conservan exactamente sus métricas; (3) los accesos a `r->mask` de los puntos medios tienen comprobación 0<=x<w, 0<=y<h; (4) todo índice de `m->tris` se valida contra `m->n_verts` y todo índice de `body_index` contra `m->n_kept`; (5) la traza de Moore arranca con `4*(w+h)+256` y crece sin superar `w*h`; (6) candidato canónico, estado, `.bin` y app anterior preservados; (7) reporte/estado/hashes. 7/7 definidos antes de editar.
- **Prueba en la app nativa:** selftest, tests C y harness headless; sin CUA.
- **Método de medición:** autotest de retícula y medida; harness de la foto real 507×760; A/B de métricas antes/después; estrés de 50 cadenas completas.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; no se toca el candidato canónico `68704706…` ni el estado `35d29a8a…`.
- **Herramientas existentes que reutilizo:** `motor_reticula`, `motor_t3`, `motor_medida_triangulos`, autotests, harness headless, `build_win.py`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No aplica: PRODUCTO.
- **Integración en el generador (obligatoria si BASE_ANATOMICA):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si BASE_ANATOMICA):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO`

## Pedido literal del usuario

> Blindar `motor_reticula.c`: validar límites de imagen en los puntos medios de `motor_reticula_build`, validar índices de vértice en `raster_t3` y en el bloque de pares tipo 3 (líneas 552/845), y reducir la reserva inicial de `reticula_trace_smooth_outer` de `w*h` a `4*(w+h)+256` con crecimiento dinámico.

## Punto de partida

- `motor_reticula_build` indexaba `r->mask[(int)floor(m01y) * w + (int)floor(m01x)]` sin comprobar límites; el centroide sí se comprobaba.
- `raster_t3` y el bloque de pares tipo 3 leían `m->body_index[m->tris[...]]` sin comprobar `m->tris[...] < m->n_verts` ni `body_index < m->n_kept`.
- `reticula_trace_smooth_outer` reservaba `w*h` floats para cada eje (3,08 MB por llamada en 507×760) aunque el contorno real es mucho menor.
- La incidencia 0xC0000374 no se había reproducido de forma fiable; estas guardas eliminan tres vías reales de acceso fuera de rango y reducen la fragmentación.

## Cambios aplicados

- `motor_reticula_build`: se validan `a,b,c` contra `nv`; se calculan `x01,y01,x12,y12,x20,y20` y se comprueba cada uno en `[0,w)×[0,h)` antes de indexar `r->mask`, con índice `size_t`.
- `raster_t3`: se valida `m/pose`, se valida `m->tris`/`m->body_index` no nulos, y se comprueban `m->tris` contra `m->n_verts` y `body_index` contra `m->n_kept` antes de usar `body/px`.
- Bloque de pares tipo 3 de `motor_reticula_build` y render sintético del autotest: mismas validaciones de `m->tris`, `n_verts` y `n_kept`.
- `reticula_trace_smooth_outer`: reserva inicial `4*(w+h)+256` (acotada a `w*h`), crecimiento por duplicación con `realloc` hasta `w*h`; si falla la reserva se libera y devuelve 0; `max_steps` pasa a `size_t`. En 507×760 la reserva inicial pasa de 385.320 floats/eje (3,08 MB entre los dos) a 5.324 floats/eje (42,6 KB), con crecimiento solo si el contorno lo exige.
- No se cambia la lógica geométrica ni se toca el candidato canónico.

## Verificación

### Si PRODUCTO
- [x] Compilación RC0: `--selftest` RC0 (`MOTOR_T3_PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_RETICULA_EDT_PASS bad=0`, `MOTOR_MEDIDA_TRIANGULOS_PASS`, `MOTOR_INFERENCIA_MORFOS_PASS`, `selftest OK: 54 fotogramas`); `--tests` `TODO OK`; app `--app --app-name AvatarTrainingSuite_nuevo.exe --selftest` RC0. Sin warnings de `motor_reticula.c` tras corregir el comentario `*sx/*sy`.
- [x] A/B de la cadena real completa (módulo anterior vs endurecido): **0 diferencias** en 43 campos: 11.699 triángulos T3, 1.545 con frontera, 1.377 vértices, contorno 2,6840/30,2811 px, 1.785 observados/1.375 evaluables, reproyección 0,006336/0,626141, desplazamientos 3,2813/11,5135, 0 flips/0 geometría inválida/0 inputs inválidos, K 13,601469, H 9,424703, R 0,106104 m, las 11 circunferencias y la inferencia final (`status=0`, 27 claves, 906 pares, `pose_rms=14.888176`, cobertura 0,807757, IoU 0,760383, mejora 0,5015 %).
- [x] Guardas de puntos medios: `x01/x12/x20` y `y01/y12/y20` se comprueban contra `w/h` antes de `r->mask`; el índice usa `size_t`. Se validan también los vértices `a,b,c` de Delaunay contra `nv`.
- [x] Guardas de índices: `raster_t3`, bloque de pares tipo 3 y render sintético validan `m->tris` contra `m->n_verts` y `body_index` contra `m->n_kept`, incluidos índices negativos.
- [x] Moore: reserva inicial reducida a `4*(w+h)+256` (5.324 floats por eje en 507×760), crecimiento con `realloc` acotado a `w*h`; la retícula sintética y la medida real dan las mismas métricas.
- [x] Estrés: **50/50 cadenas completas** de tres clics (`Medir → Aplicar → Aplicar fina`) con el harness endurecido y redirección directa de `cmd`; 0 fallos. El mismo harness sin endurecer había fallado ~1/30 (run 16) y el primer fallo histórico también había aparecido en la cadena; con estas guardas no reapareció.
- [x] Integridad/copias: candidato canónico `68704706…`, estado `35d29a8a…`, `.bin` `819a98fa…` (24.130.544 bytes), manifiesto `fd7e8f05…` y candidato calibrado `b10558a6…` intactos; backup `build/backup_endurecer_reticula_20261231/`.
- [x] App final instalada `2be6d4d8bf01c9639be97a440e298bb624e824a6677104b07397f7a25b1c5dad` (986.616 bytes); anteriores `d01e4b0b…` en `.viejo40-20261231` y `a61ecd39…` en `.viejo39-20261231`.
- [x] Reporte y `docs/ESTADO_ACTUAL.md` actualizados; fila nueva tras la de CORTES TRANSVERSALES Y ANTROPOMETRÍA 3D.

## Resultado y decisión

- **Aplicado:** las tres guardas de endurecimiento en `motor_reticula.c`: validación de límites de imagen en los puntos medios de `motor_reticula_build`, validación de `m->tris`/`body_index` en `raster_t3`, pares tipo 3 y autotest, y reserva dinámica de Moore `4*(w+h)+256` creciente hasta `w*h`.
- **Resultado:** A/B sin cambios (0 diferencias en 43 campos), selftest/tests/app RC0 y **50/50 cadenas completas sin 0xC0000374**. Las tres vías de acceso fuera de rango quedan cerradas; la lectura de `r->mask` sin límites y los índices sin validar eran riesgos reales del código, aunque no puedo demostrar que fueran la causa exclusiva del fallo intermitente, porque no fue reproducible de forma determinista. La evidencia es consistente con que el endurecimiento elimina el fallo observado.
- **Límite:** el fallo original se manifestó de forma intermitente (~1/30 cadenas directas) y no se capturó una pila; no hay ASan en este MinGW (`cannot find -lasan`). La causa exacta no está demostrada con trazador; el resultado se apoya en auditoría de índices, A/B sin cambios y 50 cadenas seguidas sin fallo.
- **Porcentaje de éxito de la pasada:** 7/7 comprobaciones definidas. T3 sigue NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; el IoU 0,760 sigue bajo 0,91.
- `docs/ESTADO_ACTUAL.md` actualizado: sí, fila final tras la de CORTES TRANSVERSALES Y ANTROPOMETRÍA 3D.

## Registro de alcance

- Capa PRODUCTO: endurecimiento de memoria de la retícula observada; no se cambia la base canónica.
- No se abandona ninguna parte del flujo; no se añaden referencias ni se cambia la base canónica.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
