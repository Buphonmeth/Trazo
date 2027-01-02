# Reporte de pasada — 2027-01-02 — T3-RGB: horneador UV C puro para R7 (`trazo_r7_bake_uv.h`)

> **CORRECCIÓN POSTERIOR (2027-01-02).** Este reporte presentaba la cabecera como «integrada» y la puerta como «PASA». No es correcto: `trazo_r7_bake_uv.h` es una cabecera aislada, no incluida ni llamada por ningún `.c` de la app (solo la incluye `trazo_r7_sym_uv.h`, que tampoco tiene llamador). No se ejecutó sobre ref04 ni produjo marcas R7. La prueba de humo es real, pero solo valida el núcleo en aislamiento. Estado real: **NO INTEGRADO EN APP / `PROTOTIPO_EXTERNO_NO_INTEGRADO / NO_SUFICIENTE_PRODUCTO`; R7 0/368233; T3 NO APROBADO.** Los datos originales se conservan como registro de la sonda, no como evidencia de integración.

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama T3-RGB; horneado UV para R7/C10.
- **Fase del PLAN_PRODUCTO:** `4` — comprobación externa.
- **Historia de usuario / objetivo:** el usuario aportó un horneador C puro que valida el atlas TZUV, construye el z-buffer de la malla poseada, proyecta los triángulos de cuerpo al atlas UV, escribe píxeles de la capa RGBA recortada y contabiliza cobertura/atención para R7 (incluida una segunda pasada de borde a radio 2 px).
- **Entrega verificable:** cabecera `app/src/main/c/trazo_r7_bake_uv.h` con `trazo_r7_bake_layer_to_uv`, `trazo_r7_build_zbuf` y `TrazoR7BakeStats`; sonda C aislada en `build/` (no versionada) que la ejecuta sobre foto/pose/atlas de prueba; logs. **No hay integración en la app.**
- **Criterios técnicos de humo definidos por el agente (no son la aceptación de producto):** (1) compila con GCC sin errores; (2) valida `magic TZUV`, `n_tris` y `n_kept_verts` contra `MotorT3`; (3) calcula profundidad correcta para el z-buffer y no usa el valor de retorno inexistente de `motor_t3_pose_project`; (4) ejecuta UV→foto→z-buffer y escribe en el atlas; (5) mantiene la contabilidad `input = direct + seam + unattended` y separa `strict_unattended_px`; (6) no toca el modelo, atlas ni R7. **6/6 en sonda aislada; la puerta de producto NO se cumple** y el horneado real de ref04 queda pendiente por falta de pose/cámara T3 alineadas.
- **Prueba en la app nativa:** **NO REALIZADA.** No se modificó la app y ningún `.c` de la app incluye la cabecera. La sonda corre en C con GCC directo.
- **Método:** GCC directo, sin Python. Sonda con `build/time_huge_titis.bmp` (507×760), sus 15 puntos, bin T3 y atlas `build/c8c9_test/trazo_uv_atlas_t3.bin` (éste sí exportado desde el candidato). **No es la foto de R7**: se usa una máscara alpha artificial 255 en todo el recuadro para ejercitar el código.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 históricos retirados; R7 **0/368233**; ninguna base aprobada.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No.
- **Integración en el generador:** **no integrado.** La cabecera es reutilizable por un flujo que tenga una pose T3 alineada con ref04 y el atlas TZUV, pero hoy no tiene llamador en la app; el llamador tendría que aportar la capa RGBA recortada y los acumuladores multi-pose.
- **Marcas 2D — prioridad y estado:** no se horneó ref04; R7 sigue 0/368233.
- **Resultado de la puerta:** **NO PASA como PRODUCTO:** sin prueba en la app nativa; `PROTOTIPO_EXTERNO_NO_INTEGRADO / NO_SUFICIENTE_PRODUCTO`. 6/6 solo en sonda aislada; no es aprobación de R7. No se ejecutó `tools/check_scope.py` por la prohibición de Python externo.

## Estado en una línea

`NO INTEGRADO EN APP / NO SUFICIENTE PRODUCTO` — cabecera C aislada que compila y pasa una sonda de humo; ningún llamador en la app; horneado real de ref04 bloqueado por falta de pose/cámara T3 alineadas y de auditoría de cobertura.

## Pedido literal del usuario

> Aquí tienes el proyectador/horneador UV en C puro (trazo_r7_bake_uv.h), construido sobre tu contrato binario TZUV … [valida atlas, construye z-buffer, rasteriza UV inverso, contabiliza direct/seam/unattended y cobertura C10].

## Cambio único

