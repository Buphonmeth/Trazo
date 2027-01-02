# Reporte de pasada — 2027-01-01 — Diagnóstico de IoU: centroides, cajas y recorte

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T10` — ampliación de diagnóstico solicitada por el usuario. No cambia el solver, el `mask_iou` ni las puertas.
- **Fase del PLAN_PRODUCTO:** `2` — capacidad editable/integrada en desarrollo.
- **Historia de usuario / objetivo anatómico:** «Quiero saber si el T3 sobrante es un problema de grosor/escala o de brazos/cabeza mal alineados o recortados, y si los pies fuera de cuadro están inflando el denominador del IoU.»
- **Entrega verificable:** por sección, centroide observado, centroide T3, desplazamiento 2D y cajas envolventes; por máscara, caja global y contacto con los cuatro bordes; confirmación de que la silueta T3 ya se rasteriza dentro del encuadre.
- **Prueba de aceptación:** los centroides y cajas deben ser coherentes con píxeles; las sumas de máscara deben seguir iguales; la foto actual debe generar el JSON/CSV actualizado; debe confirmarse si T3 se recorta al encuadre y si los pies quedan fuera; no deben cambiar IoU, umbrales, solver 4A/4B ni R1–R6; build, `--tests` y selftest deben pasar. Clic nativo pendiente.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** harness C de la pantalla Foto y archivos automáticos escritos por la app. Clic real pendiente, sin CUA.
- **Método de medición de precisión (obligatorio si `BASE_ANATOMICA`):** no aplica; es diagnóstico de máscaras ya calculadas.
- **Medidas de la base (obligatoria si `PRODUCTO`):** R1–R6 no validados, R7 0/368233, `measurement_fit=false`, T3 NO APROBADO.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6 casos:
  1. Centroides observado/T3, diferencia y distancia por sección.
  2. Cajas envolventes por sección, caja global y contacto con bordes de imagen.
  3. Global de máscaras e IoU siguen igual que antes; el T3 se rasteriza dentro de `w×h`.
  4. Diagnóstico de la foto actual, incluyendo pies fuera de cuadro.
  5. Sin cambios de IoU, umbrales, 4A/4B, R1–R6; build, `--tests` y selftest PASS.
  6. Clic real nativo.
  Se espera 5/6 sin CUA; el 6 queda pendiente.
- **Herramientas existentes que reutilizo:** `motor_reticula_iou_regions`, `motor_t3_render_silhouette`, `photo_write_iou_regions`, `motor_reticula_section_of`, `g_reticula.mask`, `g_rc_joints` y `build_win.py`.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No.
- **Integración en el generador (obligatoria si `BASE_ANATOMICA`):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si `BASE_ANATOMICA`):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO — DIAGNÓSTICO DE IoU: SEPARAR GROSOR/ESCALA DE POSICIÓN Y RECORTE`

## Pedido literal del usuario

> «1. Diferenciar “T3 gordo” vs. “Brazos/cabeza mal alineados o recortados” […] 2. Verificación rápida antes de tocar el solver: Separa error de grosor vs. error de posición (centroide): Compara el centroide 2D de cada sección T3 frente al centroide de la máscara observada en esa región […] Revisa el bounding box vertical de la máscara: Si los pies están recortados en el borde inferior de la imagen, recorta o enmascara también la proyección T3 por debajo de Y_max de la imagen…»

## Punto de partida

- `IOU_REGIONES.json` actual da IoU global 0,555261 y desglose por secciones, pero no centroides ni cajas.
- La silueta T3 que alimenta `mask_iou` se rasteriza con `motor_t3_render_silhouette(m, pose, w, h, ...)`, por lo que los píxeles T3 fuera de la imagen no se cuentan en el denominador; falta dejarlo explícito y comprobar el recorte observado/T3.
- En la foto actual los pies tienen 0 px observados y 0 px T3; el borde inferior de la máscara está en y≈759. Falta confirmar si ambas máscaras tocan el borde y si eso puede afectar a la pose/escala.

## Cambio único

- Se amplía `MotorReticulaIouRegion` con:
  - `observed_cx/cy`, `t3_cx/cy`, `centroid_dx/dy`, `centroid_distance_px`.
  - Cajas `observed_x0/y0/x1/y1`, `t3_x0/y0/x1/y1` por sección.
