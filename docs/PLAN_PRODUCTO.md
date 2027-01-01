# Auditoría de herramientas y plan del generador de personajes

## Revisión vigente 2026-12-23 — ruta por partes del motor de proporciones

El plan aprobado por el usuario es
[`PLAN_INICIAL_MOTOR_PROPORCIONES.md`](PLAN_INICIAL_MOTOR_PROPORCIONES.md).
Reemplaza las fases históricas de este archivo como ruta operativa:

- **Parte 0 — Acta y línea base:** ejecutada el 2026-12-23; activo T3 rigado de
  desarrollo fijado por SHA-256; línea de escultura congelada. Sin cambios de
  malla.
- **Parte 1 — Banco sintético de verdad conocida 3D↔2D.**
- **Parte 2 — Cotejador cuantitativo de retícula proyectada vs referencias 2D.**
- **Parte 3 — Estimador de proporciones sobre verdad sintética.**
- **Parte 4 — Prueba con vídeo real; salida `.blend/.glb` con proporciones
  estimadas.**
- **Parte 5 — Integración nativa «Generar desde vídeo».**
- **Parte 6 — Continuar cuerpo editable, apariencia, armario, pose y export.**

Cada parte se cierra con evidencia y visto bueno antes de abrir la siguiente.
La base T3 rigada es un activo de desarrollo NO APROBADO:
`measurement_fit=false`; su uso en desarrollo fue autorizado expresamente. El
objetivo final no cambia. El texto siguiente se conserva como antecedente.

**Antecedente 2026-12-21 (segunda corrección).** El proyecto tiene dos líneas activas e
inseparables: **(A) construir la base anatómica femenina completa y reutilizable**
usando las referencias, relieves, hulls y marcas; y **(B) integrarla en el
generador para que el usuario cree, edite, vista, pose y exporte sus personajes**.
La línea de anatomía NO está fuera de alcance: es la fábrica del activo base.

La pregunta de producto sigue siendo:

La secuencia concreta de herramientas —construir una, probarla, decidir si basta
o pasar a la siguiente— está en [`ORDEN_HERRAMIENTAS.md`](ORDEN_HERRAMIENTAS.md).
Ese documento manda sobre el orden de implementación; este plan describe el
alcance y las fases.

> **¿Puede el usuario crear, editar, vestir, posar, guardar y exportar su propio
> personaje sin perder ninguna elección?**

Y la de la base anatómica:

> **¿El relieve/hull/marcas están produciendo una base femenina completa, editable
> y utilizable por el generador, no solo un experimento aislado?**

## 1. Revisión de lo que ya tenemos

### Aplicación nativa (base aprovechable)

| Pieza | Dónde está | Estado |
|---|---|---|
| App C11/Win32, una ventana, render software, menús, atajos | `app/src/main/c/` | Construye y pasa pruebas. Es la base de la interfaz y del guardado |
| Generador procedural 2D / `CharSpec` / `Look` | `figure.c`, `tags.c`, `char.c`, `fastgen.c`, `screens_*` | Muy desarrollado: cuerpo, rostro, pelo, ropa 2D, poses, paleta y acabados. Sirve de inspiración y para la ficha 2D, pero su resultado no es una malla 3D editable |
| Galería, variantes, búsqueda, azar, método | `screens_gallery.c`, `screens_variants.c`, `screens_diversity.c`, `screens_search.c` | Reutilizables como flujo de selección/presets |
| Fichas, turnaround, PNG transparente | `export.c`, menú Archivo | Sirven de base para export visual; no equivalen a export 3D con ropa y rig |
| Persistencia de personaje | `char.c`, `%APPDATA%\Trazo\personaje.txt` | Funciona en 2D; hay que ampliarla/versionarla para cuerpo y vestuario 3D |
| Pruebas y compilación | `tests/host/test_core.c`, `tools/build_win.py` | 65 pruebas y selftest; base de regresión, faltan pruebas de integración 3D |
| Medición de imagen y comparador nativos | `measure_native.c`, `compare_views.c`, `dist/measure/`, `dist/compare/` | Funcionales; forman parte de la **línea activa de base anatómica** (máscaras, siluetas, comparación). No son el generador final |

