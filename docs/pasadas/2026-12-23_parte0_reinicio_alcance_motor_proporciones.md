# Reporte de pasada — 2026-12-23 — Parte 0: reinicio de alcance hacia el motor de proporciones 3D↔2D

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T1` — nueva definición aprobada: banco sintético 3D↔2D y cotejador cuantitativo. Esta pasada es la **Parte 0 de gobernanza** previa; no construye aún T1 ni declara capacidades de producto.
- **Fase del PLAN_PRODUCTO:** `0` — cerrar alcance, referencias y representación canónica.
- **Historia de usuario / objetivo anatómico:** «Quiero que Trazo se base en un motor que tome un modelo 3D rigado con su retícula, lo coteje con referencias 2D del mismo modelo y, tras validar el cotejo, analice un vídeo para obtener un modelo 3D con las mismas proporciones.»
- **Entrega verificable:** plan aprobado enlazado desde los documentos rectores; acta de la decisión del usuario; documentos `AGENTS.md`, `ALCANCE_PRODUCTO.md`, `PLAN_PRODUCTO.md`, `ORDEN_HERRAMIENTAS.md`, `PROTOCOLO_COPIA_REFERENCIAS.md` y `ESTADO_ACTUAL.md` con la nueva prioridad y las contradicciones marcadas; ruta y SHA-256 del activo T3 rigado de desarrollo; lista de lo congelado.
- **Prueba de aceptación:** comprobar que los documentos apuntan al mismo plan y a la misma base T3 (`trazo_base_t3_v01_rigged.blend`, SHA-256 `d2d1d05d…`), que el activo abre en Blender con 82 claves, 1 UV, 19 158 vértices y 163 huesos, que la línea SDF queda fuera de la ruta crítica sin borrarse y que esta acta pasa `tools/check_scope.py`. No se modifica ninguna malla.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** No aplica a esta pasada documental: no se declara ninguna capacidad nueva de usuario. La prueba nativa de clic real se exigirá en la parte de integración del motor y en cada capacidad posterior.
- **Método de medición de precisión (obligatorio si `BASE_ANATOMICA`):** No es una pasada `BASE_ANATOMICA`; no se añaden medidas anatómicas ni se valida R6/R7. Se comprueba estructura del activo T3 con Blender en modo lectura y SHA-256 del archivo.
- **Medidas de la base (obligatoria si `PRODUCTO`):** T3 rigado se usa como **activo de desarrollo NO APROBADO**; `measurement_fit=false`, R1–R6 no validados, R7 0/368233. La regla vigente que impedía mostrar una base no validada en pantallas de producto se modifica únicamente según la aprobación explícita del usuario para desarrollo, con aviso visible y sin declarar aprobación final.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** No es una prueba funcional. Del acta documental se definen 6 casos: (1) plan canónico creado y aprobado; (2) `ALCANCE_PRODUCTO` actualizado; (3) `PLAN_PRODUCTO` actualizado; (4) `ORDEN_HERRAMIENTAS` y protocolo/AGENTS alineados; (5) `ESTADO_ACTUAL` actualizado; (6) T3 y congelamiento verificables por ruta/SHA. Umbral 6/6; sin fallo crítico documental.
- **Herramientas existentes que reutilizo:** `docs/INVENTARIO_HERRAMIENTAS_GENERADAS.md`; `tools/check_scope.py`; Blender 5.3 en modo lectura para verificar el `.blend`; copia de rescate `recuperacion_trazo_20261223/`; documentos rectores existentes.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No en esta pasada. Se conservan como evidencia y laboratorio congelado; no se borran.
- **Integración en el generador (obligatoria si `BASE_ANATOMICA`):** No aplica. El activo de desarrollo T3 es la base del motor; su integración al generador será objeto de las partes posteriores con sus propias puertas.
- **Marcas 2D — prioridad y estado (obligatorio si `BASE_ANATOMICA`):** No aplica a esta pasada. El inventario R7 continúa en 0/368233 aplicadas; no se declara cumplimiento.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO` — plan inicial aprobado y nueva prioridad registrada; activo de desarrollo T3 NO APROBADO; sin malla nueva y sin capacidad de producto declarada.

## Pedido literal del usuario

> creo ue el proyecto debe basarse en el modulo que toma el modelo 3D con Reticula y lo coteja con las referencias 2d del mismo modelo 3D yasi puede hacer un analisis de un video y con los fotogramas poder generar un modelo 3d com las mismas proporciones

Después, ante la lectura propuesta del motor, el usuario eligió:

> «Sí: ese es el núcleo; apruebo la Parte 0»

## Qué herramienta/producto mejora esta pasada

- **Capacidad que se prepara:** un motor de proporciones desde vídeo basado en cotejo 3D↔2D, no otra herramienta de escultura.
- **Opciones presentadas:** (A) producto primero con T3 de desarrollo [revisión 1]; (B) mantener la regla estricta de base validada primero; (C) motor de proporciones por cotejo 3D↔2D con T3 rigado como activo de desarrollo no aprobado. El usuario aclaró que el proyecto debe basarse en el cotejo 3D↔2D y aprobó la Parte 0 de esta orientación.
- **Motivo:** el inventario muestra muchas herramientas de escultura/medición sin candidato aprobado, ausencia de rig en la base activa de escultura, sin pose/cámara calibrada y sin clic nativo verificado. La ruta anterior convirtió medios en fines.