- `motor_reticula_iou_regions` acumula sumas de x∈[0.5, w-0.5], y∈[0.5, h-0.5] y cajas; en secciones vacías deja caja inválida `-1`.
- `photo_write_iou_regions` añade al JSON y CSV los centroides, cajas, flags de contacto con los bordes y confirmación de que la silueta T3 se limita a `w×h`.
- No se toca el cálculo de `mask_iou` ni el solver. No se cambian umbrales ni R1–R6.
- Copia de seguridad en `build/backup_iou_centroides_20270101/`.

## Verificación

- **C1 PASA — centroides y cajas por sección.** `MotorReticulaIouRegion` incorpora `observed_cx/cy`, `t3_cx/cy`, `centroid_dx/dy`, `centroid_distance_px` y las cajas `observed_x0/y0/x1/y1`, `t3_x0/y0/x1/y1`. `motor_reticula_iou_regions` calcula los centroides con los centros de píxel y deja cajas vacías en `-1`. El JSON/CSV automático se amplía y sube a esquema `trazo.iou_regiones/2`.
- **C2 PASA — no se altera el global.** En la foto actual siguen `observed_px=80902`, `t3_px=132965`, `intersection_px=76355` y `union_px=137512`, con `mask_iou=global_iou=0,555261`. El selftest sintético sigue dando `MOTOR_RETICULA_IOU_REGIONES ... B=188141 T3=188141 ... result=PASS`. La silueta T3 se renderiza con `motor_t3_render_silhouette(m, pose, w, h, ...)`; el JSON lo declara con `t3_clipped_to_image=1`.
- **C3 PASA — lectura de forma y recorte.** En la foto de 507×760:
  - Observado: caja `[138, 6, 360, 759]`, 223×754 px.
  - T3: caja `[112, 0, 392, 759]`, 281×760 px; es 58 px más ancho y 6 px más alto en el encuadre.
  - Ambos tocan el borde inferior (`y=759`); T3 toca además el borde superior (`y=0`) y el observado empieza en `y=6`. Los pies (`PIE_L`, `PIE_R`) tienen 0 px en ambas máscaras: están fuera de cuadro.
  - El recorte de T3 al marco ya existe: los píxeles fuera de `w×h` no forman parte de la unión ni del `mask_iou`. No hay que agregar un recorte de denominador para esta métrica. El recorte sí puede sesgar la pose si el ajuste necesita pies fuera de cuadro, pero eso no se prueba con este IoU de máscaras.

| Grupo macro | Centroide observado | Centroide T3 | Desplazamiento | Distancia | IoU |
|---|---:|---:|---:|---:|---:|
| CABEZA_CUELLO | (245,98; 116,61) | (252,13; 105,03) | (+6,16; −11,58) | 13,12 px | 0,532107 |
| TRONCO | (248,03; 329,68) | (252,17; 333,13) | (+4,14; +3,45) | **5,39 px** | **0,848858** |
| BRAZOS | (232,36; 319,08) | (256,46; 289,49) | (+24,10; −29,59) | **38,17 px** | **0,338152** |
| PIERNAS | (245,34; 580,64) | (251,93; 594,09) | (+6,58; +13,45) | 14,97 px | 0,560453 |

  - **Tronco:** caja observada `[181,208,323,300]`, T3 `[181,208,324,300]`; está prácticamente clavado. Eso descarta un error de escala global uniforme: el tronco no está inflado, pero brazos, cabeza y piernas sí.
  - **Cabeza:** caja observada de 94 px de ancho frente a 170 px de T3 (**1,81×**); el centroide solo se desplaza 8,89 px, casi todo horizontal (+8,89; −0,36). El problema dominante es exceso de ancho/tamaño, no un simple desplazamiento. Puede ser grosor de la cabeza T3 o que la máscara observada no capture pelo/contorno ancho.
  - **Brazos superiores:** tienen desplazamiento grande además de área. `BRAZO_SUP_R`: centroide a 34,38 px (+26,54; +21,85), caja T3 `[281,132,392,340]` frente a observada `[281,166,343,266]`; `BRAZO_SUP_L`: 22,75 px (−21,91; −6,14), T3 `[112,136,225,340]` frente a `[155,159,225,328]`. T3 se extiende hacia afuera y a lo largo; el patrón es compatible con brazos T3 más extendidos/gruesos **o** con brazos observados ocultos/fundidos con el tronco. La máscara observada de esos brazos es mucho menor (2.905 y 4.942 px frente a 13.343 y 12.787 de T3).
  - **Muslos:** el desplazamiento es vertical y hacia abajo. `MUSLO_R`: distancia 22,59 px (+12,01; +19,14), caja T3 termina en `y=690` frente a `671`; `MUSLO_L`: 17,96 px (−8,01; +16,08), termina en `y=688` frente a `662`. No es solo grosor: T3 es más largo hacia abajo, compatible con largo de pierna/pose, no con un grosor uniforme.
  - **Conclusión de la separación:** no hay un único “T3 gordo” global ni un único fallo de alineación. El tronco está alineado; la cabeza tiene exceso de ancho con centroide casi centrado; los brazos tienen posición/extensión y área; los muslos tienen desplazamiento vertical. El siguiente paso es revisar pose/extensión de brazos y largo de piernas antes que un morph de grosor.
