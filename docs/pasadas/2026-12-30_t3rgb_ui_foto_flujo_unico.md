# Reporte — 2026-12-30 — T3-RGB: flujo único de la pantalla de foto

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2 v2` — conectar el motor C al flujo nativo de foto y eliminar la navegación/botones duplicados, sin tocar el solver.
- **Fase del PLAN_PRODUCTO:** `4` — pose, export y comprobación externa.
- **Historia de usuario:** «la aplicación no está funcional porque no está bien conectada al ui y todo está hecho un caos de botones mal etiquetados con botones repetidos en las dos filas superiores y cuando uno busca el boton para ingresar la foto no se entiende».
- **Entrega verificable:** una sola entrada clara para elegir foto; eliminación de la segunda fila de navegación global que repite Inicio/Módulos; eliminación de los botones duplicados de la cabecera de foto; panel reorganizado por pasos (Foto → Pose/Retícula → Medida/Propuesta) con la ruta C como principal y la ruta manual Python relegada a una sección avanzada o retirada de la pantalla. El motor y los scripts activos no cambian.
- **Prueba de aceptación:** compilación RC0; preview headless de la pantalla de foto generado; selftest nativo pasa; un único botón de apertura de foto; sin acción «Abrir foto/Ejemplo/Aplicar» duplicada en la cabecera; botones de la ruta C agrupados y con etiquetas comprensibles; ninguna acción activa dependiente de Python eliminada. 6/6 comprobaciones definidas antes de editar.
- **Prueba en la app nativa:** captura headless de preview, simulación headless de pulsación/soltura sobre los botones renderizados y selftest de consola; no habrá clic real ni CUA.
- **Método de medición:** inspección del layout renderizado y del código; recuento de botones con etiqueta «Abrir foto»; clic simulado en el preview con el motor real; selftest C; hashes del motor/canónicos.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; candidato y estado intactos.
- **Porcentaje de éxito esperado y casos definidos:** 6 casos que deben pasar / 6 definidos: (1) compilar, (2) preview de foto, (3) un único acceso a abrir foto, (4) sin segunda fila de navegación repetida, (5) flujo C agrupado y legible, (6) selftest y canónicos intactos. Sin fallo crítico.
- **Herramientas existentes que reutilizo:** `screens_photo.c`, `menu.c`, preview headless, selftest y los módulos C ya integrados.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No aplica: PRODUCTO.
- **Integración en el generador (obligatoria si BASE_ANATOMICA):** no aplica.
- **Marcas 2D — prioridad y estado (obligatorio si BASE_ANATOMICA):** no aplica.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO`

## Pedido literal del usuario

> la aplicacion no está funcional porque no está bien conectada al ui y todo está hecho un caos de botones mal etiquetados con botones repetidos en las dos filas superiores y cuando uno busca el boton para i ngresar la foto no se entiende

## Qué herramienta/producto mejora esta pasada

- Capacidades que faltan: la app ya tiene motor C de pose/retícula/medida/inferencia, pero la pantalla de foto mezcla la ruta manual Python con la nueva, tiene dos accesos «Abrir foto», una segunda fila global con Inicio/Módulos repetidos y etiquetas técnicas que no guían al usuario.
- Opciones: (a) añadir otro botón, (b) reordenar solo etiquetas, (c) sustituir la cabecera/panel por un flujo único por pasos. Se elige (c); el usuario pide claridad y conexión real.
- No se toca el motor C, ni se elimina la posibilidad de usar la foto de ejemplo.

## Punto de partida

- Fase 4; app `dist/AvatarTrainingSuite.exe` `33abccc2…`; motor C completo en la rama de foto y botón de refinamiento.
- `screens_photo.c` dibuja en la cabecera `Abrir foto`, `Ejemplo` y `Aplicar`; el panel izquierdo/ derecho mezcla el botón manual Python con siete acciones C.
- `menu.c` dibuja barra de menú + segunda fila `Inicio / Módulos` dentro de `draw_options`.
- El preview headless no enlaza porque `platform_host.c` no define `plat_exe_dir`; se añade el stub `build`, necesario porque la app resuelve `assets/` y `docs/` subiendo un nivel desde su carpeta de ejecutable.

## Cambio único

- Se reorganiza la UI de foto y la cabecera global; no se toca el solver, los scripts activos ni el modelo.
- La ruta C queda como flujo principal: elegir foto → esqueleto → alinear T3 → retícula → medir → estimar/aplicar. «Refinar pose» queda en diagnóstico avanzado porque es provisional y en foto real revierte.
- La ruta manual Python queda fuera de la zona principal (o en una sección «Avanzado/legado» claramente separada) para que no compita.
- Se elimina la segunda fila global `Inicio/Módulos` y los botones duplicados de cabecera. Módulos conserva su propia fila de áreas de trabajo y recupera su altura con `MENU_OPT_H`.
- La apertura de foto pasa a ser contextual: sin foto hay un único botón primario «Elegir foto» en el lienzo; con foto hay un único «Cambiar foto» en la cabecera. «Ejemplo», «Aplicar pose y ropa al personaje 2D», «Refinar pose» y el método manual Python quedan en «Opciones avanzadas».
- Las correspondencias densas de la retícula se ocultan en el flujo principal; están disponibles con un botón propio en avanzado. La medida por triángulo no se mezcla con flechas de correspondencia.
- Copia de seguridad/rollback: se conservan fuentes actuales y binario; no se persiste estado de personaje.