## Punto de partida

- **Fase, capa y archivos afectados:** gobernanza de producto; únicamente documentos rectores y este reporte. No se editan mallas, assets, app ni pruebas funcionales.
- **Escena/archivo base y versión:** `assets/models/base_t3/trazo_base_t3_v01_rigged.blend`, 10 585 473 bytes, SHA-256 `d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6`, verificado en lectura con Blender 5.3.
- **Estado en `docs/ESTADO_ACTUAL.md`:** documento desfasado; se antepone una revisión vigente y se conserva el historial como antecedente.
- **Bloqueo o intento anterior conocido que se evita:** acumulación de ramas SDF/Crease/Grab/Boolean sin aceptación; pérdida de checkpoints 015–142; contradicción documental. No se reabre ninguna de esas líneas en la Parte 0.

## Cambio único

- **Qué se cambia:** plan canónico aprobado; revisiones de alcance, plan, orden, protocolo y estado; acta de aprobación. Se incorpora T3 rigado como activo de desarrollo no aprobado y se congela la investigación de escultura.
- **Qué no se toca y por qué:** no se modifica ninguna malla, `.blend`, shape key, rig, app, test funcional ni activo aprobado; no existe base aprobada. Tampoco se reescribe el historial de pasadas anteriores.
- **Parámetros o valores concretos:** activo T3 rigado: `Mujer_Base_MPFB` 19 158 vértices, 18 486 polígonos, 82 shape keys, 1 UV; armature `Mujer_Base_MPFB.rig` con 163 huesos. `measurement_fit=false`, R7 0/368233. Investigación congelada: serie SDF 006–014 y búsqueda R6/R7, Crease, Grab, Boolean, inflates, ajustes de referencia, densificación de landmarks.
- **Copia de seguridad/rollback:** original T3 intacto; copia de rescate verificada en `recuperacion_trazo_20261223/`; documentos previos se conservan en el mismo archivo debajo de la revisión vigente.

## Verificación

### Si `PRODUCTO`

- [ ] Crear/elegir personaje: no aplica; no hay capability nueva en Parte 0.
- [ ] Editar la propiedad objetivo: no aplica.
- [ ] Guardar, cerrar y reabrir: no aplica.
- [ ] Exportar/comprobar fuera: no aplica.
- [ ] No se ha perdido otra propiedad del personaje: no aplica; ningún asset editado.
- [ ] Pruebas automáticas ejecutadas: verificación documental y Blender de lectura; `check_scope.py` sobre este reporte.

### Si `BASE_ANATOMICA`

No aplica.

Capturas, rutas y valores medidos:

- **Antes:** documentos con plan histórico y estado mezclado; sin una revisión vigente que recogiera la idea del usuario.
- **Después:** revisión vigente enlazada desde alcance, plan, orden, protocolo y estado; activo T3 de desarrollo identificado por SHA; línea congelada declarada.
- **Regresión o fallo residual:** no se añade ninguno funcional; siguen sin existir motor, integración nativa de este flujo ni base aprobada. `measurement_fit=false`.

## Resultado y decisión

- **Qué queda realmente aplicado y qué queda pendiente:** aplicada la Parte 0 documental y de trazabilidad; pendientes las Partes 1–6 del plan (banco sintético, cotejador, estimador, vídeo real, integración nativa y continuación del generador).
- **Porcentaje de éxito medido:** 6 / 6 = 100 % de los casos documentales definidos; 0 / 0 capacidades de producto declaradas; fallos críticos funcionales: no evaluados porque no se ejecutó una capacidad nueva.
- **Decisión de pulido o avance:** Parte 0 suficiente para iniciar la Parte 1 solo con nuevo visto bueno (regla del plan aprobado: una parte por vez).
- **¿Avanza la fase?** sí, la fase de gobernanza queda registrada; no avanza la madurez de producto por sí sola.
- **Siguiente paso del PLAN_PRODUCTO:** Parte 1 — Banco sintético de verdad conocida 3D↔2D.
- **¿Necesita revisión/aprobación del usuario?** sí, antes de iniciar la Parte 1.
- **`docs/ESTADO_ACTUAL.md` actualizado:** sí.

## Registro de alcance

- **Capa usada y por qué no es una desviación:** `PRODUCTO`, Fase 0, decisión de alcance y representación canónica aprobada por el usuario. El motor de proporciones se considera el núcleo del generador, no una línea ajena.
- **Activo reutilizable o capacidad de usuario que queda disponible:** T3 rigado como fixture de desarrollo no aprobado; documentos rectores alineados; no se declara capacidad de usuario nueva.
- **¿Se abandonó alguna parte necesaria del flujo?** No se borran las referencias, marcas, hulls ni checkpoints; la investigación anatómica queda congelada fuera de la ruta crítica. El objetivo final sigue siendo un generador editable, vestible y exportable, ahora con el motor de proporciones como núcleo.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