- **C4 PASA — se mantiene el diagnóstico de área.** El error sigue siendo 92,57 % T3 extra y 7,43 % observado fuera; si se eliminara el T3 extra el IoU sería ~0,9438, mientras que eliminar solo lo observado fuera dejaría ~0,5742. El ranking de secciones no cambia: `BRAZO_SUP_R`, `CABEZA`, `BRAZO_SUP_L`, `MUSLO_R`, `MUSLO_L`.
- **C5 PASA — sin regresiones.** Build RC0; `--tests TODO OK`; selftest RC0 con 54 fotogramas; `MOTOR_T3_PASS`, `MOTOR_RETICULA_IOU_REGIONES PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_REGISTRO_RETICULA_PASS`, `MOTOR_INFERENCIA_MORFOS_PASS`. No se tocaron `mask_iou`, umbrales, pose, máscara, solver 4A/4B, R1–R6 ni R7.
- **C6 PENDIENTE — clic real nativo.** No se usó CUA. La pasada queda **5/6**.

La app instalada es `dist/AvatarTrainingSuite.exe`, SHA `BD1D19F0C03253963DD189BF85036D8E3A45D2EEB23684EB5DF57E23B7815DC0`, 1.081.568 B; la versión anterior `C47DAADA…` quedó en `dist/AvatarTrainingSuite.exe.viejo66-20270101`. Evidencia: `docs/references/motor_proporciones/t3_rgb_v2/iou_centroides_R1/VERIFICACION_IOU_CENTROIDES.json` y copias de JSON/CSV con centroides y cajas.

## Resultado y decisión

- **El diagnóstico ya separa forma, posición y recorte.** El tronco está alineado (5,39 px de desplazamiento de centroides; IoU 0,849), por lo que no hay una escala global uniforme que explique todo el error. La cabeza es 1,81× más ancha con centroide casi centrado; los brazos tienen desplazamientos de 22–34 px y cajas mucho más grandes; los muslos caen 16–19 px, con T3 más largo hacia abajo.
- **Lectura práctica:** primero revisar la pose/extensión de brazos y la segmentación observada de brazos (la máscara observada solo tiene 2.905/4.942 px en los brazos superiores, frente a 13.343/12.787 de T3). En cabeza, medir si el exceso de ancho viene del modelo o de pelo/contorno observado. En muslos, revisar largo de pierna/pose antes que grosor. No es correcto aplicar un único morph de “T3 gordo” en todo el cuerpo.
- **Pies recortados:** ambos tocan `y=759` y los pies tienen 0 px; T3 también toca `y=0`. El `mask_iou` ya usa solo píxeles dentro de `w×h`; no hay inflado del denominador por T3 fuera de cuadro. El recorte puede afectar la estimación de escala/pose, pero eso requiere auditar la pose y sus 15 puntos, no el cálculo de IoU.
- **Decisión:** conservar el diagnóstico automático y no tocar el solver todavía. El siguiente paso es usar centroides/cajas para comparar la pose de brazos y el largo de piernas contra los 15 puntos antes de proponer cualquier cambio de cámara, pose o morph.
- **Pendiente:** clic físico nativo (6/6). `measurement_fit=false`; R1–R6 no validados; R7 0/368233; T3 NO APROBADO.

## Registro de alcance

- Capa PRODUCTO: diagnóstico de forma/posición de la silueta; no valida anatomía ni T3. `measurement_fit=false`, R1–R6 no validados, R7 0/368233, T3 NO APROBADO.
- Activo reutilizable o capacidad de usuario: diagnóstico automático que separa exceso de grosor, desplazamiento y recorte.
- ¿Se abandonó alguna parte necesaria del flujo? No.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