### Cuerpo 3D

| Pieza | Dónde está | Lo que da / le falta |
|---|---|---|
| Base adulta MPFB realista con shape keys | `tools/blender_mpfb_base_body.py`, `assets/blender/mpfb_base_curve6..12.blend` | Malla anatómica real, curvas y cintura independientes en `.blend`; no está conectada de forma general al personaje de la app |
| Controles muslo/pecho/cadera que lanzan Blender | `tools/blender_mpfb_morph.py`, `docs/CUERPO_EDITABLE.md` | Generan un BMP con medidas; bloquean la interfaz, no son morph en vivo ni devuelven una malla con ropa |
| Base VRM anime/cómic | `assets/models/vroid/AvatarSample_B.vrm`, `assets/blender/vrm_anime_shape1..4.blend`, `vrm_comic_shape1..4.blend` | Malla, rostro, ojos, pelo y armature reales; los renders son estáticos y el pelo/ropa son en gran parte los del personaje de muestra. Los morphs no están conectados a los sliders de la app |
| Variantes de estudio y diagnóstico | `anime_femenino_mpfb.blend`, `humano_femenino_mpfb.blend`, `screens_review.c` | Útiles como laboratorio de proporciones; son bases fijas, no un personaje editable vivo |
| Reconstrucción 3D desde foto | `human3d.c`, `screens_3d.c`, `tools/makehuman_bridge.py` | Rama experimental de malla/esqueleto por cápsulas y OBJ; no sustituye a un cuerpo con morphs y ropa |
| **Base anatómica femenina desde referencias (línea activa)** | `video_hull_frame0_remesh_v2_candidate.blend` (hull de silueta, 54 152 verts), relieves `ref04_relief*` (2.5D, experimentales), `tools/build_video_voxel_hull.py`, `texture_video_hull_frame0*.py`, `tools/measure_native.c`, `compare_views.c`, pruebas `TEST_ONLY_ref04_marks_uv.blend` | Es el laboratorio de la **forma femenina real**: el hull pasa las tres siluetas pero aún es un envoltorio sin anatomía fina ni textura; faltan volúmenes internos, textura UV consistente y transferir todas las marcas anatómicas. Es la vía para completar el cuerpo base, no un personaje final |

### Vestuario, pelo, cara y pose

| Pieza | Dónde está | Lo que da / le falta |
|---|---|---|
| Vestuario 2D procedural | `char.c`, `figure.c`, `tags.c` | 12 prendas y paletas en el dibujo procedural; no hay prendas 3D equivalentes intercambiables |
| Ropa original VRM | `vrm_anime_b.blend`, `tools/blender_vrm_render.py` | Solo permite mostrar/ocultar el look original; no es un armario editable |
| Catálogo de moda | `screens_catalog.c`, `docs/CATALOGO.md` | Imágenes de looks realistas; sirve de referencia visual, no viste una malla elegida |
| Pelo y ojos | scripts MPFB/VRM y assets empaquetados | En VRM suelen ser fijos del personaje de muestra; en MPFB hay variantes generadas. Falta un sistema de slots/estilos intercambiables y guardables |
| Pose | armature VRM, `pose_db.c`, `pose_db`, `blender_mpfb_pose.py` | Hay huesos y pose desde foto, pero no un editor de pose completo conectado al personaje vestido y exportable |

### Apoyo, IA y fotografía (opcional)

| Pieza | Estado | Papel en el producto |
|---|---|---|
| Motor procedural ligero, ONNX AnimeGANv2, ComfyUI opcional | Funcional/parcial | Acabado o generación de imágenes de apoyo; no entrega por sí solo un personaje 3D editable |
| Foto: 15 puntos, biblioteca privada, entrenamiento, lote | Implementado con límites | Puede sugerir proporciones/pose; no debe reconstruir a una persona ni redefinir el producto |
| Dataset sintético y predictor de anatomía | Dataset base; predictor no entrenado | Útil más adelante para «medir y sugerir», no prioritario para el MVP |

### Lo que no existe o no está integrado

