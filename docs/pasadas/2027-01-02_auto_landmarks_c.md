# Reporte de pasada — 2027-01-02 — Integración del detector geométrico de 15 puntos (`trazo_auto_landmarks.h`)

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3` — app nativa / colocación automática de los 15 puntos de la foto.
- **Fase del PLAN_PRODUCTO:** `4` — comprobación externa e integración en la app nativa.
- **Historia de usuario / objetivo:** «Puedo abrir una foto, obtener los 15 puntos colocados automáticamente desde la silueta, revisarlos/corregirlos y seguir el flujo de medida».
- **Entrega verificable:** app instalada `BCF772E0…` con el detector geométrico como primera vía de `photo_auto_joints`, auto-colocación al abrir foto completa y botón explícito «Auto-detectar los 15 puntos»; si el detector falla o devuelve puntos incoherentes, se conserva la heurística de filas anterior.
- **Prueba de aceptación:** (1) sonda sintética con y sin brazos separados: 15 puntos dentro de imagen y entrepierna correcta; (2) sonda con foto real de referencia: detector devuelve 15 puntos, orientación L/R correcta y sin fuera de rango; (3) compilación GCC de la app sin errores; (4) autotest oculto de 54 fotogramas PASS en el binario instalado; (5) hash instalado verificado. La prueba de clic real en la ventana queda pendiente (CUA no disponible en esta sesión).
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** binario instalado y autotest interno RC0. La interacción manual con botón/ventana **no se ha podido verificar con CUA**; no se declara prueba de clic real.
- **Medidas de la base:** sin cambios. `measurement_fit=false`, T3 NO APROBADO, R7 0/368233. Esta pasada no usa ni desbloquea medidas de base.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 3/3 casos de sonda (2 sintéticos + 1 foto real) y autotest interno; clic real de GUI aparte, pendiente. Criterio: puntos dentro de imagen y coherencia básica; no se evalúa precisión anatómica contra ground truth.
- **Herramientas existentes que reutilizo:** `photo_load`, `photo_auto_joints`, `row_background`, `color_distance`, `photo_analyze`, `photo_reset_analysis`, `ui_button`, `app_toast` y el selftest nativo.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No. Es una mejora de la app sobre la foto de referencia; no toca la base T3 ni sus marcas.
- **Marcas 2D — prioridad y estado:** no aplica a esta pasada. R7 sigue 0/368233.
- **Resultado de la puerta:** `PASA` (alcance de producto: integración de colocación automática; prueba de clic real pendiente y así declarada). No se ejecutó `check_scope.py` para respetar la restricción vigente de no usar Python en esta pasada.

## Estado en una línea

`ENTREGABLE_PARCIAL_NO_APROBADO` — detector integrado en la app instalada y verificado por sondas GCC + selftest; falta clic real de GUI y mejora de casos con brazos/poses complejas.

## Pedido literal del usuario

> «Qué hace internamente este detector geométrico» + código `trazo_auto_landmarks.h` + instrucciones para engancharlo en `screens_photo.c` («Auto-colocar 15 puntos» o automático al abrir foto).

## Qué herramienta/producto mejora esta pasada

- Capacidades que faltan: colocación automática de los 15 puntos usando el detector geométrico aportado (componente mayor, perfiles de filas, cuello, hombros, entrepierna, piernas y brazos), en lugar de depender sólo de la heurística RowSpan.
- Opciones presentadas al usuario: el usuario ya indicó el código y el enganche; no se abrió otra línea de trabajo.
- Decisión: integrar el detector como primera vía de `photo_auto_joints`, con respaldo a la heurística anterior.

## Punto de partida

- Fase, capa y archivos afectados: `app/src/main/c/photo.c`, `app/src/main/c/screens_photo.c`; nuevo `app/src/main/c/trazo_auto_landmarks.h`.
- Escena/archivo base y versión: app `D29FFB6A…` (rendimiento ya publicado en `99adabc`); no se toca T3 ni el port de medidas.
- Estado en `docs/ESTADO_ACTUAL.md`: el detector aportado no estaba integrado; `photo_auto_joints` seguía siendo la heurística de filas.
- Bloqueo o intento anterior conocido que se evita: no mezclar con el port Python→C ni con cambios de mantenimiento/asíncrono revertidos.

## Cambio único

- **`app/src/main/c/trazo_auto_landmarks.h` (nuevo):**
  - Copia adaptada del detector aportado: máscara `0/1` o `0/255` (foreground `!=0`), componente conexa mayor, hasta **8** bloques por fila, cuello/hombros/cadera con selección del bloque más cercano al eje del cuerpo, y detección de entrepierna por seguimiento del centro del torso y hueco entre bloques anchos laterales.
  - Corrige el defecto del código original con brazos separados: ya no cuenta 3 bloques (brazo-torso-brazo) como dos piernas. Prueba sintética: `crotch=260` con y sin brazos.
  - Documenta la convención: el detector usa L=+X de pantalla; `PhotoRef`/T3 usan L=-X. `photo.c` intercambia los pares 3↔4, 5↔6, 7↔8, 9↔10, 11↔12, 13↔14.
- **`app/src/main/c/photo.c`:**
  - Incluye el header y construye una máscara binaria con `row_background`/`color_distance > 30²` (la app no tenía una `obs_mask` de persona).
  - Aplica cierre morfológico binario de radio 2 (une huecos de líneas/sombras de ropa sin puentear la separación entre piernas).
  - `photo_auto_joints` intenta primero `trazo_auto_detect_landmarks`; valida rango y coherencia (orden vertical, cuello cerca de cabeza, cadera no desproporcionada respecto a hombros). Si falla, usa la heurística de filas existente.
  - Copia los puntos normalizados a `p->joint` con el mapa L/R.
- **`app/src/main/c/screens_photo.c`:**
  - Al abrir una foto `PHOTO_FRAME_FULL`, auto-coloca y analiza; toast distinto si hubo auto-colocación.
  - En el panel avanzado, botón «Auto-detectar los 15 puntos» que llama a `photo_auto_joints`, `photo_analyze` y `photo_reset_analysis`, con toast de éxito/fallo.
- **No se toca:** el traductor Python de medidas, el port C de medidas ya publicado, `screens_modules.c`, `menu_modules.c`, ni los activos T3 protegidos. No se añadió ninguna llamada Python nueva.

## Verificación

### Sonda sintética (GCC directo, sin Python)

Código: `tests/photo/test_auto_landmarks.c` (versionado). Antes del arreglo, con brazos separados daba `crotch=205`; después:

```text
AUTO_TEST arms=0 ok=1 top=21 bot=460 neck=71 sh=96 crotch=260 split=1 armrows=0
AUTO_TEST_INVALID=0
AUTO_TEST arms=1 ok=1 top=21 bot=460 neck=71 sh=96 crotch=260 split=1 armrows=114
AUTO_TEST_INVALID=0
AUTO_TEST_PASS
```

### Sonda con foto real (GCC directo, sin Python)

Imagen: `docs/references/imagenes/referencia_rosa_combate.jpg` (render de referencia, no persona real; SHA-256 `CA88AB4E…`). Sonda: `tests/photo/test_photo_auto.c`; usa `photo_load` y `photo_auto_joints` de `photo.c`.

```text
PHOTO_AUTO ok=1 img=422x760
PHOTO_J 00 x=0.5794 y=0.0500 px=(244.5,38.0)
PHOTO_J 01 x=0.5355 y=0.1263 px=(226.0,96.0)
PHOTO_J 02 x=0.5628 y=0.1553 px=(237.5,118.0)
PHOTO_J 03 x=0.2498 y=0.2395 px=(105.4,182.0)
PHOTO_J 04 x=0.6388 y=0.2395 px=(269.6,182.0)
PHOTO_J 09 x=0.4336 y=0.4276 px=(183.0,325.0)
PHOTO_J 10 x=0.5735 y=0.4276 px=(242.0,325.0)
PHOTO_J 11 x=0.4450 y=0.6934 px=(187.8,527.0)
PHOTO_J 12 x=0.7035 y=0.6934 px=(296.9,527.0)
PHOTO_J 13 x=0.4789 y=0.9250 px=(202.1,703.0)
PHOTO_J 14 x=0.7576 y=0.9250 px=(319.7,703.0)
PHOTO_LR shoulders=OK hips=OK knees=OK ankles=OK elbows=OK wrists=OK
PHOTO_OUTSIDE=0
```

- El primer intento real (antes de los arreglos) dio cuello x=103.5 frente a cabeza x=235 y caderas x=141/177, por una máscara fragmentada y por elegir el bloque más ancho (brazo). Se corrigió con el cierre morfológico, la selección por proximidad y el seguimiento del centro del cuerpo.
- La comparación contra la heurística anterior en la misma foto mostró mejor cabeza/cuello (244.5/237.5 frente a 193.5/193.5) y tobillos (202/320 frente a 176/217).
- **Límite real:** en esta pose el brazo levantado no se rastrea hasta la cara; el detector coloca la muñeca a la altura de cadera. El código aportado no resuelve brazos doblados/levantados. Queda documentado y no se afirma precisión anatómica.
- La máscara depende de un fondo simple; fondos complejos pueden dar una segmentación mala. La puerta de coherencia reduce el riesgo de puntos absurdos, pero no sustituye una máscara semántica.

### App completa

- Compilación GCC directa de la app (59 archivos de objeto/recurso): `APP2_BUILD_RC=0`; sin avisos en `photo.c`, `trazo_auto_landmarks.h` ni `screens_photo.c`.
- Binario de build: `build/ATS_auto_landmarks2.exe` = `BCF772E0…` (1.109.467 B).
- Selftest del build: `selftest OK: 54 fotogramas, 1520x1000, 1520.0 dp`, RC0.
- App instalada: `dist/AvatarTrainingSuite.exe` = `BCF772E0CBE6BDEAD9AF3272789A174D44C293FD22FA330E1284C9D0F78D62D4`.
- Respaldo de la versión anterior: `dist/AvatarTrainingSuite.exe.viejo74-20270102` = `D29FFB6A1469E765870865B053C7E10D57FF2C5699EFC8C8AFF5CCC1BA40E42B`.
- Selftest del binario instalado: `selftest OK: 54 fotogramas, 1520x1000, 1520.0 dp`, RC0 (`build/selftest_auto_landmarks_installed.log`).
- **No verificado:** clic real con CUA de la ventana, botón o apertura de foto. La sesión mantiene el bloqueo conocido de captura (`WINDOW_CHANGED`); no se declara prueba de usuario nativa.

## Resultado y decisión

- **Aplicado y probado:** detector geométrico integrado en la build instalada, como primera vía de `photo_auto_joints`, con respaldo a la heurística anterior; auto-colocación al abrir foto completa y botón explícito; sondas sintética y real; selftest del binario instalado.
- **Pendiente:** clic real en la app (CUA); probar más fotos/poses, en especial brazos levantados y fondos complejos; no hay ground truth anatómico ni se validó R1–R6/R7.
- **Porcentaje de éxito medido:** 3/3 casos de sonda (2 sintéticos + 1 foto real) y autotest interno RC0; **0/1 prueba de clic real de GUI** (no ejecutada). Fallo crítico conocido: brazos levantados no rastreados.
- **Decisión de pulido o avance:** no se amplía más esta pasada; se documenta la limitación y se deja la prueba de clic real como siguiente verificación de producto. No se declara el flujo completo como aprobado.
- ¿Avanza la fase? Parcialmente: la colocación automática ya usa el detector en la app instalada, pero la puerta de prueba de usuario nativa sigue pendiente.
- Siguiente paso: verificar con clic real cuando CUA esté disponible y seguir con las piezas pendientes del port Python→C (sin mezclar con esta pasada).
- ¿Necesita revisión/aprobación del usuario? Sí, revisión visual de los puntos automáticos.
- `docs/ESTADO_ACTUAL.md` actualizado: sí.

## Registro de alcance

- Capa PRODUCTO: mejora directa de la pantalla de foto de la app nativa.
- Activo reutilizable: `trazo_auto_landmarks.h` y la máscara/primera vía de `photo_auto_joints`.
- ¿Se abandonó alguna parte necesaria del flujo? No. El respaldo de filas se conserva; el port de medidas y el resto de Python no se tocan.

## Protegidos / hashes

- `assets/models/base_t3/trazo_base_t3_v01_rigged.blend` — `D2D1D05D…` (intacto).
- `assets/models/motor/t3_modelo_motor_v1.bin` — `9BA9C4E4…` (intacto).
- `assets/models/motor/reticula_modelo_registro.bin` — `44802A0A…` (intacto).
- `dist/AvatarTrainingSuite.exe` — `BCF772E0…` (instalada en esta pasada).
- `docs/INFORME_LOCAL_T3_RGB.md` — modificado localmente de forma permanente; **no stageado ni commiteado**.