- **`app/src/main/c/trazo_r7_bake_uv.h`**:
  - Valida la cabecera TZUV (`magic`, versión 1, `n_tris == m->n_tris`, `n_kept_verts == m->n_kept`) y los límites de `cfg`/imagen.
  - **Corrección**: `motor_t3_pose_project` no devuelve profundidad; se proyecta xy y se calcula `proj_z[i] = dot(body_posed[i], cam_forward_normalizado)`. El z-buffer usa la menor `z` (superficie más cercana) y el test de oclusión `iz > zbuf + z_eps_m`.
  - Construye el z-buffer de 26.756 triángulos de cuerpo con `recs[ti].flags & 1`, rasteriza el dominio UV de los triángulos con flags 3, interpola posición/normal y comprueba cara visible (`-dot(normal, cam_forward) >= min_facing_cos`), encuadre, máscara alpha y oclusión.
  - Escribe RGB/alpha en `io_uv_atlas_rgba` y marca `io_uv_filled_mask`; no borra lo acumulado de llamadas anteriores (multi-pose).
  - Estadísticas `input_fg_px`, `attended_direct_px`, `attended_seam_px`, `unattended_px`, **`strict_unattended_px`**, texeles UV totales/llenados y `uv_body_coverage_pct`.
  - **Corrección de honestidad**: los píxeles de la pasada de borde (<=2 px de un impacto directo) se cuentan en `attended_seam_px`, pero **no se escriben en el atlas** y no se consideran atendidos estrictos. R7 estricto debe usar `strict_unattended_px = input_fg_px - attended_direct_px`; no se declara R7 cumplida por `unattended_px==0`.
  - `uv_body_coverage_pct` es cobertura de texels del **cuerpo completo** en el atlas, no cobertura de las 368.233 marcas; se mantiene como diagnóstico y no sustituye C10/R7.
- **No se toca:** `MotorT3`, atlas TZUV, modelo/bin, manifiesto, registro, candidato ni app. No se horneó ref04.

## Verificación

- **Compilación (GCC directo, RC0):** sonda `build/test_r7_bake.c` + `motor_t3.c` + `image.c` + `platform_win32.c`; sin errores. Log `build/r7_bake_test/build.log`.
- **Ejecución de humo (RC0):**

```text
BAKE_SMOKE rc=0 ok=1 pose_ok=1 cam3d=1 input=385320 direct=110568 seam=21789 unattended=252963 strict_unattended=274752 body_uv_total=654450 filled=228516 coverage=34.9173% sum_ok=1
```

  Log: `build/r7_bake_test/run.log`.
  - `input = direct + seam + unattended` se cumple (`sum_ok=1`).
  - `strict_unattended_px=274752` = `385320 − 110568`.
  - El atlas TZUV se cargó y sus conteos (36.972 / 13.380) coincidieron con el MotorT3.
- **Naturaleza de la prueba:** foto `time_huge_titis.bmp` con pose T3 de ese caso, crop = imagen completa 507×760 con alpha artificial 255 y atlas de 1024×1024. Sirve para validar el código; **no** mide R7, no usa ref04 ni su recorte y no puede usarse como C10 real. La cobertura 34,9 % de texels del cuerpo no es cobertura de las marcas R7.
- **Activos:** el header nuevo no cambia bin/manifiesto/registro/candidato ni la app (`5D211EF5…`).

**Cumplimiento:** 6/6 de los casos técnicos definidos para la sonda de humo. **No es cumplimiento de la puerta de producto ni de R7**: no hay integración en la app; R7 queda en 0/368233.

## Bloqueo para el horneado real de R7

1. **Falta una pose/cámara de T3 alineada con `04_sentada_frontal_brazos_abajo.jpg`.** La pose disponible en la sonda es la de `time_huge_titis.bmp`; no existe en el bin/candidato actual un `MotorT3Pose` guardado para ref04. Se necesita un `MotorT3Pose` (cam_3d=1) obtenido con los 15 puntos de ref04 y, si procede, refinar la pose; sin ello el z-buffer y la proyección no corresponden a la foto de R7.
2. **La capa R7 real** es `docs/references/ref04_lower_marks_r7/ref04_lower_marks_r7_rgba.png` (920×521, crop [0,850,920,521], 368.233 px foreground); la sonda usó otra imagen artificial.
3. **C10/R7 estrictos:** tras hornear hay que verificar los 368.233 píxeles de la capa real con `strict_unattended_px` y auditoría por grupo/UV, no sustituirlos por la cobertura de texels del cuerpo ni por `attended_seam_px`. Las partes ocultas de ref04 tendrían que complementarse con otras poses si se exige el inventario completo.
4. **Auditor:** `tools/trazo_marks_v2.py` todavía espera una imagen de marcas transferida para su C9 de cobertura; el atlas TZUV estructural ya existe, pero la integración del lector del atlas y la verificación del render/cobertura reales quedan pendientes.

## Evidencia

- Cabecera: `app/src/main/c/trazo_r7_bake_uv.h` SHA-256 `2DC2BAAF…`.
- Sonda: `build/test_r7_bake.c`, ejecutable `build/r7_bake_test/test_r7_bake.exe`; logs `build/r7_bake_test/build.log`, `build/r7_bake_test/run.log`.
- Atlas usado en la sonda: `build/c8c9_test/trazo_uv_atlas_t3.bin` (SHA `699889C4…`, FNV de triángulos `0x60ed6595373f5501`).

## Registro de alcance

- Evidencia de núcleo (no integrada en app): módulo C de horneado UV multi-pose con validación TZUV, oclusión y contabilidad exacta.
- Activo candidato, no integrado: `trazo_r7_bake_layer_to_uv`; estadísticas separadas direct/seam/strict y cobertura de texels UV.
- Integración real: **NO**; ningún `.c` de la app incluye la cabecera y no hay llamador.
- ¿Se abandonó alguna parte necesaria del flujo? No; el horneado real de ref04 requiere la pose/cámara T3 de ref04 y la verificación posterior, y falta conectar la cabecera a la app.
