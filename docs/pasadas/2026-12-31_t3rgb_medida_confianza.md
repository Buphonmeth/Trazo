# Reporte — 2026-12-31 — medida por triángulo: confianza, visibilidad y validación

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — mejorar la salida descriptiva de la pieza de medida por triángulo para alimentar la inferencia/validación con confianza y trazabilidad.
- **Fase del PLAN_PRODUCTO:** `4` — pose, export y comprobación externa.
- **Historia de usuario:** «@triangulos.txt @triangulos2.txt aqui hay unas mejoras para que revises y apliques».
- **Entrega verificable:** portar a `motor_medida_triangulos.c/.h` las mejoras compatibles de los archivos entregados: esquema `/2`, `in_obs_mask` y `confidence` por triángulo T3, `confidence` en el triángulo observado, `n_invalid_inputs`, validación robusta de finitos/geometría/índices/baricéntricas, deduplicación conservando el menor error, CSV con confianza y baricéntricas, creación recursiva de carpetas y salvaguarda de todos los campos de limitaciones del JSON. El archivo `.c` recibido está truncado en el autotest (línea 755), por lo que no se sustituye a ciegas: se porta sobre el módulo completo actual y se conserva/amplía su autotest.
- **Prueba de aceptación:** (1) compilación RC0; (2) `MOTOR_MEDIDA_TRIANGULOS_PASS` y selftest nativo pasan; (3) el test sintético conserva los conteos y la precisión esperados; (4) las confianzas están en 0..1, la máscara observada se registra y no hay entradas inválidas en el caso sintético; (5) los CSV y el JSON nuevos se escriben completos, con esquema `/2` y columnas nuevas; (6) candidato/estado/motor de pose intactos. 6/6 casos definidos antes de editar.
- **Prueba en la app nativa:** selftest de consola y pruebas nativas; no hará falta CUA ni clic para este cambio de módulo.
- **Método de medición:** comparación línea a línea del módulo actual y los archivos entregados; autotest sintético existente; comprobación de encabezados y filas de salida; selftest completo.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; candidato y estado intactos.
- **Herramientas existentes que reutilizo:** `motor_medida_triangulos.c/.h`, `motor_reticula.c`, `motor_t3.c`, autotest sintético, `build_win.py`, selftest y pruebas de núcleo.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No aplica: PRODUCTO.
- **Integración en el generador (obligatoria si BASE_ANATOMICA):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si BASE_ANATOMICA):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO`

## Pedido literal del usuario

> @C:\Users\Jesus\Desktop\triangulos.txt @C:\Users\Jesus\Desktop\triangulos2.txt aqui hay unas mejoras para que revises y apliques

## Qué herramienta/producto mejora esta pasada

La medida por triángulo ya describe lados, ángulos, áreas, correspondencias y desplazamientos, pero no publica una confianza por triángulo ni si el centroide T3 cae en la máscara observada; tampoco valida de forma uniforme todos los índices, NaN y geometrías mapeadas. Los archivos entregados proponen cubrir esas carencias y expulsar las baricéntricas a CSV. Es una mejora de contrato de salida, no una nueva dosis ni una validación clínica.

## Punto de partida

- `motor_medida_triangulos.c` actual: 611 líneas, schema `/1`, sin `confidence`, sin `in_obs_mask`, sin `n_invalid_inputs`, sin baricéntricas en CSV; salida JSON con `methods` y `limits`.
- `motor_medida_triangulos.h` actual: 115 líneas; el entregado: 91 líneas y esquema `/2`.
- `triangulos2.txt` termina en la línea 755 con `med_render_synth(&m, body, px, img, w,` dentro del autotest: falta el cierre y el resto de la prueba. No es un archivo compilable.
- La entrega también añade comprobaciones de finitos, `med_geom_ok`, validación de índices y deduplicación por menor error, y cambia la escritura a rutas portables con creación recursiva de carpeta.

## Cambio único

- Se porta el bloque de implementación válido de los archivos entregados sobre el módulo completo actual, ampliando la documentación del header y conservando los campos de limitaciones del JSON.
- No se copia el autotest truncado; se mantiene el autotest completo actual y se le añaden comprobaciones de confianza/máscara/invalid_inputs. Los resultados esperados del banco sintético se registran antes y después.
- No se toca el solver de pose, la retícula, la inferencia de morfos, la UI ni los archivos canónicos.

## Verificación

### Si PRODUCTO
- [x] Compilación RC0: selftest RC0, app RC0 y `--tests` en `TODO OK`, sin advertencias en la unidad modificada.
- [x] `MOTOR_MEDIDA_TRIANGULOS_PASS` y selftest nativo: `MOTOR_MEDIDA_TRIANGULOS_PASS`, `MOTOR_T3_PASS`, `MOTOR_INFERENCIA_MORFOS_PASS` y `selftest OK: 54 fotogramas, 1520x1000, 1520.0 dp`.
- [x] Conteos y precisión sintéticos sin regresión: antes `t3=14020 t3_boundary=2235 t3_boundary_v=1730 obs=938 obs_eval=929 flips=0 reproj_max=0.000107 t3_disp_mean=0.7500 t3_disp_max=2.1394 obs_disp_mean=3.9489 bad_geom=0`; después exactamente lo mismo y `invalid_inputs=0`.
- [x] Confianza 0..1, máscara observada e `invalid_inputs` verificados: T3 `t3_mask_in=13717`, `t3_mask_out=303`, `conf_bad=0`, `obs_conf_bad=0`; CSV T3 con confianza 0,35–1,00, observado 0–1; el autotest falla si alguna confianza sale de ese rango, si hay inválidos o si no hay centroides dentro de la máscara.
- [x] CSV/JSON con esquema `/2` y columnas nuevas: `medida_t3_triangulos_c.csv` 34 columnas × 14.020 filas (antes 32); `medida_observada_triangulos_c.csv` 58 × 938 (antes 48); 0 filas con ancho incorrecto. T3 añade `in_obs_mask,confidence`; observado añade `confidence` y las 9 baricéntricas `bary*`. JSON con `schema: trazo.medida_triangulos_c/2`, `invalid_inputs: 0`, `methods` y `limits` conservados.
- [x] Candidato y estado intactos: `68704706…` y `35d29a8a…`; `motor_t3.c` `093d986e…`, `motor_reticula.c` `5b7ab4db…` y `screens_photo.c` `e6da74ce…` sin cambios.

### Si BASE_ANATOMICA
- No aplica.

Capturas, rutas y valores medidos (no solo impresiones):

- Antes: `.c` de 611 líneas y 31.321 bytes; `.h` con schema `/1`; sin `confidence`, `in_obs_mask` ni `n_invalid_inputs`; 32 columnas en T3 y 48 en observado; `_mkdir` no recursivo y sin error de retorno comprobado.
- Después: `motor_medida_triangulos.c` `9bb493b2…` (37.748 bytes) y `.h` `4ff8749f…` (6.301 bytes). Se incorporan `med_finite2/3`, `med_mkdir_recursive`, `med_tri_verts_valid`, `med_geom_ok`, retornos validados en `med_tri2/3`, `med_bary` con umbral relativo, contabilización de entradas inválidas, deduplicación de pares tipo 1/3 conservando el menor error, `in_obs_mask`/`confidence` en T3 y `confidence` en observados, CSV ampliados y JSON `/2` con `invalid_inputs`.
- `triangulos2.txt` está truncado en la línea 755 (`med_render_synth(...` a medias): no se copió su autotest incompleto. Se conservó el autotest completo actual, se reutilizó `med_render_synth` y se le añadieron comprobaciones de confianza, máscara e inválidos.
- Regresión o fallo residual: la confianza es una heurística provisional sin calibrar; `in_obs_mask` solo evalúa el centroide en la máscara observada, no la oclusión por triángulo ni un z-buffer fotográfico. Las baricéntricas tomadas de `MotorReticula` pueden quedar levemente fuera de [0,1] dentro de la tolerancia de 0,05 (en el banco: mínimo −0,038, máximo 1,012); es el contrato tolerado del par de correspondencia, pendiente de validar en foto real.

## Resultado y decisión

- Qué queda aplicado y pendiente: módulo de medida actualizado y app instalada `22ad5733…` (941.484 bytes), anterior `14946d99…` en `.viejo29-20261231`. Pendiente: validar la confianza y las baricéntricas con una foto real, y decidir si la confianza se usa como peso en la inferencia regularizada.
- **Porcentaje de éxito medido:** 6/6 comprobaciones definidas; `MOTOR_MEDIDA_TRIANGULOS_PASS` y `build_win.py --tests` en `TODO OK`. Sin regresión en los conteos, reproyección, flips ni geometría del banco sintético.
- **Decisión de pulido o avance:** se aplica el port compatible y se cierra la mejora de contrato; no se copia el archivo truncado ni se fuerza el uso de confianza en la inferencia. T3 sigue NO APROBADO.
- ¿Avanza la fase? no: sigue la fase 4; `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- Siguiente paso: usar la salida `/2` en la siguiente pasada de inferencia/validación y comprobar la confianza en una foto real.
- ¿Necesita revisión/aprobación del usuario? Sí para aceptar el contrato `/2`.
- `docs/ESTADO_ACTUAL.md` actualizado: sí, fila nueva tras el botón único.

## Registro de alcance

- Capa PRODUCTO: mejora del contrato de salida de una pieza existente; no es desviación.
- Capacidad disponible: confianza y visibilidad por triángulo para revisar la medición; no valida R1–R6/R7 ni aprueba T3.
- No se abandona ninguna parte del flujo; no se añaden referencias ni se cambia la base.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
