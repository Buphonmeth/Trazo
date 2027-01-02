# Reporte de pasada — 2027-01-02 — Rastreo de brazos por cresta interior (DT + Dijkstra)

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3` — app nativa / colocación automática de los 15 puntos de la foto, bloque de codos y muñecas.
- **Fase del PLAN_PRODUCTO:** `4` — comprobación externa e integración en la app nativa.
- **Historia de usuario / objetivo:** «Puedo abrir una foto y que el detector coloque brazos levantados, abiertos en T o doblados hacia la cintura sin depender de heurísticas de bloques por fila».
- **Entrega verificable:** `trazo_auto_landmarks.h` con `trazo_arm_dt1d` y `trazo_track_single_arm_medial` integrados en el bloque #5 de `trazo_auto_detect_landmarks`; si el rastreador devuelve 0 por lado, se conserva el respaldo anterior. App instalada `E08CF4C7…`.
- **Prueba de aceptación:** (1) sonda directa del rastreador en T derecha, T izquierda, brazo levantado sobre la cabeza y sin brazos; (2) detector completo con T a ambos lados y brazo levantado; (3) foto real `referencia_rosa_combate.jpg` con ambos brazos rastreados; (4) compilación GCC de la app; (5) selftest de 54 fotogramas PASS en la app instalada; (6) hash verificado. El clic real de ventana/botón sigue pendiente (CUA no disponible).
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** binario instalado y autotest interno RC0. La interacción manual con ventana/botón **no se ha podido verificar con CUA**.
- **Medidas de la base:** sin cambios. `measurement_fit=false`, T3 NO APROBADO, R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 4/4 casos directos del rastreador (T derecha, T izquierda, levantado, sin brazos) y 1/1 foto real; los casos de detector completo se registran como observación. Criterio: muñeca en la rama lateral esperada y respaldo cuando no hay brazo.
- **Herramientas existentes que reutilizo:** `trazo_auto_landmarks.h`, `photo_auto_joints`, `photo_analyze`, el detector de 15 puntos y el selftest nativo.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No.
- **Marcas 2D — prioridad y estado:** no aplica. R7 0/368233.
- **Resultado de la puerta:** `PASA` para la integración del módulo de brazos con las pruebas declaradas; prueba de clic real pendiente. No se ejecutó `check_scope.py` por la restricción vigente de no usar Python en esta pasada.

## Estado en una línea

`ENTREGABLE_PARCIAL_NO_APROBADO` — brazos por cresta interior integrados y verificados por sondas + selftest; falta clic real de GUI y validación con más fotos/poses.

## Pedido literal del usuario

> Módulo geométrico en C puro «listo para añadir a trazo_auto_landmarks.h (reemplazando o complementando el bloque #5 Codos y Muñecas) sin añadir dependencias externas ni IA», con rastreo por cresta interior (DT), Dijkstra desde cada hombro y codo por máxima distancia perpendicular, para brazos levantados, abiertos o doblados en la cintura.

## Cambio único

- **`app/src/main/c/trazo_auto_landmarks.h`:**
  - Añadidas `trazo_arm_dt1d` (transformada de distancia 1D) y `trazo_track_single_arm_medial` (distancia interior + Dijkstra geodésico + codo por máxima perpendicular).
  - El bloque #5 llama al rastreador para `side=+1` y `side=-1`; si devuelve 0, conserva el respaldo por bloques y brazos al costado.
  - **Adaptaciones respecto al código aportado:**
    1. La búsqueda incluye desde la parte superior de la máscara (`y0=0`), no sólo desde `y_neck`, para alcanzar brazos por encima de la cabeza.
    2. El bloque central se identifica por una banda de media anchura `0.10 * body_H` alrededor del eje del cuello (`axis_cx`); no se bloquea el bloque entero cuando el brazo está fusionado al hombro. Pared, siembra, banda y extremo usan el mismo eje.
    3. Se añadió una banda de paso alrededor del hombro (8 % arriba, 15 % abajo de `sh_y`) para entrar en la rama del brazo sin recorrer el torso.
    4. El heap usa `decrease-key` con posición por píxel (una entrada por píxel). Se corrigió además una sombra de variable en la macro `HEAP_UP(hi)` que producía `int hi = (hi);` (comportamiento indefinido y fallo de acceso en `-O2`).
    5. La longitud del brazo se mide por el camino geodésico, no por la cuerda hombro–mano; así un brazo doblado con la mano cerca del hombro no se rechaza.
    6. Para brazos levantados, el puño de una manga colgante puede ser el punto más lejano. Si hay una rama lateral con recorrido propio por encima del hombro, se elige su extremo alto como mano (umbral reducido a 0.05·H); si no, se usa el extremo geodésico más lejano (umbral 0.22·H).
    7. Si el hombro calculado por el detector cae dentro del bloque del torso (p. ej. brazos en T, donde el bloque de hombros incluye los brazos) y no hay rama lateral por encima, la siembra se recoloca al borde interior de la banda central.
  - El fallback anterior (bloques por fila y brazos al costado) se conserva íntegro.
- **No se toca:** `photo.c` (la máscara y la puerta de coherencia de la pasada anterior siguen igual), `screens_photo.c`, el traductor Python, el port de medidas, ni la base T3. El informe local `docs/INFORME_LOCAL_T3_RGB.md` no se commitea.

## Verificación

### Sonda directa del rastreador (GCC, sin Python)

Código: `tests/photo/test_arm_track.c` (versionado; instrucciones de compilación en `tests/photo/README.md`).

```text
ARM_CASE T_right ok=1 elbow=(259.5,120.0) wrist=(319.0,135.0)
ARM_CASE T_left  ok=1 elbow=(60.0,120.0)  wrist=(0.0,135.0)
ARM_CASE raised_right ok=1 elbow=(210.0,62.5) wrist=(220.0,20.0)
ARM_CASE no_arms ok=0 elbow=(0.0,0.0) wrist=(0.0,0.0)
ARM_TRACK_PASS fails=0
```

- T derecha e izquierda acaban en el extremo lateral del brazo.
- Brazo levantado: muñeca en y=20, por encima de la cabeza sintética.
- Sin brazos: el rastreador devuelve 0 y no inventa una rama lateral.

### Detector completo sobre las mismas siluetas

```text
DETECTOR_CASE T_right ok=1 elbowR=(305.2,122.5) wristR=(319.0,135.0)
DETECTOR_CASE T_both  ok=1 elbowR=(296.9,122.5) elbowL=(22.1,122.5) wristR=(319.0,135.0) wristL=(0.0,135.0)
DETECTOR_CASE raised_right ok=1 elbowR=(213.2,58.0) wristR=(220.0,20.0)
DETECTOR_CASE no_arms ok=1 ... (respaldo; sin brazos reales)
```

- Con ambos brazos en T, el detector sigue las dos ramas y coloca las muñecas en los extremos.
- En `no_arms`, el detector completo sigue devolviendo 15 puntos mediante el respaldo; el rastreador directo no encontró rama de brazo.

### Foto real (sonda `photo_load` + `photo_auto_joints`)

Imagen: `docs/references/imagenes/referencia_rosa_combate.jpg` (render de referencia; SHA-256 `CA88AB4E…`), 422×760. Sonda `tests/photo/test_photo_auto.c`, ejecutada como `build/test_photo_auto.exe`:

```text
PHOTO_AUTO ok=1 img=422x760
PHOTO_J 05 x=0.2730 y=0.1888 px=(115.2,143.5)   codo L
PHOTO_J 06 x=0.7092 y=0.3500 px=(299.3,266.0)   codo R
PHOTO_J 07 x=0.2962 y=0.1382 px=(125.0,105.0)   muñeca L
PHOTO_J 08 x=0.7796 y=0.4605 px=(329.0,350.0)   muñeca R
PHOTO_LR shoulders=OK hips=OK knees=OK ankles=OK elbows=OK wrists=OK
PHOTO_OUTSIDE=0
```

- La muñeca izquierda (levantada, junto a la cara) pasa de la altura de cadera del respaldo a (125,105).
- La muñeca derecha (brazo bajo) queda en (329,350), en el puño visible.
- El codo derecho queda en (299,266) y el izquierdo en (115,143).
- **Límite:** la manga colgante del brazo levantado sigue siendo un caso difícil; la selección del extremo alto es una heurística. Si la mano toca el torso/cabeza o el brazo queda completamente pegado, el rastreador puede devolver 0 y se usa el respaldo (que puede ser impreciso).

### App completa

- Compilación GCC directa de la app (59 archivos de objeto/recurso): `APP_BUILD_RC=0`; sin avisos en `trazo_auto_landmarks.h`, `photo.c` ni `screens_photo.c`.
- Binario de build: `build/ATS_arm_crest.exe` = `E08CF4C7…` (1.116.254 B).
- Selftest del build: `selftest OK: 54 fotogramas, 1520x1000, 1520.0 dp`, RC0.
- App instalada: `dist/AvatarTrainingSuite.exe` = `E08CF4C7500541540C6E11F5DB866C9CFD31BFB8F56398AFA41D24A3BE11A0E2`.
- Respaldo de la versión anterior: `dist/AvatarTrainingSuite.exe.viejo75-20270102` = `BCF772E0CBE6BDEAD9AF3272789A174D44C293FD22FA330E1284C9D0F78D62D4`.
- Selftest del binario instalado: `selftest OK: 54 fotogramas, 1520x1000, 1520.0 dp`, RC0 (`build/selftest_arm_crest_installed.log`).
- **No verificado:** clic real con CUA de la ventana o del botón; no se cambió el flujo de UI en esta pasada.

## Resultado y decisión

- **Aplicado y probado:** módulo de brazos por cresta interior integrado en el header y en la app instalada; T derecha/izquierda, T con ambos brazos, brazo levantado sobre la cabeza, sin brazos y foto real con brazo levantado + brazo bajo; selftest del binario instalado.
- **Pendiente:** clic real de GUI; validación con más fotos reales, ropa colgante, manos tocando torso/cabeza y cuerpos con torso más ancho que 20 % de la altura; no hay ground truth anatómico ni se validó R1–R6/R7.
- **Porcentaje de éxito medido:** 4/4 casos directos del rastreador + 1/1 foto real con ambos brazos rastreados; 0/1 prueba de clic real de GUI (no ejecutada). Los casos de detector completo son observación, no aserción automática salvo la sonda directa.
- **Decisión de pulido o avance:** se cierra esta pasada con la mejora y se deja la prueba de clic real y la validación con más poses como siguiente paso. No se declara el flujo completo como aprobado.
- ¿Avanza la fase? Parcialmente: el bloque de brazos ya usa el rastreo por cresta en la app instalada; la puerta de usuario nativa sigue pendiente.
- Siguiente paso: probar con CUA cuando esté disponible y ampliar casos reales; no mezclar con el port Python→C.
- ¿Necesita revisión/aprobación del usuario? Sí, revisión visual de los puntos automáticos.
- `docs/ESTADO_ACTUAL.md` actualizado: sí.

## Registro de alcance

- Capa PRODUCTO: mejora del bloque de brazos del detector automático de la pantalla de foto.
- Activo reutilizable: `trazo_arm_dt1d` y `trazo_track_single_arm_medial` dentro de `trazo_auto_landmarks.h`, más la conexión con el respaldo existente.
- ¿Se abandonó alguna parte necesaria del flujo? No. El respaldo previo se conserva; no se toca el port de medidas ni Python.

## Protegidos / hashes

- `assets/models/base_t3/trazo_base_t3_v01_rigged.blend` — `D2D1D05D…` (intacto).
- `assets/models/motor/t3_modelo_motor_v1.bin` — `9BA9C4E4…` (intacto).
- `assets/models/motor/reticula_modelo_registro.bin` — `44802A0A…` (intacto).
- `dist/AvatarTrainingSuite.exe` — `E08CF4C7…` (instalada en esta pasada).
- `docs/INFORME_LOCAL_T3_RGB.md` — modificado localmente de forma permanente; **no stageado ni commiteado**.
