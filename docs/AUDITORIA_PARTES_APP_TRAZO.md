# Auditoría de las partes de Trazo

**Fecha de la auditoría:** 2027-01-01  
**Objetivo:** listar las partes de la aplicación con enlace a su archivo real, separar lo construido de lo probado, decir qué falta en cada parte y retirar las afirmaciones mías que no se sostienen.  
**Naturaleza de esta revisión:** inventario y auditoría estática del árbol de Trazo, lectura de puntos de llamada y de las evidencias ya ejecutadas. **No es una certificación del producto** y no aprueba ninguna base ni medición.

> **No se usó CUA ni se pulsó la ventana de la aplicación durante esta auditoría.** Las únicas pruebas de ejecución que cito son las que ya están registradas en los archivos enlazados: compilación, autotests de piezas, un selftest y una ejecución del *mismo código* de la aplicación compilado como binario de consola equivalente. No hay prueba de un clic real en la ventana nativa.

## 1. Dictamen general

- La aplicación **existe, compila y pasa sus autotests de piezas**. Eso no demuestra que el flujo de usuario funcione de extremo a extremo.
- **T3 no está logrado ni aprobado.** El candidato actual parte de una base experimental y no tiene validación anatómica.
- **`measurement_fit=false`; R1–R6 no validados; R7 = 0/368233; targets R1–R6 no aprobados.**
- El camino completo de foto (pose, retícula observada, medidas, inferencia y conexión del registro) **sí se ejecutó en el binario de consola equivalente** desde `dist`, pero **no está demostrado que lo ejecute la ventana GUI instalada al pulsar un botón**.
- La retícula que la app muestra con «Ver retícula 2D anterior» es un archivo estático generado por mí. La retícula observada de la medición es otra cosa: la construye el motor C en tiempo de ejecución a partir de la máscara de la foto.
- La interfaz no es autocontenida: `platform_win32.c` usa rutas absolutas de esta máquina y Python instalado fuera de `dist`. No hay prueba de instalación limpia ni de funcionamiento en otra carpeta o en otro equipo.
- Las pantallas heredadas 2D, la reconstrucción 3D y la mayoría de herramientas externas **no tienen prueba E2E nativa en esta auditoría**; no puedo afirmar que funcionen.

## 2. Cómo leer los estados

| Estado | Significado |
|---|---|
| **VERIFICADO (pieza)** | El archivo existe, el código está compilado y hay un autotest de pieza ejecutado. No equivale a aceptación del producto. |
| **EJECUTADO (equivalente)** | La función de la app se ejecutó en el binario de consola equivalente de `dist` (mismo `WinMain`, `app_load`, `platform_win32` y medidas C), no en la ventana GUI. |
| **PARCIAL** | Hay construcción y alguna prueba, pero falta la prueba de usuario, de calidad o de persistencia que permita llamarlo terminado. |
| **NO VERIFICADO** | Hay código compilado, pero no hay prueba de que la función del usuario funcione. No digo que esté roto; digo que no lo he probado. |
| **NO SOSTENIDO** | La afirmación correspondiente choca con el código, los datos o la ausencia de prueba. |

## 3. Artefactos que identifican el estado actual