- Un **estado único y versionado del personaje 3D** que reúna cuerpo, cara, pelo, piel, ropa, colores y pose.
- Un **armario 3D**: catálogo de prendas 3D, tallas/morphs, capas, materiales y previsualización sobre el personaje.
- Un **visor/editor 3D dentro de la app** con morphs aplicados en vivo o, como mínimo, un servicio local con progreso, cancelación y resultado persistente.
- **Peinados, ojos, piel y accesorios intercambiables** en 3D.
- **Rig y pose** conectados de extremo a extremo con el guardado y la ropa.
- **Exportación 3D final** del personaje creado (GLB/glTF o formato acordado) con rig, texturas, ropa y pose.
- Un **recorrido de aceptación automatizado** «crear → editar → vestir → guardar → reabrir → exportar → comprobar».
- Una **política de licencias** decidida para MPFB/MakeHuman (GPL) y VRoid (términos de modelo de muestra) antes de distribuir.

## 2. Herramientas que hay que construir o integrar

Prioridad **P0** = imprescindible para el primer MVP; **P1** = siguiente; **P2** = ampliación.

| # | Herramienta a construir/integrar | Base existente que se reutiliza | Terminado cuando… | Prioridad |
|---|---|---|---|---|
| 0a | **Base anatómica femenina completa** (workstream BASE): depurar y completar la malla adulta a partir de relieves/hulls; resolver volúmenes internos, anatomía fina, superficies y textura UV | `video_hull_frame0_remesh_v2_candidate.blend`, scripts de hull/remesh, `ref04_relief*`, `TrazoMeasure`/`TrazoCompare` | La base es un cuerpo femenino utilizable, coherente y validado en varias vistas; no solo una silueta | **P0 (activo)** |
| 0b | **Transferir TODAS las marcas 2D a la malla** (prioridad operativa; R7 = todas las de la zona inferior): inventario completo; aplicar a geometría/UV temprano y verificar entrada=atendidas. **Cuantos más detalles aplicados, más información hay para avanzar** | `TEST_ONLY_ref04_marks_uv.blend` (prueba UV exitosa), `RASGOS_DUROS.md`, referencias 2D autorizadas | Cada marca solicitada está en la malla, se conserva al girar y no fue filtrada ni borrada; el estado de cada pasada de base lo declara | **P0 — PRIORIDAD 1** |
| 0c | **Convertir la base en activo editable**: topología útil, rig, shape keys/morphs para cuerpo, UV y texturas empaquetadas; integrarla a la biblioteca de bases del generador | Malla hull/relieve, base MPFB con shape keys, VRM armature | El generador puede seleccionar la base, cambiar parámetros corporales, guardar y exportar el cuerpo con textura | **P0 (integración)** |
| 1 | **Especificación de personaje 3D** (`CharacterSpec3D`) con versión: base, morphs, piel, ojos, pelo, colores, prendas, pose, cámara | `CharSpec`, `Look`, `screens.h`, guardado de `char.c` | Guardar/reabrir reproduce exactamente el personaje y admite migración de versión | P0 |
| 2 | **Motor de cuerpo editable**: seleccionar base y cambiar alturas, anchura de hombros, cintura, cadera, busto, músculo, brazos, muslos, pantorrillas | Shape keys de `mpfb_base_curve*.blend`, scripts MPFB; malla VRM `vrm_anime_shape*` | Un control cambia solo su zona en la vista previa; el cambio persiste y se exporta | P0 |
| 3 | **Visor/editor 3D integrado** con cámara, luz neutra, giro y encuadre; render bajo demanda con progreso/cancelación si no es tiempo real | `human3d.c`, `screens_3d.c`, rasterizador; puente a Blender en `platform_win32.c` | El usuario ve y gira al personaje mientras cambia parámetros o ropa; no queda la UI bloqueada | P0 |
| 4 | **Sistema de apariencia**: piel/tono, ojos, cejas, boca, pelo por piezas/estilos y colores | VRM (ojos, pelo, materiales), scripts MPFB de pelo/ojos, tags 2D | Se puede cambiar pelo y ojos por un preset guardable y ver el cambio en la malla | P0/P1 |
| 5 | **Armario 3D**: catálogo con categorías, prendas de hombre/mujer adultas, materiales, prenda superior/inferior/calzado/exterior/accesorios | Ropa 2D de `figure.c` como catálogo de diseño; look VRM; `vrm_anime_shape*.blend` como base sin ropa | Se elige una prenda y sigue cuerpo/pose; se guarda en el personaje; hay al menos un conjunto mínimo completo | **P0 (núcleo)** |
| 6 | **Ajuste de ropa al cuerpo**: transferir morphs/shape keys o skinning de la prenda; ocultar piel bajo tela; resolver clipping y capas | Rig VRM y scripts de `blender_vrm_render.py`; scripts MPFB de vestimenta | Combinaciones de cuerpo/ropa sin atravesar piel; la ropa cambia con el cuerpo y la pose | P0 |
| 7 | **Pose editable**: biblioteca de poses, huesos o ángulos básicos, reset, guardar pose y ver la ropa deformándose | armature VRM (125 huesos), pose desde foto, `pose_db.c`, scripts MPFB pose | Elegir/editar una pose, guardarla y reabrirla con el cuerpo y la ropa correctos | P1 |
| 8 | **Proyecto/escena**: nuevo, guardar, abrir, duplicar, deshacer/rehacer; galería de personajes propios y presets | Persistencia 2D, galería, variantes, atajos | Se puede trabajar en varios personajes y volver a uno sin pérdida ni corrupción | P0 |
| 9 | **Exportación 3D final**: GLB/glTF con malla, armature, materiales/texturas, ropa y pose; opcionalmente FBX; ficha PNG/turnaround | Export PNG actual, export OBJ de `human3d`, scripts VRM | El archivo exportado se abre en Blender/visor externo con todo incluido; test de reimportación | P0/P1 |
| 10 | **Selector y empaquetado de base 3D**: una base canónica elegida, recursos offline, tamaño de descarga y licencias declaradas | MPFB GPL + instalación local; VRM/Vroid de muestra | MVP reproducible en una máquina limpia; avisos y licencia visibles | P0 |
| 11 | **Asistente de referencia (opcional)**: sugerir proporciones/pose/color desde una foto o video, nunca obligar a copiarla | `TrazoMeasure`, `TrazoCompare`, `photo.c`, `pose_db.c`, predictor pendiente | Consejos visibles y aceptables/rechazables, sin sustituir decisiones ni crear personajes automáticamente | P2 |
| 12 | **Calidad y entrega**: pruebas unitarias + integración, renders de regresión, auditoría de licencias, paquete fuente/ejecutable | 65 pruebas, selftest, `build_win.py`, scripts de firma | Recorrido completo automatizado y paquete reproducible | P0/P1 |