## Verificación

### Si PRODUCTO
- [x] Compilación RC0: preview RC0, app `AvatarTrainingSuite_nuevo.exe` RC0 y selftest nativo RC0.
- [x] Preview de la pantalla de foto: `build/preview/photo.png` y `build/preview/photo_base.png`; evidencia estable en `docs/media/ui/20261230_foto_ui_vacia.png`, `…_cargada.png`, `…_medida.png` y `…_abstencion.png`.
- [x] Un solo acceso claro a abrir foto: 0 apariciones de «Abrir foto» en `screens_photo.c`; 1 botón «Elegir foto» en el estado vacío y 1 «Cambiar foto» por layout (escritorio o móvil, mutuamente excluyentes).
- [x] Sin fila superior repetida: eliminados `OptTab`, `TABS`, `tab_active` y `draw_options`; la barra global mide solo `MENU_BAR_H` (34 px). Módulos conserva su fila propia de 38 px.
- [x] Flujo C agrupado y comprensible: pasos 1 Foto/esqueleto, 2 Alinear, 3 Retícula, 4 Medir, 5 Proponer/validar; lo no principal está plegado en «Opciones avanzadas».
- [x] Selftest y hashes canónicos: `MOTOR_T3_PASS`, `MOTOR_POSE_BENCH_PASS`, `MOTOR_REFINA_POSE_PASS`, `MOTOR_RETICULA_PASS`, `MOTOR_MEDIDA_TRIANGULOS_PASS`, `MOTOR_INFERENCIA_MORFOS_PASS` y `selftest OK: 54 fotogramas, 1520x1000, 1520.0 dp`; `--tests` termina en `TODO OK` (antes falló solo porque no existía `build/export`; al crear esa carpeta de trabajo pasó). Candidato `68704706…`, estado `35d29a8a…` y motor intactos.

### Si BASE_ANATOMICA
- No aplica.

Capturas, rutas y valores medidos (no solo impresiones):

- Antes: dos acciones `Abrir foto` en `screens_photo.c`; cabecera con `Ejemplo/Aplicar`; segunda fila global `Inicio/Módulos`; panel con botón manual Python y siete acciones C; la ruta C tenía botones 2D y 3D compitiendo y el refinador no se distinguía de la ruta principal.
- Después: 0 «Abrir foto»; el estado vacío muestra un CTA central «Elegir foto» y el estado con foto un único «Cambiar foto» en cabecera; una sola fila de menú; 5 pasos C progresivos con una acción primaria por etapa y «Opciones avanzadas» plegada por defecto.
- Flujo simulado con 4 clics headless, usando el motor C real y la foto de ejemplo: (1) «Alinear T3 con esta foto» ⇒ T3 3D alineado, error medio 14,96 px, máximo 19,24 px, aparece el paso 3; (2) «Crear retícula sobre la foto» ⇒ 6208 vértices, 5489 triángulos, cobertura 12,9 %, IoU 0,392, se avisa que no es apta y aparece el paso 4; (3) «Medir triángulos» ⇒ 832/5489 evaluables, contorno 55,23 px, 0 inversiones, aparece el paso 5; (4) «Estimar muslo y pantorrilla» ⇒ la inferencia C se abstiene por `reticula_cobertura_baja (12,9 % < 75,0 %)` y no propone ajuste. La UI muestra la abstención sin inventar propuesta.
- Regresión o fallo residual: el ejemplo integrado no pasa la puerta de retícula y no hay propuesta; no se fuerza el umbral ni se oculta el rechazo. No se probó una foto real con retícula apta ni el botón «Aplicar propuesta» por una ruta que pase calidad. No hubo clic humano real ni CUA; el clic fue simulado en el renderizador headless.

## Resultado y decisión

- Qué queda aplicado y pendiente: cambios de UI en `screens_photo.c`, `menu.c`, `app.c` y stub de preview en `tests/host/platform_host.c`; app instalada `7db4013b…` (936.235 bytes), anterior `33abccc2…` en `.viejo27-20261230`. Pendiente: clic humano real y prueba con foto real que supere la puerta de retícula para ver «Aplicar propuesta» en la app.
- **Porcentaje de éxito medido:** 6/6 comprobaciones del alcance; además `--tests` en `TODO OK`. El recorrido C simulado completó 4/4 acciones y mostró la abstención correctamente. No se declara aprobación de T3 ni del producto.
- **Decisión de pulido o avance:** se da por cerrado este pase de conexión/claridad de UI; no se amplía el alcance ni se toca el solver. La siguiente prueba debe ser humana, con una foto real, para validar la experiencia y, si la retícula pasa, el «Aplicar» de la propuesta.
- ¿Avanza la fase? no: sigue la fase 4; T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- Siguiente paso: abrir la app instalada, comprobar el estado vacío/«Elegir foto», recorrer los pasos con una foto real y registrar el resultado. No declarar suficiente producto solo por preview.
- ¿Necesita revisión/aprobación del usuario? Sí para aceptar el nuevo flujo visual.
- `docs/ESTADO_ACTUAL.md` actualizado: sí, fila nueva tras la limpieza de Python.

## Registro de alcance

- Capa PRODUCTO: conexión y claridad de la UI que usa el motor C; no es desviación.
- Capacidad disponible: una entrada comprensible y un flujo C ordenado; sin clic real todavía.
- No se abandona ninguna parte del flujo; no se añaden referencias ni se cambia la base.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