| Activo | Enlace | SHA-256 | Tamaño / lectura |
|---|---|---|---|
| App GUI instalada | [AvatarTrainingSuite.exe](../dist/AvatarTrainingSuite.exe) | `95014f940c73322c926817e554a0339694bbd36c58c63b1b570546a63f6042da` | 1.038.389 B. La anterior `5edd1de2…` está en [.viejo53](../dist/AvatarTrainingSuite.exe.viejo53-20261231). |
| Binario de consola equivalente | [app_auto_console.exe](../dist/app_auto_console.exe) | `cac8c0e23380dbbe6658b52ceac7eb2514d8490e688b243756ae0cb9b24e14c3` | 1.013.795 B. Compilado con `GUI_FILES+CORE_FILES` y `platform_win32`; es el que produjo `APP_AUTO_MEDIR_OK`. |
| Candidato T3 actual | [trazo_t3_editor_custom_candidate.blend](../assets/models/candidates/t3_editor_state/trazo_t3_editor_custom_candidate.blend) | `39f2dbf0f33ce2d1edcc2392612c8e081d3155a31bc8e93e82c8a27b3ed1c9f6` | 10.784.420 B, 92 claves. Sigue siendo candidato experimental, no base aprobada. |
| GLB del candidato | [trazo_t3_editor_custom_candidate.glb](../assets/models/candidates/t3_editor_state/trazo_t3_editor_custom_candidate.glb) | `2737af045041a47fdf4e91c9ff669c9330df0092469a497fe415dbcaeffa9294` | 22.854.780 B. La importación `[92,2,2,2]` consta en el [reporte de reversión](../docs/pasadas/2026-12-31_t3rgb_revertir_base_calibrada.md), de una pasada anterior; no se repitió en esta auditoría. |
| Estado editable | [EDITOR_TAMANO_STATE.json](../docs/references/motor_proporciones/t3_rgb_v2/editor_tamano/EDITOR_TAMANO_STATE.json) | `35d29a8a027b4287bc77ef123684fcdb32412793a703fa86fb24e4c34871276a` | 3.810 B; 48 morfos declarados; modo `personalizado_medidas`. |
| Modelo binario del motor | [t3_modelo_motor_v1.bin](../assets/models/motor/t3_modelo_motor_v1.bin) | `75a0b29ecdaaa2cbb4d7461ecb4e37c4604438921f33d1d6ad2c8f2ed1081db3` | 23.210.688 B; 19.158 vértices, 36.972 triángulos, 92 claves, 163 huesos, 13.380 vértices `kept`. |
| Manifiesto del modelo | [T3_MODELO_MOTOR_V1.json](../assets/models/motor/T3_MODELO_MOTOR_V1.json) | `3e94607755c22b57bda97cbf7ecc59e6570bf47fa9dfc0779951e33f3715dfd4` | Apunta al candidato `39f2dbf0…` y al `.bin` `75a0b29e…`. |
| Registro binario de retícula | [reticula_modelo_registro.bin](../assets/models/motor/reticula_modelo_registro.bin) | `00ff3b1d75e594d0841ba53b9ceb953579a7a48f494cb58a521a0f0dc112d46b` | 976.936 B; formato TRZREG1; 13.380 nodos, 40.134 aristas, 26.756 triángulos, 17 secciones. |
| Sidecar del registro | [reticula_modelo_registro.json](../assets/models/motor/reticula_modelo_registro.json) | `55fb534b9b099af1b57bcfcd848967bc31787f373d29a554fd95f5d823d3ceee` | 1.682 B; enlaza SHA de candidato, `.bin`, NPZ y anotación. |
| T3 v01 de referencia | [trazo_base_t3_v01_rigged.blend](../assets/models/base_t3/trazo_base_t3_v01_rigged.blend) | `d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6` | 10.585.473 B; activo de desarrollo **NO APROBADO** según [AGENTS.md](../AGENTS.md#L14-L18). No es la base activa del editor. |
| Base activa del editor | [trazo_base_t3_v02_medial_pose_v03.blend](../assets/models/base_t3/trazo_base_t3_v02_medial_pose_v03.blend) | `d6521a1039fd22269bb83631009795bd63420e15afa95897f41cc1ce1e1c2198` | 10.779.043 B; experimental; a ella apunta `aplicar` de [trazo_laboratorio_acciones.py](../tools/trazo_laboratorio_acciones.py#L53). |
| Base calibrada que sigue en disco | [trazo_base_t3_v03_calibrada.blend](../assets/models/base_t3/trazo_base_t3_v03_calibrada.blend) | `b10558a64d7e15ae1c48f42be90b0734c84d9d9eded7b1238139038109ee44f5` | 10.947.753 B; sigue existiendo y [blender_t3_editor_apply.py](../tools/blender_t3_editor_apply.py#L23) todavía la acepta como `EXPECTED_CALIB`. |

## 4. Aplicación, arranque y soporte

| Parte | Destino | Estado real | Qué falta o qué impide llamarla terminada |
|---|---|---|---|
| Entrada `WinMain`, cwd, selftests y modo de auto-medición | [main_win32.c](../app/src/main/c/main_win32.c#L148-L252) | **PARCIAL / ejecutado en consola equivalente** | Fija el cwd en `exe_dir\..` y llama a `app_load`; los autotests se activan con `TRAZO_SELFTEST=1`, no por un argumento. La medición GUI lanzada por el entorno no dejó resultado observable. Falta prueba nativa observada de abrir, medir, guardar y reabrir. |
| Estado global, navegación y carga de la app | [app.c](../app/src/main/c/app.c) | **NO VERIFICADO (E2E)** | `app_load` se ejecutó dentro del selftest y del binario de consola equivalente, pero no hay prueba de arranque limpio en un equipo o carpeta distintos. La incidencia `0xC0000374` se mitigó; **no está certificada como cerrada**. |
| Plataforma Windows, archivos, diálogos y procesos | [platform_win32.c](../app/src/main/c/platform_win32.c#L427-L497) | **PARCIAL** | `plat_start_tool` y `plat_run_tool` usan rutas absolutas a `C:\Users\Jesus\Documents\deepseek-harness\default-workspace` y a un Python concreto. Eso hace que la app no sea portable ni autocontenida. No hay prueba de cada herramienta lanzada desde la GUI. |
| Interfaz, widgets y dibujo | [ui.c](../app/src/main/c/ui.c), [widgets.c](../app/src/main/c/widgets.c), [gfx_soft.c](../app/src/main/c/gfx_soft.c), [font.c](../app/src/main/c/font.c) | **NO VERIFICADO (interacción nativa)** | Compilan y el selftest dibuja 54 fotogramas a 1520×1000. No hay prueba de clics, arrastres, foco de teclado ni recorrido de cada pantalla. |
| Carga de imagen | [image.c](../app/src/main/c/image.c) | **NO VERIFICADO** | Forma parte del arranque y de la foto, pero no tiene prueba visual propia en esta auditoría. |
| Carga/guardado de foto y 15 puntos | [photo.c](../app/src/main/c/photo.c) | **PARCIAL** | La lectura/escritura de metadatos de 15 puntos tiene una prueba de ida y vuelta de una pasada anterior (`PHOTO_META_ROUNDTRIP_PASS`), y se corrigieron lectores sin NUL. Falta E2E de elegir foto, arrastrar puntos, guardar, cerrar y reabrir. El fallo de memoria histórico no está certificado como cerrado. |
| Exportador PNG | [export.c](../app/src/main/c/export.c) | **NO VERIFICADO** | Es un codificador PNG propio. No genera GLB ni el producto 3D final. No hay prueba E2E de exportar desde la interface. |
| Menús globales y de Módulos | [menu.c](../app/src/main/c/menu.c), [menu_modules.c](../app/src/main/c/menu_modules.c) | **NO VERIFICADO** | El menú de Módulos llama a scripts externos y documentos de revisión. No hay prueba de clics ni de que cada destino exista en un equipo limpio o de que el resultado se refleje en la UI. |
| Compilación Windows | [build_win.py](../tools/build_win.py) | **VERIFICADO (compilación)** | Compila la app y ejecuta tests/selftest. No copia a `dist` un Python, un Blender ni las dependencias de [build/pylibs](../build/pylibs); `dist` no contiene `python*.exe` ni `blender*.exe`. |
| Empaquetado y distribución | [dist](../dist) | **NO VERIFICADO / NO SOSTENIDO como instalable** | La app usa `plat_exe_dir()\..\assets` y `plat_exe_dir()\..\docs`, es decir, el árbol del proyecto, y procesos con rutas absolutas. Falta un paquete limpio, inventario de licencias, prueba en otra máquina y retirar las rutas fijas. |

## 5. Pantallas

Todas las pantallas de abajo están incluidas en `GUI_FILES` de [build_win.py](../tools/build_win.py#L33-L38) y compilan. Salvo la ruta de foto que se indica, **no hay prueba de clic real nativo**. «No verificado» significa que no he comprobado el recorrido de usuario; no significa que el archivo no exista.

| Pantalla | Destino | Estado real | Qué falta para poder llamarla funcional |
|---|---|---|---|
| Inicio | [screens_home.c](../app/src/main/c/screens_home.c#L51) | **NO VERIFICADO** | Prueba de clic en «Preparar base de referencias», generación de la base de referencias y revisión posterior dentro de la app. Los scripts dependen de Python y librerías externas no empaquetadas. |
| Estudio | [screens_studio.c](../app/src/main/c/screens_studio.c#L492) | **NO VERIFICADO** | Prueba E2E de crear/editar, guardar, cerrar y reabrir personaje; comprobar que el guardado y el render corresponden a lo mostrado. Es línea 2D/heredada, no la base T3 validada. |
| Foto | [screens_photo.c](../app/src/main/c/screens_photo.c) | **PARCIAL / medida ejecutada en consola equivalente** | El código del botón se ejecutó en `app_auto_console.exe`, no en la GUI. Faltan clic real, cargar una foto desde el diálogo, arrastrar/aceptar los 15 puntos, ver la propuesta en pantalla, guardar y reabrir. La salida `APP_AUTO_MEDIR_OK` solo indica que la función terminó con éxito; no acredita calidad anatómica ni que la propuesta deba aceptarse. |
| Módulos | [screens_modules.c](../app/src/main/c/screens_modules.c#L1100-L1153) | **PARCIAL** | Es un contenedor de 11 vistas: Resumen, Referencias, Mallas, Resultado, Prueba 3D, Búsqueda, Motor T3-RGB, Tamaño, Laboratorio, PoseVisor y Perchance. El guardado de Tamaño se probó aislado con 96 claves, no en UI nativa con guardar/reabrir. Las demás vistas no tienen E2E. |
| Validación anatómica | [screens_review.c](../app/src/main/c/screens_review.c#L170) | **NO VERIFICADO** | No hay prueba de que esta pantalla ejecute R1–R6 sobre la geometría final, ni de que sea un gate real. Su título no convierte los datos mostrados en validación aprobada. |
| Búsqueda | [screens_search.c](../app/src/main/c/screens_search.c#L125) | **NO VERIFICADO** | No hay E2E de editar parámetros/sitios, persistirlos, reiniciar y comprobar que se recuperan. |
| Generar avatar | [screens_ai.c](../app/src/main/c/screens_ai.c#L108) | **NO VERIFICADO** | Los puentes [onnx_engine.py](../tools/onnx_engine.py), [comfy_bridge.py](../tools/comfy_bridge.py) y [makehuman_bridge.py](../tools/makehuman_bridge.py) existen, pero requieren motores/modelos/entornos externos que no están dentro de `dist`. No he probado ninguno desde la GUI. |
| Estudio Pro | [screens_pro.c](../app/src/main/c/screens_pro.c#L29) | **NO VERIFICADO** | No hay E2E del render de acabado, iluminación o busto 3D ni de que el resultado se pueda guardar/exportar. |
| Poses | [screens_poses.c](../app/src/main/c/screens_poses.c#L43) | **NO VERIFICADO** | Falta probar importar, corregir y aplicar poses, y la persistencia de la base de poses. La pose de la foto es una estimación provisional, no un gate CP2 validado. |
| Hoja de personaje / giro | [screens_sheet.c](../app/src/main/c/screens_sheet.c#L38) | **NO VERIFICADO** | Falta E2E de componer la hoja y exportarla. |
| Biblioteca | [screens_library.c](../app/src/main/c/screens_library.c#L31) | **NO VERIFICADO** | Falta E2E de marcar fotos y de que esas marcas se usen realmente en una preparación posterior. Línea 2D/heredada. |
| Crítica Atelier | [screens_atelier.c](../app/src/main/c/screens_atelier.c#L27) | **NO VERIFICADO** | No hay E2E; la crítica es heurística y no es validación anatómica. |
| Personaje 3D | [screens_character.c](../app/src/main/c/screens_character.c#L62) | **NO VERIFICADO / demo no aprobada** | La propia pantalla dice «demo técnica de desarrollo» y que R1–R6 están pendientes y R7 sin aplicar. Usa [trazo_app_worker.py](../tools/trazo_app_worker.py). Faltan base aprobada, métricas validadas, empaquetado y E2E. |
| Reconstrucción 3D | [screens_3d.c](../app/src/main/c/screens_3d.c#L22) | **NO VERIFICADO / experimental** | Falta prueba E2E de reconstruir, guardar y reabrir; no es el editor T3 ni una base validada. |
| Avatar 2D | [screens_avatar2d.c](../app/src/main/c/screens_avatar2d.c#L18) | **NO VERIFICADO** | Falta E2E de interacción y exportación; es un motor procedural 2D, no el modelo T3. |
| Variedad | [screens_diversity.c](../app/src/main/c/screens_diversity.c#L32) | **NO VERIFICADO** | Falta E2E de crear series y persistirlas. |
| Catálogo de moda | [screens_catalog.c](../app/src/main/c/screens_catalog.c#L38) | **NO VERIFICADO** | Falta E2E de aplicar piezas de catálogo y comprobar el resultado. |
| Galería | [screens_gallery.c](../app/src/main/c/screens_gallery.c#L50) | **NO VERIFICADO** | Falta E2E de generar, seleccionar y guardar variantes. |
| Variantes | [screens_variants.c](../app/src/main/c/screens_variants.c#L11) | **NO VERIFICADO** | Falta E2E de guardar, recuperar y alternar variantes. |
| Método, lección y Acerca de | [screens_method.c](../app/src/main/c/screens_method.c#L13) | **NO VERIFICADO** | Son textos y navegación. No hay click real ni comprobación visual de todas las lecciones. |
| Cabecera común | [screens_common.c](../app/src/main/c/screens_common.c) | **NO VERIFICADO** | Utilidad de cabecera compartida. No es una pantalla, pero no tiene prueba visual propia. |

## 6. Motores C

| Motor | Destino | Estado real | Qué mide/hace y qué le falta |
|---|---|---|---|
| Modelo T3: carga, shape keys, skinning, proyección y pose | [motor_t3.c](../app/src/main/c/motor_t3.c) | **VERIFICADO (pieza)** | Autotest `MOTOR_T3_OK verts=19158 tris=36972 keys=92 bones=163 kept=13380` y `MOTOR_T3_PASS`. Carga y proyecta. Falta que el modelo de entrada sea una base/geometría aprobada y validada; no convierte un candidato experimental en T3 válido. |
| Retícula observada y correspondencias con T3 | [motor_reticula.c](../app/src/main/c/motor_reticula.c) | **VERIFICADO (pieza) / parcial en foto** | Construye la máscara y la retícula observada a partir de la foto, con correspondencias contra T3. El comentario del módulo reconoce límites: máscara con umbral fijo, pose 3D ortográfica sin perspectiva y oclusión entre partes que puede requerir visibilidad más fina. Falta prueba de calidad suficiente en foto real y clic nativo. |
| Medida por triángulos | [motor_medida_triangulos.c](../app/src/main/c/motor_medida_triangulos.c) | **VERIFICADO (pieza) / descriptivo** | Mide geometría de triángulos y confianza. El propio encabezado dice que es descriptivo, que no infiere morfos ni aplica dosis, y que la confianza es heurística provisional. Falta validación anatómica; no es una evaluación R1–R6/R7. |
| Inferencia de morfos por contorno | [motor_inferencia_morfos.c](../app/src/main/c/motor_inferencia_morfos.c) | **VERIFICADO (pieza) / propuesta limitada** | Produce una propuesta, no un resultado aceptado. El encabezado limita: una vista frontal, no infiere los 92 morphs, no resuelve profundidad independiente, la pose debe estar aceptada con RMS≤15 px provisional y el modo complexión usa IoU de entrada 0,52 como hipótesis. `apply_validate` solo aplica en memoria y revierte si la silueta no mejora. No hay gate anatómico R1–R6 ni control de saturación demostrado; no valida R1–R6/R7 ni es CP6. |
| Ajuste de silueta | [motor_ajuste_silueta.c](../app/src/main/c/motor_ajuste_silueta.c) | **VERIFICADO (pieza)** | Propone desplazamientos en memoria y tiene rollback si no mejora. Su criterio es silueta/geometría, no validez anatómica. Falta E2E nativo y aprobación de formato; no debe presentarse como arreglo de la anatomía. |
| Refinador de pose | [motor_refina_pose.c](../app/src/main/c/motor_refina_pose.c) | **VERIFICADO (pieza)** | Refina pose con correspondencias y backtracking. No hay CP2 aprobado ni error real de pose validado para producción. |
| Banco de pose | [motor_pose_bench.c](../app/src/main/c/motor_pose_bench.c) | **VERIFICADO (pieza)** | Banco de prueba de pose/cámara. No es evidencia de T3 final. |
| Registro de retícula conectado al modelo | [motor_registro_reticula.c](../app/src/main/c/motor_registro_reticula.c#L1-L12) | **VERIFICADO (pieza) / medidas no validadas** | Carga el registro, verifica los 13.380 nodos contra `motor_t3_eval_kept` (error máximo 7,15e-7 m), sustituye secciones en los pares y escribe medidas geométricas R1–R6. El archivo declara `validated=false` y que no activa gates. Falta aprobación de targets y prueba nativa. |

## 7. Flujo real de la foto: qué sí está conectado y qué no

| Paso | Destino | Qué hace | Estado y límite |
|---|---|---|---|
| 1. Arranque | [main_win32.c](../app/src/main/c/main_win32.c#L152-L166) | Fija el cwd en `dist\..` (la raíz del proyecto) para que `assets` y `docs` se resuelvan. | Se ejecutó en el binario de consola equivalente. El GUI real no se observó. Sigue dependiendo del árbol del proyecto, no de un paquete autónomo. |
| 2. Entrada de prueba | [scr_photo_auto_medir](../app/src/main/c/screens_photo.c#L1386-L1405) | Carga una imagen y 15 puntos desde un `.txt`, sin usar el diálogo ni arrastrar puntos. | Es una entrada técnica de prueba. No demuestra la interacción del usuario. |
| 3. Medición principal | [photo_measure_all](../app/src/main/c/screens_photo.c#L1353-L1383) | Ejecuta pose, retícula, refinador si hace falta, medida y propuesta. Es la misma función que el botón «Medir esta foto». | Se ejecutó desde `app_auto_console.exe`; no hay clic real en el botón de la ventana. |
| 4. Retícula observada | [motor_reticula_app](../app/src/main/c/screens_photo.c#L865) | Construye máscara y retícula desde la foto actual. | No es la retícula estática. La salida de calidad no está validada; la función puede abstenerse. |
| 5. Registro | [screens_photo.c:1039-1060](../app/src/main/c/screens_photo.c#L1039-L1060) | Carga `reticula_modelo_registro.bin` exe-relativo, lo verifica contra el `.bin` y aplica las secciones anotadas. | Se verificaron 1.186 pares en el JSON de la ejecución de consola; si el modelo cambia y no se regenera el registro, la app se detiene con un aviso de error. La regeneración no es automática. |
| 6. Medida | [motor_medida_app](../app/src/main/c/screens_photo.c#L987) | Escribe medidas descriptivas de triángulos. | No valida anatomía ni aprueba morfos. |
| 7. Propuesta de morfos | [motor_inferencia_app](../app/src/main/c/screens_photo.c#L1024-L1120) | Propone claves `measure-*` y, según el IoU, prueba variantes de complexión o finas. | Propuesta, no verdad. Sin gate R1–R6; sin garantía de no saturación; no prueba calidad con la foto del usuario final. |
| 8. Ver retícula 2D anterior | [screens_photo.c:1791-1803](../app/src/main/c/screens_photo.c#L1791-L1803) | Abre/oculta un overlay desde [reticula_2d_app.txt](../docs/references/motor_proporciones/t3_rgb_v2/cotejo_reticula_R1/ultima_foto/reticula_2d_app.txt). | **Es un archivo estático que generé con Python.** No se recalcula al pulsar; solo se muestra. Arranca oculto. Esto responde a «la retícula está donde la dejaste tú»: la del botón de retícula anterior, sí. |
| 9. Guardar en T3 / aplicar / render | [screens_photo.c:1280](../app/src/main/c/screens_photo.c#L1280), [trazo_aplicar_medicion_c.py](../tools/trazo_aplicar_medicion_c.py), [trazo_laboratorio_acciones.py](../tools/trazo_laboratorio_acciones.py) | Escribe la propuesta en estado, respalda y lanza el aplicador/render. | El script declara en su cabecera que **no valida R1–R6/R7**. No hay prueba E2E de guardar/reabrir en la app nativa con el registro conectado. La propuesta que se probó en consola no se aplicó ni se guardó. |
| 10. Retícula anotada de nodos T3 | [T3_TRIANGLES_ACTUAL.json](../docs/references/t3_triangle_annotations/actual_candidate/T3_TRIANGLES_ACTUAL.json), [REGISTRO_SECCIONES_RETICULA.json](../docs/references/motor_proporciones/t3_rgb_v2/registro_secciones_reticula/REGISTRO_SECCIONES_RETICULA.json) | Anotación offline de 13.380 nodos T3 y 26.756 triángulos del candidato actual; 17 secciones. | Es información del modelo, no una medición de la foto. La app solo la usa para verificar y etiquetar; no coloca los puntos observados con ella. |

## 8. Pantallas, herramientas y activos que rodean la foto

| Parte | Destino | Estado real | Qué falta |
|---|---|---|---|
| Editor Tamaño | [screens_modules.c](../app/src/main/c/screens_modules.c#L1146) y [EDITOR_TAMANO_STATE.json](../docs/references/motor_proporciones/t3_rgb_v2/editor_tamano/EDITOR_TAMANO_STATE.json) | **PARCIAL** | Prueba aislada de conservar morfos ocultos al guardar; no E2E nativo de sliders, guardar, cerrar y reabrir. No hay control de saturación. |
| Aplicador de medida C | [trazo_aplicar_medicion_c.py](../tools/trazo_aplicar_medicion_c.py#L3-L10) | **PARCIAL** | Actualiza estado y lanza render con respaldo. Declara que no toca la base ni valida R1–R6/R7. Falta E2E nativo y validación previa. |
| Aplicador del editor T3 | [blender_t3_editor_apply.py](../tools/blender_t3_editor_apply.py#L23) | **VERIFICADO (visita/saneamiento) / no aprobación** | Acepta la base v02, la v01 y también `EXPECTED_CALIB` v03. Sus propios límites dicen que el candidato no es aprobado. Falta retirar o etiquetar de forma inequívoca la v03 como ruta aceptada; no hay prueba E2E desde la UI. |
| Acciones de laboratorio | [trazo_laboratorio_acciones.py](../tools/trazo_laboratorio_acciones.py#L53) | **PARCIAL** | La acción `aplicar` usa la base v02 experimental. No hay validación final ni E2E nativo. |
| Trabajador manual de foto | [trazo_trabajador_foto_manual.py](../tools/trazo_trabajador_foto_manual.py) | **NO VERIFICADO (E2E)** | Existe y se lanza desde Foto. Usa GrabCut clásico; no es la misma ruta que `photo_measure_all` y no hay prueba nativa del resultado ni de la calidad. |
| Traducción de medidas a modelo | [trazo_medidas_a_modelo.py](../tools/trazo_medidas_a_modelo.py) | **NO VERIFICADO** | Existe, pero no hay prueba de que el resultado tras el cambio de base sea aceptable ni de que todos los gates de pose/anatomía se cumplan en la UI. |
| Exportador y aplicación de propuesta de resultado | [trazo_aplicar_propuesta_resultado.py](../tools/trazo_aplicar_propuesta_resultado.py), [trazo_exportar_resultado.py](../tools/trazo_exportar_resultado.py), [trazo_exportar_jiggle.py](../tools/trazo_exportar_jiggle.py) | **NO VERIFICADO** | Existen y los llama Módulos. No hay E2E de exportar PNG/GLB/manifiesto desde la app ni verificación de que el archivo exportado se reabra correctamente. |
| Visor, revisión y estado de la UI | [trazo_abrir_visor07.py](../tools/trazo_abrir_visor07.py), [trazo_review.py](../tools/trazo_review.py), [trazo_ui_status.py](../tools/trazo_ui_status.py) | **NO VERIFICADO** | Son herramientas externas llamadas desde botones o refresco. No hay clic real ni prueba de que el estado mostrado corresponda al archivo final. |
| Worker de personaje | [trazo_app_worker.py](../tools/trazo_app_worker.py) | **NO VERIFICADO** | Persiste y renderiza el personaje de la línea 3D demo. Falta E2E y base aprobada. |
| Referencias y entrada de imágenes | [trazo_reference_db.py](../tools/trazo_reference_db.py), [trazo_intake.py](../tools/trazo_intake.py) | **NO VERIFICADO** | Existen puentes locales; no hay prueba E2E del botón de Inicio ni de que la base de referencias se genere/relea correctamente en un entorno limpio. |
| Perchance y puentes de IA | [trazo_perchance.py](../tools/trazo_perchance.py), [onnx_engine.py](../tools/onnx_engine.py), [comfy_bridge.py](../tools/comfy_bridge.py), [makehuman_bridge.py](../tools/makehuman_bridge.py) | **NO VERIFICADO** | Existen. Requieren Chrome, ComfyUI, ONNX Runtime/pesos u otros entornos que no están empaquetados; no hay E2E. Perchance está marcado como cuarentena sintética, no como verdad anatómica. |
| Exportador Blender del motor | [blender_motor_t3_export.py](../tools/blender_motor_t3_export.py) | **VERIFICADO (artefacto histórico)** | Se usó para generar el `.bin` actual, pero la auditoría no repitió la exportación ni demostró que el modelo resultante sea aprobado. |
| Script de anotación de triángulos y registro | [blender_t3_triangle_annotations_actual.py](../tools/blender_t3_triangle_annotations_actual.py), [trazo_secciones_reticula.py](../tools/trazo_secciones_reticula.py), [trazo_cotejo_reticula.py](../tools/trazo_cotejo_reticula.py), [trazo_registro_reticula_bin.py](../tools/trazo_registro_reticula_bin.py) | **VERIFICADO (artefactos existentes)** | Generaron la anotación y el registro actuales. No se ejecutaron de nuevo en esta auditoría. Cualquier cambio de candidato exige regenerarlos; la app no lo automatiza. |
| Targets anatómicos y medición R1–R6 | [trazo_r123_r6_anatomia.py](../tools/trazo_r123_r6_anatomia.py), [trazo_anatomy_targets.py](../tools/trazo_anatomy_targets.py) | **NO SOSTENIDO como validación** | Existen y produjeron propuestas. No hay targets aprobados ni medición R1–R6 válida sobre el candidato restaurado. |
| Legacy `trazo_medir_foto.py` | Sin enlace: el archivo **no existe** en `tools/` y una búsqueda en el repositorio tampoco lo encontró. | **AUSENTE** | No debe citarse como herramienta disponible. La ruta manual actual es [trazo_trabajador_foto_manual.py](../tools/trazo_trabajador_foto_manual.py) y la ruta C es `photo_measure_all`. |

## 9. Base anatómica, targets, R1–R6 y R7

| Frente | Destino | Estado real | Qué falta |
|---|---|---|---|
| Base T3 v01 | [trazo_base_t3_v01_rigged.blend](../assets/models/base_t3/trazo_base_t3_v01_rigged.blend) | **NO APROBADA** | Es activo de desarrollo según el alcance vigente. R1–R6 no validados, R7 0/368233, `measurement_fit=false`. No es la base que edita la app. |
| Base experimental v02 usada por el editor | [trazo_base_t3_v02_medial_pose_v03.blend](../assets/models/base_t3/trazo_base_t3_v02_medial_pose_v03.blend) | **EXPERIMENTAL / NO APROBADA** | Falta aprobación anatómica y mediciones validadas sobre esa geometría. Es la base con la que se generó el candidato actual. |
| Base calibrada v03 | [trazo_base_t3_v03_calibrada.blend](../assets/models/base_t3/trazo_base_t3_v03_calibrada.blend) | **FUERA DE LA RUTA DE APLICAR, PERO TODAVÍA ACEPTADA POR EL APLICADOR** | La acción `aplicar` volvió a v02, pero el aplicador todavía acepta v03 con `EXPECTED_CALIB`. No está eliminada ni marcada como rechazada en todos los caminos. |
| Candidato actual | [trazo_t3_editor_custom_candidate.blend](../assets/models/candidates/t3_editor_state/trazo_t3_editor_custom_candidate.blend) | **CANDIDATO EXPERIMENTAL** | No es T3 aprobado. La cabeza volvió a dimensiones cercanas a la base v02/v01, pero eso no valida el resto del cuerpo ni las dosis. No hay R1–R6 sobre esta geometría final. |
| R1–R3 targets y R6 | [R1_R3_TARGETS_PROPUESTA.json](../docs/references/anatomy_targets/R1_R3_TARGETS_PROPUESTA.json), [R1_R6_TARGETS.json](../docs/references/anatomy_targets/R1_R6_TARGETS.json) | **PROPUESTA, SIN APROBAR** | El usuario no ha fijado los targets. R6 no está cerrado. R2 solo tiene proxy frontal; la proyección sagital queda pendiente. R3 2D BODY2 no se midió en el candidato actual: faltaba la dependencia Sapiens2. |
| Medición R1–R3/R6 llamada «actual» | [R1_R3_R6_MEDICION_ACTUAL.json](../docs/references/anatomy_targets/R1_R3_R6_MEDICION_ACTUAL.json) | **HISTÓRICA / OBSOLETA** | Se hizo sobre el candidato deforme anterior `e3b4cf6a…`, no sobre el candidato restaurado `39f2dbf0…`. No puede presentarse como medición del modelo actual. R6 no se cerró. |
| Baseline 3D | [T3_CANDIDATO_3D_BASELINE.json](../docs/references/anatomy_targets/T3_CANDIDATO_3D_BASELINE.json) | **HISTÓRICA, con bandas no auditables** | Altura 1,694744 m del candidato anterior; cadera y muslo no auditables. No es baseline del candidato restaurado. |
| R7 | Estado global y reportes de R7 | **0/368233** | No hay ninguna marca R7 aplicada ni verificada. Cualquier frase de T3 logrado sin R7 es falsa. |
| Medidas R1–R6 de retícula | [RETICULA_MODELO_MEDIDAS.json](../docs/references/motor_proporciones/t3_rgb_v2/reticula_modelo_R1/RETICULA_MODELO_MEDIDAS.json) | **GEOMÉTRICAS, NO VALIDADAS** | `validated=false`; `measurement_fit=false`. R6 de aquí es el retroceso geométrico del centro del PECHO, no el proxy de luminancia R6. No sustituyen targets ni gates. |

## 10. Módulos de apoyo y línea 2D/3D heredada

No están auditados funcionalmente en esta pasada. Se listan para que se sepa dónde están; la falta común es prueba E2E nativa, empaquetado y comprobación de sus dependencias.

| Grupo | Destino | Estado real | Qué falta |
|---|---|---|---|
| Personaje, catálogo y poses | [char.c](../app/src/main/c/char.c), [library.c](../app/src/main/c/library.c), [pro.c](../app/src/main/c/pro.c), [pose_db.c](../app/src/main/c/pose_db.c) | **NO VERIFICADO** | Persistencia y editor 2D/heredado sin E2E de guardar/reabrir; `pose_db.c` no acredita pose anatómica validada. |
| Generación y estilado 2D | [figure.c](../app/src/main/c/figure.c), [ink.c](../app/src/main/c/ink.c), [aesthetic.c](../app/src/main/c/aesthetic.c), [avatar2d.c](../app/src/main/c/avatar2d.c), [ref_style.c](../app/src/main/c/ref_style.c) | **NO VERIFICADO** | No hay prueba de que el avatar o el estilo generados sean el personaje T3 ni de que sobrevivan al guardado. |
| Reconstrucción 3D | [human3d.c](../app/src/main/c/human3d.c) | **NO VERIFICADO / experimental** | Silueta→esqueleto→profundidad→malla→skinning; sin base aprobada ni E2E. |
| Anatomía, crítica y generación rápida | [anatomy.c](../app/src/main/c/anatomy.c), [atelier.c](../app/src/main/c/atelier.c), [fastgen.c](../app/src/main/c/fastgen.c), [tags.c](../app/src/main/c/tags.c) | **NO VERIFICADO** | Son maniquí, filtros y etiquetas 2D. No son validación R1–R7 ni sustituyen el motor de proporciones. |
| Contenido y marca | [method.c](../app/src/main/c/method.c), [brand.c](../app/src/main/c/brand.c) | **NO VERIFICADO** | Contenido visual/textual; sin prueba de clic ni de todas las vistas. |
| Comparador y medidor nativos | [compare_views.c](../app/src/main/c/compare_views.c), [measure_native.c](../app/src/main/c/measure_native.c) | **NO VERIFICADO** | Son utilidades separadas; `measure_native.c` depende de ONNX Runtime y un modelo local, que no están empaquetados en `dist`. No son la validación del flujo T3. |

## 11. Pruebas: qué demuestran y qué no

| Prueba | Evidencia | Qué demuestra | Qué no demuestra |
|---|---|---|---|
| Tests de piezas C | [tests_app_auto.log](../build/reticula_stage/tests_app_auto.log) | `--tests` terminó `TODO OK`. | No es un recorrido de usuario ni valida anatomía. |
| Selftest de compilación | [build_app_auto.log](../build/reticula_stage/build_app_auto.log) | RC0; `MOTOR_T3_PASS`, `MOTOR_REGISTRO_RETICULA_PASS`, 54 fotogramas a 1520×1000. Se activa con `TRAZO_SELFTEST=1`. | No prueba el botón de foto de la ventana ni que la propuesta sea buena. |
| Ejecución del código de la app en binario de consola equivalente | [APP_AUTO_MEDIR_RESULTADO.json](../docs/references/motor_proporciones/t3_rgb_v2/reticula_modelo_R1/APP_AUTO_MEDIR_RESULTADO.json) y [RETICULA_MODELO_MEDIDAS.json](../docs/references/motor_proporciones/t3_rgb_v2/reticula_modelo_R1/RETICULA_MODELO_MEDIDAS.json) | Mismo `WinMain`, `app_load`, `platform_win32`, `scr_photo_auto_medir` y `photo_measure_all`, ejecutado desde `dist` con cwd=`dist`; `APP_AUTO_MEDIR_OK`; 1.186 pares con secciones anotadas. | No es el exe GUI, no es un clic físico, no demuestra calidad y no fue seguido de guardar/reabrir. |
| Prueba del exe GUI con variable de auto-medición | [RUTA_EXE_RESULTADO.json](../docs/references/motor_proporciones/t3_rgb_v2/reticula_modelo_R1/RUTA_EXE_RESULTADO.json) | El lanzador devolvió el control sin dejar archivo ni proceso observable. | No cuenta como prueba nativa ni como fallo del código de medición; simplemente no se pudo observar. |
| Selftest de la app GUI | [2027-01-01_t3rgb_app_auto_medir.md](../docs/pasadas/2027-01-01_t3rgb_app_auto_medir.md) | Se compiló e instaló la app; reporte 6/7 con C4 no cumplido literalmente. | No es PUERTA PRODUCTO aprobada. |
| Clic CUA real | No existe evidencia en esta auditoría. | Nada. | No se probó el recorrido de ratón/teclado en la ventana. |
| Estabilidad del arranque | [ESTADO_ACTUAL.md](../docs/ESTADO_ACTUAL.md#L89-L92) y reportes históricos | Se mitigó un lector sin NUL y hubo cadenas exitosas. | El aborto `0xC0000374` no está certificado como cerrado; no hay prueba de stress actual en esta auditoría. |

## 12. Afirmaciones mías que retiro

| Afirmación mía | Por qué no se sostiene | Corrección verificable |
|---|---|---|
| «La aplicación ya logró T3». | El candidato parte de una base experimental; no hay R1–R6 validados ni aprobación. | T3 **NO APROBADO**. Solo hay un candidato experimental y su render/export. |
| «El bloqueo era el editor o la base y ya está resuelto». | El editor funciona como persistencia, pero la base activa sigue siendo experimental y no existe base aprobada. | El bloqueo anatómico y de validación permanece. |
| «La base calibrada era una mejora». | Se aplicó una deformación global no pedida: cabeza X×0,58/Y×0,75, hombros −0,025 m y cuerpo ×0,92, y se presentó como avance. | Era una alteración no aprobada. Se revirtió la ruta activa, pero la base v03 sigue en disco y aceptada por el aplicador. |
| «R1–R3/R6: 7/7». | Ese porcentaje era de ejecución, no de validez. R6 no se cerró; los targets no están aprobados; R1/R2/R3 son proxies 2D y las mediciones eran del candidato deforme. | R1–R6 **NO VALIDADOS**. R7 0/368233. Los targets siguen pendientes de aprobación. |
| «La retícula está conectada al motor y a la app: 7/7». | La primera medición con 1.186 pares salió del harness desde la raíz. La app lanzada desde `dist` no encontraba el registro hasta corregir la ruta, y después el harness en `dist` falló en `app_load`. | El código C está conectado y la medida se ejecutó en el binario de consola equivalente; la GUI y el clic real siguen sin prueba. Pasada **6/7**, C4 no cumplido literalmente. |
| «La app instalada pasó selftest RC0 y por eso el botón funciona». | Sin `TRAZO_SELFTEST=1`, el exe GUI no ejecuta los autotests. El selftest válido es del build o del binario de consola equivalente; no pulsa el botón de foto. | Un selftest PASS acredita piezas, no el flujo de usuario ni la calidad de la medición. |
| «Quedó restaurado». | El candidato actual `39f2dbf0…` y el `.bin` `75a0b29e…` se regeneraron; no son copia byte a byte de los antiguos `68704706…`/`64aaae3a…`. Además la base v02 sigue siendo experimental. | Restauración funcional de la ruta activa, no byte a byte. Los antiguos están en respaldos; T3 sigue sin aprobar. |
| «La calibración quedó fuera de la ruta activa». | Cierto solo para `aplicar` de laboratorio. La v03 sigue en disco y `blender_t3_editor_apply.py` todavía la acepta (`EXPECTED_CALIB`). | Ruta principal revertida, pero el aplicador conserva una puerta a la base calibrada. |
| «La app mide la foto». | Lo que existe es código que lo hace y una ejecución del **binario de consola equivalente** con una foto y 15 puntos fijos. No hay clic real en la ventana. | El camino de medición está ejecutado en consola equivalente; la app GUI no está demostrada de extremo a extremo. |
| «La app puso la retícula a partir de la foto; ya está conectada». | Hay dos retículas: la estática de [reticula_2d_app.txt](../docs/references/motor_proporciones/t3_rgb_v2/cotejo_reticula_R1/ultima_foto/reticula_2d_app.txt), que es mía y se muestra con un botón, y la observada en tiempo de ejecución. Mezclarlas indujo a error. | La estática no se recalcula; la observada la produce el motor C. Que la GUI la produzca al pulsar sigue sin prueba nativa. |
| «La medida C y la inferencia están controladas anatómicamente». | [motor_inferencia_morfos.c](../app/src/main/c/motor_inferencia_morfos.c#L1-L18) declara propuesta limitada y una sola vista frontal. [trazo_aplicar_medicion_c.py](../tools/trazo_aplicar_medicion_c.py#L3-L10) declara que no valida R1–R6/R7. No hay gate anatómico ni control de saturación demostrado. | Es un ajuste de silueta/contorno. No es una validación anatómica y puede saturar claves. |
| «Las medidas R1–R6 de la retícula son la validación anatómica». | El JSON de la propia app marca `validated=false`, `measurement_fit=false`; R6 geométrico no es el proxy de luminancia. | Son medidas geométricas de secciones. No sustituyen R1–R6 ni desbloquean R7. |
| «La cadena automática 7/7 demuestra que el resultado es válido». | Ese 7/7 fue ejecución de aplicar/render/órbitas/jiggle, no aceptación anatómica. | Ejecución técnica, no validez. |
| «El modelo restaurado ya no está deforme / es un T3 válido». | La cabeza se restauró a dimensiones cercanas a la base, pero el cuerpo sigue sobre base experimental con dosis y sin mediciones aprobadas. | La restauración de cabeza es un hecho; la validez de T3 no. |
| «La aplicación está funcional y se puede usar sin ayuda». | No hay E2E nativo de la mayoría de pantallas, ni guardar/reabrir, ni medición válida. Además hay rutas absolutas y dependencias fuera de `dist`. | La app es un prototipo de desarrollo; no está lista como producto. |
| «La app es autocontenida porque existe `dist`». | `dist` no incluye Python, Blender ni las dependencias de [build/pylibs](../build/pylibs); el código C llama a rutas absolutas de esta máquina. | No se puede distribuir `dist` sola ni probar en otra máquina sin resolver antes el empaquetado. |
| «El selftest y los `MOTOR_*_PASS` equivalen a la validación del producto». | Son tests sintéticos/de piezas. R1–R6/R7 no se validan con ellos. | PASS de pieza, no aprobación anatómica ni prueba de usuario. |
| «`trazo_medir_foto.py` está disponible». | El archivo no existe en `tools/` ni en el repositorio. | No existe. La herramienta manual actual es [trazo_trabajador_foto_manual.py](../tools/trazo_trabajador_foto_manual.py); la ruta C es `photo_measure_all`. |
| «`APP_AUTO_MEDIR_OK` significa que la foto se midió correctamente». | Solo confirma que la función retornó 1. El JSON no trae una medida de calidad aceptada y declara `validated=false`. | Es una prueba de ejecución del código; no una medición válida ni una propuesta aceptada. |

## 13. Lo que no construí

- Una base anatómica aprobada; una T3 final validada y aprobada.
- R1–R6 medidos y validados sobre la geometría final, con targets aprobados.
- R7 aplicado y verificado: **0/368233**.
- Una medición de foto de producción demostrada en la ventana nativa con clic real.
- Prueba de guardar → cerrar → reabrir con el registro conectado.
- Un control anatómico o de saturación de la inferencia C que impida propuestas fuera de rango.
- Regeneración automática del registro cuando cambia el candidato; hoy si no coincide, la app se niega a inferir.
- Medición 2D BODY2 de R3 sobre el candidato actual.
- Prueba E2E de la mayoría de las pantallas, del editor Tamaño en UI, de exportar PNG/GLB y de los módulos externos.
- `trazo_medir_foto.py`, que cité en documentación histórica pero no existe.
- Un paquete limpio, autocontenido, con licencias y QA en otra máquina.
- Certificación de que el aborto histórico `0xC0000374` está cerrado.
- Aprobación del usuario para target alguno o para presentar la app como producto.

## 14. Orden concreto para salir del engaño

1. **Demostrar el flujo nativo, sin atajos.** Abrir el exe instalado, elegir foto, pulsar «Medir esta foto», ver el resultado o la abstención, guardar, cerrar y reabrir. Si el clic real necesita CUA, pedir autorización y hacerlo; no volver a presentar el binario de consola como si fuera la ventana.
2. **Separar “ejecutó” de “es válido”.** Añadir al reporte de auto-medición la métrica de calidad, la abstención y los gates con su resultado; no usar `APP_AUTO_MEDIR_OK` como aprobación.
3. **Empaquetado real.** Eliminar las rutas absolutas de [platform_win32.c](../app/src/main/c/platform_win32.c#L427-L497), inventariar Python/Blender/librerías y probar en una carpeta y una máquina limpias. Sin esto no existe app instalable.
4. **Cerrar la base y los targets.** Decidir y aprobar targets R1–R6; medir R1–R6 sobre la geometría final, resolver R2 sagital, R3 y R6; aplicar y verificar R7 (0/368233). La v03 calibrada debe quedar rechazada o aceptada explícitamente; no puede seguir como puerta oculta.
5. **Endurecer la inferencia.** Gate anatómico, límites/saturación, pruebas negativas, rollback y pruebas de guardar/reabrir. Solo entonces tiene sentido hablar de producto T3.
6. **Auditar pantalla por pantalla** las 21 pantallas restantes y los módulos heredados; hasta entonces todas son «no verificadas», no «funcionan».

## 15. Comprobación de esta auditoría

- **156 enlaces relativos comprobados; 0 destinos ausentes** (se resuelven desde este documento y se ignora el fragmento `#L…`).
- **12 SHA-256 principales verificados contra los archivos en disco; 0 discrepancias**: app GUI, app de consola equivalente, candidato BLEND, GLB, estado, `.bin`, manifiesto, registro binario, sidecar, T3 v01, base v02 y base v03.
- Comprobación de líneas críticas: `photo_measure_all` en [screens_photo.c:1353](../app/src/main/c/screens_photo.c#L1353); `scr_photo_auto_medir` en [1386](../app/src/main/c/screens_photo.c#L1386); `motor_reticula_app` en [865](../app/src/main/c/screens_photo.c#L865); `motor_medida_app` en [987](../app/src/main/c/screens_photo.c#L987); lectura del registro en [1047](../app/src/main/c/screens_photo.c#L1047); acción `aplicar` sobre v02 en [trazo_laboratorio_acciones.py:53](../tools/trazo_laboratorio_acciones.py#L53); `EXPECTED_CALIB` en [blender_t3_editor_apply.py:23](../tools/blender_t3_editor_apply.py#L23); rutas absolutas de procesos en [platform_win32.c:427](../app/src/main/c/platform_win32.c#L427).
- Esta comprobación verifica **existencia, hashes y texto citado**. No convierte en válida ni en aprobada ninguna prueba descrita arriba.