## 3. Pasos redefinidos del proyecto

### Fase 0 — Cerrar alcance, referencias y representación canónica (P0)
- Leer este plan y `ALCANCE_PRODUCTO.md`: la línea anatómica está ACTIVA. El objetivo no es archivar relieves/hulls/marcas, sino convertirlos en una base femenina completa.
- Escoger la **representación canónica de la base** para el MVP: MPFB realista editable, VRM anime/cómic o la base nueva derivada de la línea anatómica. Recomendación: usar la base anatómica derivada de referencias como fuente de forma y, si hace falta, MPFB para topología/morphs. La otra queda como estilo posterior.
- Fijar formato de export 3D (recomendado **GLB/glTF 2.0**) y qué significa «vestir a gusto» en el MVP (prenda superior + inferior + calzado + colores, como mínimo).
- Criterio de salida: decisión escrita; una sola ruta de base; el trabajo anatómico tiene destino de integración.

### Fase 1 — Base anatómica femenina completa (P0, workstream BASE activo)
- Partir del mejor hull/relieve y de las referencias; resolver los volúmenes internos fantasma, el escalonado y la falta de anatomía fina. El hull del frame 0 con remesh v2 (54 152 vértices, IoU 0,9825/0,9848/0,9802) es el punto de partida actual, no el final.
- **Prioridad de información:** en cuanto la geometría permita colocar las marcas con correspondencia, transferir **todas las marcas 2D a la malla** (R7 y demás marcas visibles). No esperar a un pulido final: cada detalle aplicado es una referencia que ayuda a avanzar y a detectar errores. Mantener inventario y estado de aplicación.
- Completar busto, torso, cintura, caderas, glúteos, piernas, brazos, cuello/cabeza y superficies necesarias para vestir y posar; dar topología útil para edición, rig y ropa.
- Transferir **todas las marcas anatómicas solicitadas** (R7 incluye la zona debajo de los senos) a la malla; verificar que no se pierde ninguna. La prueba `TEST_ONLY` de UV y el relieve son antecedentes válidos.
- Rehacer la textura UV de la base con píxeles/fuentes del video y las referencias vestidas; las poses desnudas solo para detalles anatómicos faltantes (protocolo, sección 5).
- Criterio de salida: base femenina completa, sin huecos ni duplicados graves, validada en varias vistas; lista para pasar a activo editable e integrarse.

### Fase 2 — Base editable e integrada en el generador (P0)
- Convertir la base en activo reutilizable: topología limpia, rig, shape keys/morphs (altura, cintura, cadera, busto, músculo, brazos, muslos, pantorrillas…), UV y texturas empaquetadas.
- Crear `CharacterSpec3D` versionado y unirlo al guardado actual.
- Conectar la base elegida y al menos 6 parámetros de cuerpo a la vista previa; integrar el activo a la biblioteca de bases del generador.
- Implementar nuevo/guardar/abrir/duplicar/undo; visor/editor 3D con giro y luz neutra.
- Criterio de salida: crear un personaje a partir de la base, cambiar cuerpo, cerrar, reabrir y ver diferencias persistentes.

### Fase 3 — Apariencia y armario 3D (P0)
- Slots de piel/ojos/pelo.
- Catálogo de prendas 3D con materiales y categorías; primera colección mínima jugable.
- Ajuste de ropa al cuerpo, capas, clipping y guardado de conjunto.
- Criterio de salida: mismo personaje con al menos dos conjuntos de ropa distintos, ambos persistidos y exportables.

### Fase 4 — Pose, export y comprobación externa (P0/P1)
- Rig conectado a la base; biblioteca de poses; guardar/restaurar.
- Export GLB con malla, rig, materiales, texturas y ropa; reimportar en Blender.
- Criterio de salida: recorrido completo nuevo→cuerpo→cara/pelo→ropa→pose→guardar→reabrir→GLB, verificado por una prueba de integración.

### Fase 5 — Amplitud, rendimiento y opcionales de referencia/IA (P1/P2)
- Más prendas, peinados, ojos, tonos, expresiones, categorías; hombre/mujer adulto según decisión de producto.
- Rendimiento en CPU, progreso/cancelación, caché, presets y galería; empaquetado sin Blender en la máquina del usuario si se puede pre-bakear o usar runtime incluido.
- Foto/video pueden sugerir medidas/paleta/pose; mostrar propuesta y confirmación. TrazoMeasure/TrazoCompare se reutilizan como apoyo de la línea anatómica y de usuario.
- Criterio de salida: un conjunto amplio de combinaciones estables, base integrada y referencias como apoyo, no como obligación para cada personaje.

## 4. Definición de «terminado» para el MVP

- [ ] Base anatómica femenina completa, editable y reutilizable, con licencia/empaquetado decidido.
- [ ] Hull/relieve/marcas usados para completar esa base (no descartados); todas las marcas anatómicas aplicadas y verificadas (R7).
- [ ] Cuerpo editable con ≥6 morphs conectados y persistentes.
- [ ] Piel, ojos y pelo intercambiables y guardables.
- [ ] Armario 3D con mínimo 3 prendas (superior, inferior, calzado) más variantes de color.
- [ ] La ropa sigue al cuerpo y a la pose, sin clipping grave.
- [ ] Pose elegible y guardable.
- [ ] Guardar/cerrar/abrir conserva exactamente el personaje.
- [ ] Export GLB reimportable con malla, rig, texturas y ropa.
- [ ] Prueba automática del recorrido completo y una revisión visual tuya.
- [ ] La base femenina completa está integrada en el generador; las referencias y sus marcas fueron puente de construcción, no el personaje final.

**Estado del plan: aprobado como dirección de trabajo; no hay todavía un MVP
terminado.** Las herramientas se construirán por fases, empezando por completar
e integrar la base anatómica femenina y cerrar el recorrido editable/vestible.
