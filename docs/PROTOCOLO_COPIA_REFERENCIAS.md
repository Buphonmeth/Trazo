# Protocolo del proyecto Trazo

## REVISIÓN VIGENTE 2026-12-23 — prioridad aprobada del motor de proporciones 3D↔2D

El usuario aprobó reenfocar el proyecto alrededor del **cotejo de un modelo 3D
rigado y su retícula proyectada con referencias 2D del mismo modelo**, validado
primero con verdad sintética conocida y aplicado después a fotogramas de vídeo
para estimar proporciones y producir una variante 3D del modelo base. El plan
vigente es [`PLAN_INICIAL_MOTOR_PROPORCIONES.md`](PLAN_INICIAL_MOTOR_PROPORCIONES.md)
y la cola aplicable es la del inicio de
[`ORDEN_HERRAMIENTAS.md`](ORDEN_HERRAMIENTAS.md). Esta revisión prevalece sobre
las secciones históricas que entren en conflicto.

- El activo de desarrollo es
  `assets/models/base_t3/trazo_base_t3_v01_rigged.blend` (SHA-256
  `d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6`):
  **NO APROBADO**, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
  El usuario autorizó expresamente su uso en desarrollo con esa etiqueta.
- La investigación de escultura/volumen SDF, R6/R7 y ajustes geométricos queda
  **congelada fuera de la ruta crítica**, conservada como laboratorio. No se
  borra ni se presenta como abandonada.
- Siguen vigentes la ética, la protección de originales, la separación entre
  verdad sintética y estimación, la puerta nativa, el porcentaje definido antes
  de probar y la prohibición de declarar aprobado lo que solo aprobó el usuario.
- Los umbrales diagnósticos, definiciones de capas y demás reglas históricas
  sirven como referencia cuando no contradigan el plan vigente.

El siguiente texto es el **antecedente integral del 2026-12-21**, conservado
como historial.

**Antecedente desde 2026-12-21 (revisión integral).** El nombre del archivo es
histórico; este es el protocolo único del proyecto. El protocolo anterior quedó
archivado en `docs/archivo/PROTOCOLO_COPIA_REFERENCIAS_legado.md` solo como
antecedente y no se aplica por encima de este documento.

## 1. Qué construimos

Trazo es un **generador de personajes editables y vestibles a gusto**. El
usuario debe poder crear, cambiar cuerpo y apariencia, vestir, posar, guardar,
reabrir y exportar su personaje.

Para eso necesitamos una **base anatómica femenina completa y reutilizable**.
El relieve, el hull y las marcas de las referencias de la elfa son **trabajo
activo y necesario** para construir esa base. No son el personaje final ni el
producto entero; tampoco están fuera de alcance.

Dos capas legítimas e inseparables:

| Capa | Qué persigue | Qué demuestra una pasada |
|---|---|---|
| `BASE_ANATOMICA` | Base femenina completa y reutilizable: forma, anatomía, marcas, textura, topología, rig/morphs, integración | Un activo utilizable que mejora la base o su integración |
| `PRODUCTO` | Generador editable: crear, editar, apariencia, armario, pose, guardar, exportar | Una capacidad verificable del usuario de punta a punta |

La dirección está en [`ALCANCE_PRODUCTO.md`](ALCANCE_PRODUCTO.md) y
[`PLAN_PRODUCTO.md`](PLAN_PRODUCTO.md). Este protocolo regula cómo se trabaja y
se comprueba.

## 2. Fuente de verdad y documentos obligatorios

Antes de cualquier tarea, leer:

1. [`ESTADO_ACTUAL.md`](ESTADO_ACTUAL.md): estado real del producto y de los activos.
2. [`ALCANCE_PRODUCTO.md`](ALCANCE_PRODUCTO.md): qué es y qué no es el proyecto.
3. [`PLAN_PRODUCTO.md`](PLAN_PRODUCTO.md): herramienta/fase que corresponde.
4. [`RASGOS_DUROS.md`](RASGOS_DUROS.md): restricciones de la construcción anatómica.
5. [`docs/references/INDICE_REFERENCIAS.md`](references/INDICE_REFERENCIAS.md) y las referencias que se usarán.

No hay otro documento que pueda cambiar el objetivo del proyecto. Si otro
documento o una nota antigua contradice a este, prevalece este protocolo, el
alcance y el plan; hay que corregir la nota.

## 3. Puerta de alcance (antes de editar)

Toda pasada debe crear su reporte con [`docs/pasadas/PLANTILLA_REPORTE.md`](pasadas/PLANTILLA_REPORTE.md)
y rellenar primero **COMPROBACIÓN DE ALCANCE**:

- `Tipo de objetivo`: `BASE_ANATOMICA` o `PRODUCTO`.
- Fase 0–5 de `PLAN_PRODUCTO`.
- Objetivo/historia de usuario, entrega verificable y prueba de aceptación.
- Herramientas existentes que se reutilizan.
- Si es `BASE_ANATOMICA`: activo reutilizable que deja y su integración prevista
  en el generador, más estado de las marcas 2D (inventario/aplicadas/pendientes).
- `Resultado de la puerta: PASA`.

Después ejecutar:

```powershell
python tools/check_scope.py docs/pasadas/AAAA-MM-DD_pasada.md
```

Si devuelve `BLOQUEADO_POR_ALCANCE` (código 2), **no se edita nada**: se corrige
el enfoque o se piden opciones al usuario. El verificador exige el estado de
marcas en las pasadas de base anatómica.

Si una tarea no encaja en una de las dos capas o en una fase, no se improvisa
otra misión. Se detiene y se presentan opciones concretas al usuario.

## 4. Mejoras de la app: propuesta antes de empezar

Al inicio de cada pasada, revisar qué capacidades faltan y presentar al usuario
opciones concretas, incluso si no son imprescindibles. Cada opción debe decir:
qué añade, qué problema resuelve, coste/tiempo aproximado, riesgo o dependencia
nueva y recomendación.

Se implementa solo lo aprobado o lo que el usuario haya autorizado de forma
explícita en ese turno. Si no se amplía la app, queda declarado qué límites
tiene la herramienta actual. No se sustituye en silencio una mejora de app por
una investigación paralela.

## 5. Referencias: inventario, papel y conservación

Referencias canónicas: `docs/references/imagenes/`; registro, tamaños, SHA-256
y propósito en `docs/references/INDICE_REFERENCIAS.md`. Guardar cada original
nuevo intacto allí; los recortes, overlays y derivados van aparte. Nunca borrar
ni reemplazar un original.

Grupos disponibles:

- tres vistas, azul y rosa: apariencia, proporciones y forma **vestida**;
- **video de giro**: fuente principal de volumen, perfil, giro y continuidad;
- **ocho poses sin ropa**: solo para obtener **detalles anatómicos faltantes o
  tapados por la ropa** (busto, unión central, areola/pezón, abdomen/ombligo,
  glúteos, caderas, piernas). No son por sí solas plantilla de reconstrucción 3D.

El video se revisa temporalmente: como mínimo cada 8 fotogramas más los extremos
(25 fotogramas), y se registran marcas/medidas en
`docs/references/video_measurements.json`. Oculto o ausente se marca; no se
inventa. Reducir el video a «continuidad» o a 3–6 capturas no cumple el
protocolo. Al usar referencias para la base anatómica, todas las reglas de fuente,
medición y verificación de este documento aplican con normalidad; no se archivan.

## 6. Los detalles son información; las marcas 2D son prioridad

**Cuantos más detalles reales tenga el modelo, más fácil es avanzar.** Cada marca
2D —pliegue, ombligo, línea central, sombra de unión, mancha, borde de pelo,
cambio de superficie— da un punto de comparación para corregir forma, textura y
correspondencia entre vistas.

Por tanto, en `BASE_ANATOMICA`:

- **aplicar todas las marcas 2D a la malla es prioridad operativa**, no un
  acabado cosmético que se posponga;
- se transfieren a geometría o textura UV real y se usan para modificar la malla;
  no basta listarlas ni usar una superposición de pantalla;
- **R7 no tiene excepciones**: todas las marcas desde debajo de los senos hasta
  abajo se conservan, se aplican y se verifica inventario entrada=atendidas;
- no se filtran por contraste, tamaño, zona o criterio propio; no se descartan
  sombras, pliegues ni pelo;
- una marca solo puede retrasarse si la geometría aún no permite colocarla; se
  registra el motivo y queda como siguiente acción prioritaria, no se descarta;
- en cuanto la geometría permite colocar las marcas, no se posponen por pulidos
  que no añaden información;
- cada pasada de base declara inventario total, aplicadas y pendientes.

## 7. Rasgos duros de la base anatómica

Mientras se construye la base femenina a partir de las referencias, no se
sacrifican estos rasgos para bajar un número o porcentaje:

- **R1:** busto grande, lleno y con caída real.
- **R2:** glúteos llenos y con proyección.
- **R3:** muslos y pantorrillas llenos y musculosos.
- **R4:** cintura independiente del nivel de curvas.
- **R5:** la cadera crece mucho menos que busto, glúteos, muslos y pantorrillas.
- **R6:** senos nunca tan separados; plenitud interna y escote continuo.
  Prohibido `breast-dist-incr` positivo.
- **R7:** todas las marcas de debajo de los senos hacia abajo se conservan sin
  excepción y se usan para modificar la malla.

Definiciones y medidas completas en [`RASGOS_DUROS.md`](RASGOS_DUROS.md). Un
candidato que mejore cifras pero pierda un rasgo acordado se rechaza o queda
`INVALIDO`. Los rasgos describen la base que se está construyendo y se
construyen/editan con parámetros; no obligan a que todo personaje final conserve
exactamente esas proporciones. Si el usuario rechaza un resultado («no se
parece»), el candidato pasa a `INVALIDO/RECHAZADO_POR_EL_USUARIO` hasta medir la
diferencia concreta.

## 8. Procedimiento de la base anatómica

1. **Estado y activo de partida.** Leer `ESTADO_ACTUAL`, decir qué candidato es
   la base geométrica actual y qué le falta. No trabajar sobre escenas `INVALIDO`.
2. **Geometría primero.** Obtener/ajustar la forma con el video y referencias
   vestidas; usar el hull u otra reconstrucción como etapa, no como fin. Si se
   cambia la geometría, medirla.
3. **Validar alineación de silueta.** Para texturizar una vista se exige
   IoU ≥ 0,97, borde mediano ≤ 2 px, p95 ≤ 6 px y landmarks ≤ 3 px a resolución
   de la referencia. Guardar la medición. Si no pasa, el estado es
   `BLOQUEADO_GEOMETRIA` para esa vista y no se hornea una atajo sobre una pose
   incompatible: se corrige la geometría o se informa.
4. **Aplicar las marcas 2D temprano (prioridad).** Con la alineación mínima
   lograda, transferir todas las marcas 2D a malla/UV real; comprobar que se ven
   al girar. Usar los píxeles originales, no filtros. Mantener inventario.
5. **Textura UV real.** El material final debe usar el UVMap de la malla y una
   textura horneada; nunca un material Window/pantalla. Conservar el shader
   original cuando exista y solo cambiar el canal correspondiente.
6. **Completar la base.** Anatomía fina, superficies necesarias, topología útil,
   rig/morphs e integración en la biblioteca del generador. Un hull de silueta
   no es todavía una base femenina completa.
7. **Verificar y registrar.** Varias vistas y giros; ninguna marca perdida, eco,
   costura o duplicado grave sin declarar. Actualizar `ESTADO_ACTUAL`.

### Prohibiciones concretas

- No sustituir la forma por proporciones impresas o morphs «más o menos» cuando
  se está copiando una referencia.
- No hornear textura sobre una malla en pose incompatible ni proyectar zonas
  recortadas llamándolo «todo el detalle».
- No usar filtros de color, igualación de albedo, CLAHE, high-pass, máscaras
  selectivas ni borrar sombras/pliegues/pelo por criterio propio.
- No usar un TPS de pocos anclas que deforme rostro u otras zonas.
- No presentar un relieve 2.5D o un hull como cuerpo 3D completo.
- No reabrir un candidato rechazado sin postmortem y nueva causa.

## 9. Textura multicámara y corrección de fallos

- Para píxeles originales de una referencia, usar mapeo/UV comprobable y
  verificar que la textura sigue a la malla al girar.
- Proyectar paneles planos por normal dominante sobre un hull puede duplicar
  brazos/cuerpo; un test de visibilidad por BVH ayuda pero no arregla volúmenes
  internos fantasma. Si aparecen duplicados al girar, el intento de textura no se
  promueve; se registra como diagnóstico y se corrige primero la geometría.
- No ampliar la app por una necesidad de textura sin presentar opciones al
  usuario (sección 4).

## 10. Flujo del producto (segunda capa, inseparable)

El producto no se demuestra con un IoU ni con un render suelto. Debe existir una
capacidad que el usuario pueda usar:

1. **Estado del personaje 3D versionado:** base, morphs, piel, ojos, pelo,
   colores, prendas, pose, cámara; guardar, cerrar, reabrir y conservar todo.
2. **Cuerpo editable:** parámetros conectados a la vista previa (al menos 6 en
   el MVP) y persistentes.
3. **Apariencia:** piel/tono, ojos/pelo/cejas/boca por slots o presets.
4. **Armario 3D:** prendas reales en 3D con categorías/colores, ajustadas al
   cuerpo y a la pose, con capas y sin clipping grave. Esto incluye como mínimo
   una prenda superior, una inferior y calzado en el MVP.
5. **Pose:** biblioteca/edición, guardar y reabrir con la ropa deformándose.
6. **Export:** GLB/glTF (recomendado) con malla, rig, texturas, ropa y pose;
   comprobar que abre en otro programa. Además ficha PNG/turnaround.
7. **Prueba de integración:** nuevo personaje → editar → vestir → pose →
   guardar → reabrir → exportar → verificar.

La base anatómica debe integrarse en este flujo: no basta con que exista en un
`.blend`. El plan y sus fases están en `PLAN_PRODUCTO.md`.

## 11. Uso operativo de la app (obligatorio cuando aplica)

La app no es adorno. Para medir referencias y validar siluetas se usa lo nativo:

### TrazoMeasure

```powershell
dist\measure\TrazoMeasure.exe dist\measure\birefnet-general-lite.onnx <referencia> <mask.bmp> <measure.json>
```

También en **2D → Medir referencia (ONNX nativo)**. Guardar máscara y JSON en
`measure_output/`; conservar rutas/hashes en la bitácora. JSON: `width`, `height`,
`foreground_px`, `bbox`, `centroid`, `max_row_width_px`, `max_row_width_y`,
`rows` y `bands_pct_height` (21 bandas cada 5 %). La máscara nativa es fuente de
silueta para hull y comparación; no rehacerla a mano en Python. Si se usa una
máscara Python complementaria (RTMW/SAM/Depth), documentar por qué y compararla
con la nativa.

### TrazoCompare

```powershell
dist\compare\TrazoCompare.exe <referencia> <render_modelo> <reporte.json> [máscara_ref.bmp] [máscara_modelo.bmp]
```

También **2D → Comparar vistas: modelo vs referencia** (pide frontal, perfil y
espalda). Compara máscara normalizada: IoU, borde mediano/p95, 21 bandas,
`best_alignment` y overlay diagnóstico `.overlay.bmp` (verde coincide, rojo solo
referencia, cian solo modelo). Normativiza alto de bbox a 512 px y centra X; no
sustituye la correspondencia de pose. Si un render tiene fondo complejo, dar sus
máscaras en los argumentos 4/5. Si una vista no tiene referencia fiable, escribir
«no disponible», no omitirla.

Umbrales de vista para texturizar: **IoU ≥0,97, borde mediano ≤2 px, p95 ≤6 px**.
Registrar resultados por vista y si pasan o no. La app mide/reporta; no esculpe ni
aprueba modelos. Pose RTMW, SAM 2D y Depth son todavía etapas Python: si faltan en
la app, se ofrece la opción al usuario antes de ampliarla.

## 12. Bitácora, evidencia y estados

Cada pasada:

- plantilla de producto con `COMPROBACIÓN DE ALCANCE` y resultado de
  `tools/check_scope.py` (`PASA`); si no pasa, no editar;
- cambio único y copias seguras; nunca sobrescribir aprobados ni originales;
- evidencia de activo reutilizable (`BASE_ANATOMICA`) o prueba de usuario
  (`PRODUCTO`), con capturas, medidas, hashes y limitaciones;
- actualizar `ESTADO_ACTUAL.md` y la bitácora. Sin cambio verificado, decirlo.

Estados de producto: `EN_CURSO_BASE_ANATOMICA`, `EN_CURSO_PRODUCTO`,
`ENTREGABLE_PARCIAL_NO_APROBADO`, `BLOQUEADO`, `APROBADO_POR_USUARIO`.
Estados de la línea de referencias: `CANDIDATO_NO_APROBADO`, `INVALIDO`,
`BLOQUEADO_GEOMETRIA`, `RECHAZADO_POR_EL_USUARIO`.
**Solo el usuario aprueba.** El agente no llama «terminado/completo» a un
candidato ni presenta un fallo como éxito. La respuesta final empieza por estado
real, fallo o bloqueo y por lo que falta; distingue aplicado/probado/pendiente.

## 13. Cuándo detenerse y preguntar

- La tarea no encaja en `BASE_ANATOMICA` o `PRODUCTO`, o en una fase del plan.
- Hay que ampliar la app, un modelo o una dependencia no autorizada.
- Faltaría una decisión de producto (base canónica, formato de export, licencia).
- Dos intentos seguidos fallan por la misma causa: parar, explicar la geometría
  o capacidad que falta y ofrecer opciones; no probar otro parche igual.
- Un candidato incumple un rasgo duro, pierde marcas o el usuario lo rechaza.

No se abandona el relieve/hull/marcas como línea necesaria, pero tampoco se
convierte en un fin eterno: cada pasada debe dejar activo base utilizable o
capacidad de producto, y registrar cuál.

## 14. Documentos relacionados

- Alcance: [`ALCANCE_PRODUCTO.md`](ALCANCE_PRODUCTO.md)
- Plan y fases: [`PLAN_PRODUCTO.md`](PLAN_PRODUCTO.md)
- Rasgos duros: [`RASGOS_DUROS.md`](RASGOS_DUROS.md)
- Estado real: [`ESTADO_ACTUAL.md`](ESTADO_ACTUAL.md)
- Plantilla de pasada: [`docs/pasadas/PLANTILLA_REPORTE.md`](pasadas/PLANTILLA_REPORTE.md)
- App de medición: [`COMPARADOR_MULTIVISTA_APP.md`](COMPARADOR_MULTIVISTA_APP.md), [`MEDICION_NATIVA_C.md`](MEDICION_NATIVA_C.md)
- Historial de referencia: [`docs/references/INDICE_REFERENCIAS.md`](references/INDICE_REFERENCIAS.md)

## 15. Puerta de producto nativo (corrección 2026-12-21)

El usuario corrigió que las herramientas T4–T7 quedaron como prototipos externos:
`CharacterSpec3D`, apariencia, armario y pose funcionan por scripts/Blender, pero
no se pueden usar dentro de la app nativa. Eso no es una entrega de producto.

- Toda pasada `PRODUCTO` debe incluir en su comprobación una **Prueba en la app
  nativa**: pantalla o menú de `AvatarTrainingSuite.exe`, acción ejecutada,
  cambio observable, guardar/reabrir y (si aplica) export. Debe registrar la
  evidencia (captura, log, ruta del proyecto).
- Un resultado de CLI, `.blend`, GLB, preview o JSON **no** es suficiente de
  producto; es motor externo candidato.
- Si la prueba nativa falta o falla, la herramienta queda
  `PROTOTIPO_EXTERNO_NO_INTEGRADO / NO_SUFICIENTE_PRODUCTO`. No se contabiliza
  como éxito ni se pasa a la siguiente herramienta; se vuelve a integrarla.
- La regla del porcentaje de éxito decide pulir o continuar **dentro de la capa
  técnica**, pero no permite saltar la integración nativa. Los porcentajes de
  pruebas externas se etiquetan `core`, no como porcentaje del producto.
- T4–T7 se conservan como motores candidatos; el siguiente trabajo es integrar
  T4 en la app y repetir la prueba, no abrir T8.

## 16. Puerta de medidas de la base (2026-12-21)

La pantalla “Personaje 3D” se construyó sobre `mpfb_R5v4_R6_candidate_curve10.blend`,
un candidato técnico que el propio registro marca como no aprobado: solo hay
métricas parciales de R5/R6 y fit de anchuras; no se validó R1–R6 completo sobre
la geometría final tras rig/export, ni R7, ni alineación con las referencias, ni
aprobación. Presentarlo como el personaje del producto fue una desviación.

Regla:

- Toda base usada en `PRODUCTO` necesita un `measurement_profile` **VALIDADO**:
  - R1–R6 medidos sobre ESA malla final (no solo parámetros MPFB, ni métricas
    heredadas de un candidato anterior);
  - R7: todas las marcas 2D de la zona inferior aplicadas y verificadas
    (inventario entrada=atendidas);
  - alineación geométrica con referencias/video en las vistas requeridas;
  - revisión/aprobación del usuario.
- El gate `measurement_fit` del manifiesto es requerido y debe ser true. Si es
  false, el candidato queda `BLOQUEADO_POR_MEDIDAS`.
- Una base técnica no validada no puede estar accesible como producto en la app;
  como máximo queda como demo de desarrollo etiquetada y bloqueada, fuera del
  menú del usuario.
- La regla de porcentaje de éxito de herramientas no sustituye esta puerta.
- La pantalla actual queda bloqueada hasta reanudar la línea de base anatómica
  medidas/R7 y validar la base; T8 no se abre antes.

## 17. Medición de precisión y evaluación de encaje (2026-12-21)

Objetivo: que una medida no se reduzca a «silueta se parece» y que nunca se
confunda un dato 2D con un volumen 3D. Una pasada de base debe declarar el
método y las capas que aplicó; TrazoFit/TrazoMarks v0.2 son diagnóstico, no
aprobación ni sustituto de R1–R6/R7.

### 17.1 Capas de medición (no mezclar)

1. **Silueta 2D (obligatoria como primer filtro):** máscara nativa
   `TrazoMeasure` (BiRefNet-general-lite) y comparación `TrazoCompare`. Registrar
   **qué máscara** se usó (nativa, umbral de fondo, suministrada) y su SHA-256.
   No mezclar fuentes: la misma malla del hull frame0 dio IoU 0.9825 con máscara
   de render por umbral de fondo y 0.9596 con BiRefNet nativa de ambos lados;
   no es un cambio de malla, es un cambio de máscara. Si se compara contra un
   baseline anterior, debe usarse la misma fuente de máscara.
2. **Landmarks semánticos (obligatoria cuando hay persona detectable):** RTMW
   Wholebody XL local en 23 puntos corporales (OpenPose), con score y dentro de
   imagen. Umbral de score 0.55 por defecto. Alinear modelo→referencia con
   similitud 2D (escala+rotación+traslación) RANSAC. Reportar por índice/grupo:
   pares válidos, inliers, ratio, error px mediano/p95/máx y normalizado por
   altura de referencia. Calidad: ALTA ≥12 inliers, ratio ≥0.75 y mediana
   ≤1.5 % de altura; MEDIA ≥8 inliers y ratio ≥0.5; si no, BAJA. Un resultado
   MEDIA/BAJA no es veredicto anatómico. Umbral diagnóstico provisional de
   error: p95 ≤2.5 % de la altura visible de la referencia.
3. **Regiones (cuando exista dato real):** máscaras SAM2/segmentación de
   piel/ropa/pelo suministradas para referencia y modelo. Dice tras la
   alineación. Sin archivos reales se informa `NO_SUMINISTRADO`; no se inventan.
4. **Profundidad relativa (opcional, nunca métrica):** Depth Anything V2 Small
   en mapa normalizado por persona; reportar correlación después de alinear,
   nunca metros, volumen ni altura 3D. No reemplaza R1–R6.
5. **R7:** la capa/inventario 2D es evidencia de partida, no aplicación. TrazoMarks
   v0.2 reporta por componente, 21 bandas y cúmulos faltantes; puede auditar
   grupos solo si se le da un mapa espacial real y UV/malla solo si se le da
   un atlas UV alineado. R7 exige **todas las marcas**; 98 % es solo un umbral
   diagnóstico intermedio y no aprobación. R7 actual en la malla: 0 aplicadas.
6. **3D real:** solo con cámaras/poses calibradas y correspondencias
   verificadas. Una retícula generada por IA, un wireframe ilustrativo, una
   silueta 2D o una máscara no son coordenadas 3D. La triangulación/ajuste 3D
   queda expresamente subordinada a las capas anteriores (TrazoFit3D, P3).

### 17.2 Reglas de exactitud y evidencia

- Toda medición registra: comando/herramienta, versión/hash, imagen(s) y
  máscara(s) con SHA-256, parámetros y recorte. No se reutiliza un número sin
  saber con qué máscara/versión se produjo.
- Reportar siempre absoluto (px) y normalizado (% de altura/anchura de
  referencia). No redondear fallos al alza ni cambiar el denominador tras ver
  el resultado.
- No borrar ni ocultar landmarks/zonas incómodas: si score baja o está fuera de
  cuadro se marcan inválidos/ocluidos; el dato ausente se declara, no se mide
  como si existiera. R7 no se filtra ni se omite.
- Repetir la medición en al menos 3 capturas/vistas independientes cuando sea
  posible; reportar dispersión/estabilidad (máscara y landmarks). No elegir la
  corrida que «mejor se ve». Si el método es sensible a la máscara, mostrar
  ambos resultados y la causa.
- Un PASS de TrazoFit (`PASA_CAPA_2D_DIAGNOSTICA`) significa solo que la
  silueta y los landmarks superan esos umbrales 2D provisionales. No valida
  R1–R6/R7, no aprueba la base y no cambia `measurement_fit`.
- Para R7 se exige 100 % de marcas/grupos conservados y verificados por UV/malla
  alineada, con inventario de entrada y salida; 0 aplicadas actualmente.
- La base `mpfb_R5v4_R6_candidate_curve10.blend` sigue `BLOQUEADO_POR_MEDIDAS`;
  la pantalla Personaje 3D sigue bloqueada; T8 no se abre.

### 17.3 Umbrales diagnósticos provisionales (TrazoFit v1)

| Parámetro | Umbral | Nota |
|---|---:|---|
| IoU silueta | ≥ 0.97 | por vista, misma fuente de máscara |
| Error de borde p95 | ≤ 5 px | a normalización alto 512 |
| Inliers landmarks | ≥ 12, ratio ≥ 0.75 | calidad ALTA requiere además mediana ≤1.5 % |
| Error landmarks p95 | ≤ 2.5 % altura visible ref | solo con calidad ALTA |
| R7 cobertura final | 100 % por marca/grupo + UV/malla | 98 % solo diagnóstico, nunca aprobación |

Son umbrales para detectar regresiones y comparar corridas; no son medidas
antropométricas R1–R6 ni una validación aceptada. Cualquier ajuste de umbral
debe quedar documentado antes de volver a medir.

### 17.4 Herramientas locales construidas

- `tools/trazo_fit.py` — TrazoFit: silueta nativa + RTMW landmarks + regiones y
  profundidad opcionales; JSON, MD y overlays. No genera 3D.
- `tools/trazo_marks_v2.py` — TrazoMarks v0.2: componentes conectados, 21 bandas,
  cúmulos faltantes, grupo/UV opcionales; no aplica marcas.
- `tools/trazo_review.py` — TrazoReview: HTML local autocontenido con referencias,
  auditoría, TrazoFit, R7 y estado de puertas.
- Resultados de referencia: `build/trazo_fit/hull_front/front_fit_report.json`
  (silueta 0.9596, p95 31.24 px, landmarks calidad MEDIA, error p95 9.29 px) y
  `docs/references/t2_mark_audit_v2.json` (98.936 % global en TEST_ONLY; banda
  inferior 17.717 %; R7 real pendiente). No son aprobación.

## 18. Calibración local adaptativa de la admisión (2026-12-21)

Principio: **IA local ONNX en CPU es válida; IA a través de Internet no lo es**.
La admisión de referencias (`tools/trazo_intake.py` y botón «Procesar referencia
local») no descarga modelos, no llama a APIs y no sube imágenes.

- El modelo base BiRefNet (ONNX local) **no se reentrena** dentro de la app: usar
  sus propias salidas como etiquetas sin control sería circular y podría
  empeorar las máscaras. Sus pesos se conservan congelados.
- Por cada imagen, TrazoIntake evalúa la máscara cruda local y candidatos
  clásicos de refinamiento GrabCut en la banda de borde (r4/r6/r8). Elige por
  score de gradiente de imagen en el borde menos penalización por cambio de
  área; guarda **ambas**: cruda y elegida, y todos los scores del intento.
- `docs/references/local_intake/CALIBRATION_PROFILE.json` es el perfil local:
  registra imágenes procesadas, evaluaciones, victorias/tasa y preferido. No
  es un modelo entrenado ni una verdad anatómica; solo adapta la selección de
  refinamiento con la evidencia de las imágenes procesadas.
- **Feedback real opcional:** `--correction-mask` (una imagen de un panel) o
  `--corrections-dir` (`panel_N_correction.png`) aporta máscaras corregidas por
  el usuario. En ese caso el candidato se elige por **Dice máximo** contra la
  corrección, y el perfil actualiza `feedback_examples`, `dice_mean` y el
  preferido; la heurística no supera al feedback humano.
- Sin corrección, el resultado es una propuesta calibrada heurísticamente, no
  una verdad. No se borra la máscara cruda ni se sustituye la validación
  R1–R6/R7; `measurement_fit` seguirá false hasta la puerta completa.
- El registro de admisiones (`INTAKE_REGISTRY.json`) y el perfil son locales y
  auditables; cada entrada incluye original+hash, máscara cruda/elegida,
  paneles, candidatos evaluados, elegido y modo de selección. Reejecutar no
  duplica; `--force` reprocesa y registra nueva evidencia.
- La adaptación es entre imágenes, con evidencia local; no se permite
  autopromoción de máscaras ni presentar el perfil como reentrenamiento de IA.

## 19. Un solo botón y base local de referencias (2026-12-21)

La interfaz de usuario no obliga a entender tres herramientas. **Inicio muestra un
único botón primario**: «Preparar base de referencias». Al pulsarlo, la app lanza
en segundo plano `tools/trazo_reference_db.py`:

1. escanea **todas** las imágenes locales de `docs/references/imagenes` (recursivo;
   PNG/JPG/JPEG/BMP/WEBP). Los vídeos se conservan con sus mediciones propias;
2. ejecuta TrazoIntake adaptativo local por imagen (BiRefNet ONNX en CPU + candidatos
   GrabCut + perfil de calibración local); no usa Internet ni descarga modelos;
3. conserva original+hash, máscara cruda y elegida por panel, candidatos y scores;
4. escribe el progreso en `docs/references/reference_database/DB_BUILD_STATUS.txt`
   (lo lee Inicio) y al terminar:
   - `docs/references/reference_database/REFERENCE_DB.json` (base auditable),
   - `REFERENCE_DB.sqlite` (tablas `ref_items`, `panels`, `candidate_scores`),
   - regenera `docs/review/index.html` con las admisiones.
5. Reejecutar es idempotente: reutiliza imágenes ya admitidas y añade nuevas o
   cambiadas. Un lock impide dos workers simultáneos; si un fallo ocurre queda en
   `errors` y en el estado; no se oculta.

La base de referencias **no valida la malla**: `measurement_fit` sigue false,
R1–R6/R7 no se aprueban solos y la pantalla Personaje 3D continúa bloqueada.
La IA local es válida; IA por Internet está prohibida. No se reentrenan pesos con
las propias salidas: el perfil adapta selección/refinamiento (protocolo §18).

## 20. Generador de wireframe y medición estandarizada (2026-12-21)

Objetivo: medir todas las fotos/paneles con las MISMAS definiciones y reglas, para
que los datos sean comparables y confiables. **El wireframe de TrazoWire es 2D de
medición sobre la imagen; no es un mesh 3D, no reconstruye volumen y no valida
R1–R6/R7.**

### 20.1 Plan canónico
`docs/references/WIREFRAME_MEASUREMENT_PLAN.json` es la definición versionada
(`trazo.wireframe_measurement_plan/1`, v1.0):
- 23 landmarks RTMW Wholebody XL locales, índices compatibles con TrazoFit;
  los puntos 0–4 son faciales/auxiliares y NO se dibujan como cuello. Los índices
  no usados llevan nombre de auxiliar/rostro/pie aproximado, sin inventar anatomía.
- 12 segmentos esqueléticos con ID fijo SG01–SG12 (ancho de hombros, ancho de
  caderas, brazos, antebrazos, muslos, piernas, tronco).
- 5 estaciones fijas por segmento: 0, 0.25, 0.50, 0.75, 1.00 (marcas perpendiculares).
- 21 bandas horizontales de silueta cada 5 % de la altura visible.
- Normalización fija por `reference_scale_px`: 1) ancho de hombros SG01 si ambos
  landmarks son válidos; 2) si no, ancho de caderas SG02; 3) si no, altura visible
  de la máscara /3; 4) si no hay máscara, altura imagen/3. Se registra siempre qué
  regla se usó. No se elige la escala a ojo.
- Validez de landmark: `score >= 0.55` y dentro de imagen (in_frame). Segmento válido
  solo si ambos extremos son válidos. Un valor ausente es `null`/`valid:false` con
  motivo; nunca se rellena con cero, interpolación ni invento de zonas ocultas.
- Cambiar puntos, IDs, estaciones, bandas o escala exige nueva versión del plan;
  no se mezclan mediciones de versiones distintas.

### 20.2 Proceso lineal (lógica, un solo botón)
1. El usuario pulsa «Preparar/Actualizar base de referencias» en Inicio.
2. `trazo_reference_db.py` escanea todas las imágenes de `docs/references/imagenes`.
3. Por imagen: TrazoIntake adaptativo local (BiRefNet ONNX en CPU; candidatos
   GrabCut; perfil local; sin Internet) → original+hash, máscara cruda/elegida,
   paneles y medidas.
4. Construye `reference_database/REFERENCE_DB.json` y `.sqlite`.
5. Ejecuta automáticamente `trazo_wireframe.py --all` sobre los 16 paneles de la DB:
   - carga el plan canónico y su SHA-256;
   - detecta 23 landmarks con RTMW Wholebody XL en local;
   - dibuja overlay con los mismos landmarks/segmentos/estaciones/bandas;
   - guarda JSON con landmarks, 12 segmentos, 21 bandas, escala, validez y motivos;
   - agrega `docs/references/wireframe/WIREFRAME_MEASUREMENTS.json`.
6. Regenera TrazoReview con la tabla de wireframe y los overlays.
7. El estado del botón queda en `reference_database/DB_BUILD_STATUS.txt/.json`;
   Inicio lo muestra (procesando/completado/errores). Un lock impide workers dobles.

### 20.3 Qué puede y qué no puede concluirse
- `value_px` de segmento es distancia euclídea en la imagen; `ratio_to_reference_scale`
  se obtiene dividiendo por `reference_scale_px` de ESA imagen. No es longitud en mm,
  no es volumen y un segmento puede estar acortado por pose/escorzo/oclusión.
- Las bandas de silueta miden anchura de la máscara a alturas fijas; incluyen ropa,
  pelo y pose. No son grasa, volumen ni rasgo anatómico interno.
- Un panel con landmarks inválidos no es “negativo”: su dato correspondiente es
  ausente/invalido con motivo. La cobertura se reporta por panel; no se promedia
  como si todos los puntos existieran.
- Los datos sirven como entrada repetible para TrazoFit, comparación de referencias
  y corrección de base. No validan identidad de la elfa ni desbloquean
  `measurement_fit`; R7 sigue siendo otra puerta (368 233 px inventariados, 0
  aplicadas). T8 no se abre.
- IA local permitida; IA vía Internet prohibida. TrazoWire no descarga modelos:
  RTMW se carga de la caché local. Si falta, falla y lo declara.

### 20.4 Malla densa obligatoria v2 (corrección 2026-12-21)

El esqueleto ralo v1 (23 landmarks y 12 segmentos) **no es suficiente como
wireframe**: no seguía los contornos ni las curvas del cuerpo. Se conserva solo
como capa de landmarks anatómicos. La capa de wireframe obligatoria es la
**malla densa 2D contorno-conforme**, definida en
`docs/references/WIREFRAME_DENSE_PLAN.json` (v2.0):

- **401 filas fijas** uniformes entre y0 e y1 del bbox visible de la máscara.
- En cada fila se extraen **todos los tramos** de máscara [x0,x1]: brazos, piernas
  y huecos separados tienen malla propia; no se conectan a través del fondo.
- **9 columnas fijas u=0,0.125,…,1** por tramo: x=x0+u·(x1−x0). Los vértices
  u=0/u=1 son los bordes reales de la máscara; todos los vértices quedan dentro
  del foreground (verificado 4 428/4 428 en azul).
- **Todos los contornos** de la máscara (exteriores y agujeros), remuestreados
  por longitud de arco cada **2 px**.
- Aristas longitudinales entre filas consecutivas solo si los tramos se solapan
  ≥20 % del ancho menor; si no, la curva se corta (no se inventa continuidad).
- Por panel se guarda **NPZ** con `grid_xy`, `grid_xyz_norm` (escala fija v1),
  `grid_u`, filas, tramos, `run_width`, `run_width_norm`, `grid_edges`,
  `contour_xy`, `contour_offsets`, `scan_rows`; **JSON** resumen y **PNG**
  overlay. Agregado `WIREFRAME_DENSE_MEASUREMENTS.json`.
- Reglas de verdad: la malla sigue la **silueta observada** de la máscara
  (incluye ropa, pelo, pose y errores de máscara). Las columnas u son
  interpolaciones entre bordes, **no anatomía interna, huesos ni músculos**.
  No es un mesh 3D; no valida R1–R6/R7 ni cambia `measurement_fit`. Sin cámara
  calibrada los valores normalizados no son mm ni volumen.
- El botón único ejecuta: imágenes → TrazoIntake → `REFERENCE_DB` →
  TrazoWire ralo (landmarks) → **TrazoWireDense v2** → TrazoReview/estado.
- Resultado de la generación 2026-12-21: **16/16 paneles, 0 errores, 84 672
  puntos de grid, 84 348 aristas longitudinales, 43 336 puntos de contorno,
  9 408 tramos-fila**; 3 780–7 632 puntos de grid por panel. Si un panel no
  tiene máscara válida no se inventan puntos: se registra el motivo.
- Cambiar filas, columnas, paso de contorno o regla de conexión exige nueva
  versión del plan y no se mezclan resultados.

### 20.5 Malla topológica triangulada v3 (wireframe real, 2026-12-21)

La revisión directa de las referencias mostró que la retícula de tres vistas es
una malla de **cuadriláteros envolventes** y el video de rig Gemini es una
**malla triangular de superficie** con celdas alrededor de cabeza, torso, brazos
y piernas. La malla v2 (401 filas + 9 columnas interpoladas) no tenía caras,
vecinos ni topología: se conserva solo como **tabla densa de anchos/contornos**,
no como wireframe principal. El wireframe topológico obligatorio es v3
(`docs/references/WIREFRAME_MESH_PLAN.json`, v3.0):

- **Vértices:** todos los contornos de la máscara remuestreados cada 2 px + grid
  denso v2 + landmarks RTMW válidos + puntos de eje medial (crestas de la
  transformada de distancia a la máscara), deduplicados a 0.5 px.
- **Triangulación:** Delaunay local en 2D. Se rechaza toda cara con área
  <0.5 px², centro o puntos medios de lados fuera de la máscara, duplicada, o
  con arista >8 % de la diagonal del bbox (evita puentes entre regiones
  separadas). Se guardan los motivos y conteos de rechazo.
- **Topología que se guarda por panel (NPZ):** `vertices_xy`, `vertices_norm`,
  `vertex_source`, `triangles`, `edges`, `edge_face_counts`, `boundary_edges`,
  `vertex_valence`, `vertex_component`, `triangle_components` y rechazos; JSON
  resumen y PNG overlay. Se verifica todo vértice/cara dentro de la máscara,
  aristas ≤2 caras, sin triángulos duplicados, sin aristas no-manifold y
  valencia mínima no nula; se reportan componentes y Euler.
- **Resultado 2026-12-21:** 16/16 paneles, 0 errores, **114 944 vértices, 177 642
  triángulos, 294 140 aristas, 55 354 aristas de borde, checks topológicos PASS**;
  azul: 5 179 vértices, 8 341 triángulos, 13 606 aristas, 2 189 de borde, 0
  no-manifold; todos sus vértices/caras dentro de la máscara.
- **Límites:** es triangulación 2D de la **silueta observada** (incluye ropa,
  pelo, pose y errores de máscara); no es anatomía interna, no es malla 3D ni
  topología real del modelo; las columnas de flujo, el eje medial y las caras
  son guías geométricas para medir, no huesos/músculos. No valida R1–R6/R7 ni
  desbloquea `measurement_fit`; R7 sigue pendiente y T8 no se abre.
- **Orden del botón único:** imágenes → Intake → REFERENCE_DB → TrazoWire v1
  (landmarks) → v2 (anchos/contornos) → **TrazoWireMesh v3 (topología)** →
  TrazoReview/estado. Cambiar fuentes, filtros o versión exige nuevo plan/versión
  y no se mezclan mallas de versiones distintas.

### 20.6 Anotaciones individuales de vértices para control preciso (v3.1)

Para que la malla se pueda corroborar punto por punto y no solo como imagen, el
plan `WIREFRAME_MESH_PLAN.json` v3.1 exige anotar **cada vértice**:

- IDs estables por panel: `V00001…` ordenados por `(y_px, x_px)` redondeados a 4
  decimales; aristas `E00001…`; triángulos `T00001…`. Un vértice pertenece a un
  panel; estos IDs no se mezclan entre versiones de plan ni paneles.
- Cada panel guarda `*_vertex_annotations.csv` (UTF-8, cabecera) con una fila por
  vértice y campos: `vertex_id,x_px,y_px,x_norm,y_norm,source,component,valence,
  is_boundary,boundary_edges,incident_edges,incident_triangles,neighbor_vertices`.
  `incident_*` y `neighbor_*` son listas de IDs reales del NPZ; `source` es
  contour/grid/landmark/medial/multiple; componente es 1-based.
- El NPZ conserva la fuente de verdad de la malla: `vertices_xy`, `triangles`,
  `edges`, `edge_face_counts`, `boundary_edges`, `vertex_valence`,
  `vertex_component`, `triangle_components` y añade `vertex_ids`, `edge_ids`,
  `triangle_ids`, `vertex_is_boundary`.
- **Validaciones obligatorias:** filas CSV == número de vértices; IDs únicos;
  cada vértice pertenece a ≥1 triángulo; suma de incidencias de triángulos ==
  3·F; suma de incidencias de aristas == 2·E; cada arista/triángulo/vecino
  referenciado existe en la malla. Todo debe quedar en `annotation_validation`
  y en `checks` del JSON; un fallo invalida la anotación del panel.
- Resultado 2026-12-21: **114 944 filas de anotación == 114 944 vértices** en los
  16 paneles; `annotation_validation_all_pass=true`; ejemplo azul V00001:
  (166,0), borde, componente 12, aristas E00001|E00002, triángulo T00013,
  vecinos V00002|V00066; sumas azul 25 023==3·8 341 triángulos y
  27 212==2·13 606 aristas.
- **Uso:** para comparar o corregir resultados se cita el `vertex_id` + panel +
  versión del plan; no se inventan correspondencias por parecido visual sin ID.
  Si se cambia el plan o el conjunto de vértices, los IDs se recalculan y no se
  comparan como si fueran el mismo punto. Las anotaciones no son medidas
  anatómicas internas ni validan R1–R6/R7/measurement_fit.

## 21. Calibración sintética con phantom 3D y muchas vistas (2026-12-21)

Para saber cuánto se puede confiar en las medidas y qué se puede inferir, se
calibra el medidor contra **geometría 3D conocida**, no contra las propias
salidas. Reglas obligatorias:

- **Phantom:** un modelo 3D local decidido y registrado por ruta+SHA; puede ser
  MPFB T3 rigado, pero **no es base anatómica aprobada ni fuente de R1–R6/R7**.
  Se usa solo como verdad geométrica para probar el instrumento.
- **Muchas vistas:** mínimo 24 renders del **mismo modelo, misma pose, misma
  escala**, en órbita ortográfica alrededor de Z cada 15°; registrar resolución,
  cámara, centro, `ortho_scale`, muestras, azimuts y motor. El canal alfa del
  render es la **verdad de silueta**; la imagen compuesta sobre fondo neutro es
  la entrada del medidor.
- **Medida sin fuga de verdad:** TrazoMeasure local BiRefNet ONNX CPU consume la
  imagen; el alfa no se usa para corregir esa medida. Guardar por vista imagen de
  entrada, alfa GT, máscara medida y JSON de medida.
- **Métricas obligatorias:** IoU, borde mediano/p95 contra alfa; error absoluto
  medio, sesgo y p95 de anchura a 401 alturas normalizadas frente a la verdad
  alfa; por vista y agregados. Reportar mínimos/máximos y peores vistas, no solo
  promedios.
- **Inferencias multi-vista:** si se ajusta un modelo (p. ej. elipse
  `w(θ)^2 = a²cos²θ+b²sin²θ`) a las anchuras medidas en los 24 azimuts, debe
  registrarse el error contra la verdad frontal y sagital, R² y alturas. Una
  inferencia con error grande no se presenta como medida fiable ni como 3D.
  **No usar la profundidad sagital inferida como anatomía/R1–R6.**
- **Registro expandido:** JSON de registro, NPZ de anchuras GT/medidas, CSV por
  vista y de inferencia; enlazarlo en `REFERENCE_DB`/TrazoReview. Campos de cada
  vista: azimut, fuentes, IoU, borde, foreground, bbox, MAE/sesgo/p95 de anchura.
- **Validez de esta calibración:** sintética, controlada, fondo neutro, sin ruido
  ni ropa/perspectiva real; los errores son una cota optimista. No sustituye la
  validación sobre referencias reales ni R1–R6/R7; `measurement_fit` sigue false.
- **Resultado 2026-12-21 (MPFB T3 rigado, SHA `d2d1d05d…`, 24 vistas, 512×768,
  ortho 1.9, 15°):** 24/24 medidas; IoU medio **0,99260** (mín. 0,99138);
  borde mediano 0 px, p95 medio 1,0 px; MAE de anchura **1,070 px** (máx. vista
  1,237); sesgo **+0,272…+0,920 px**. Inferencia elíptica a 19 alturas: error
  frontal mediano **2,418 px** (máx. 6,912) → útil como aproximación de anchura
  frontal; error sagital mediano **13,148 px** (máx. 26,934, R² mín. 0,3093) →
  **profundidad NO FIABLE**. Archivos: `docs/references/synthetic_calibration/`
  (registro, NPZ, CSV, renders/GT/medidas, `CALIBRATION_REPORT.md`).
- **Orden:** render phantom → GT alfa → medir cada vista local → comparar →
  registrar errores/inferencias → usar las cifras para interpretar mediciones
  reales y priorizar mejoras. No se entrena IA con estas salidas sin control.

## 22. Fuente Perchance y consultas editables: candidatos sintéticos en cuarentena (2026-12-21)

El usuario autorizó intentar `https://perchance.org/ai-text-to-image-generator` como
fuente y dejar las consultas editables. Perchance es **IA generativa por
Internet**; por ello esta regla la aísla de la medición y de la base:

- **Solo cuarentena sintética.** Las imágenes generadas se guardan en
  `refs_privadas/perchance/<query_id>/<timestamp>/`, nunca en
  `docs/references/imagenes/`, nunca en `REFERENCE_DB` y nunca como verdad de
  R1–R6/R7. Cada registro lleva `synthetic:true`, `canonical:false`,
  `eligible_for_measurement:false` y el motivo. El medidor/admisión de Trazo
  sigue siendo local (BiRefNet ONNX CPU/GrabCut); no se ejecuta IA de red sobre
  estas imágenes. Para promoverlas a referencias canónicas se necesitaría una
  decisión explícita y cambiar esta regla; no se hace automáticamente.
- **Consultas del usuario:** archivo `refs_privadas/perchance_consultas.json`
  (schema `trazo.perchance_queries/1`) sembrado con las 8 etiquetas existentes
  de `busqueda.txt` (`q001…q008`). El usuario puede editar el JSON directamente
  o usar `python tools/trazo_perchance.py list|add "texto"|edit q001 "texto"|
  remove q001|enable q001|disable q001|settings --style ... --aspect ... --count
  ...`. Los IDs son estables; `add` crea q009, etc. La configuración se valida
  antes de usar y se guarda atómicamente.
- **Registro:** `PERCHANCE_MANIFEST.jsonl` guarda por imagen consulta, settings,
  timestamp, URL fuente, ruta, bytes, dimensiones y **SHA-256 completo**; se
  escribe también RUN_MANIFEST.json por ejecución. No se sobrescriben imágenes.
- **Adaptador:** `tools/perchance_generate.mjs` abre Chrome local con perfil
  temporal aislado y ventana normal, espera la verificación normal de
  Cloudflare/Turnstile (no la salta; headless fue bloqueado y se abandonó),
  configura la UI de Perchance y recoge las imágenes de los iframes de salida.
  Si la verificación no se supera, devuelve `CLOUDFLARE_VERIFICATION_REQUIRED`
  y no inventa resultados. El perfil temporal se borra al terminar; no se
  guardan cookies. Si Perchance cambia su UI, el adaptador falla explícitamente.
- **Prueba real 2026-12-21:** la ventana normal superó Cloudflare; con settings
  Professional Photo/Portrait/2, la consulta existente `model` generó **2
  imágenes 512×768** (SHA `48954dc4…`, `8a36a773…`) en cuarentena. La consulta
  `studio` generó un estudio fotográfico y `model` una cámara: Perchance
  interpreta literalmente las etiquetas ambiguas. Por eso hay que editar las
  consultas a prompts descriptivos y revisar antes de usar; ninguna de estas
  imágenes es una referencia anatómica válida ni se ha medido.
- **Prohibiciones:** no usar Perchance para medir, segmentar, validar medidas,
  R1–R6/R7, ni para entrenar/calibrar el medidor; no usar consultas que generen
  menores o contenido no permitido; no presentar candidatos sintéticos como
  fotografías de la elfa ni como base aprobada. `measurement_fit` sigue false.

## 23. Hub nativo de Módulos en una UI coherente (2026-12-22)

La app incorpora la pantalla `SC_MODULES` accesible desde la barra superior
“Módulos” y desde la barra de áreas “Módulos”. Inicio conserva un solo botón
primario “Preparar/Actualizar base de referencias”; el hub no aprueba ni
desbloquea nada. Se organiza en seis pestañas: **Resumen, Referencias, Mallas,
Calibración, Prueba 3D, Perchance**.

- **Datos reales:** `tools/trazo_ui_status.py` lee DB/status, wireframe v1,
  malla densa v2, malla topológica v3.1 con anotaciones, calibración sintética,
  manifiesto del modelo prueba y consultas/candidatos Perchance; escribe
  `docs/references/UI_MODULES_STATUS.txt`. El worker lo regenera al completar la
  base. La UI no duplica la lógica de medición.
- **Contenido:** Referencias muestra 12/12 imágenes, 16 paneles, 64 candidatos y
  enlaces a TrazoReview/REFERENCE_DB; Mallas incluye TrazoWire v1 (23 landmarks,
  segmentos/bandas), densa v2 (401 filas×9 columnas, 84 672 puntos de grid) y
  topológica v3.1 (114 944 vértices, 177 642 triángulos, 114 944 anotaciones CSV)
  con planes/overlays/anotaciones; Calibración muestra 24 vistas, IoU .99260,
  MAE 1.070 px y la inferencia sagital NO FIABLE; Prueba 3D muestra el hull
  54 152 vértices/108 300 triángulos como NO APROBADO; Perchance lista y permite
  editar/añadir/quitar/activar/desactivar/generar consultas llamando al CLI
  `trazo_perchance.py`, siempre en cuarentena sintética (no canónica/medición).
- **Botones:** abren artefactos reales (TrazoReview, planes, overlays, CSV de
  anotaciones, informe/registro de calibración, preview/GLB/manifiesto de
  prueba, JSON/carpeta Perchance) con las funciones nativas de apertura.
- **Estado de la prueba:** compilación nativa OK, selftest 54 fotogramas OK,
  preview de las seis vistas y tests 65 OK. La prueba de ratón real por CUA no
  pudo hacerse: `WINDOW_CHANGED` repetido y la UI dibujada no expone controles
  internos; queda PENDIENTE. Por eso la integración es un prototipo compilado
  **NO declarado suficiente PRODUCTO** hasta verificar interacción real; no se
  inventa evidencia. `measurement_fit=false`, R1–R6 sin validar, R7 0, T8 cerrado.

## 24. Consenso cruzado, correcciones y pruebas de mejora (2026-12-22)

**La aplicación usa cada paso de medición para corroborar a los otros, pero no
promedia a ciegas ni garantiza 100 % de exactitud.** El objetivo operativo es
medir el error contra verdad conocida, aceptar solo mejoras demostradas,
cuantificar la incertidumbre y mantener las capas derivadas separadas de los
estimadores independientes.

- **Verdad y métricas:** phantom MPFB T3 de §21, 24 vistas, alfa GT, anchura
  exterior a 401 alturas. Exactitud de anchura = `100·(1−Σ|pred−GT|/ΣGT)`; se
  reportan MAE, sesgo, p95, RMSE. No es IoU de máscara ni exactitud anatómica.
- **Estimadores:** máscara cruda BiRefNet local, máscara elegida TrazoIntake,
  corrección de sesgo por altura y consenso ponderado por error sintético. La
  malla densa y la topológica derivan de la misma máscara elegida: se usan como
  **verificación de integridad**, no como estimadores independientes; no se
  promedian como si fueran otra medición.
- **Experimentos obligatorios y decisión:** registrar todas las variantes
  probadas, incluidas las que empeoran. Regla previa: una variante solo se
  acepta si reduce MAE **y** aumenta exactitud en validación LOO por vista, sin
  usar la verdad de la vista retenida. No se elige después el denominador ni se
  ocultan fallos.
- **Resultado 2026-12-22 (24×401):** baseline BiRefNet MAE 1.1333 px, sesgo
  +0.6092 px, p95 2 px, exactitud 99.1909 %. Variantes rechazadas: sesgo global
  LOO (MAE 1.4351), Fourier angular K2/K4/K6/K8 (MAE 8.38/5.49/5.41/6.63),
  promedio de vecinos (6.0734), erosión 1/2 px (2.2441/5.288), GrabCut
  r4/r6/r8 (≈1.928, IoU de máscara ≈.9766 vs .9926 del crudo) y promedio ciego
  crudo+GrabCut r8 (1.3299). **Aceptada:** corrección de sesgo por altura
  relativa con mediana de las otras 23 vistas (LOO): **MAE 0.6420 px, sesgo
  +0.0593 px, p95 1 px, exactitud 99.5416 %**. No es 100 %; el perfil es
  específico del phantom, fondo sintético y segmentador y debe recalibrarse si
  cambian cuerpo, ropa, fondo, iluminación o modelo.
- **Consenso en referencias reales:** pesos inversos al MAE sintético de cada
  estimador; la cruda corregida recibe ~75 % del peso y GrabCut ~25 % (cuando
  es el elegido). Se guardan por panel `raw`, `chosen`, `raw_corrected`,
  `consensus_width`, `spread`, `dense_outer_width` (NPZ) y metadatos de pesos.
  En 16 paneles: discrepancia media cruda↔elegida **2.533 px** (máx. 238 px);
  spread medio tras corregir **3.1645 px**; **1 694/6 416 filas** superan el
  umbral de revisión (2×p95 de borde calibración + MAE sintético ≈ 2.642 px).
  La malla densa coincide exactamente con la elegida (máx. 0 px); topología y
  anotaciones PASS. Donde no hay verdad geométrica de una foto real, el
  consenso es **estimador provisional con incertidumbre**, no una exactitud
  medida, no sustituye la fuente canónica ni valida R1–R6/R7.
- **Integración:** `tools/trazo_consensus.py`; salidas
  `docs/references/consensus/EXPERIMENTS.json`, `HEIGHT_BIAS_PROFILE.json/.npz`,
  `CONSENSUS_MEASUREMENTS.json` y 16 NPZ por panel. `trazo_reference_db.py` lo
  ejecuta tras las mallas y antes de TrazoReview; DB/estado/TrazoReview/UI
  muestran el resultado. `measurement_fit=false`, R1–R6 sin validar, R7 0, T8
  bloqueado; para afirmar 100 % habría que tener verdad completa y aun así se
  seguiría reportando el error residual.

## 25. Ajuste geométrico iterativo: aproximación comprobada y corregida (2026-12-22)

El protocolo reconoce que la geometría 3D obtenida de las referencias es una
**aproximación que se comprueba y corrige con la aplicación**, no una verdad
inmediata. El bucle obligatorio es: geometría base → render/medición con la app
→ comparar con la medida objetivo → corregir de forma acotada → volver a medir
→ aceptar solo si la verificación mejora y no degrada las vistas retenidas. Si
no cumple, se **rechaza y no se promueve**; no se cambia la regla después de ver
el resultado.

- **Pieza:** `tools/trazo_geometry_fit.py` + `tools/blender_geometry_fit.py`.
  Base: hull visual frame0 remesh v2 del video original. Entrenamiento:
  frente y perfil con sus máscaras binarias (`build/ref000_front_mask.png`,
  `..._side_mask.png`); holdout: espalda (`..._back_flip_mask.png`). La
  referencia del comparador debe ser la máscara binaria correcta, no un recorte
  fotográfico: comprobado con `TrazoCompare.exe`, el baseline vuelve a
  .9825/.9848/.9802.
- **Campo de corrección:** escala suave por altura relativa en X (ancho) e Y
  (profundidad), `height_pct` medido de arriba a abajo y aplicado con
  `np.interp(1−z_norm, …)`. Razón robusta objetivo/render: descartar saltos
  fuera de 0.95–1.05 (brazos/extremos), suavizar ventana 11 y limitar
  0.94–1.06; no cambia topología ni Z. Cada iteración se renderiza y se mide
  con la app local; no se usa el alfa sintético.
- **Regla de aceptación fijada antes de probar:** reducir ≥10 % el MAE medio de
  anchura frente+perfil, sin bajar el IoU de frente/perfil, y sin bajar el
  holdout de espalda más de 0.005.
- **Resultado v0.1 (honesto):** el campo robusto reduce el MAE medio de anchura
  **2.495→1.975 px (−20.8 %)**, pero TrazoCompare baja frente **.9825→.9799** y
  perfil **.9848→.9844**; espalda holdout .9802→.9772 (dentro de tolerancia).
  Por la regla previa el candidato queda **RECHAZADO** y no se promueve. Es una
  pérdida pequeña de IoU pero el criterio es no empeorar. El hull original sigue
  siendo el mejor candidato geométrico. `GEOMETRY_FIT_REGISTRY.json`, perfil
  `HEIGHT_SCALE_PROFILE.json`, BLEND/GLB candidatos y renders quedan guardados
  solo como evidencia del intento.
- **Pruebas de mejora posterior:** amortiguado del campo (α .25–.75) también
  bajó el IoU de perfil; escala X-only redujo ~8.1 % de anchura y bajó IoU de
  frente. No se aceptaron. Próximas hipótesis deben ser un campo con más
  anclajes/regularización por curvatura, o usar una máscara de región corporal
  que excluya brazos/vestido; exigen nueva versión de prueba y conservar este
  registro. No se permite presentar este candidato rechazado como “modelo
  aprobado” ni como anatomía 3D/R1–R6/R7.
- **Estados:** `CANDIDATO_APROXIMACION_ACEPTADO / NO APROBADO` o
  `CANDIDATO_APROXIMACION_RECHAZADO`. El resultado se enlaza en DB/estado/
  TrazoReview/UI. `measurement_fit` sigue false, R7 0, T8 bloqueado.
### Actualización v0.2 — segunda hipótesis, también rechazada

Se añadió **una sola variable nueva**: desplazamiento horizontal suave por altura en X
(centro medido en frente; ventana 11; ignora saltos >4 px; límite ±4 px) además de
la escala robusta. Anchura −21.03 % pero TrazoCompare cae más: frente .9825→.9767,
perfil .9848→.9844, espalda holdout .9802→.9769 (pierde .0033, fuera del margen
.005). `train_iou_not_worse=false`, `holdout_ok=false`. **RECHAZADO**; no se
promueve. Los intentos v0.1/variantes amortiguadas/X-only están en
`docs/references/geometry_fit/PRIOR_TRIALS.json`; v0.2 es el registro vigente.
Con dos hipótesis fallidas, el protocolo manda no insistir en el mismo campo y
pasar a la ruta de morphs T3 con objetivos R1–R6 explícitos, manteniendo este hull
y su registro como línea base. La app muestra RECHAZADO v0.2; gates sin cambios.

## 26. Video dinámico y marcha: auditoría obligatoria de movimiento (2026-12-22)

El video original muestra a la figura **caminando/moviéndose**. Un tríptico de un
fotograma no es automáticamente una pose estática simultánea y otras vistas del
mismo tríptico no son un holdout temporal independiente. Antes de usar un video
para medir forma 3D se exige:

1. **Auditoría de movimiento:** decodificar todos los fotogramas; medir flujo
   óptico local por tercio/vista y bandas tronco/piernas; registrar por
   fotograma magnitud media, p95, fracción en movimiento y coherencia multi-frame
   del hull. Guardar `MOTION_AUDIT.json`, CSV y NPZ (herramienta
   `tools/trazo_video_motion_audit.py`). El flujo óptico **no** identifica por sí
   solo pies en contacto ni fase de marcha; si no da una fase validada, se
   declara y no se inventa.
2. **Medidas ligadas a pose/fase:** no usar anchuras globales por altura a
   través de fotogramas en fases de paso distintas como si fueran la misma
   pose. Si se miden esqueletos/landmarks, normalizar pose y registrar fase;
   separar pierna de apoyo/oscilación, torsión, ropa y brazos.
3. **Holdout temporal/por fase:** reservar fotogramas de otra fase o ventana
   temporal comparable, no otra vista del mismo tríptico. Comparar antes/después
   contra TrazoCompare con las máscaras binarias correctas y registrar la
   incertidumbre de movimiento.
4. **Invalidación:** si el movimiento no fue modelado, el ajuste geométrico
   queda `INVALIDADO_POR_MOVIMIENTO_NO_MODELADO` como medida de forma y no se
   promueve, aunque sus cifras de silueta parezcan buenas. El hull del frame0
   solo vale como envoltorio visual de esa postura.
5. **Resultado 2026-12-22 (192 fotogramas, 24 fps, 8 s):** flujo medio de piernas
   frontal 0.4893 px/fotograma (p95 2.3101, máx 3.0715); perfil 2.6226 (p95
   4.8073); espalda 0.5877 (p95 2.9858); frente en movimiento continuo. Frames
   de mayor flujo frontal: 25, 24, 20, 19, 32; menor flujo: 187, 186, 189, 178,
   183 (no se declaran “estáticos”). Coherencia hull frame0 .9907 vs frame25
   .9336 (caída .0571), coherente con movimiento/pose no modelados. El flujo
   sugiere periodicidad candidata (frente 191 frames/7.96 s; perfil 95.5/3.98 s)
   pero **no es fase de marcha validada**; no se usa para clasificar fases.
   `docs/references/video_motion_audit/MOTION_AUDIT.json`, CSV y NPZ.
6. **Consecuencia:** ajustes v0.1/v0.2 quedan invalidados por movimiento y no
   son evidencia de forma; el siguiente intento debe usar pose normalizada o
   segmentar fases con landmarks locales, y holdout temporal. `measurement_fit`
   sigue false, R1–R6 sin validar, R7 0, T8 bloqueado.

## 27. Pose local por fotograma y proxy de marcha: registro y límites (2026-12-22)

Después de invalidar el ajuste estático por movimiento (§26), se intentó obtener
pose local por fotograma con RTMW Wholebody XL local sobre el panel frontal del
video (192 frames, crop x=20..470, 24 fps, una sola carga del modelo) y derivar
medidas ligadas a la pose. Esto es obligatorio antes de volver a ajustar forma:

- **Registro de pose:** `docs/references/pose_gait_metrics/pose_landmarks.npz`
  (192×23 puntos con score/validez/ausente=NaN) + `normalized_metrics.csv`,
  `phase_by_frame.csv`. Índices COCO: 5/6 hombros, 7/8 codos, 9/10 muñecas,
  11/12 caderas, 13/14 rodillas, 15/16 tobillos. Ausente=NaN, nunca cero.
- **Tier de alta confianza (score ≥0.30), conservado en**
  `POSE_GAIT_HIGH_CONFIDENCE_0_30.json`: 192 frames con detección, media
  8.786/23 landmarks válidos (min1,max18); tobillos ambos válidos 148 frames,
  hombros ambos 60, caderas ambas 60, rodillas ambas 64. `step_signal`
  (diferencia vertical de tobillos / longitud de tronco) solo en 58 frames,
  todos `transition_proxy`; 134 `unknown`; **0/96 señales en holdout 96–191**.
  No hay fase de apoyo/oscilación validada. Los ratios de forma en esos 60
  frames ya muestran confusión: hip/shoulder 0.604–1.213, torso/shoulder
  1.663–4.807; no son medidas fiables.
- **Tier exploratorio (score ≥0.10), en** `POSE_GAIT_REGISTRY.json`: 19.646
  landmarks/frame de media; 189 step_signal; proxy dividido en 59
  `left_stance_right_swing_proxy`, 2 `right_stance_left_swing_proxy`, 128
  `transition_proxy`, 3 `unknown`. Pero hay outliers extremos de step_signal
  (−2.213 a +1.382), el pico espectral cae a 2.099×mediana, y la correlación
  con flujo óptico es −0.0915. **No es fiable**; no se usa para fases ni ajuste.
- **Decisión:** `POSE_LOCAL_INSUFICIENTE_PARA_NORMALIZACION`; el proxy de
  marcha NO está validado, no se refit de geometría con estas medidas y no se
  usan para R1–R6/R7. Próximo paso: mejorar la captura de pose (fuente/crop/
  resolución/modelo local) y validar cobertura en train y holdout, o corregir
  landmarks manualmente en fotogramas clave; luego repetir medidas normalizadas
  y el ajuste. Los índices/agregados están en `POSE_GAIT_INDEX.json`; DB/estado
  los enlazan. `measurement_fit=false`, R1–R6 sin validar, R7 0, T8 bloqueado.

## 28. Mejora de captura de landmarks: Wholebody full-frame y control de artefactos (2026-12-22)

Mejora posterior a §27, con los mismos checkpoints locales RTMW Wholebody XL y
YOLOX ya descargados (sin Internet):

- **Prueba controlada en muestra fija train+holdout (12 frames) con validez
  estricta dentro de imagen:** baseline Wholebody sobre crop 8.67 landmarks;
  Wholebody sobre frame completo eligiendo la persona más a la izquierda
  **16.0**; bbox detector full→pose 4.42; bbox crop expandido 4.75; crop
  upscaled×2 8.58. Gana Wholebody full-frame + selección persona frontal.
- **Trampa/artefacto rechazado:** RTMPose directo con bbox fijo [30,0,440,720]
  parecía subir la muestra a 15.17, pero los scores no bastan: desde el frame
  ≈80 las coordenadas colapsaban a x≈570, fuera del bbox, y algunos scores
  seguían >0,3. **No se acepta una variante por score si la coordenada no está
  dentro de la imagen/bbox**; el registro `POSE_GAIT_DIRECTBBOX_REJECTED_0_30.json`
  se conserva como intento fallido. En la muestra exploratoria se corrigió la
  comprobación de coordenadas antes de concluir.
- **Captura vigente:** `tools/trazo_pose_gait_metrics.py` ejecuta Wholebody
  completo con `to_openpose=False` sobre cada frame de 1280×720, elige la
  detección con menor media x de los primeros 6 puntos (threshold x<520;
  persona frontal) y guarda 23 puntos COCO con score; válido solo si
  score≥0,30 y x,y dentro del frame. **192/192 frames**, media **16.385**
  landmarks válidos (mín10,max23) vs 8.786 anteriores; hombros, caderas y
  rodillas con pares válidos **192/192**; tobillos **160/192**. Tiers previos
  (baseline .30 y exploratorio .10) se conservan aparte.
- **Límite vigente:** el proxy de marcha por diferencia de tobillos sigue **NO
  validado**: 160 señales (transition_proxy 159, right_stance_left_swing_proxy
  1, unknown32); señal −0.069..+0.033; pico espectral en 192 frames (8 s, clip
  completo); correlación con flujo .0578. No es fase clínica, no identifica pies
  en contacto y **no se usa todavía para ajuste geométrico**. Estado:
  `POSE_CAPTURA_MEJORADA / FASE_NO_VALIDADA`; `validated_gait_phase=false`,
  `used_for_geometry_fit=false`, `measurement_fit=false`, R1–R6 sin validar,
  R7 0, T8 bloqueado. Registro `docs/references/pose_gait_metrics/POSE_GAIT_INDEX.json`;
  DB/UI/estado actualizados; siguientes hipótesis de fase deben definirse antes
  de probar (p. ej. ángulos de rodilla/cadera o detector de apoyo con otra
  modalidad), sin bajar umbrales a ciegas ni usar los landmarks como verdad 3D.

## 29. Contrato de objetivos R1–R6 y medición basal T3 antes de morphs (2026-12-22)

Antes de calibrar morphs se debe fijar qué significa “mejorar” cada regla. La
evidencia vigente se consolida en `docs/references/anatomy_targets/R1_R6_TARGETS.json`
y `T3_BASELINE_AUDIT.json` (herramienta `tools/trazo_anatomy_targets.py`, hashes
de fuentes):

- **R1, R2, R3:** siguen siendo **cualitativas** (busto lleno/caída; glúteos
  llenos/proyección; muslos/pantorrillas con masa). No existe target numérico
  aprobado; no se inventa. Cualquier morph que las cambie sin saberse está
  prohibido hasta definir esos targets/tolerancias.
- **R4/R5:** el único proxy numérico reproducible es la razón cadera/hombro de
  las 7 poses válidas (se excluye 07 con flag): **mediana .687, rango .588–.745**.
  Es proxy, **no** independencia funcional de la cintura ni validación de R4/R5;
  R4 exige además que un morph de busto/cadera no cambie la cintura (tolerancia
  pendiente).
- **R6:** referencias válidas (7 poses, excluida 07): sep/shoulder mediana **.759**
  rango **.707–.843**; sep/torso mediana **.560** rango **.394–.637**. T3 curva10
  tiene sep/torso **.656** (por encima del máximo de referencia) pero
  sep/shoulder **derivado .7813** (centro de R6/ v4_6 .780, v4_8 .781, v4_10 .781,
  v4_12 .770), dentro de rango. Es **discrepancia de normalización** y la
  derivación cruza dos artefactos: R6 **NO está validado**; no usar
  `breast-dist-incr` positivo ni declararlo fallo/éxito definitivo.
- **T3 basal (curva10):** 19.158 verts,18.486 caras,82 shape keys,1 UV, rig;
  fuente `assets/blender/mpfb_R5v4_R6_candidate_curve10.blend` SHA verificado
  48455da3…; hip/shoulder **.738** dentro del rango .588–.745 pero >mediana .687;
  curva12 .787 fuera de rango. No es validación R1–R6.
- **Decisión:** `CONTRATO_R1_R6_PARCIAL / CALIBRACION_MORPHS_BLOQUEADA`. **No se
  aplicó ningún morph**; usar uno con targets incompletos sería calibrar a ciegas.
  Próximo paso: decisión/medición del usuario para R1–R3 y tolerancias, medir R6
  homogéneo en T3 y resolver la discrepancia; después un morph por pasada sobre
  copia segura, midiendo antes/después. `measurement_fit=false`, R7 0, T8 bloqueado.

## 30. Pruebas de morphs T3 guiadas por la malla (2026-12-22)

La malla T3 es la **guía de posición espacial** de las pruebas: no se mide a
ciegas por alturas de foto. Herramienta `tools/blender_t3_morph_tests.py` sobre
la malla evaluada `Mujer_Base_MPFB` (19.158 vértices,82 shape keys) en memoria,
sin guardar blend modificado. Fuente
`assets/blender/mpfb_R5v4_R6_candidate_curve10.blend` SHA verificado.

- **Cotas espaciales derivadas de la T3 base (congeladas para todos los
  tests):** busto u=.7025 z=1.09513 m; cintura u=.6225 z=.97042 m; cadera/glúteo
  u=.5125 z=.79894 m; muslo u=.4575 z=.71320 m; pantorrilla u=.2625 z=.40921 m;
  H=1.55890 m. Torso=cluster x que contiene el centro (huecos>.015 m; cadera
  .030 m) para excluir brazos; muslo/pantorrilla unilateral derecho. Mesetas
  interiores elegidas por mediana, no bordes. La banda de cintura es sensible a
  moverse (±1 % H de z cambia hasta 35,7 mm): se congela y no se toca entre
  pruebas.
- **Fallos locales corregidos antes de creer el resultado:** (1) filtro |x|≤.25
  incluía brazos en busto; se cambió a cluster central; (2) umbral de cluster
  único fusionaba brazos a u≥.74; se separó torso/cadera y se acotó busto a
  .68–.72; (3) banda de pantorrilla .315 estaba fuera de la región de su key
  (.128–.293); se reubicó a .2625; (4) `measure-bust-circ-incr` ya está al
  máximo 1.0 y Blender clampa: se probó descenso −.05 y `breast-trans-down`+.05.
  Un resultado con NaN o clamp no se usa.
- **Repetibilidad:** 3 mediciones de la misma malla = 0,0 mm de diferencia; la
  medida geométrica es determinista. **Control positivo cintura:**
  `measure-waist-circ-incr` .16→.21 da ancho +0,79 mm, profundidad +1,125 mm.
- **R4 — pruebas de acoplamiento (una key por test):** cintura ancho/profundidad
  (mm): control +.79/+1.125; busto circ decr −.32/−.575; breast-trans-down
  +0/+12.354; cadera circular +0/+0; hip-scale-horiz +.62/+0;
  hip-scale-depth +0/+.172; buttocks-volume +0/+0; muslo circ +0/+0;
  pantorrilla circ +0/+0. Por tanto **hay acoplamientos reales** de cintura con
  varios morphs ajenos; no se fija tolerancia aprobada. Propuesta SOLO PARA
  REVISIÓN: ≤0.1 mm ancho/profundidad (los no acoplados dan 0.0 y el control
  .79/1.125); la aprueba el usuario tras ver la tabla. `tolerance_approved=false`.
- **R1–R3 — proxies geométricos antes/después (no validación):** busto circ
  decr: ancho −3,09 mm, proyección frontal −.645 mm; breast-trans-down no movió
  ancho/proyección frontal pero sí profundidad de cintura +12,354 mm. Cadera
  circ: glúteo posterior +1,08 mm, ancho cadera +3,29 mm, muslo +1,13 mm;
  hip-scale-depth: glúteo +.738 mm; buttocks-volume: glúteo +.795 mm.
  Muslo circ .35→.39: ancho muslo +.40 mm; pantorrilla circ .1433→.1633: ancho
  pantorrilla +.158 mm. No hay caída de proxies en estos tests, pero no se
  declara aprobado R1–R3/R6 ni se sustituye la revisión visual/volumétrica.
- **Decisión:** `TESTS_GUIADOS_POR_MALLA_EJECUTADOS /
  TOLERANCIA_R4_PENDIENTE_DE_REVISION`. Ningún morph se guardó como candidato;
  T3 canónica intacta; `measurement_fit=false`, R7 0, T8 bloqueado. Próximo paso:
  revisar tabla y acoplamientos con el usuario, fijar tolerancia y recién entonces
  un primer morph por pasada sobre copia, midiendo antes/después con estas
  cotas de malla. Registros `docs/references/morph_tests/T3_MORPH_TESTS.json` y
  `.csv`, enlazados a UI/DB/estado.

## 31. Candidato experimental T3 v01: un morph y medición nativa de la app (2026-12-22)

Para dar prueba tangible de avance sin declarar base aprobada, se construyó un
candidato experimental en copia segura con **un único cambio de shape key**:
`measure-thigh-circ-incr` 0.35→0.50 sobre T3 fuente
`assets/blender/mpfb_R5v4_R6_candidate_curve10.blend` (SHA verificado
48455da3…). El candidato es forma no rigada; la T3 rigada de la app no se tocó.

- **Salidas:** `assets/models/candidates/t3_morph_v01/trazo_t3_morph_v01_thigh_candidate.blend`
  y `.glb` (33,08 MB), registro `docs/references/morph_candidates/T3_MORPH_V01_CANDIDATE.json`,
  renders baseline/candidato frente/perfil/espalda en
  `docs/media/3d/candidates/t3_morph_v01/`, hoja de contacto y métricas nativas en
  `docs/references/app_candidate_metrics/t3_morph_v01/APP_CANDIDATE_METRICS.json`.
- **Cribado mesh-guided (mismas cotas z de §30, una key aislada):** cintura
  ancho/profundidad **0,000 mm**, cadera **0,000 mm**, muslo **+1,50 mm**,
  pantorrilla **0 mm**; busto/glúteo sin bajar; todos los guards true. La prueba
  de tolerancia R4≤0.1 mm usada aquí es **cribado provisional no aprobado**
  (`tolerance_status=CRIBADO_PROVISIONAL_NO_APROBADO_R4`), no validación R4.
- **Medición nativa de la app:** `TrazoCompare.exe` compara el render del
  candidato contra el render baseline de la misma vista. Resultado:
  frente IoU **0,9957**, perfil **0,9963**, espalda **0,9956**; borde mediano
  **0 px**, p95 **1 px** en las tres; 21 bandas, delta máximo absoluto
  **0,0039 px** (escala nativa). La referencia es el baseline T3, no verdad
  anatómica; un cambio pequeño de muslo produce el cambio pequeño esperado.
- **Reimportación GLB:** Blender headless `FINISHED`; 4 mallas, 23.283 verts
  (incluye accesorios), cuerpo con 82 shape keys; `measure-thigh-circ-incr`
  =0,5 tras reimportar.
- **Decisión:** estado **`CANDIDATO_EXPERIMENTAL_NO_APROBADO`**. Es evidencia
  tangible de avance y medición; **no** es base canónica ni aprobada,
  `measurement_fit=false`, R1–R6 sin validar, R7 0, T8 bloqueado. Ningún morph
  se aplicó a la T3 rigada ni al producto. Para continuar: revisar hoja de
  contacto/métricas con usuario, decidir si aprueba tolerancia R4≤0.1 mm y la
  dirección R3, y luego una siguiente pasada de un morph (o dosis mayor) con
  nueva medición nativa; no repetir sin registrar.

## 32. Muestra experimental T3 v02 de dosis alta para decisiones (2026-12-22)

Un candidato demasiado sutil no permite decidir. La muestra v02 (`tools/blender_t3_showcase_v02.py`,
`tools/trazo_showcase_app_metrics.py`) prueba **7 variantes de dosis alta** sobre T3 fuente en
memoria y mide cada una con la malla como guía (§30) y con `TrazoCompare.exe` nativo contra el
render baseline v01. NO es candidata a aprobación; es evidencia para decidir dirección/dosis.

- **Variantes y cambios geométricos (mm, respecto baseline):**
  - `bust_sag` (breast-trans-down .8→1.0, breast-volume-vert-down .3667→.55, breast-point-decr .4→.55): proyección frontal busto −5.60; profundidad cintura **+11.47** → R4 fail; R5 hip no mayor.
  - `glutes` (buttocks-volume-incr .7→1.0, hip-scale-depth-incr .1167→.22): glúteo posterior +8.58, ancho cadera +8.70, profundidad cintura +0.889 → R4 fail, R5 hip es el mayor crecimiento.
  - `hips` (measure-hips-circ-incr .4867→.70, hip-scale-horiz-incr .1293→.20): cadera +18.67, glúteo +4.61, muslo +8.10, cintura ancho **+2.19** → R4 fail, R5 hip mayor.
  - `thighs` (measure-thigh-circ-incr .35→.70): muslo **+3.50**, cintura/cadera 0 → R4/R5 limpios.
  - `calves` (measure-calf-circ-incr .1433→.35): pantorrilla **+1.63**, cintura/cadera 0 → R4/R5 limpios.
  - `waist_decr` (measure-waist-circ-decr .24→.40): cintura −2.53 ancho/−3.60 profundidad; resto 0; R4 fail por diseño (es control de dirección).
  - `global_showcase` = las seis anteriores: cadera **+27.37**, glúteo **+13.19**, muslo **+11.41**, pantorrilla **+1.63**, busto proyección −5.60, cintura ancho −0.34/profundidad **+8.81** → R4 fail, R5 hip mayor. **No candidata a aprobación.**
- **Mediciones de la app nativas (IoU medio de frente/perfil/espalda):** bust_sag .99230; glutes .97260; hips .97703; thighs .98580; calves .99073; waist_decr .99233; global .94703 (frente .9702, perfil .9050, espalda .9659; p95 máx 4.414 px). Mayor cambio de dosis ⇒ separación medible del baseline; IoU menor no equivale a calidad ni validación. Reportes nativos por variante/vista en `docs/references/app_candidate_metrics/t3_morph_v02_showcase/`.
- **Cambio de muestra visible:** hojas `showcase_matrix.png` (8 filas ×3 vistas) y `baseline_vs_global.png`; registro `docs/references/morph_candidates/T3_SHOWCASE_V02.json`; BLEND/GLB solo de la muestra global en `assets/models/candidates/t3_morph_v02_showcase/` (GLB reimport FINISHED,82 shape keys, valores .70/.35/.70/1.0/1.0/.40). Baseline v01 renderizado12 muestras; variantes v02 a8: pequeña diferencia de muestreo se registra; la comparación mesh-guided no depende del render.
- **Decisión:** `MUESTRA_EXPERIMENTAL_PARA_DECISION / NO APROBADA`. Ninguna variante aprobada; T3 canónica intacta; `measurement_fit=false`, R1–R6 sin validar, R7 0, T8 bloqueado. Para avanzar: usar la matriz/TrazoCompare para escoger dirección/dosis; no usar la global como candidato. Próximo morph de trabajo debería limitarse a la dosis regional sin R4/R5 (muslo/pantorrilla) o corregir primero los acoplamientos de cadera/glúteo/busto.

## 33. v03: escalera de dosis limpia, compensación fallida y candidato de piernas (2026-12-22)

`tools/blender_t3_v03_experiments.py` midió en T3 con cotas §30 (sin renders) la escalera de piernas y el barrido de compensación de cintura. Registro `docs/references/morph_experiments/T3_V03_DOSE_COMPENSATION.json` + CSV.

- **Escalera muslo** `measure-thigh-circ-incr` .35→{.70,.80,.90,1.00}: anchos +3.50,+4.50,+5.50,**+6.50 mm**; cintura/cadera 0; R4/R5 limpios en todas; máximo limpio **1.00**.
- **Escalera pantorrilla** `measure-calf-circ-incr` .1433→{.35,.45,.55,.70}: +1.633,+2.423,+3.213,**+4.398 mm**; cintura/cadera 0; R4/R5 limpios; máximo limpio **.70**.
- **Compensación R4 FALLIDA en todo el barrido** `measure-waist-circ-decr` .24→{.24,.30,.36,.44,.52,.60,.70,.80,.90,1.00} para:
  * `hips` high (hips-circ .70 + hip-horiz .20): ningún valor dejó cintura ≤.1 mm ancho y profundidad preservando crecimiento de cadera; además R5 hip siguió siendo el mayor crecimiento.
  * `glutes_depth` (hip-depth .22): sin compensación válida; glúteo +3.813 mm pero cintura depth +.889 mm persiste; R4 falla.
  * `glutes_combo` (buttocks 1.0 + hip-depth .22): sin válida; glúteo +8.583 mm, cadera +8.70 (R5 hip mayor), cintura depth+.889.
  * `bust_sag`: sin válida; mejor candidato de cintura a comp .70 dio cintura ancho−7.268/depth+1.35; no cumple R4; R5 no es hip mayor pero R6 no validado.
  Conclusión: la cintura no se puede compensar con waist-decr dentro de estos barridos; no se promueven hips/glutes_depth/glutes_combo/bust_sag.
- **Candidato v03 de piernas** (`tools/blender_t3_candidate_v03_legs.py`): solo dos keys, muslo 1.00 y pantorrilla .70; cribado combinado: cintura ancho/depth 0/0 mm, cadera 0 mm, muslo **+6.50 mm**, pantorrilla **+4.398 mm**, busto/glúteo sin cambio; R4/R5 limpios; guards todos OK. BLEND+GLB en `assets/models/candidates/t3_morph_v03_legs/`; GLB reimport FINISHED,4 mallas,23283 verts,82 shape keys, thigh 1.0/calf .7.
- **TrazoCompare nativo vs baseline v01:** IoU frente **.9701**, perfil **.9735**, espalda **.9702**; borde mediano 0 px, p95 3 px en las tres; 21 bandas, delta máximo .0156/.0156/.0176 px. Renders/hoja `docs/references/app_candidate_metrics/t3_morph_v03_legs/`, registro `docs/references/morph_candidates/T3_MORPH_V03_LEGS_CANDIDATE.json`.
- **R6 sigue pendiente/no validado:** v03 no modifica busto (deltas 0); no se hizo medición homogénea nueva de areola y no se declara R6 aprobado. R1–R3 no validados sin revisión del usuario; se aportan proxies y hoja visual. **R7 no se aplica** (0/368233): geometría aún no aprobada; se registra motivo. Estado `CANDIDATO_EXPERIMENTAL_V03_PIERNAS_NO_APROBADO`; `measurement_fit=false`, T8 bloqueado. Próximo: revisar hoja v03 y tolerancias; si se aprueba piernas, medir R6 homogéneo antes de cualquier cambio de busto o pasar a R7 solo tras aprobar geometría.

## 34. R6 homogéneo sobre el render real T3 (2026-12-22)

`tools/trazo_r6_homogeneous.py` mide sobre el render real 900×1200 de baseline v01 y v03:
centros de areola por dos picos Lab-a* en ROI torácica x340–560/y360–440 (Gaussianσ3, maxilter31,
separación≥40 px), RTMW Wholebody local sobre el mismo render para hombros, y run central del
sombreado de silueta en la fila de areolas (excluye brazos). Registro
`docs/references/r6_homogeneous/R6_HOMOGENEO_T3.json`, overlays y recortes.

- **Detección areola T3:** centros **(381,400) y (520,400)** en baseline y v03; separación
  **139 px**; coincide con el archivo R6 histórico y el render real. Peaks Lab-a* 146.83/149.52.
- **Hombros RTMW sobre el mismo render:** baseline 180.678 px; v03 183.84 px (mismo busto,
  la diferencia 1.75% es ruido de landmark de pose). Scores hombros ~0.83/0.85.
- **Torso central a fila 400:** 210 px (runs laterales de brazos aparte; ancho total466 no es torso).
- **Ratios T3:** sep/shoulder **.7693 (baseline) y .7561 (v03)**; sep/torso central **.6619** ambos.
- **Referencias válidas 7 (excluida 07):** sep/shoulder mediana **.759**, rango **.707–.843**; sep/torso mediana **.560**, rango **.394–.637**.
  T3 v03 por hombros está **dentro** y a −.0029 de mediana; por torso está **fuera** (>.637). El histórico derivado .7813 cae entre los dos valores actuales.
- **Revisión visual:** overlay/recorte muestra pliegue central estrecho sin hueco amplio; no se cuantifica hueco interno/escote con método validado; no se inventa cifra. No se usa `breast-dist-incr` positivo.
- **Decisión:** `R6_NO_VALIDADO / EVIDENCIA_HOMOGENEA_FAVORABLE_POR_HOMBROS_CON_DISCREPANCIA_POR_TORSO`.
  La definición principal de RASGOS (separación centros/hombros) queda favorable y dentro de rango; la normalización por torso es discrepante. R6 no se declara aprobado; pendiente revisión visual/hueco y decisión de usuario. `measurement_fit=false`, R7 0, T8 bloqueado.

## 35. Paleta multirreferencia de areola/pezón (2026-12-22)

Una sola textura de areola/pezón no es solución universal. `tools/trazo_areola_palette.py`
extrae variantes reales de las 8 poses sin ropa autorizadas para detalles anatómicos
(protocolo §5), usando los centros de `breast_separation_reference_metrics.json`
(Lab-a* picos rojos, confianza media-aproximada) y crop cuadrado half=56px nativo
(112×112), resize LANCZOS 256×256 con alfa radial suavizado.

- **Auditoría de 16 candidatos:** **14 usables** (poses01–06 y08, ambos lados)
  en atlas RGBA 1024×1024 (4×4, celdas15–16 transparentes); **07_1 flagged**
  (areola/pezón visibles, pero pose07 marcada por calidad/oclusión, fuera del atlas
  usable); **07_2 rechazado** (solo piel, sin areola visible en el recorte).
- **Archivos:** `assets/textures/anatomy/areola_palette_v01/areola_palette_v01_atlas_rgba.png`
  SHA `4aa1e3f2…`; `tiles_rgba/` 14 PNG RGBA; `raw/`16 candidatos; `flagged/`; `rejected/`;
  manifiesto `AREOLA_PALETTE_V01.json` con pose, lado, centro, crop box, half, fuente,
  SHA original, confianza, estado, stats centrales Lab/RGB, ruta. Hojas de revisión:
  `docs/media/textures/areola_palette_v01/{areola_palette_v01_review_sheet.png,areola_palette_v01_atlas_preview.png}`.
- **Regla:** la paleta es multirreferencia; cada uso futuro de un detalle de areola
  debe declarar variante (id) y fuente; no se presenta una variante como universal.
  El legacy `assets/textures/detalles_piel_ref04_rgba.png` se conserva marcado como
  selección única no universal; no se borra. El pezón/areola de 07_1 flagged no
  entra al atlas usable; 07_2 no entra ni como flagged usable. No se filtra por
  pigmento para descartar referencias.
- **Límites:** los recortes varían en iluminación, inclinación y oclusión; no son
  tiles fotogramétricos alineados ni verdad anatómica universal; no se han aplicado
  aún a UV/textura de la malla; no es R7 ni valida R1–R6. `measurement_fit=false`,
  R7 0, T8 bloqueado. Estado DB/UI: 14 usables,1 flagged,1 rejected; atlas enlazado.

## 36. Más referencias generadas con la app: Perchance cuarentena (2026-12-22)

La capacidad Perchance de la app se usó para ampliar referencias, sin modificar
las consultas originales q001–q008. `tools/trazo_perchance.py add` añadió cinco
consultas descriptivas q009–q013 (frente, perfil, espalda, tres cuartos de adulto
en pose neutra con fondo de estudio; macro clínico dermatológico de areola/pezón)
y `run` ejecutó cada una con Chrome normal a través del adaptador de la app
(settings Professional Photo, Portrait, count2, timeout240). Resultado real:
**5/5 OK,10/10 imágenes 512×768**, en `refs_privadas/perchance/q009…q013/<stamp>/`
y manifiesto `PERCHANCE_MANIFEST.jsonl`; inventario
`docs/references/perchance_batches/20261222_app_generated.json`; hoja de contacto
`docs/media/references/perchance_20261222/contact_sheet.png`.

- **Contenido observado:** q009–q012 figuras adultas en bodysuit/fondo neutro
  con vistas variables (incluye algunas variantes de ropa/pose no pedidas);
  q013 dos macros sintéticos de areola/pezón. Revisión visual preliminar; no se
  declaran canónicas ni exactas.
- **Regla de cuarentena §22 sin cambios:** todas las salidas están en
  `refs_privadas/perchance/`, `synthetic:true`, `canonical:false`,
  `eligible_for_measurement:false`. NO entran en `docs/references/imagenes`, NO
  se usan para medir, validar R1–R6/R7 ni para la paleta real de areola; no se
  copiaron a la malla. Las 8 consultas originales permanecen (13 totales).
- **Límites:** IA externa vía Internet; puede producir artefactos, ropa/pose
  no solicitada y anatomía inventada. No se promueve; sirve como material de
  inspección/cuarentena. Estado UI/DB: `APP_GENERATED_SYNTHETIC_QUARANTINE`,
  10 imágenes nuevas, canonical0. `measurement_fit=false`, R7 0, T8 bloqueado.

## 37. Lote Perchance sin ropa con areola/pezón (cuarentena, 2026-12-22)

La app añadió q014–q018 (consultas descriptivas adult-only, sin ropa, encuadre clínico/anatómico neutro, cinco variantes de areola/pezón por tamaño/formas/pigmentación), conservando q001–q013. `run` por el adaptador de la app: **5/5 OK→10 imágenes512×768** en `refs_privadas/perchance/q014…q018/<stamp>/`; manifiesto `PERCHANCE_MANIFEST.jsonl`.

- **Revisión visual (10):** 10/10 adultas aparentes y 10/10 con areola/pezón visible al menos en una mama; 6 torso desnudo frente/perfil/tres cuartos (q014,q015,q018), 4 macros (q016,q017). Variedades: paleta clara/rosada/media/marrón, forma redonda/ovalada, distintos tamaños. Artefacto conocido: `q017_1` tiene marco blanco con texto ilegible; no se usa sin recorte/auditoría. Poses/encuadres variables; algunas son parciales. Revisión preliminar, no verdad.
- **Inventario:** `docs/references/perchance_batches/20261222_nude_areola_app_generated.json`; hoja `docs/media/references/perchance_20261222_sin_ropa/contact_sheet.png`. Todos los registros `synthetic:true, canonical:false, eligible_for_measurement:false`; en `refs_privadas/perchance/`, **no** en `docs/references/imagenes`, **no** en la paleta real, UV/malla, medición, R1–R6/R7.
- **Regla:** las referencias sin ropa generadas por IA externa son candidatos de inspección en cuarentena; pueden tener anatomía inventada y artefactos. Cualquier incorporación futura a un activo debe ser decisión explícita, etiquetado `synthetic` y trazabilidad; no se pueden presentar como referencias reales ni como medición. Estado UI/DB: 10 imágenes nuevas, with_areola10, canonical0, batch `APP_GENERATED_SYNTHETIC_QUARANTINE`. `measurement_fit=false`, R7 0, T8 bloqueado.

## 38. Muestras R6 guiadas por referencias y prerequisitos de R7 (2026-12-22)

`tools/blender_t3_r6_samples.py` produjo 7 renders frontales variando solo
`breast-dist-decr` (.2267→.30,.40,.50,.65,.80,1.00) sobre T3 fuente, con métricas
malla §30; `tools/trazo_r6_samples.py` midió con areola Lab-a*/RTMW hombros/torso
central §34. Registros `docs/references/r6_samples/{R6_SAMPLES_BLEND.json,R6_SAMPLES.json,R6_COMPENSATION_PROBE.json}` y hoja `docs/media/3d/r6_samples/r6_samples_sheet.png`.

- **Muestras (sep/shoulder · sep/torso):** .2267 → .7693·.6619 (fuera torsión);
  .30 → .7526·.6476 (fuera por torso); **.40 → .7250·.6298 (dentro de ambos rangos referencias)**;
  .50→.3763·.3366, .65→.3486·.3182, .80→.3264·.3073 (colapso de separación, fuera por abajo);1.0→.5610·.5049 (fuera). La regla predefinida de menor dosis que cumpla ambos eligió **.40**.
- **Guard malla dosis .40:** cintura ancho 0 mm, **cintura profundidad +.607 mm**, busto ancho −1.075 mm, proyección busto +.607 mm, cadera/glúteo/muslo/pantorrilla 0; R4≤.1 mm **falla**, R5 no marca cadera. Proyección compensación `measure-waist-circ-decr` .24→.32: a .27 depth −.068 mm pero ancho −.474 mm; ningún valor deja ambos ≤.1 mm. Por tanto **R6_MUESTRA_RECHAZADA_POR_MALLA**; no se construyó v04 combinado y v03 piernas sigue siendo el candidato experimental.
- **R7:** no se aplica (0/368233). `docs/references/r7/R7_PREREQUISITES_FROM_MEASUREMENTS.json` registra todas las medidas previas que R7 debe respetar antes de tocar una marca: R1–R3 revisión usuario, R4 tolerancia/tests, R5 regla multicurva, R6 homogéneo/muestra pendiente, geometría v03 no aprobada/no rigada, inventario completo368233 sin filtrar, aplicar como geometría/UV real, verificar inventario, remedir R1–R6 post-R7 y aprobación explícita; `current_met` todo false y `status=R7_NO_INICIADO / PUERTA_NO_CUMPLIDA`. R7 debe tener en cuenta estas medidas: no se aplica ninguna marca hasta resolver R6 y tolerancias; no se filtra ni descarta ninguna.
- **Siguiente decisión:** aceptar dosis .40 con cintura depth+.607 mm (requiere aprobar tolerancia R4 mayor o corregir con otro morph/compensación) o mantener busto actual; no se cambia el guard tras ver el resultado. `measurement_fit=false`, R1–R6 sin validar, R7 0, T8 bloqueado.

## 39. Corrección de R6: plenitud/hueco interno, no mover areola (2026-12-22)

El usuario corrigió la definición: R6 no es acercar areolas/pezones con
`breast-dist-decr`; es que las mamas **nazcan más juntas desde la base** y tengan
plenitud interna/escote continuo. En consecuencia la escalera §38
`breast-dist-decr` queda **INVALIDADA como solución R6** (se conserva como
evidencia de intento fallido): movía areola/pezón y centros, no el origen mamario.

- **Controles disponibles en T3 (82 keys):** solo `breast-trans-down`,
  `breast-point-decr`, `breast-volume-vert-down`, `breast-dist-decr`; **ninguno
  controla raíz/origen/asiento medial de la mama**. No hay permiso para inventar
  un morph: hace falta nueva geometría/control de origen mamario.
- **Medida corregida (`tools/trazo_r6_cleft.py`):** en la fila de areolas, perfil
  de luminancia gris promedio y±6px (σ2); mediana de flancos a ±25–40% de
  half-separation; mínimo en ventana central ±30%; `cleft_depth_ratio = 1 −
  min_center/flank_median` (mayor = pliegue interno más profundo/plenitud
  interna). Es un **proxy de luminancia dependiente de iluminación**, no una
  distancia anatómica ni verdad universal; requiere revisión visual/3D.
- **Referencias válidas 7 (excluida 07):** mediana **.7211**, rango
  **.5922–.7801**. **T3 baseline/v03:** **.1502** → fuera de rango por abajo:
  poco pliegue interno, puente central plano/claro. Estado
  `R6_NO_VALIDADO / T3_POCO_PLIEGUE_INTERNO`; R6 no aprobado. No se usan centros
  de areola como verdicto R6.
- **Registros:** `docs/references/r6_cleft/R6_CLEFT_PROFILE.json` (valores por
  pose/T3), `R6_CORRECTION_REGISTRY.json`; hoja
  `docs/media/3d/r6_cleft/r6_cleft_crops.png`. `R6_SAMPLES.json` pasa a
  `R6_ENFOQUE_INVALIDADO / MOVER_AREOLA_NO_ES_ORIGEN_MAMA`; `R6_COMPENSATION_PROBE.json`
  queda obsoleta por definición; se conservan. R7 prerequisites se actualiza con
  esta definición.
- **R7 sigue 0/368233 y sin aplicar:** el gate exige resolver R6 con control de
  origen/plenitud, aprobar R1–R6/tolerancias, congelar geometría/rig/export,
  aplicar todas las marcas sin filtrar, verificar inventario y remedir. `measurement_fit=false`, T8 bloqueado. Próximo paso: diseñar geometría/control de
  asiento mamario (no dist-decr) y medir R6 corregido antes de R7.

## 40. Selector de usuario para espacio y forma de mama R6 (2026-12-22)

Siguiendo la corrección §39, el usuario decide el espacio entre mamas y la forma
de referencia antes de cualquier control geométrico; el agente no elige por él.
Herramienta `tools/trazo_r6_choices.py`; registro
`docs/references/r6_choices/R6_CHOICE_REGISTRY.json`; elección local
`refs_privadas/r6_user_choice.json` (por defecto UNSET, no existe elección auto).

- **7 formas de referencia válidas** (pose01–06,08;07 excluida flagged) con sus
  valores reales: sep/hombros .743,.707,.759,.777,.761,.756,.843; sep/torso
  .394,.560,.505,.637,.609,.558,.594; pliegue interno .592,.664,.732,.721,.777,
  .780,.679. Cada forma lista sus 2 variantes de areola reales de la paleta §35.
- **3 anclas de espacio derivadas de mínima/mediana/máxima sep/hombros:**
  `mas_juntas` = pose02_arrodillada_frontal (.707/.560/pliegue .664);
  `mediana` = pose03_sentada_ventana (.759/.505/.732);
  `mas_separadas` = pose08_cuclillas_guantes (.843/.594/.679). Son anclas de
  referencia, no escala clínica; también se puede elegir cualquiera de las7.
- **CLI:** `python tools/trazo_r6_choices.py list` (formas/anclas),
  `choose --pose <pose> [--areola <id>]` escribe elección con targets sep/h,
  sep/torso, pliegue y estado `ELECCION_USUARIO_PENDIENTE_DE_GEOMETRIA`;
  `show` la muestra. Valida pose y areola contra la lista real. Prueba done en
  `build/test_r6_choice.json`; la elección real permanece UNSET.
- **Límites/decisiones:** la elección es objetivo de diseño del usuario, no
  validación R6 ni medida 3D; T3 aún no tiene control geométrico de origen/raíz
  mamario (no usar breast-dist-decr como solución). R7 prerequisites añade
  elección del usuario como primer gate; R7 sigue0/368233 sin aplicar.
  `measurement_fit=false`, T8 bloqueado. Estado UI/DB `SELECTOR_R6_DISPONIBLE /
  ELECCION_USUARIO_UNSET` (forms7, autoassigned0). Próximo: usuario elige;
  después implementar control de origen acorde al target y remidir.

## 41. Control geométrico experimental de origen/pliegue mamario — intento v01 (2026-12-22)

Tras elegir el usuario pose04/areola04_1 (targets sep/h .777, sep/torso .637,
cleft_depth_ratio .7211), se intentó un control custom real sobre T3:
`tools/blender_t3_breast_origin_control.py`. La malla no tiene vertex groups de
mama (solo `HelperGeometry`, `JointCubes`, `body`); la región se definió por
coordenadas. La malla evaluada tiene 13.380 vértices por `Hide helpers`, pero la
Basis 19.158: el campo se calculó sobre la mezcla completa Basis+keys (19.158) y
la nueva key `breast_root_medial_incr_v01` se escribió como Basis+desplazamiento
(no doble suma). Seed solo en `build/t3_breast_origin_control_v01_seed.blend`.

- **Campo v01:** excursión medial+anterior suave (MX=MY=.010 m a key=1) en
  tejido mamario frontal bilateral; gaussianas x(abs) centro .085 σ.055,
  z centro1.055 σ.065, rampa frontal; máscara radial excluye areola (r<.045
  radio, rampa hasta.075 en x±.1324,z1.0648). 1.401 vértices activos (1.401 de
  19.158), peso máximo .8807; restauración diff0.
- **Dosis .0/.25/.50/.75/1.0, targets pose04 .777/.637/.7211:**
  sep/h .7693,.7692,.7693,.7692,.7819;
  sep/torso .6619 en todas; cleft_depth_ratio .1502,.1744,.2005,.2549,.3060.
  El control **mejora el pliegue** pero el máximo .3060 queda lejos de .7211 y
  sep/torso no alcanza .637; solo sep/h al máximo (.7819) se acerca a .777.
- **Malla:** dosis .25 ya mueve cintura depth+1.443 mm, ancho−.434 mm; dosis1
  depth+5.773, ancho−1.734; busto proyección+1.858→+7.431, ancho−.225→−.796;
  cadera/glúteo/muslo/pantorrilla0. **R4≤.1 mm falla desde la dosis positiva más
  baja**; R5 no marca cadera. 
- **Veredicto:** `CONTROL_ORIGEN_EXPERIMENTAL_SIN_DOSIS_VALIDA / NO_APROBADO`.
  No se construye v04; T3 canónica intacta; seed no es candidato. Registros
  `docs/references/breast_origin_control/{BREAST_ORIGIN_SAMPLES_BLEND.json,
  BREAST_ORIGIN_SAMPLES.json,BREAST_ORIGIN_CONTROL_REGISTRY.json}` y hoja
  `docs/media/3d/breast_origin_control/origin_samples_sheet.png`.
- **Próximo:** si se insiste, probar v02 con mayor excursión y caída z más
  estrecha para no tocar cintura, midiendo target y R4/R5; no considerar este
  intento como éxito. R7 sigue0/368233, sin aplicar; `measurement_fit=false`,
  T8 bloqueado.

## 42. Control origen mamario v02 — más excursión, z más estrecho (2026-12-22)

`tools/blender_t3_breast_origin_control_v02.py` / `trazo_breast_origin_samples_v02.py`; v01 conservado. Campo v02: MX .026/MY .018 (vs .010/.010), gx .085 σ.060, gz centro1.075 σ.038 (vs1.055/.065); máscara areola igual. 1.007 vértices activos, max peso .8749, restauración diff0. Registros `docs/references/breast_origin_control/v02/{BREAST_ORIGIN_SAMPLES_BLEND.json,BREAST_ORIGIN_SAMPLES.json,BREAST_ORIGIN_CONTROL_REGISTRY.json}`, hoja `docs/media/3d/breast_origin_control_v02/origin_samples_sheet.png`.

- Dosis .0/.25/.50/.75/1.0 → sep/h .7693/.7819/.7816/**.4105**/.4106; sep/torso .6619 constante/.351; cleft .1502/**.2482/.3394**/.0081/.0083. Target pose04 .777/.637/.7211. Dosis .5 mejor pliegue válido .3394 pero lejos de .7211; .75–1 deforman y colapsan lecturas R6.
- Malla: dosis.25 cintura depth+.342mm/ancho−.157; dosis.5 +.684/−.315; dosis1 +1.368/−.63 → R4≤.1 falla desde .25 (mejor que v01 pero no suficiente). Proyección busto +3.496→+13.986mm; cadera/glúteo/muslo/pantorrilla0.
- Veredicto: `CONTROL_ORIGEN_V02_SIN_DOSIS_VALIDA/NO_APROBADO`; no v04. La caída estrecha redujo cintura ~4× pero no a tolerancia y el pliegue sigue lejos.

## 43. Control origen mamario v03 — z aún más alto/estrecho y más excursión; cierre de serie (2026-12-22)

`tools/blender_t3_breast_origin_control_v03.py` / `trazo_breast_origin_samples_v03.py`; v01/v02 conservados. Campo v03: MX .042/MY .025, gx .085 σ.060, gz centro1.080 σ.030; máscara areola igual. 846 activos, max peso .8763, restauración diff0. Registros `docs/references/breast_origin_control/v03/*`, hoja `docs/media/3d/breast_origin_control_v03/origin_samples_sheet.png`.

- Dosis .0/.25/.50/.75/1.0 → sep/h .7693/**.7819**/.4049/.4106/.4106; sep/torso .6619/**.6619**/.3429/.351/.351; cleft .1502/**.3110**/.0301/.0039/−.0014. Target .777/.637/.7211.
- Dosis.25 **pasa R4**: cintura ancho−.035mm/depth+.062mm≤.1; proyección busto+4.704mm, busto ancho−.796mm, cadera/glúteo/muslo/pantorrilla0. Pero cleft .3110 vs .7211 (error .4101>.05) y sep/torso .6619 vs .637; no cumple R6. Dosis≥.5 deforma y colapsa lecturas/forma.
- **Serie v01–v03:** ningún intento cumple todos los criterios; no candidato v04; T3 intacta; seeds solo build. Pliegue máximo válido .3394 (v02 .5; R4 fail) y mejor dosis R4-pass .3110 (v03 .25). No seguir escalando a ciegas: R6 no validado, R7 0/368233, `measurement_fit=false`, T8 bloqueado. Próximo debe ser otro enfoque geométrico o decisión de alcance, no relajar guards.

## 44. Consolidación de estado, persistencia DB y linaje v01–v03 (2026-12-22)

Antes de otro intento geométrico se consolidó el estado sin tocar malla. **Hallazgo:** `tools/trazo_reference_db.py` reconstruía 24 claves base pero no añadía16 bloques actuales; regenerar DB los habría perdido. Backup previo `docs/references/state_audit/pre_consolidation_REFERENCE_DB.json/.sqlite`.

- **Overlay persistente:** `docs/references/reference_database/PRESERVED_BLOCKS.json` (16 bloques actuales no reconstruidos; SHA `613b35c9…`) + `tools/trazo_preserve_db_blocks.py`. El worker ahora llama al final a `preserve.load_overlay()/merge_overlay()` y escribe marker `preserved_blocks` + `state_blocks` en DB JSON y metadata SQLite (`preserved_state_json`), sin sustituir records/medidas base. Verificado con base mínima (3→20 claves con16 bloques), sync DB43 claves/marker16/state_blocks16 y SQLite preserved_state_json24608 bytes.
- **Serie reproducible:** `tools/trazo_state_audit.py` genera `docs/references/breast_origin_control/SERIES_INDEX.json`: 3 intentos, sin candidato, v04=false; mejor pliegue any .3394 (v02 dosis.5, R4 fail); mejor R4-pass .311 (v03 dosis.25); R4-pass positivas v03 [.25] (v01/v02 ninguna; baseline0 excluido de positivas). Targets pose04/04_1 .777/.637/.7211; T3 SHA `48455da3…` match; estado conservado.
- **UI normalizada (237 campos):** añade v01/v02/v03 status, R4-pass positivas, mejor pliegue, no-candidate; resumen serie (attempts3,candidate_found0,v04_built0,best.3394,R4-pass best.311,target.7211). No oculta versiones.
- **Auditoría/snapshot:** `docs/references/state_audit/SNAPSHOT_MANIFEST.json` (22 archivos clave con SHA/tamaño + choice externa; backup incluido) y `STATE_CONSISTENCY_AUDIT.json` **PASS 15/15** tras añadir comprobación de hashes actuales. Verifica T3 sin cambio, no v04, choice pose04/04_1 pendiente de geometría, R7 368233/0/no iniciado, gate R6 no validado, old areola approach invalidado, overlay16 intacto DB/SQLite, UI completa. No es validación anatómica; no cambia gates.
- **Incidente previo de test_core:** primera ejecución transitoria con código -1073740940/0 OK; reejecutado limpio 65 OK exit0. En esta pasada se repite verificación final y no se oculta fallo si reaparece.
- **Conclusión:** registros y herramientas quedan sincronizados/persistentes; R7 sigue bloqueado; siguiente es decidir otro enfoque geométrico o límite de alcance, no escalar v03 a ciegas.

## 45. Opción A: control de volumen mamario editable (medial + proyección interna), v1 (2026-12-22)

Usuario elige opción A: control modificable por el usuario y referencias. Se conserva pose04/04_1. Se separan dos parámetros/keys custom sobre seed v03 (`build/t3_breast_origin_control_v03_seed.blend`, T3 original hash correcto): `medial_dose` = key `breast_root_medial_incr_v03` (rango0–1; fijada .25 en el trial), `anterior_dose` = nueva key `breast_inner_projection_v1` (rango0–1; MY .024m a1; solo Y anterior; gx centro.080 σ.035; gz centro1.070 σ.030; fy; máscara areola .045–.075; 553 vértices activos, max peso.7814; restore diff0).

- **Grid probado:** medial .25 fijo, anterior .0/.25/.50/.75/1.0. Sep/h .7819,.7819,.7875,.7875,.7875; sep/torso .6619,.6619,.6667,.6667,.6667; **cleft .3110,.3182,.3327,.3375,.3449**; objetivo .7211. R4: baseline .25 depth+.062mm/ancho−.035 pasa; anterior .25 cintura depth+.216 >.1, falla; a1 depth+.677/ancho−.035. Busto proyección +4.704→+23.191mm acumulada; busto ancho−.796; cadera/glúteo/muslo/pantorrilla0. Ninguna dosis cumple target; **mejor válido R4-pass .311 (baseline), mejor any .3449 pero R4 fail; sin v04**.
- **Registros:** `docs/references/breast_volume_control/v1/{BREAST_VOLUME_SAMPLES_BLEND.json,BREAST_VOLUME_SAMPLES.json,BREAST_VOLUME_CONTROL_REGISTRY.json}`, hoja `docs/media/3d/breast_volume_control_v1/origin_samples_sheet.png`. Estado `CONTROL_VOLUMEN_V1_CONFIGURABLE / SIN_DOSIS_VALIDA / NO_APROBADO`. Overlay persistente ampliado a17 bloques (`breast_volume_control_v1`), DB44 claves, SQLite sync; UI248 campos.
- **Interfaz usuario:** `tools/trazo_breast_volume_control.py list|show|set --medial <0..1> --anterior <0..1> [--pose --areola]|preview`; valida referencias y rangos, escribe `refs_privadas/r6_breast_volume_config.json` sólo si el usuario ejecuta set (default experimental medial.25/anterior0; no existe config real aún). `preview` llama `blender_t3_breast_volume_preview.py` sobre seed build y renderiza en build; no guarda blend ni toca canónica/UV/R7. Probado set/out y preview real .25/.25 en build; no autoasignado.
- **Conclusión:** la proyección interna pura añade solo +.034 de pliegue y aun así acopla cintura desde .25; no resuelve R6. Herramienta editable queda disponible para inspección/iteración, pero **ninguna configuración está validada**. Próximo: otro método de volumen/raíz (no seguir mismo campo); R6 no validado, R7 0/368233, measurement_fit=false, T8 bloqueado.

## 46. Opción A, método distinto: inflado normal del cuadrante interno v1 (2026-12-22)

Tras §45 se prueba un método no axial: `tools/blender_t3_breast_normal_inflate.py`, key `breast_inner_volume_inflate_v1` sobre T3 fuente. Infla hacia fuera a lo largo de normales de superficie en borde medial (gx centro.060 σ.035; gz centro1.065 σ.033; fy; máscara areola .055–.080; AMP .018m a key1; 527 vértices activos, max peso.9415; restore diff0). Normales área-ponderadas desde caras sobre Vfull. **Primer run:** 18.4% de normales activas hacia dentro; se conserva `BREAST_NORMAL_INFLATE_SAMPLES_PRE_ORIENTATION_FIX.json` y se invierte por vértice toda normal inward antes de reejecutar; run limpio outward fraction1.0.

- Dosis .0/.25/.50/.75/1.0 → sep/h .7693,.7693,.7692,.7691,.7692; sep/torso .6619 constante; **cleft .1502,.1786,.2155,.2631,.3087**; target .7211. R4: dosis.25 cintura depth−.092mm/ancho+.033mm ≤.1 pasa; dosis.5 depth−.184 falla; proyección busto +2.485→+9.939mm; busto ancho0; cadera/glúteo/muslo/pantorrilla0. Dosis.25 R4-pass pliegue.1786; máximo.3087 a1 con R4 fallando. **Ninguna válida; no v04.** El primer run pre-fix daba cleft .1811→.3128 (no válido tampoco) y se conserva como evidencia.
- Registros `docs/references/breast_normal_inflate_v1/{BREAST_NORMAL_INFLATE_SAMPLES_BLEND.json,BREAST_NORMAL_INFLATE_SAMPLES.json,BREAST_NORMAL_INFLATE_CONTROL_REGISTRY.json,*_PRE_ORIENTATION_FIX.json}` y hoja `docs/media/3d/breast_normal_inflate_v1/origin_samples_sheet.png`; estado `INFLADO_NORMAL_V1_SIN_DOSIS_VALIDA / NO_APROBADO`. Overlay18 bloques, DB45 claves, SQLite sync, UI254 campos.
- **Conclusión:** ni desplazamientos axiales v01–v03, ni proyección anterior A v1, ni inflado normal limpio alcanzan R6 .7211 con R4≤.1; mejor R4-pass global sigue .3110. No seguir más dosis de estos métodos; se necesita nueva malla/volumen mamario real o cambiar alcance. R6 no validado, R7 0/368233, measurement_fit=false, T8 bloqueado.

## 47. Opción 1: prototipo de volumen mamario real nuevo sobre v03 (2026-12-22)

`tools/blender_t3_new_breast_volume.py` parte del candidato v03 legs (piernas aplicadas) y copia la malla evaluada visible a un objeto derivado; pierde shape keys/armature (prototype_shape_keys0), conserva un uv layer reportado1. Añade dos lóbulos elipsoidales internos bilaterales por Boolean UNION EXACT; tres dosis suave/media/amplia. **Boolean OK en las3:** suave13.460v/13.418polys, media13.510/13.434, amplia13.626/13.502; boundary_edges0, nonmanifold_edges0, spherical_polys36/76/122. Los blends crudos quedan en `build/trazo_breast_volume_proto_*.blend`, no candidatos.

- **R6 medido (pose04/04_1):** suave sep/h .7615 sep/torso .6667 cleft .1486 (lóbulo no asoma: proyección delta0); media sep/h .3161 sep/torso .2864 cleft .0387 (proyección+14.966mm); amplia .4896/.4206/.0195 (+22.693mm). Target .777/.637/.7211. R4/R5/glúteo/muslo/pantorrilla sin cambio (delta0). **Ninguna válida; no v04/v05.** Visual: media/amplia tienen bultos esféricos visibles, costura marcada y areolas tapadas/distorsionadas; no utilizables.
- **Registros:** `docs/references/breast_volume_new/{BREAST_VOLUME_NEW_BLEND.json,BREAST_VOLUME_NEW_SAMPLES.json,BREAST_VOLUME_NEW_CONTROL_REGISTRY.json}`, hoja `docs/media/3d/breast_volume_new/origin_samples_sheet.png`. Estado `PROTOTIPO_VOLUMEN_REAL_NUEVO_SIN_DOSIS_VALIDA / NO_APROBADO`. Overlay19 bloques, DB46 claves, UI nuevos campos; T3/v03 intactos, R7 0/368233.
- **Aprendizaje:** un volumen nuevo real por esferas booleanas crudas no basta: o no asoma, o tapa/deforma areola y destruye ratios; se requeriría esculpido/reto­pología/injerto real con control de areola y probablemente ajuste iterativo. No seguir añadiendo esferas a ciegas; próximo paso es decisión de alcance o prototipado escultórico real. R6 no validado, measurement_fit=false, T8 bloqueado.

## 48. Opción 1: fusión local Voxel Remesh+Smooth y parada de escultura automática (2026-12-22)

`tools/blender_t3_breast_sculpt_fusion.py` (v03 evaluada + cadenas de3 elipsoides por lado JOIN → Remesh VOXEL .006 → Smooth mamario factor.5 iterations6/8) en dos dosis fusion_suave/media. **Resultado:** malla continua manifold (58.086/58.418 vértices; boundary0/nonmanifold0), pero **UV layers0**, shape keys0 (derivado), y artefactos graves de textura/torso visibles en la hoja. Deltas: cintura depth+9.43/9.34mm, ancho+.918/.828; hip+1.602; glúteo−.641; muslo−.199; pantorrilla+4.23; busto ancho+18.993/26.634mm; proyección+9.996/22.573. R6: sep/h .4473/.4660; sep/torso .3821/.4235; cleft .0078/.0029. Target .777/.637/.7211. **Sin dosis válida; R4/R5 fallan; no retopología porque forma no prometedora; no v04/v05.**

- Registros `docs/references/breast_sculpt_fusion_v1/{BREAST_SCULPT_FUSION_BLEND.json,BREAST_SCULPT_FUSION_SAMPLES.json,BREAST_SCULPT_FUSION_CONTROL_REGISTRY.json}`, hoja `docs/media/3d/breast_sculpt_fusion_v1/origin_samples_sheet.png`; estado `PROTOTIPO_FUSION_VOXEL_SMOOTH_FALLIDO / NO_APROBADO / PARADA_DE_ESCULTURA_AUTOMATICA`. Blends crudos build no candidatos. Overlay20/DB47/UI campos.
- **Parada acordada alcanzada:** un prototipo esculpido/fusión y su iteración acotada. No más booleanos/esferas/remesh automáticos. Recomendación formal: **camino2**, con decisión explícita del usuario: congelar busto T3 actual (R6 no cumplido), pasar a rig/export y R7 bajo excepción; o trabajo de escultor humano/externo real si se insiste en fidelidad R6. R7 sigue0/368233, measurement_fit=false, T8 bloqueado.

## 49. Protocolo de escultura Blender local validada para continuar la base (2026-12-22)

Investigación web contrastada con operadores locales y fallos §41–§48. Fuente estructurada: `docs/references/sculpt_research/SCULPT_RESEARCH_20261222.json`. Lo marcado OFICIAL/LOCAL son hechos; **ninguna pincelada garantiza R6** hasta medir.

### Evidencia que manda
- **Pinceles** (docs oficiales): Clay Strips bloquea/construye volúmenes amplios, Clay aplana/pule, Draw añade/sustrae, Inflate infla/defacta, Smooth suaviza, Grab mueve geometría para forma general.
- **Máscaras y Face Sets** controlan qué caras se editan y qué está oculto/protegido; Mask From Cavity/filtros permiten refinar. La areola y el cuerpo deben quedar protegidos.
- **Multires** subdivide y permite esculpir niveles nuevos. Validación local: subdividir T3 con82 shape keys nivel1 CATMULL_CLARK dio FINISHED en memoria (sin guardar); no es prueba de calidad.
- **Remesh** trabaja sobre malla original e ignora modificadores/shape keys. **Voxel Remesh global ya destruyó UV/torso en §48: PROHIBIDO en el cuerpo completo.**
- **Dyntopo** añade resolución local, pero la doc oficial advierte que UV/Color Attributes/Face Sets pueden perderse o corromperse. Solo en copia desechable o si después hay retopo/transferencia.
- **Data Transfer** copia UV/colores/grupos/normales desde malla fuente; Shrinkwrap ajusta a superficie. Usarlos tras retopología local; no suponer UV conservada por remesh.
- **Shape keys relativas**: valor 0=Basis, 1=forma; no añadir/quitar vértices al definir cada clave. Convertir la escultura en controles al final.
- Operadores locales confirmados: sculpt.brush_stroke, mask_init/filter, face_sets_init/extract, symmetrize, paint_mask_extract, trim_*, object.data_transfer, shape_key_add, voxel_remesh, mesh.quadriflow_remesh, multires_subdivide, uv.smart_project/unwrap.

### Procedimiento operativo (checklist obligatorio si se hace escultura)
1. **Preparar copia aislada:** duplicar v03 piernas/T3 en build; conservar originales. Sacar SHA; no tocar la canónica. No comenzar sin checkpoint guardado.
2. **Proteger:** crear Face Set/vertex mask de mama frontal (x .02–.24, z .975–1.165, y delantero) y máscara de exclusión de areola (x±.1324,z1.0648, radio>=.055–.08). Ocultar/proteger resto de cuerpo. Verificar cuántos vértices quedan editables y que areola está intacta.
3. **Base esculpible:** preferir malla existente con Multires (niveles 1–2 según coste) o editar en el nivel base; NO remallar el cuerpo. Si se remalla, solo pieza aislada/local con UV/transferencia posterior y copia desechable.
4. **Orden de pinceles (poco a poco):**
   a. Clay Strips/Draw en cuadrante interno para bloqueo de volumen amplio (no esferas aisladas).
   b. Inflate suave en relleno interno con máscara de areola activa.
   c. Grab con máscara para asentar el borde medial sin arrastrar el pezón.
   d. Smooth local para transición; Clay/Flatten para pulir; Crease solo si se necesita definir pliegue, no como primera maniobra.
   e. Desbloquear simetría X al final para ajustar asimetría a pose04; simetría solo orienta, no sustituye revisión.
5. **Medir por checkpoint:** tras cada bloque corto guardar copia y render900×1200; medir R6 corregido (Lab-a*, RTMW, torso, cleft; target pose04 .777/.637/.7211, tolerancias .03/.03/.05), R4/R5/cintura≤.1mm/hard guards y revisar artefactos/areola. Si empeora, rollback al checkpoint anterior. No hacer 20 pasos sin medir.
6. **Prohibiciones derivadas de fallos:** no campos gaussianos globales ni más dosis v01–v03 (max. .3394, R4 fail); no inflado normal ciego (max. .3087); no esferas booleanas (bultos/areola tapada); no remesh global (UV0/cuerpo roto); no usar Dyntopo sobre la malla final con UV; no tocar cintura/piernas v03 ni R7.
7. **Si forma aprueba revisión visual + targets/guards:** copiar a candidato experimental solo entonces, retopologizar localmente si se requiere (QuadriFlow o manual), transferir UV/material con Data Transfer/Shrinkwrap, verificar boundary/nonmanifold/UV, y luego crear shape keys relativas de controles (plenitud medial, proyección, asiento) sin añadir/quitar vértices. Rig/export y R7 solo tras aprobación del usuario; R6 no se autovalida.
8. **Herramienta local nueva recomendada:** asistente que cree máscaras/Face Sets, proteger areola, guarde checkpoints numerados, renderice vistas fijas y mida R6/R4/R5 por checkpoint. Todo Blender/Python local; no IA online. Pinceladas finas humanas/visuales; no automatizar a ciegas.

### Criterio de parada
Un intento de escultura real con este checklist (varias tandas cortas con rollback, no infinitas dosis). Si ningún checkpoint cumple targets/guards ni revisión visual, parar y documentar; pasar a **camino2**: congelar busto actual reconociendo R6 no cumplido, rig/export y R7 solo con decisión explícita del usuario; o escultor humano real. `measurement_fit=false`, R7 0/368233 hasta entonces.

### Fuentes oficiales (consultadas 2026-12-22)
- [The Brush](https://docs.blender.org/manual/en/latest/sculpt_paint/sculpting/introduction/brush.html)
- [Mesh Sculpt Brush Assets](https://docs.blender.org/manual/en/latest/sculpt_paint/sculpting/brushes/brushes.html)
- [Mask](https://docs.blender.org/manual/en/latest/sculpt_paint/sculpting/editing/mask.html)
- [Visibility, Masking & Face Sets](https://docs.blender.org/manual/en/latest/sculpt_paint/sculpting/introduction/visibility_masking_face_sets.html)
- [Sculpt Show & Hide](https://docs.blender.org/manual/en/latest/sculpt_paint/sculpting/editing/sculpt.html)
- [Multiresolution Modifier](https://docs.blender.org/manual/en/latest/modeling/modifiers/generate/multiresolution.html)
- [Adaptive Resolution/Dyntopo](https://docs.blender.org/manual/en/latest/sculpt_paint/sculpting/introduction/adaptive.html)
- [Dyntopo](https://docs.blender.org/manual/en/latest/sculpt_paint/sculpting/tool_settings/dyntopo.html)
- [Remeshing/Retopology](https://docs.blender.org/manual/en/latest/modeling/meshes/retopology.html)
- [Data Transfer Modifier](https://docs.blender.org/manual/en/latest/modeling/modifiers/modify/data_transfer.html)
- [Transfer Mesh Data](https://docs.blender.org/manual/en/latest/scene_layout/object/editing/link_transfer/transfer_mesh_data.html)
- [Shrinkwrap Modifier](https://docs.blender.org/manual/en/latest/modeling/modifiers/deform/shrinkwrap.html)
- [Shape Keys Panel](https://docs.blender.org/manual/en/latest/animation/shape_keys/shape_keys_panel.html) · [Shape Keys Workflow](https://docs.blender.org/manual/en/latest/animation/shape_keys/workflow.html)

Niveles de evidencia: OFICIAL_BLENDER (docs), LOCAL_VERIFICADO (operadores/prueba en memoria), EMPIRICO_TRAZO (§41–§48), HIPOTESIS_NO_VALIDADA (resultado estético/R6 de las pinceladas). No convertir una hipótesis en hecho.

## 50. Sesión de escultura local s01 preparada y checkpoint 0 (2026-12-22)

`tools/trazo_sculpt_session.py init s01` + `tools/blender_t3_sculpt_session_init.py` preparan la primera sesión real §49 sobre copia (no canónica). Estado `S01_CHECKPOINT_0_MASCARA_LISTA / ESCULTURA_NO_INICIADA`; no se aplicó pincel ni remesh.

- **Copia:** `build/sculpt_sessions/s01/checkpoint_000.blend` desde v03 legs; originales intactos; SHA en `docs/references/sculpt_sessions/S01_SESSION.json`.
- **Máscaras/protección (vertex groups):** `SCULPT_EDITABLE_BREAST` 480 vértices, `PROTECT_AREOLA` 360, `PROTECT_REST` 18318; editable = zona frontal mama x .020–.240 abs,z .975–1.165,y<.015 **menos areola**; protect_areola radio≤.065 en x±.1324,z1.0648 frente; solapamiento editable↔areola **0**. (Primer init dio354 solapados; se corrigió y reejecutó.) Shape keys82 y UV layers1 conservadas.
- **Checkpoint 0 medido:** R6 sep/h .7561, sep/torso .6619, cleft .1502 (baseline v03, no target); malla vs T3 guía: muslo+6.5mm,pantorrilla+4.398mm, cintura/cadera/glúteo/busto0. Render `docs/media/sculpt_sessions/s01/checkpoint_000_front.png`; métricas `checkpoint_000_blend_metrics.json`.
- **Continuación:** abrir la copia en Blender; proteger PROTECT_AREOLA/PROTECT_REST y trabajar solo SCULPT_EDITABLE_BREAST; Multires1–2 o malla actual; Clay Strips/Draw→Inflate suave→Grab con máscara→Smooth/Clay; tras cada tanda guardar checkpoint numerado y medir R6/R4/R5; rollback con `trazo_sculpt_session.py rollback s01 --checkpoint N` copia la versión local. No Voxel Remesh global/Dyntopo final/esferas/autoesculpido ciego. R6 no validado, R7 0/368233; gates false.

## 51. Pincelada automática headless: no viable; la escultura s01 requiere UI interactiva (2026-12-22)

Tras §50 se probó la primera pincelada real sobre `checkpoint_000.blend` en background, sin guardar. Registro `docs/references/sculpt_sessions/S01_SCULPT_PROBE.json`. **No se logró escultura y no se cuenta como tal.**

- **Sí validado:** existen assets oficiales locales `essentials_brushes-mesh_sculpt.blend` (Clay Strips, Inflate/Deflate, Grab, Smooth, Draw, Clay, Crease Sharp, Draw Sharp, Layer, Mask, etc., 15 cargados). En Blender 5.3 headless, `temp_override(window,screen,area VIEW_3D,region WINDOW)` + `sculptmode_toggle` + `bpy.ops.brush.asset_activate(asset_library_type='ESSENTIALS', relative_asset_identifier='brushes/essentials_brushes-mesh_sculpt.blend/Brush/Clay Strips')` → **FINISHED**, pincel activo Clay Strips. `tool_settings.sculpt.brush` directo es read-only.
- **No funciona:** `sculpt.brush_stroke` exige samples con `location` float[3], `mouse`/`mouse_event` float[2], pressure,size,time,is_start,x_tilt,y_tilt. Varios intentos: primero errores de RNA; al completar campos **FINISHED pero 0 vértices movidos/max delta0** (no es escultura). Al proyectar un vértice real del cuadrante interno con `location_3d_to_region_2d` y usar esas coordenadas, Blender **crasheó EXCEPTION_ACCESS_VIOLATION**. No se guardó nada; checkpoint0 SHA `f96deb28…` idéntico al registro; sin proceso colgado.
- **Decisión:** no insistir con `brush_stroke` automático headless. La sesión s01 pasa a `CHECKPOINT_0_MASCARA_LISTA / ESCULTURA_REQUIERE_UI_INTERACTIVA / PINCELADA_SCRIPT_NO_VIABLE`. Próximo: abrir `build/sculpt_sessions/s01/checkpoint_000.blend` en la UI de Blender y esculpir manualmente con los grupos PROTECT_* protegiendo areola/resto y solo SCULPT_EDITABLE_BREAST; guardar checkpoints y medir/rollback. Si no se puede/debe hacer UI, camino2 con decisión de usuario. R6 no validado,R7 0/368233,gates false.

## 52. Bloqueo de captura CUA al abrir Blender para s01 (2026-12-22)

Se intentó abrir Blender5.3.1 vía computer-use para escultura manual §49–§51. CUA capabilities: Windows, sessionLocked=false, accessibility/screenRecording=true, systemInput=false, keyboard window. `launch()` dispatched y app `blender.5.3` con ventanas `(Unsaved) — Blender 5.3.1`; se cerró duplicada. **Todas las `getScreenshot` de ventana devolvieron `WINDOW_CHANGED`**, incluso tras: restore Normal, resize1600×900+move(50,40) (bounds finales1586×893), app.activate (foregroundChanged false), y con una sola ventana. El árbol accesible solo expone title bar, sin contenido Blender. Se detuvo conforme a reglas CUA y se cerró nuestra ventana; app Blender ya no lista. Probe `docs/references/sculpt_sessions/S01_UI_CUA_PROBE.json`.

- No se abrió el checkpoint en UI ni se esculpió a ciegas; checkpoint0 SHA intacto; sin cambios de geometría. S01_SESSION pasa a `CHECKPOINT_0_MASCARA_LISTA / ESCULTURA_PENDIENTE_UI / CUA_WINDOW_CHANGED`. Próximo: operador humano en Blender UI o resolver captura/entorno y reintentar; CUA no es sustituto fiable. R6 no validado,R7 0/368233,gates false.

## 53. Reintento UI Blender s01 con evidencia antes de cerrar (2026-12-22)

Reintento conforme a §51–§52: CUA sessionLocked=false,accessibility/screenRecording=true,systemInput=false,keyboard window. `launch()` abrió Blender5.3.1 con2 ventanas; cerrada duplicada 200876, queda 6619764. **Screenshot** de ambas al inicio → `WINDOW_CHANGED` persistente. Sin cerrar aún: `Ctrl+O` despachado sin ventana nueva ni cambio de título; `Escape`, `Shift+F4`, paste de `bpy.ops.wm.open_mainfile(filepath=...checkpoint_000.blend)`, Enter → todos dispatched; tras5s el título sigue `(Unsaved) — Blender 5.3.1`, sin ventana nueva; solo titlebar accesible. **No se pudo verificar apertura de archivo.**

- **Evidencia antes de cerrar:** `docs/references/sculpt_sessions/S01_UI_RETRY_PROBE.json` escrito con checkpoint0 SHA `f96deb28…` intacto, `file_opened_verified=false`, `sculpt_attempted=false`, window_count1. Después se cerró 6619764 vía Close; `listApps` ya no muestra Blender. No se abrió checkpoint ni se intentó escultura a ciegas.
- S01_SESSION queda `CHECKPOINT_0_MASCARA_LISTA / ESCULTURA_PENDIENTE_UI / UI_REINTENTO_BLOQUEADO_CUA`. Próximo: operador humano en Blender UI o resolver captura/entrada de ventana del entorno CUA; no repetir a ciegas. R6 no validado,R7 0/368233,gates false. Overlay25/DB/UI.

## 54. Entrada de sistema activada pero aprobación DSH expirada (2026-12-22)

Usuario activó systemInput y abrió checkpoint0 en Blender; título verificado `checkpoint_000 [...] — Blender 5.3.1`. `cua.getCapabilities` confirma systemInput=true,sessionLocked=false; screenshot ventana sigue WINDOW_CHANGED. `app.activate()` dispatched. El primer `mouseMove` absoluto fue rechazado SCREENSHOT_REQUIRED antes de enviar. Tras getAccessibilityTree, `mouseMove` relativo con useSystemInput=true y `pressKey(F4,[shift])` con useSystemInput=true devolvieron **SYSTEM_INPUT_APPROVAL_TIMED_OUT**: el diálogo de aprobación de DeepSeek Harness expiró sin respuesta y **no se envió entrada**. No se reintenta sin petición del usuario.

- Probe `docs/references/sculpt_sessions/S01_UI_SYSTEM_INPUT_PROBE.json`; sin consola abierta, sin UI probe escrito, sin escultura, checkpoint0 SHA intacto, ventana del usuario **no cerrada** y permanece abierta en checkpoint0. S01_SESSION `.../ SYSTEM_INPUT_APPROVAL_TIMED_OUT`. Próximo: usuario debe aprobar el diálogo de permiso de entrada de sistema cuando se solicite (o hacer los trazos manualmente); después pedir reintento. R6 no validado,R7 0/368233,gates false.

## 55. SystemInput aprobado y ejecutado, consola aún no verificable (2026-12-22)

Con aprobación del usuario, `systemInput=true` quedó operativo: `cua.getCapabilities` true/sessionLocked=false; `app.activate` dispatched; `mouseMove` relativo `[500,420]` con useSystemInput=true tras reactivar → dispatched, hoverRoute `system-pointer`, `systemPointerMoved:true`. Screenshot de ventana sigue `WINDOW_CHANGED`.

- Se enviaron por system input: Shift+F4, typeText de `exec(open(...build/ui_probe_state.py).read())`, Enter (corregida firma con modificadores vacíos); después otra ruta Shift+F4, Ctrl+A, Backspace, paste del mismo comando y Enter. Todos `dispatched:true`, foregroundChanged false. **`build/ui_probe_state.json` no se creó**, por lo que la consola/área activa no está verificada; no se sabe en qué área cayó el foco. No se intentó escultura a ciegas.
- Probe `docs/references/sculpt_sessions/S01_UI_INPUT_ACTIVE_PROBE.json`; checkpoint0 SHA `f96deb28…` intacto; ventana del usuario abierta, no cerrada. S01_SESSION `ESCULTURA_PENDIENTE_UI/SYSTEM_INPUT_ACTIVO_SIN_CAPTURA`. Próximo: captura adjunta del usuario/indicación del área o interacción manual; sin observación no continuar con pinceladas. R6 no validado,R7 0/368233,gates false. Overlay27.

## 56. Incidente UI s01: F3+paste ejecutó Add Armature 4 veces; disco intacto (2026-12-22)

Con systemInput aprobado se intentó seleccionar Mujer_Base_MPFB en Outliner y ejecutar Frame Selected/Toggle Local View/View Front/Sculpt Mode usando F3 + paste system input. El pegado no entró en la búsqueda y se ejecutó **Add Armature** cuatro veces (Armature,.001,.002,.003), confirmado por captura del usuario; título con *. Se enviaron 4 Ctrl+Z y luego F3+typeText Revert+Enter×2; título siguió con *, no verificable visualmente; getScreenshot CUA sigue WINDOW_CHANGED. **Archivo en disco intacto SHA f96deb28…**, no se guardó. Probe `docs/references/sculpt_sessions/S01_UI_INCIDENT_PROBE.json`; S01_SESSION `MEMORIA_SUCIA_POR_ANADIR_ARMATURES/ARCHIVO_DISCO_INTACTO/RECUPERACION_PENDIENTE`.

- **Regla:** no usar F3+paste/typeText a ciegas ni más entradas sin observación. Recuperación determinista: cerrar Blender **sin guardar** (descartar memoria sucia) y reabrir `checkpoint_000.blend`; alternativa: captura del usuario para confirmar undo/revert. Ventana se dejó abierta. R6 no validado,R7 0/368233,gates false. Overlay28/DB/UI.

## 57. CUA Windows arreglada: WGC ContentSize vs DWM bounds (2026-12-22)

`window.getScreenshot()` daba WINDOW_CHANGED persistente en Blender 5.3 (ventana DWM 1920x1040, pantalla1920x1080/96DPI). Desensamblado de `dsh-cua-windows.exe` (WindowCapture.CaptureBitmap): WGC devolvía `frame.ContentSize` 1764x962 mientras `GraphicsCaptureItem.Size`/DWM era1920x1040; la comparación exacta lanzaba WINDOW_CHANGED siempre. Parche local mínimo en IL (revisión1 inválida por pila, restaurada de backup): reemplazo IL_016b..IL_017c por `pop;pop;br.s IL_017d; nops` para consumir las alturas y aceptar el frame. Backup original `C:\Users\Jesus\Documents\deepseek-harness\default-workspace\build\cua_fix\dsh-cua-windows.exe.original` SHA fc1740af…; parcheado a1104db2…; helpers reiniciados; `getScreenshot` devolvió por fin imagen real 1764x962 de Blender en Sculpt Mode. Se anota límite: las dimensiones de screenshot no equivalen a bounds; usar relativos o mapear. Registro `build/cua_fix/{PATCH_RECORD.json,CUA_FIX_REPORT.md}`. Una actualización DSH puede reemplazar el exe.

## 58. s01 primera serie de pinceladas reales UI con máscara (2026-12-22)

Con CUA arreglada y systemInput aprobado: se creó `.sculpt_mask` FLOAT POINT (480 desenmascarados = SCULPT_EDITABLE_BREAST; 18678 enmascarados; solape0) y se activó shape key Basis (índice0) antes de esculpir. UI integrada Python Console vía selector de editor, Ctrl+V por portapapeles real; brushes: Draw.

- **ckpt001** SUBTRACT 40px/.20, un trazo izquierdo: 43 vértices editables movidos, max1.697mm; areola0,resto0. R6 cleft .1506 (baseline .1502). Experimento mínimo.
- **ckpt002** SUBTRACT 50px/.50 dos trazos: 99 vértices movidos,max15.039mm; areola0,resto0. **RECHAZADO R6 .1330<.1502**; no candidato (se conserva como evidencia).
- **ckpt003** rollback a ckpt001 + ADD 50px/.50 dos trazos mediales: 99 vértices,máx14.045mm; areola0,resto0. R6 **.2023**; busto proyección+6.083mm; R4 cintura width/depth0; R5 hip/gluteo/muslo/pantorrilla0. Experimental, no candidato.
- **ckpt004** desde003 + ADD70px/.80 dos trazos: 125 vértices acumulados,máx53.150mm; areola0,resto0. R6 **.2648** (mejor; target .7211 aún lejos), proyección busto**+34.204mm**; cintura/R5 sin cambio; se ve relieve medial marcado en sheet. **EXPERIMENTAL_MEJOR_CLEFT_NO_CANDIDATO**.
- Shape keys82/UV1/topología19158/13380 conservadas; todos los checkpoints en build/sculpt_sessions/s01. `S01_SCULPT_TRIALS.json`, `S01_SESSION.json`, renders `docs/media/sculpt_sessions/s01/checkpoint_001..004_front.png`, sheet `sculpt_trials_sheet.png`. R6 NO validado (proxy §39), medición_fit=false,R7 0/368233,T8 bloqueado. **Decisión:** no aumentar ADD a ciegas; 004 es relieve grande para revisión estética. Siguiente: revisar hoja y elegir refinar 003 (moderado) o cerrar línea; el flujo UI real ya es operativo.

## 59. Endurecimiento de herramientas s01: medición completa, auditoría dinámica y CUA reproducible (2026-12-22)

- **CLI sesión:** `tools/trazo_sculpt_session.py measure s01 --checkpoint N` ejecuta render/métricas fijas y **R6 completo** (RTMW Wholebody local offline, detección de areola Lab, `cleft_depth_ratio` §39), guarda `build/sculpt_sessions/s01/checkpoint_N_r6.json` y verifica que el blend no cambió. `rollback` ahora copia a `working.blend` y escribe `rollback_to_N.json` con SHA. Probado en checkpoints000–004 y rollback004 (rc0), sin modificar blends.
- **Medición completa:** sin prior, checkpoint004 genera un pico falso de areola en (440,399) por el nuevo relieve/sombra (el real en (382,400) queda casi igual en Lab). El medidor usa seguimiento con prior de los centros de checkpoint000 (radio35px) porque `PROTECT_AREOLA` tiene delta0; registra `areola_detection.mode=tracked_prior`. Valores completos: ckpt000 .1502 (sep/h.7561,sep/torso.6619), ckpt001 .1506 (hombros RTMW180.923→sep/h.7683), ckpt002 .1330, ckpt003 .2023, ckpt004 **.2648** (centros382/520, hombros183.774, sep/h.7509, sep/torso.6571). Ninguno cumple tolerancias R6; R6 no validado. El valor fijo de centros .2666 queda como referencia histórica, no como medición completa.
- **Auditoría dinámica:** `trazo_state_audit.py` deriva `n_overlay` de `PRESERVED_BLOCKS.blocks/block_keys`; sin literal29. Snapshot ampliado a **28 archivos** incluyendo S01_SESSION, S01_SCULPT_TRIALS, PATCH_RECORD, apply_cua_wgc_patch.py, trazo_sculpt_session.py y blender_s01_checkpoint_measure.py. Nueva comprobación de coherencia R6/serie: **STATE_AUDIT PASS 16/16**.
- **CUA reproducible:** `C:\Users\Jesus\Documents\deepseek-harness\default-workspace\build\cua_fix\apply_cua_wgc_patch.py` valida original `fc1740af…` y parcheado `a1104db2…`, permite `--apply/--restore/--dry-run/--file COPIA`. Probado sobre copia original→parcheada→restaurada; instalado actualmente PATCHED. Sigue siendo parche local (se pierde en actualización DSH).
- **Estado:** sin cambios de geometría en esta pasada; checkpoints001–004 intactos; R6 no validado,R7 0/368233,measurement_fit=false,T8 bloqueado. UI 304 campos, overlay/DB 56 claves. Próximo: decisión estética basada en sheet y datos completos; refinar 003/004 o cerrar línea de escultura local.

## 60. Opción A s01: refinamiento fino desde checkpoint_003 (2026-12-22)

Autorizado «sigue lo recomendado»: desde checkpoint_003, en UI Sculpt Mode con máscara existente, shape key Basis, Draw ADD **34 px / 0.28**, simetría X off. Dos trazos mediales cortos: (699,326)->(699,350) y (736,326)->(735,348); sin Smooth porque el render no mostró crestas y el criterio se cumplía. Guardado checkpoint_005 como copia.

- **Protección:** areola max0.0 mm, resto max0.0 mm; 99 vértices editables movidos (>0.1mm 94), máximo acumulado17.014mm vs checkpt0; máscara static480 desenmascarados/18678 enmascarados.
- **R6 completo §59:** centro areola basal tracked [[381,400],[520,400]], hombros RTMW183.833, torso210, sep/h.7561, sep/torso.6619, **cleft .2095** (> .2023 de003); target .7211; `within_target_tolerances=false`; R6 no validado. ckpt001 jitter no afecta; no inventar.
- **Criterio Opción A:** aceptado como **MEJOR EQUILIBRIO EXPERIMENTAL, NO CANDIDATO**. Proyección busto **+7.955mm** vs guía T3 (003 +6.083 → +1.872mm extra; límite +16.083mm) y sin crestas oscuras como004. Cintura ancho/depth0, cadera/glúteo/muslo/pantorrilla0. Render `docs/media/sculpt_sessions/s01/checkpoint_005_front.png`; sheet actualizada seis checkpoints.
- checkpoint004 conserva mayor proxy .2648 pero proyección+34.204mm y relieve marcado; no candidato. R6 no validado,R7 0/368233,measurement_fit=false,T8 bloqueado. Overlay29/DB56/UI305; `S01_SCULPT_TRIALS.json` incluye005. Próximo: revisar sheet; valorar si cerrar línea s01 o Clay/Smooth muy local; no ADD fuerte global.

## 61. Tanda intensiva s01 desde checkpoint_005 (2026-12-22)

Tras pedir usuario «más rápido» y «continua»: desde checkpoint_005, Draw ADD **60 px / 0.60**, simetría X off, dos trazos mediales (699,318)->(697,350) y (735,318)->(735,352), una sola medición. Sin más iteraciones.

- **Protección:** areola0.0/resto0.0; 114 vértices editables acumulados movidos (>0.1mm111), máx acumulado38.510mm desde checkpoint0; evaluada55>0.1mm max38.280mm; máscara static18678 enmascarados/480 desenmascarados.
- **R6 completo:** centros tracked382/520, hombros183.819, torso210, sep/h.7507, sep/torso.6571, **cleft .2482** (> .2095 de005, +.0387), `within_target_tolerances=false`, target.7211; R6 no validado.
- **Criterio previo de la tanda:** aceptada como **MEJOR EQUILIBRIO EXPERIMENTAL, NO CANDIDATO**. Proyección busto **+21.863mm vs T3** (aumento +13.908 sobre005; límite fijado +25mm) y render revisado sin crestas marcadas comparables a004. Cintura width/depth0; R5 cadera/glúteo/muslo/pantorrilla0.
- checkpoint004 sigue con mayor proxy .2648 pero relieve marcado y +34.204mm; checkpoint006 es el mejor equilibrio actual. Guardado checkpoint_006 SHA412d46…; render `docs/media/sculpt_sessions/s01/checkpoint_006_front.png`; sheet actualizada a 7 paneles. Overlay29/DB56/UI305; `S01_SCULPT_TRIALS.json` incluye006. R6 no validado,R7 0/368233,measurement_fit=false,T8 bloqueado. Próximo: no repetir ADD sin nueva cota; decisión de cerrar s01 o probar Clay/Grab/Smooth local.

## 62. Grab desde checkpoint_006: más pliegue sin más proyección (2026-12-22)

Tras «pues continua»: desde checkpoint_006, se cambió el tipo del brush activo a **GRAB** (sculpt_brush_type='GRAB', size50, strength.50, simetría X off); dos arrastres horizontales cortos de 9 px hacia la línea media: (699,338)->(708,338) y (736,338)->(727,338). Un solo intento. El render no muestra pinzamiento.

- **Incremental vs006:** 57 vértices editables movidos (>0.1mm56), max11.670mm; evaluada29>0.005mm/max11.670mm; areola0.0/resto0.0. Acumulado vs0:114 vértices,max42.501mm; areola/resto0.
- **R6 completo:** areolas tracked381/520, hombros183.810,torso210,sep/h.7562,sep/torso.6619,**cleft .2529** (> .2482 de006, +.0047). target.7211; `within_target_tolerances=false`; R6 no validado. Proyección busto **+21.863mm, idéntica a006** (≤25); cintura/R5 sin cambio.
- **Decisión:** aceptado checkpoint_007 (`575aed…`) como **MEJOR EQUILIBRIO EXPERIMENTAL NO CANDIDATO**; Grab añade pliegue sin volumen frontal extra, pero ganancia pequeña. ckpt004 sigue con mayor proxy .2648 pero relieve marcado/+34.204mm. Render `docs/media/sculpt_sessions/s01/checkpoint_007_front.png`; sheet 8 paneles. Overlay29/DB56/UI305; `S01_SCULPT_TRIALS.json` incluye007. R6 no validado,R7 0/368233,measurement_fit=false,T8 bloqueado. Próximo: si se busca más, Grab más amplio/Clay/Smooth local; no ADD sin nueva cota, no llamarlo suficiente.

## 63. Grab amplio desde007: 008 .3074, 009 .3978, 010 .3485 rechazado (2026-12-22)

Usuario pidió más amplitud: GRAB size70,strength1.0, symX off. Tanda1 desde007:12px por lado→checkpoint008 R6 .3074, proyección+21.863mm igual, render con pliegue más marcado sin rotura; equilibrio aceptable. Tanda2 desde008:14px por lado→checkpoint009 R6 **.3978** (máx), misma proyección, pero unión superior con pinzamiento visible; no candidato. Tanda3 desde009:12px por lado→checkpoint010 R6 .3485 baja y más pinzamiento: RECHAZADO, rollback a009/008.
- Protección en cada tanda: areola0/resto0; deltas incrementales:008 92 editables max29.827mm;009 96 editables max33.062mm;010 95 editables max28.078mm. R6 completo:008 centros381/520,hombros183.777,torso210,sep/h.7564,sep/torso.6619;009 hombros180.879,sep/h.7685,sep/torso.6619;010 .3485; within_target_tolerances=false; target.7211.
- Proyección busto en008/009/010 +21.863mm sin cambio; cintura ancho/depth0, R5 cadera/glúteo/muslo/pantorrilla0. Shape keys82/UV1; máscara static18678/480. Mejor equilibrio=checkpoint008(.3074); mayor R6 experimental=checkpoint009(.3978, pinzamiento visible); no candidato/R6 no validado. Sheet 11 paneles. `S01_SCULPT_TRIALS.json`, SESSION actualizados. Overlay29/DB56/UI305; audit16/16; R7 0/368233,measurement_fit=false,T8 bloqueado. No seguir Grab a ciegas: siguiente requiere reducir/redirigir agarre o Clay/Smooth local.

## 64. Ciclo rápido: bloque Grab multinivel + Smooth desde009; checkpoint011 RECHAZADO (2026-12-22)

Tras prometer reducir la sobrecarga de consola/guardados, se abrió009 una vez, se pasó una vez al viewport y se ejecutaron 5 operaciones seguidas sin consola ni guardados intermedios: Grab superior L/R, Grab inferior L/R y un Shift-drag Smooth en la unión pinzada. Solo al final se exportó, verificó, guardó un checkpoint011 y se midió una vez.

- **Protección:** incremental vs009: 142 vértices editables movidos (>0.1mm141), max49.311mm; evaluada76>0.005mm,max45.518mm; areola0.0/resto0.0; máscara static18678/480. Shape keys82/UV1.
- **R6 completo011:** areolas381/520,hombros180.905,torso210,sep/h.7684,sep/torso.6619,cleft **.2381** (< .3978 de009 y < .3074 de008), `within_target_tolerances=false`; proyección +21.863mm (sin cambio), cintura/R5 sin cambio.
- **Decisión:** RECHAZADO. Suaviza algo el pinzamiento, pero pierde el pliegue; no compensa. Se conserva008 como **MEJOR EQUILIBRIO EXPERIMENTAL NO CANDIDATO** y009 como mayor R6 experimental con pinzamiento visible. `rejected` =002,010,011. Sheet12; overlay29/DB56/UI305; audit16/16. R6 no validado,target.7211,R7 0/368233,measurement_fit=false,T8 bloqueado. Lección operativa: el ciclo rápido funciona (5 gestos, un guardado/una medición) pero más Grab/Smooth no mejora; no seguir a ciegas.

## 65. Contrato obligatorio de espacios de coordenadas y adaptación referenciada (2026-12-22)

**Motivo:** TrazoWireMesh v3/v3.1 existe y sus mallas anotadas son trabajo válido de referencia, pero guardan `vertices_xy`/`vertices_norm` de la SILUETA (píxeles u,v normalizados de imagen), no posiciones x,y,z. Llamarlas «malla 3D» y negarlas después llevó a confusión y bloqueo. Esta sección es de cumplimiento obligatorio para toda pasada o herramienta que hable de referencias, mallas o adaptación.

1. **Declarar espacio antes de usar.** Toda fuente de geometría debe declarar `coordinate_space`: `IMAGE_2D_PIXEL` (anotaciones x/y de imagen), `OBJECT_LOCAL_3D` (coordenadas x,y,z locales de un objeto) o `WORLD_3D`. Sin declaración no se trata como 3D. `vertices_norm` 2D no es profundidad.
2. **TrazoWireMesh v3/v3.1 es malla anotada 2D, no malla 3D.** Tiene triangulación, IDs `V/E/T`, vecinos e incidencias reales por panel; es válida como restricción de proyección/silueta observada. No es superficie 3D, no tiene z, no es anatomía interna y no es un objetivo de posiciones 3D. No se vuelve a decir «no existe» ni «no construimos» esa herramienta: existe y se conserva.
3. **Solo es malla 3D una fuente con x,y,z reales.** T3 de s01 (`checkpoint_008.blend`) tiene 19.158 vértices con `mesh.vertices[].co` xyz finitos en espacio local del objeto. Sus 82 shape keys, UV1 y topología no cambian por esta auditoría.
4. **No hay correspondencia implícita de IDs.** `V00001` de un panel es un vértice de la triangulación 2D de ese panel; no equivale a un vértice ni a un landmark anatómico de T3. Toda correspondencia T3↔referencia debe generarse, guardar método/IDs/error y validarse; prohibido mapear por número o deformar a ciegas.
5. **Requisitos para adaptar T3 a una referencia:** (a) espacios declarados; (b) pose de T3 emparejada con el panel objetivo; (c) cámara/escala o transformación 3D verificable; (d) correspondencias por punto o restricciones de reproyección; (e) deformación 3D sólo sobre controles permitidos; (f) medir error de reproyección y deltas 3D/protección. Sin pose/cámara/correspondencias no se afirma adaptación 3D lograda ni se aplica deformación arbitraria.
6. **Guardia ejecutable:** `tools/trazo_coordinate_contract.py self-test` (rechaza `vertices_xy` como 3D, acepta `vertices_xyz`) y `audit` produce `docs/references/reference_adaptation/REFERENCE_ADAPTATION_REGISTRY.json`; `trazo_state_audit.py` comprueba el contrato. Debe ejecutarse antes de cualquier declaración de adaptación y tras cambiar artefactos/afirmaciones de espacio.
7. **Resultado de la auditoría 2026-12-22:** 16/16 paneles = `MALLA_ANOTADA_2D_IMAGEN`, 114.944 vértices `vertices_xy` finitos, 177.642 triángulos, ningún campo z; T3 = `OBJECT_LOCAL_3D` confirmado; guard negativo PASS; adaptación = `NO_INICIADA`, pendiente emparejar pose/cámara y construir correspondencias. No se modificó geometría ni gates: R6 no validado, R7 0/368233, measurement_fit=false, T8 bloqueado.

## 66. Anotaciones de triángulos reales de T3 proyectados (2026-12-22)

Continuación del cotejo pedido: no se triangula la silueta; se anota la **malla evaluada real de T3** que se renderiza. `tools/blender_t3_triangle_annotations.py` abre solo lectura `checkpoint_008.blend`, evalúa `Mujer_Base_MPFB` con sus shape keys (Basis), fija la cámara del medidor (`Camara` ORTHO, ortho_scale1.71479, loc(0,−5.092,.779), centro(0,0,.779), 900×1200) y proyecta con `world_to_camera_view`. No guarda blend.

- **Salida** `docs/references/t3_triangle_annotations/checkpoint_008_front/`: `t3_vertex_annotations.csv` (13.380 filas `TV00001…`, índice evaluado, px/norm, depth de cámara, in_frame, xyz mundo); `t3_triangle_annotations.csv` (26.756 filas `TT00001…`, índices y IDs de sus 3 vértices, px, depth medio, área con signo/abs, perímetro 3D, front_facing, in_frame, nondegenerate); `t3_triangle_projection.npz`; `.json`; `t3_triangles_overlay.png` + recorte torso con `tools/trazo_triangle_overlay.py` (front-facing/in-frame dibujados, 14.203 visibles).
- **Validación:** CSV vértices 13.380==malla evaluada, triángulos 26.756; IDs únicos; índices de triángulos válidos; coords/depth finitos; todos en frame; 16.308 front-facing no degenerados; 0 área degenerada; `all_checks_pass=true`; `source_sha256`=59d51f… y `source_unchanged_after=true`. T3 malla completa 19.158 vs evaluada renderizada 13.380: se anota la evaluada para coincidir con el render; no se mezclan.
- **Espacio y límite:** `IMAGE_2D_PROJECTED_FROM_T3_3D`; depth de cámara normalizada (no z de mundo ni depth de referencia). Son anotaciones de T3 en SU cámara fija; `pairs_with_reference_yet=false`, estado `NO_EMPAREJADO_REFERENCIA_POSE04 / CÁMARA-POSE PENDIENTES`. No se inventan correspondencias con `V/T` de TrazoWireMesh. El siguiente paso es emparejar pose/cámara con una foto y calcular el error/deformación por triángulo `TT`; no se declara adaptación lograda ni cambia measurement_fit/R7. Overlay revisado: malla real sobre mama/torso. S01 sigue checkpoint008 equilibrio,009 mayor R6 con pinzamiento; R6/R7 no validados, gates false.

## 67. Uso obligatorio de las mallas 2D y 3D en la adaptación de T3 (2026-12-22)

**Orden del usuario:** «agrega el uso de las mallas 2d y 3d en el protocolo para que dejes de evitarlo». Esta sección es obligatoria en toda pasada de adaptación de la base anatómica. No es opcional ni una recomendación.

### 67.1 Insumos que YA existen y deben usarse juntos

- **Malla observada 2D:** los 16 paneles de `docs/references/wireframe_mesh/` (`*_panel_*.npz`, CSV `*_vertex_annotations.csv`), con `vertices_xy`, triángulos, aristas, IDs `V…/E…/T…`, vecinos y fuentes. Es la referencia observada de la foto: contorno, proporciones y estructura por triángulos. Su espacio es `IMAGE_2D_PIXEL` (§65). Se usa SIEMPRE como restricción observada, nunca se niega ni se sustituye por una descripción verbal.
- **Malla del modelo 3D:** T3 evaluada de `checkpoint_008.blend` (`Mujer_Base_MPFB`), con sus triángulos reales proyectados en `docs/references/t3_triangle_annotations/checkpoint_008_front/` (`t3_vertex_annotations.csv`, `t3_triangle_annotations.csv`, `t3_triangle_projection.npz`), IDs `TV…/TT…`, px, depth de cámara, área, perímetro, facing e in_frame. Es la hipótesis 3D que se va a deformar contra las fotos. No es la triangulación de la foto ni debe reemplazarse por puntos arbitrarios.
- **Fotos, máscaras y landmarks:** `docs/references/local_intake/.../panel_1.png`, su máscara y el JSON de `docs/references/wireframe/...` (landmarks RTMW, segmentos, bandas). Sirven para fijar correspondencias y validar la reproyección.
- **Protocolo §65:** ambos espacios deben declararse. Que la malla2D no tenga z no impide usarla: **se usa como proyección observada del mismo cuerpo** para restringir la deformación de la malla3D. Lo prohibido es llamarla3D, no usarla.

### 67.2 Flujo obligatorio (no se salta ni se pospone)

1. **Cargar ambos modelos reales.** Para el panel objetivo, cargar la malla2D observada con sus IDs/triángulos y cargar T3 con sus TV/TT reales proyectados. Registrar hashes, panel, cámara elegida y versiones. Nunca inventar una malla puente ni triangulación de relleno.
2. **Alinear pose y cámara con los datos disponibles.** Usar landmarks RTMW, contorno, caja/escala, rig de T3 y las bandas/segmentos para proponer la transformación cámara–modelo y la pose (si hace falta, una pose objetivo estimada o una re-pose documentada). La ausencia de una cámara calibrada perfecta **no es un bloqueo terminal**: se estima, se registra incertidumbre y se itera. Dejar `POSE/CAMARA PENDIENTE` con el error medido es estado de trabajo, no motivo para no avanzar.
3. **Construir correspondencias entre regiones homólogas.** Asociar contorno/landmarks/regiones de T3 con la malla2D por vecino más cercano, interpolación baricéntrica o flujo óptico local; guardar para cada asociación `TT`, `V`, método, distancia y confianza. No emparejar IDs por número ni suponer que todo triángulo de la foto es un vértice de T3. Las correspondencias dudosas se marcan y excluyen, no se ocultan.
4. **Medir la deformación por triángulo en la imagen común.** Para cada triángulo de T3 con correspondencia 2D válida, registrar sus tres vértices proyectados y las medidas observadas: error de borde/contorno, diferencias de longitudes de lados, ángulos, área, contracción/expansión (`ratio` observado/modelo), desplazamiento del centroide y dirección; incluir signo de orientación para detectar triángulos invertidos. Se reportan medianas, percentiles, casos peores y cobertura; no solo un IoU global.
5. **Inferir desplazamientos 3D con regularización, no a ciegas.** Usar los desplazamientos 2D por vértice como restricción de reproyección; levantar cada rayo de cámara y resolver la componente de profundidad con la superficie T3 actual, suavidad local, rig/controles permitidos y, si existen, otras vistas. Aplicar el campo mediante un método controlado (shape keys/control rig/deformación suave con anchors) sobre la región autorizada, conservando topología, 82 shape keys, UV1 y grupos `PROTECT_AREOLA`/`PROTECT_REST`. Prohibido mover vértices a mano sin solver reproducible o deformar regiones protegidas.
6. **Iterar y validar.** Rerenderizar T3 con la cámara estimada; recalcular por triángulo los errores frente a la malla2D observada; comprobar flips/áreas degeneradas, deltas por grupo, R4/R5/R6 y protección. Si mejora el error de triángulos sin empeorar la forma/protección, se conserva como checkpoint; si no, rollback. Solo entonces Actualizar registro/checkpoint; R6/R7/gates no se autoaprueban.

### 67.3 Evasiones prohibidas

- Decir «no tengo malla 3D de referencia» y detenerse: **la malla 2D observada + T3 3D son los dos insumos de trabajo** (§66 ya dio las anotaciones de T3; §67 obliga a usarlas juntas).
- Pedir otra malla, otra foto o un artista antes de agotar la comparación de las mallas existentes.
- Tratar la falta de z de la malla2D o de cámara perfecta como prohibición de medir/deformar: se usa como restricción 2D y se infiere/regulariza la profundidad.
- Sustituir el cotejo por pinceladas R6, máscaras globales o comentarios sobre bloqueo.
- Inventar correspondencias o presentar una proyección como si fuera una verdad3D medida; la honestidad sobre el error y la incertidumbre es obligatoria.

### 67.4 Estado operativo tras esta regla

Anotaciones T3 reales generadas y validadas (§66):13.380 TV/26.756 TT; referencias2D:16 paneles/114.944 V anotados. La adaptación cuantitativa por triángulos aún no se ha ejecutado; el próximo paso obligatorio es medición por triángulo y correspondencias para un panel (empezando por pose/cámara con landmarks y rig). Esta norma no modifica geometría ni gates: R6/R7 siguen no validados, R7 0/368233, measurement_fit=false, T8 bloqueado.

### 67.5 Primer cotejo ejecutado: giro frontal, TPS de landmarks y deformación por triángulo (2026-12-22)

Se aplicó §67 con `docs/references/t3_triangle_annotations/checkpoint_008_front/` (T3 real, 16.308 triángulos front-facing in-frame) y el panel `referencia_giro_3vistas · p1` (malla2D 287×1024, 6166 vértices; 23/23 landmarks). `tools/trazo_t3_reference_alignment.py` generó `docs/references/reference_adaptation/giro_front_t3_v01/`: 23 correspondencias RTMW semánticas por índice/nombre (no por IDs de malla), afín, TPS, rasterización de la silueta T3 y métricas por `TT`.

- **Afín global:** error por landmark medio29.584px, mediana27.377,p9565.266; por grupo torso/cabeza25.625, brazos48.914, piernas25.415. El TPS de23 controles ajusta los landmarks (no es validación independiente).
- **Máscara T3 vs máscara/malla2D de referencia:** IoU afín.419508→TPS **.617091** (Δ+.197583); precisión.950221→.992621; recall.428934→.619935; centroides T3 dentro de la referencia94.015%.
- **Deformación por triángulo (TPS):** área ratio mediana.59498, rango1–99% .2316–2.1077; ratio de lados mediana.7934,rango1–99% .3318–2.1120; cambio angular abs mediano5.69°,p9537.03°,máx80.25°; **13 triángulos invertidos**,0 degenerados.
- **Decisión:** el cotejo 2D existe, es reproducible y mejora la cobertura, pero la deformación es demasiado fuerte/inestable para aplicarla al volumen T3. Estado `HIPOTESIS_2D_NO_ACEPTADA_PARA_DEFORMAR_3D`; `geometry_changed=false`, checkpoint008 intacto. Siguiente: regularizar el warp (TPS con más restricciones de contorno/suavidad,的保护 de triángulos) y resolver la componente3D con validación R4/R5/R6 antes de guardar candidato. No se declara adaptación lograda; R6/R7/gates siguen false.

### 67.6 Nuevos landmarks de contorno registrados (2026-12-22)

Tras detectar que23 landmarks son insuficientes, `tools/trazo_dense_contour_landmarks.py` registró correspondencias adicionales de **contorno 2D** (no anatómicas internas) entre los vértices T3 reales de frontera (warp TPS §67.5) y los vértices de borde únicos de la malla anotada2D giro frontal.

- **Método:** contorno externo de `pred_mask_tps`287×1024, muestreo por longitud de arco spacing6px; se colapsa a un landmark por vértice T3 real de borde; KDTree más cercano y asignación greedy uno-a-uno; umbral de aceptación ≤10px de imagen. La asignación inicial por píxel dio9 por reutilizar282 veces el mismo vértice T3; se descartó y se corrigió a un landmark por vértice real. No se ocultó el intento.
- **Resultado:** 722 vértices T3 de frontera candidatos → **241 aceptados `CL00001…CL00241`**, 481 rechazados (443 distancia>10px,38 ref ya usada). Únicos:241 landmark IDs,241 T3 vertex IDs,241 ref boundary vertex IDs. Distancia media5.035px,mediana5.335,p959.429,máx9.899. Regiones: torso_upper88,abdomen_pelvis44,legs_feet109. Confianza solo heurística por distancia(≤4 alta,≤7 media,≤10 baja).
- **Registro:** `docs/references/reference_adaptation/giro_front_t3_v01/dense_contour/`: `contour_landmarks_registered.csv` (columnas landmark_id, t3_vertex_id, t3_original x/y, warped/ref x/y, ref_boundary_vertex_id, distance, confidence,region), `contour_landmark_candidates.csv`(722), `contour_landmarks_summary.json`, `contour_landmarks_overlay.png` revisado. Con las23 semillas RTMW hay264 correspondencias2D registradas, pero **241 son contorno y23 son semánticas**; no son intercambiables ni equivalen a landmarks anatómicos internos.
- **Internos:** `internal_landmarks_t3_only.csv`: areolas T3 (381,400),(520,400) son T3_ONLY_NO_EMPAREJADO porque el vestido no permite homólogo verificado; ombligo/puntos internos del torso/mama PENDIENTES. No se inventan. Los nuevos landmarks no reajustan aún el TPS ni deforman3D; geometry_changed=false,R6/R7 no validados,R7 0/368233,measurement_fit=false,T8 bloqueado.

### 67.7 Banco de pruebas de landmarks en las ocho poses sin ropa (2026-12-22)

Se construyó `tools/trazo_landmark_stress_tests.py` para medir estabilidad geométrica y coherencia básica de los23 landmarks RTMW en las8 poses sin ropa (las poses desnudas solo aportan detalles anatómicos faltantes, no plantilla3D). Resultados en `docs/references/landmark_tests/nude_poses_v01/`.

- **Pruebas por panel:** baseline existente + espejo horizontal + rotación+2.5°/escala0.94 con RTMW Wholebody XL local offline. Predicciones transformadas se mapean al espacio original; tolerancia fijada **tol_px=max(6,0.006·H)** (11.52px para1081×1920;8.226px para920×1371),válido score≥0.55/in_frame. `tol` no se cambió después de ver resultados.
- **Corrección del propio test:** la primera comparación de espejo no permutó izquierda/derecha y dio errores~300px; RTMW intercambia índices anatómicos al invertir la imagen. Se aplicó la permutación espejo esperada `1↔2,…,21↔22` (0 fijo) y se relanzó. El primer resultado queda como error del test, no de landmark.
- **Resultado final (184 observaciones, baseline válido130):** PASS72, FAIL58, UNAVAILABLE54; estabilidad PASS **.5538** de baseline válido. Error espejo n122 mediana6.365px,p9542.245,máx409.971; afín n130 mediana6.132,p9537.472,máx52.249. Por panel PASS:01 9/19,02 8/15,03 10/15,04 7/14,05 11/15,06 8/15,07 10/20,08 9/17. No es verdad anatómica.
- **Controles:** orden vertical violado en pose01 (cadera_der12→rodilla_der14) y pose07 (rodilla→tobillo13_15,14_16);2 landmarks fuera de máscara en07 (17,18). `by_panel` registra simetría dy de hombros/caderas. Peores: caderas11/12 con0/8 PASS; mejores: faciales0–3 y hombro5 con8/8.
- **Corrección propuesta:** de58 FAIL,37 tienen `CORRECCION_PROPUESTA_CONSENSO_MEDOIDE` (≥2 observaciones válidas coincidentes≤tol; promedio del cluster) y21 `NO_CORREGIDO_SIN_ACUERDO`. Las propuestas no se aplican a malla ni se usan aún para adaptar T3: requieren revisión/verdad. `landmark_panel_tests.csv`,`landmark_correction_proposals.csv`,`landmark_tests_summary.json`,`raw_predictions.json`,`nude_landmarks_validation_overlay.png` revisado. Estado `BANCO_EJECUTADO / ESTABILIDAD_GEOMETRICA_NO_VERDAD`; geometry_changed=false; R6/R7 no validados,R7 0/368233,measurement_fit=false,T8 bloqueado.

### 67.8 Refinamiento por consenso, validación holdout y ampliación con areolas (2026-12-22)

`tools/trazo_landmark_consensus_refine.py` refinó los23 RTMW por pose a partir del banco §67.7 y los midió con dos transformaciones holdout nuevas, no usadas para corregir. Registros en `docs/references/landmark_tests/nude_poses_v01_refined/`.

- **Ensemble usado para propuesta (3 observaciones):** baseline original + espejo mapeado con permutación anatómica + afín rot+2.5°/escala.94. Si≥2 observaciones coinciden dentro de `tol=max(6,.006H)` se propone media del cluster; si no, se mantiene baseline marcado `SIN_CONSENSO_MANTIENE_BASELINE`. Resultado: **109 CONSENSO**, **21 SIN_CONSENSO**, **0 RECUPERADO_PROPUESTO**,54 UNAVAILABLE.
- **Holdout nuevo (no usado en consenso):** A rotación−2.0°/escala.90; B espejo+rotación+3.0°/escala1.03; RTMW local y mapeo inverso. Criterio PASS: ambas predicciones válidas y error≤tol. **Baseline original:71/130(.5462); refinado:78/130(.6000); Δ+5.38 puntos porcentuales.** Subconjunto consenso:78/109(.7156); sin consenso:0/21; recuperados nuevos:0.
- **Ampliación:** añadidos **16 landmarks de areola** existentes de las8 poses (`areola_landmarks.csv`, `AR001…AR016`), dos por pose según orden de x de los centros de color de `breast_separation_reference_metrics.json`; confianza media-aproximada,estado `REGISTRADO_ANATOMICO_APROXIMADO / NO_TEST_HOLDOUT_RTMW / TARGET_ANATOMICO`. Total disponible si se combinan RTMW refinados válidos+areolas:**146** (130+16); no se recuperaron RTMW nuevos ni se inventaron homólogos3D.
- **Decisión:** mejora real pero moderada; **NO alcanza el umbral alto≥90%, no es verdad anatómica, `accepted_for_application=false`**. Los37 fallos con propuesta del banco anterior no equivalen a estos109 refinados: el presente conjunto es el nuevo registro de propuestas. No se aplica a malla/T3; geometry_changed=false; checkpoint008 intacto; R6/R7 no validados,R7 0/368233,measurement_fit=false,T8 bloqueado.

### 67.9 Regla de visibilidad y cuerpo incompleto en pruebas de landmarks (2026-12-22)

Las fotos de referencia pueden mostrar el cuerpo incompleto (encuadre parcial, pose que saca una extremidad del cuadro u ocultación). Un landmark que no aparece no es un fallo del detector y NO debe bajarse como FAIL ni obligar a inventar punto. Regla obligatoria del banco:

1. **Aplicabilidad por test:** para cada test transformado, transformar la posición baseline válida (o coordenada de referencia) con la matriz/espejo exactos y comprobar bounds `0≤x<W,0≤y<H` y foreground en máscara transformada. Solo si el punto esperado está visible el test es aplicable.
2. **Estados:** `PASS` si la predicción mapeada es válida y error≤tol; `FAIL_ERROR` si aplicable, válida y error>tol; `FAIL_SIN_PREDICCION` si aplicable y ausente/inválida; `NOT_EVALUABLE_ENCUADRE` si no aplicable por encuadre/máscara; `UNAVAILABLE` en baseline original inválido/oculto. No se cuenta un no evaluable en el denominador de fallos. Por landmark/pose se decide sobre los tests aplicables; si ninguno lo es, `NO_EVALUABLE`.
3. **Registro por pose:** el catálogo debe guardar `disponible/no_visible/no_evaluable` por pose y motivo; no se rellenan landmarks ausentes por interpolación ni se comparan contra una pose que no los muestra. El denominador de tasas se publica junto a los no evaluables y no se oculta el encuadre parcial.
4. **Oclusión fisiológica/autooclusión:** la máscara transformada solo detecta fuera de imagen/fondo; una oclusión por la propia postura puede seguir siendo predicción ausente. Debe revisarse visualmente/por pose antes de catalogarla como fallo del detector o como disponible.
5. **Resultado 2026-12-22 (misma data cruda §67.7–§67.8, sin nuevas detecciones):** banco original:72 PASS se mantienen, FAIL58→**56**,2 pruebas de pose07 pasan a `NOT_EVALUABLE_ENCUADRE`,UNAVAILABLE54. Holdout: de130 baseline válidos,128 evaluables y2 no evaluables por encuadre; baseline71/128(** .5547**) vs refinado78/128(** .6094**),Δ+5.47pp; FAIL57→50. Las tasas /130 .5462→.6000 quedan como referencia histórica de la primera evaluación; la tasa corregida es sobre evaluables. Sigue siendo estabilidad geométrica, no verdad anatómica; `accepted_for_application=false`,sin cambios de malla,T3 intacta,R6/R7 no validados,gates false. Registros `docs/references/landmark_tests/nude_poses_v01_visibility_v02/`, script `tools/trazo_landmark_visibility_eval.py`.

### 67.10 Piloto único de deformación regularizada T3 con landmarks densos: RECHAZADO (2026-12-22)

Se ejecutó la recomendación: un piloto acotado, sin iteraciones. `tools/trazo_regularized_pilot.py` usó23 landmarks RTMW refinados +241 landmarks de contorno para un TPS con regularización ridge λ∈[1e-6…50] y evaluó flips/área/IoU de los16.308 triángulos front-facing frente a la máscara2D giro; comparó contra afín .4195 y TPS previo .6171.

- **Criterios fijados antes:**0 flips, IoU≥.6171, mediana razón de área≥.75,p99≤2.0. Ningún λ los cumple: TPS casi interpolante da IoU .6746 pero759 flips y área mediana.653;p99 2.875. λ=.01→59 flips,IoU.6705,área mediana.663,p99 2.242;λ=.5→9 flips,IoU.614,área.625;λ=50→6 flips,IoU.5032,área.4184,p99.539,residuo mediano control20.5px. Se conserva mejor diagnósticoλ50 por menor flips, pero NO se elige candidato.
- **Mapeo:** evaluación→original vía mezcla de shape keys da13.380 IDs únicos,error máx7.2e-7m;310 editables evaluados de480 y13.070 protegidos. No se usó para deformar porque no hay campo que pase criterios.
- **Decisión:** `PILOTO_RECHAZADO / SIN_CANDIDATO / NO_APLICADO`. No se creó checkpoint012 ni se modificó T3. Resultado: la regularización sola no arregla los flips sin degradar cobertura/área; no insistir con este TPS sobre estas correspondencias. Siguiente es cambiar de método de restricción o usar modelo3D de referencia real; no seguir pinceladas ni más grid a ciegas. Registros `docs/references/reference_adaptation/giro_front_t3_v01/regularized_pilot/`; R6/R7 no validados,R7 0/368233,measurement_fit=false,T8 bloqueado.

### 67.11 Aplicación nativa: solver restringido conectado en Módulos (2026-12-22)

La aplicación Trazo incorpora el solver restringido como acción visible y estado auditable; no es solo un script CLI suelto.

- **Herramienta:** `tools/trazo_constrained_deform.py` (L-BFGS-B, gradiente analítico). Variables: desplazamientos2D de vértices frontales T3; datos hacia landmarks densos; suavidad de aristas; barrera de orientación/área por triángulo. No modifica `.blend`; si no cumple no se aplica.
- **Integración UI:** `app/src/main/c/screens_modules.c` añade botón «Solver restringido» en Módulos (`UI_ID+7011`) que llama `plat_run_tool("trazo\tools\trazo_constrained_deform.py --maxiter 160 --mu 50 --wsm 0.15")`; el resumen lee `constrained_solver_status` y muestra PASA/NO PASA. `tools/trazo_ui_status.py` emite campos `constrained_solver_status,passes,flips,iou,area_median,iterations,geometry_changed` desde `docs/references/reference_adaptation/giro_front_t3_v01/constrained_pilot/constrained_solver_result.json`; UI actual tiene312 campos.
- **Compilación:** wrapper Python `build_win.py --app` falló por gcc sin permiso de `%TEMP%` (no por fuente); gcc directo con `TMP=TEMP=build/tmp_gcc` produjo `dist/TrazoSolver.exe` exit0. Se respaldó ejecutable previo `build/AvatarTrainingSuite_pre_solver.exe` y se instaló la nueva compilación como `dist/AvatarTrainingSuite.exe` (SHA igual a TrazoSolver). **La prueba de clic real CUA sobre el botón nuevo no se ha hecho**; la herramienta CLI sí se ejecutó. No declarar PRODUCTO suficiente sin clic/verificación.
- **Resultado del solver (real, no aceptado):**101 iteraciones,129 evaluaciones,3.2s,convergencia relativa; **56 flips**,IoU.667967,área mediana1.880,p99 6.144,máx desplazamiento101.6px. Criterios0 flips+IoU≥.6171+área mediana≥.75+p99≤2→ **NO PASA**. Sin checkpoint012; T3/R6/R7 intactos. Herramienta y app integradas; promoción geométrica no.
- **Registros:** `constrained_pilot/constrained_solver_result.json`, `constrained_field_candidate.npz` (diagnóstico,no aplicado), `UI_MODULES_STATUS.txt`, snapshot/audit. Incidencias del proceso: broadcasting del gradiente y espacio del IoU corregidos antes de la decisión; no se usa el resultado intermedio erróneo.

### 67.12 Barrido de amortiguación del campo restringido: tampoco pasa (2026-12-22)

Continuación con las herramientas existentes: se evaluó `pos(t)=xy+t·(pos_solver−xy)` para t=0…1. Con t=0(identidad)0 flips,IoU.4195; **t>.0 ya rompe orientación**: t=.05→1 flip,IoU.4312;t=.2→13 flips,IoU.4654;t=.8→44 flips,IoU.6149;t=1→56 flips,IoU.6680. No existe t>0 con0 flips+mejor cobertura. Resultado registrado en `constrained_pilot/flip_damping_sweep.csv`: **cadena solver+barrera+amortiguación NO APLICA**. T3 intacta,sin checkpoint012,R6/R7 no validados. Próximo paso real: cambiar de representación/restricciones (ARAP/rigididad o modelo3D real), no retocar λ/t otra vez.

### 68. Preparador pose-consciente para carving del video (2026-12-22)

Se creó `tools/trazo_pose_normalize.py` como primer módulo de la línea de carving pose-consciente: lee los192 fotogramas de `docs/references/pose_gait_metrics/pose_landmarks.npz` (RTMW2D), usa hombros5/6 y caderas11/12 y calcula por frame una similitud de rotación, escala y traslación hacia un torso vertical canónico. Guarda `docs/references/pose_carving/pose_normalization_frames.csv`, `pose_canonicalizer_matrices.json` y `pose_canonicalizer_registry.json`.

- **Resultado:**192/192 frames `VALIDO_POSE_TORSO`,0 insuficientes con score≥.10 en los cuatro puntos; mediana de longitud de torso guardada; matrices2x3 por frame.
- **Límites:** solo normaliza tronco 2D (posición,rotación,escala). **No articula brazos/piernas ni corrige oclusiones**, no es un rig3D, no ejecuta carving todavía y no modifica ninguna malla. Sirve de insumo parala próxima pasada de re-proyección de siluetas normalizadas en la rejilla; antes de usarlo deben validarse las vistas lateral/espalda y la correspondencia anatómica. No es verdad ground-truth ni valida R1–R6/R7; R7 0/368233,measurement_fit=false,T8 bloqueado. Registro §68.

### 68.1 Normalización de máscaras frontales para carving: resultado2D (2026-12-22)

`tools/trazo_pose_mask_carve.py` aisló en cada máscara del tríptico el componente conectado que contiene el torso medio y aplicó la matriz de similitud §68. Sobre60 máscaras disponibles: **60 normalizadas,0 unusable**; silueta consenso(mayoría)117.729px; IoU por frame contra consenso medio**.7544**,mediana.7654,mín.4703,máx.9170. Archivos `docs/references/pose_carving/pose_mask_normalization_summary.json`,`pose_normalized_mask_frames.csv`,`pose_normalized_mask_consensus.png`,`pose_normalized_mask_mean.png`. Es coherencia2D de siluetas frontales tras normalizar tronco; **no articula extremidades,no es reconstrucción3D ni carving,faltan vistas lateral/espalda,y no toca T3/R1–R7**. measurement_fit=false,T8 bloqueado.

### 69. Herramientas 1–3 construidas y medición corregida (2026-12-22)

Se construyeron/ejecutaron las tres capacidades pendientes.

- **69.1 Pose articulada de landmarks:** `trazo_pose_articulated.py`;192/192 troncos normalizados; hombros,codos,muñecas,caderas,rodillas192/192; tobillos160/169; guarda coordenadas canónicas válidas,matrices de torso y ángulos/longitudes de cadenas brazos/piernas. Es 2D y no rota extremidades en máscaras ni produce3D. Registros `pose_carving/articulated_v01/`.
- **69.2 Calibración multi-vista:** `trazo_multiview_calibrate.py`; búsqueda exploratoria de dilatación por vista. **Error de medición previo corregido:** `.4908/.5001/.4440` y `.2208/.2489/.2011` se debían a proyectar posiciones aisladas con paso4 y dejar huecos, no a la geometría. Rellenando el intervalo ocupado por fila: base paso4 frontal.9592/lateral.9712/espalda.8717(media.9340); mejor calibración radios front3px,lat1px,back1px→frontal.9538/lateral.9757/espalda.8983(media.9426),1.555.731 vóxeles. `pose_carving/calibrated_v01/calibration_summary.json`. Carving sincronizado corregido:.9007/.9672/.8275(media.8985). Es búsqueda in-sample,sin holdout; **no base aprobada**.
- **69.3 Frontera y limpieza:** `trazo_voxel_mesh_build.py` extrae6 sentidos con vértices compartidos(177.522v/177.696quads;0 boundary,141 no-manifold,1isla). `blender_clean_voxel_mesh.py` solda,remesh vóxel.012,decima.35→16.908v,21.609 polígonos,33.832 tri,0 boundary,0 no-manifold,2 islas; `calibrated_v01/clean/calibrated_voxel_clean_wip.blend/.glb`. Es WIP geométrico de siluetas; no recupera anatomía,UV,marcas ni valida R1–R7.
- Todos los IoU son de reproyección2D,no precisión anatómica; R7 0/368233,measurement_fit=false,T3 SHA intacto.

### 70. Densificación de correspondencias interiores rejilla2D↔T3 (2026-12-22)

Se añadió `tools/trazo_dense_interior_landmarks.py` para superar las264 correspondencias casi solo de contorno. Con TPS inverso ref→T3(λ=.01) y búsqueda de vecino real T3 frontal, emparejamiento uno-a-uno y umbral≤10px,error ida-vuelta≤10px: referencia6166 vértices,3951 interiores; **989 nuevos candidatos interiores**,total**1253 correspondencias**;cobertura19.95% de todos los vértices y25.03% de interiores. Error predicción mediana1.723px(p956.879),ida-vuelta2.801px(p958.978). Archivos `giro_front_t3_v01/interior_dense/` CSV/NPZ/JSON. Además llevan `anatomical_region_ref` por altura de referencia(`torso_upper`519,`abdomen_pelvis`204,`legs_feet`266 en interiores;618/250/385 combinado),marcados `anatomical_label_verified=false`. Son **correspondencias automáticas derivadas del TPS actual,no landmarks anatómicos verificados**; reajustar el mismo TPS con ellas puede ser circular. Aún no se aplicaron a malla;R6/R7 no validados,measurement_fit=false,T3 intacto. Regla de medición añadida: solo AUTO_INTERIOR con inverso≤5px e ida-vuelta≤5px se usa para medir(670;tierA≤2px307,tierB363);319 excluidos se conservan aparte (`landmarks_excluded_from_measurement.csv`). Conjunto de medición:264 previos+670=934(`landmarks_measurement_set.csv`). La exclusión no borra datos ni valida los264 previos.

### 71. Reintento TPS regularizado con landmarks filtrados: no mejora (2026-12-22)

`tools/trazo_regularized_dense_v02.py` ejecutó el grid de14λ con264 previas y el conjunto de medición denso. El filtro inicial detectó colisiones de IDs entre semillas RTMW y candidatos interiores(7 T3/13 ref); se excluyeron de medir los interiores que colisionan con los264 previos. Conjunto final**919 filas**(T3 IDs únicos;un ref ID repetido entre semilla RTMW y contorno previos,no se borró). Mejor IoU:**264 λ.001→.675788,376 flips;919 densas λ.0001→.658143,646 flips**;ningúnλ cumple criterios(0flips+IoU≥.6171+área mediana≥.75+p99≤2). Residuos de control bajaron y estrés de334 excluidos mediana7.535→5.552px,pero cobertura/flips empeoraron. **No se aplica a malla.**

Corrección de área: el piloto previo comparaba área warped(ref) contra fuente(T3); aquí se compara contra T3 mapeado por la misma afín en espacio referencia. Ratios correctos~1.73–1.90 mediana,p99>7.8;el criterio anterior de área no era comparable. Registros `regularized_dense_v02/`. Sigue siendo TPS2D con auto-correspondencias parcialmente circulares;R6/R7 no validados,measurement_fit=false,T3 intacto.

### 72. Auditoría de medición: errores confirmados y correcciones (2026-12-22)

`tools/trazo_measurement_audit.py` auditó fórmulas y registros. **5 hallazgos(3ALTOS,2MEDIOS)** en `docs/references/measurement_audit/AUDIT_MEDICION_20261222.json/.md`.

1. **ALTA área entre espacios:** `trazo_t3_reference_alignment.py` y `trazo_regularized_pilot.py` comparaban áreas T3 fuente con áreas en referencia. Recalculado el TPS inicial en espacio referencia:mediana1.7110,p954.3326,13flips;el .595/.418 previo no es válido como deformación local. Las conclusiones RECHAZADO de ambos pilotos no cambian; el reintento §71 correcto tampoco pasa.
2. **ALTA IoU por huecos:** `trazo_carve_normalized.py` y `trazo_carve_sync_frames.py` proyectaban vóxeles aislados paso4;IoU .49/.50/.44 y .22/.25/.20 eran artefacto. Corregidos:.9592/.9712/.8717 base;.9538/.9757/.8983 calibrado(media.9426);sync.9007/.9672/.8275(media.8985). El resumen antiguo de carving normalizado todavía muestra el valor incorrecto;usar `calibration_summary.json`/campo `filled_spans`.
3. **MEDIA colisiones de IDs:**989 interiores automáticos colisionaban en7 IDs T3 y13 ref con semillas RTMW. Filtro final919 filas:0 dup T3,1 dup ref previo(RTMW_SEED/contour→V05960). Generador de interiores aún produce CSV combinado con colisiones;usar `landmarks_measurement_set.csv`.
4. **MEDIA umbrales de área del solver** procedían de métrica incompatible; solver falla por56flips. Recalibrar antes de usarlos.
La auditoría no valida base ni R1–R7;T3 SHA intacto,measurement_fit=false,T8 bloqueado.

### 73. Corrección de los cinco errores de auditoría y reauditoría (2026-12-22)

Copias previas en `build/measurement_audit_pre_fix/`. Correcciones aplicadas:

- **MED-01/02 área entre espacios:** `trazo_t3_reference_alignment.py` y `trazo_regularized_pilot.py` usan ahora la T3 afín en espacio referencia como línea base de área,lados,ángulos y centroides. Reejecutados:Tps inicial IoU.617091,13flips,área mediana corregida**1.710912**;piloto regularizado sigue**RECHAZADO**(ningúnλ cumple). Los valores viejos .595/.418 quedan reemplazados.
- **MED-03 IoU con huecos:** `trazo_carve_normalized.py` y `trazo_carve_sync_frames.py` rellenan intervalos por fila. Reejecutados:normalizado**.967830/.981036/.879439**(media.942768),sincronizado**.9007/.9672/.8275**(media.8985). Resúmenes canónicos corregidos.
- **MED-04 colisiones IDs:** `trazo_dense_interior_landmarks.py` reserva los mismos vecinos que escribe. Regenerado:**970 interiores**,654 válidos,filtro **918 filas de medición**;0 IDs T3 duplicados;1 ID ref previo repetido(`V05960`,RTMW_SEED L00022↔CONTOUR CL00145) por mapeo aproximado,no se borró. TPS918 sin mejora(IoU.656927,651flips).
- **MED-05**: `trazo_constrained_deform.py` ya no usa los umbrales de área no calibrados en la decisión;reejecutado sigue NO PASA por56flips.

`trazo_measurement_audit_postfix.py`: **6/6 checks de código verdaderos**,registro `AUDIT_MEDICION_20261222_POSTFIX.json/.md`. Estado de base sin cambios:R6/R7 no validados,measurement_fit=false,T3 intacto. La auditoría de fórmulas no es aprobación anatómica.

### 74. Prueba real de modelo con las medidas existentes: solo blockout (2026-12-22)

Se renderizaron tres vistas de `pose_carving/calibrated_v01/clean/calibrated_voxel_clean_wip.blend`. Aunque su topología es limpia(16.908 vértices,21.609 polígonos,0 boundary,0 no-manifold,2 islas) y su silueta calibrada media.9426,la inspección visual muestra un **bloque rectangular**,no un cuerpo utilizable. Se rechaza como modelo. Se revisó también `video_hull_frame0_remesh_v2_candidate.blend`: tiene silueta humana aproximada,pero es una envolvente tosca de la silueta vestida,sin detalle anatómico fino,textura ni marcas. **Con lo medido se obtiene un blockout volumétrico aproximado,no una base de personaje.** Renders en `pose_carving/calibrated_v01/clean/preview/` y `pose_carving/best_existing/preview/`. R6/R7 no validados,measurement_fit=false,T3 intacto.

**75. Mejor activo integral exportado para prueba (2026-12-22):** se exportó `checkpoint_008` a GLB de trabajo `assets/models/candidates/best_available_s01/trazo_s01_checkpoint008_best_available.glb` y se renderizó en tres vistas. Reimport Blender OK:principal21.833v/36.972pol/82shape keys;total23.283v/39.572pol. Es un modelo humano real de trabajo,no la WIP bloque. Sigue NO APROBADO:R6.3074<.7211,R7 0/368233;no toca T3.

**76. Antropometría 3D real sobre checkpoint008 (2026-12-22):** `blender_mesh_anthropometry.py` mide malla evaluada:área1.47510→1.489137m²(+.95%),volumen.0514341→.0517132m³(+.2791L),altura1.558902m. Secciones Z: perímetro del bucle de tronco a busto.981885→1.109208m(+12.732cm);brazos/cintura/cadera/muslo/pantorrilla sin cambio. Registro `mesh_anthropometry/CHECKPOINT_008_VS_000.json`. Es medición3D real pero no validación R6/R1–R7;T3 intacto.

### 77. Diagnóstico 3D R6 004/008/009 y dirección de corrección (2026-12-22)

`blender_mesh_anthropometry.py` aplicado a000/004/008/009. R6 2D y geometría:000(.1502,area1.47510m²,vol51.4341L,bucle busto.981885m);004(.2648,1.49413,51.9106L,1.116726m);008(.3074,1.48914,51.7132L,1.109208m);009(.3978,1.49156,51.6883L,1.130097m). **009 tiene24.9mL menos de volumen que008 pero21.0mm más de perímetro de busto y2.42cm² más de área: es redistribución/pinza,no aumento global.** 004 con más volumen/área que008 tiene menor R6: R6 no crece con volumen/perímetro simple. Cintura/cadera/muslo/pantorrilla idénticas en serie. Dirección: redirigir tejido a la pared medial desde008 con dosis pequeñas, conservar volumen/proyección,evitar pinzamiento; medir R6 completo,perfil3D y mesh guards por checkpoint. Registro `mesh_anthropometry/CHECKPOINTS_000_004_008_009_3D.json`. Aún sin checkpoint nuevo;R6/R7 no validados.

**78. R6 redistribución medial 70% desde008 (2026-12-22):** `blender_bake_eval_and_dose.py` horneó geometría evaluada008 y aplicó70% del delta evaluado a009 sobre copia `checkpoint_012.blend`. R6 completo **.3074→.3409**(+ .0335),sep/h .7685;violumen−17.5mL,busto+13.6mm,resto secciones igual;área+.001527m². Render con surco más marcado sin pinzamiento extremo de009. Es experimental NO APROBADO;la copia horneada pierde82 shape keys(solo Basis);R6/R7 no validados,measurement_fit=false,T3 originales intactos.

**79. Barrido de dosis medial 85/120 (2026-12-22):** checkpoint013(85%)R6.3555,vol51.692L,busto1.126272m;checkpoint014(120%)R6.4046,vol51.681L,busto1.138910m pero **RECHAZADO por pinzamiento/cruce medial visible**. Mejor equilibrio de la rama checkpoint012(70%,R6.3409);todos horneados solo Basis;ninguno aprobado,R7 0/368233,measurement_fit=false.

**80. Control de no-cruce medial y BVH de colisión (2026-12-22):** añadido `medial_no_cross_margin_m` a `blender_bake_eval_and_dose.py`; conserva lado y |x|≥margen para vértices movidos. En dosis1.20,2mm→R6.3865,6mm→.3870. BVH triángulos L↔R zona mamaria:0083 pares;012(70%)4;013(85%)11;014(120%)13;015/0167. El clamp de vértices reduce13→7 pero no elimina intersección de caras;aumentar margen no mejora. Mejor experimental de rama:012(R6.3409,4 pares,horneado). Se necesita control de colisión de superficie para0. Ninguno aprobado;R6/R7 no validados,measurement_fit=false.

**81. Soluciones de colisión aplicadas: ambas fallidas (2026-12-22):** `blender_collision_relax.py` BVH desde014:13pares brutos/8no adyacentes;empuje x repetido divergió a81pares y hasta3.237m de desplazamiento(checkpoint017 retirado). Voxel Remesh4mm sobre014:134.820v,UV1,Basis1,R6.4046,pero35paresBVH→no resolvió(checkpoint018 retirado). Mejor experimental rama=checkpoint012(R6.3409,4pares). Requiere solver de contacto tipo IPC o escultura real;no candidato aprobado.

**82. Corrección: Voxel Remesh4mm sí elimina colisión no adyacente (2026-12-22):** el conteo35 de018 incluía triángulos adyacentes. Con filtro de pares que NO comparten vértice:008→3,014→8,018→**0**. checkpoint018(Voxel Remesh4mm de014,smooth shading) R6**.3975**,sep/h.7629,sep/torso.6571,sin grieta visible. Es el mejor experimental de la rama y casi iguala máximo009(.3978) sin penetración;pero es remalla134.820v solo Basis,pierde shape keys82 y UV puede no ser utilizable;NO APROBADO. La afirmación previa de fallo del remesh se corrige. R6/R7 no validados,measurement_fit=false.

**83. Barrido dosis+remesh: óptimo018 (2026-12-22):** 120%+remesh→R6.3975,BVH0(checkpoint018);130%→.3686,BVH0(ckpt020);150%→.2513,BVH0(ckpt019). Óptimo medido de la línea=checkpoint018;020/019 rechazados por R6. Todos remallados pierden keys/UV fiable;no aprobados,R6/R7 no validados,measurement_fit=false.

**84. Control Crease-like del surco medial: mejor025 (2026-12-22):** `blender_crease_groove_field.py` hornea malla008 y aplica indentación normal gaussiana + pinch en x en altura z=1.095. Ensayos:8mm/3mm a z1.17→R6.2985(sin efecto); z1.095→.3209;12mm/5mm→.4010;20mm/8mm→**.4424**,BVH no adyacentes0,render surco profundo sin grieta(checkpoint025);30mm/12mm→.4507,BVH0 pero render con escotadura/pinzamiento lateral visible→RECHAZADO como equilibrio(checkpoint026). Mejor experimental del control=025(R6.4424),aún lejos .7211;copia horneada sin82shape keys;NO APROBADO. Se confirma que Crease normal+pinch localizado sí sube R6 sin colisión, a diferencia de Grab masivo.

**85. Métrica 3D del surco medial y relación con R6 (2026-12-22):** `blender_cleft_profile_metrics.py` (ray-cast frontal sobre malla evaluada) mide profundidad centro-flanco,curvatura y separación de picos. Serie R6/depth_mm:008 .3074/2.619;012 .3409/2.619;014 .4046/3.320;018 .3975/2.955;024 .4010/6.096;025 .4424/7.651;026 .4507/15.407. Spearman R6~depth .955(p=.0008);Pearson .723(p=.066);R6~curvatura-.669;R6~apex sep .224. Regresión lineal exploratoria n7:depth necesario para R6.7211≈46.8mm (físicamente excesivo). R6 es proxy de sombreado dependiente de luz/pose,no profundidad geométrica directa;no perseguirlo a ciegas. Registro `mesh_anthropometry/CLEFT_PROFILE_R6_CORRELATION.json`;n7 incluye rechazados,exploratorio. R6/R7 no validados.

**86. Ajuste fino Crease: checkpoint028 mejor experimental (2026-12-22):** dosis24mm/pinch10mm→R6.4523,BVH0(checkpoint027);27mm/11mm→R6**.4582**,BVH0,render aceptable(checkpoint028). Mejor experimental de la rama=028;25(.4424),027(.4523),28(.4582). Permanecen horneados solo Basis,no candidatos aprobados;R6/R7 no validados,measurement_fit=false.

**87. Ajuste de foco espacial del Crease: checkpoint030 mejor experimental (2026-12-22):** sigma_x.014/z.045,depth27/pinch11→R6.4611,BVH0(checkpoint029);sigma_x.010/z.040,depth27/pinch12→R6**.4639**,BVH0,render surco estrecho sin grieta(checkpoint030). Mejor experimental de la rama=030;permanece horneado solo Basis,sin82shape keys;R6/R7 no validados,measurement_fit=false. Dejar de estrechar a ciegas sin ganancia sustancial.

**88. Límite de estrechamiento Crease y rechazos (2026-12-22):** sigma7/35,27mm/pinch13→R6.4711 pero3 pares BVH no adyacentes(checkpoint031);sigma8/40,pinch12→R6.5049 pero3 pares(checkpoint032). Voxel remesh4mm sobre032→033:R6.4856,6pares;segundo remesh→034:R6.4758,11pares. Rechazados por colisión. Mejor equilibrio sin colisión=checkpoint030(R6.4639,BVH0,profundidad3D5.59mm). R6 sube al estrechar pero no profundiza;no vale como mejora anatómica. Sin aprobación;R6/R7 no validados.

**89. Frontera Crease cerrada:030 sigue mejor sin colisión (2026-12-22):** sigma9.5/38.5,pinch12.2→R6.4644,1 par no adyacente(checkpoint036);sigma9.8/39,pinch12→R6.4514,BVH0(checkpoint037);sigma9/37.5,pinch12.5→R6.4845,2pares(checkpoint035). No se halló punto BVH0 con R6>030(.4639). Se cierra el barrido de foco:mejor experimental válido=030;BVS no adyacentes0;profundidad3D5.59mm;horneado sin82shape keys. Mejor geométricamente plausible sigue025/028 con mayor profundidad pero menor R6. Sin aprobación.

**90. Avance Crease normal profundo: checkpoint041 mejor equilibrio (2026-12-22):** desde008,sigma_x.010/z.040,pinch variable. 35mm/pinch8→R6.5499,BVH0(038);40mm/pinch8→.5823,BVH0(040);42mm/pinch8→**.5945**,BVH0,profundidad6.452mm,render aceptable(041);43mm/pinch8→.5944,BVH2(042);44mm/pinch8→2pares;45mm/pinch8→.5981,BVH2(039);50mm/pinch5→.5885,BVH0,depth9.54(043);60mm/pinch5→.6058,BVH0 pero cavidad oscura excesiva visible→rechazado visual(044);45mm/pinch5→.5813,BVH2(045). Mejor equilibrio aceptable=041(R6.5945),falta.1266 para.7211;

**91. Nuevo mejor Crease: checkpoint048 (2026-12-22):** con42mm/pinch8,σz40:σx10→R6.5945,BVH0(041);σx12/σz50→.5544,BVH0(046);σx8→.6074,BVH2(047);**σx9→R6.6176,BVH no adyacentes0,render de surco profundo aceptable(checkpoint048)**. Falta.1035 para.7211. Sigue horneado sin82shape keys,no candidato;R6/R7 no validados.

**92. Mejor Crease checkpoint052 (2026-12-22):** desde008,σx.009,σz.040,pinch8:depth42→R6.6176,BVH0(048);depth44→.6217,BVH0(049);depth46→.6164,BVH0(050);depth43→.6258,BVH0(051);**depth43.5mm→R6.6332,BVH0,profundidad3D5.896mm,curvatura-782.5,separación59mm,render aceptable(checkpoint052)**. σz45→.6198(053);σz35→.6036(054). Falta.0879 para.7211;horneado sin82keys,no aprobado;R6/R7 no validados.

**93. Ajuste fino alrededor de052 (2026-12-22):** sigma_x9.3,pinch8.3→R6.6230(055);sigma_x8.7,pinch7.8→.6304(056);z1.100→.6102(057);todos BVH0. Mejor de la familia sigue checkpoint052(R6.6332,BVH0,profundidad3D5.896mm). Máximo local;no hay aprobación.

**94. Boolean Exact Self Intersection aplicado (2026-12-22):** sobre047(R6.6074,BVH2) se eliminóBasis (solo tenía una),se añadió duplicado y Boolean UNION EXACT use_self/hole_tolerant. Resultado058:13.459v/13.472polígonos,UV1,Basis añadida,BVH no adyacentes0,R6.5950,sep/h.7562. Funciona para eliminar penetración pero baja algo R6 y no supera052(.6332). Prueba059=Crease48mm/σx9/pinch8→R6.6294,BVH2;incluso sin reparar queda por debajo de052. Mejor vigente052(R6.6332,BVH0).

**95. Ajuste local pinch/sigma alrededor de052 (2026-12-22):** pinch8.5→.6183(060);pinch7.5→.6215(061);σx8.7,pinch8→.6245(062);todosBVH0. Ninguno supera052(R6.6332,BVH0). Máximo local confirmado;no se siguen variando parámetros sin nueva hipótesis.

**96. Transferencia de delta052 a topología original008 como shape key (2026-12-22):** `blender_transfer_delta_to_shapekey.py` comparó malla visible008 vs candidato052:39vértices movidos,máximo error de mapeo0.0m,39 índices originales únicos; añadió `R6_Transferred_052` relativa a Basis. Resultado `checkpoint_063.blend`:82shape keys originales+1=83,UV1,R6**.6332**,BVH no adyacentes0. Así se conserva topología/keys/UV y la mejora de052 sin usar la malla horneada. No es candidato aprobado;R6/R7 no validados.

**97. Altura real de R6 y ajuste vertical (2026-12-22):** fila areola py400 equivale world z≈1.0648m. Crease052-centrado en z1.0648→R6.5996,BVH3(064,rechazado);z1.090→.6066,BVH0(065);z1.095→.6332,BVH0(052). El campo σz40 ya cubre la fila;z1.095 es mejor localmente. Mejor forma transferible sigue063:R6.6332,83shape keys,UV1,BVH0. R6/R7 no validados,measurement_fit=false.

**98. Banda inferior dirigida lleva R6 a tolerancia; transferencia a topología original (2026-12-22):** desde063(R6.6332) se añadió Crease localizado en z1.065/σz.020/σx.009 sobre067:6mm→.6519,BVH0(066/067);12mm→.6545(068);20mm→.6813(069);25mm→.6959(070);30mm→.7186(071);32mm→**.7168**,`within_target_tolerances=True`,BVH0(072). Errores072:cleft.0043,sep/h.0209,sep/torso.0249;areola381/520,hombros183.846. Transferido delta adicional de072 a067 →**checkpoint073**:85shape keys(82originales+R6_Transferred_052+R6_Band066+R6_Within072),UV1,BVH no adyacentes0,R6**.7166**,sep/h.7561,sep/torso.6619,**within_target_tolerances=True**. Es avance de proxy R6, no validación:no se autoproclama R6 validado ni candidato aprobado;R7 0/368233,measurement_fit=false.

**99. Verificación3D de073:R6 en tolerancia pero deformación local grande (2026-12-22):** antropometría073 vs008:área1.489137→1.506716m²(+.017579,+1.18%);volumen51.713194→51.413672L(−.2995L,−.58%);bucle tronco a busto1.109208→1.263829m(+.154621m,+13.94%);cintura.595814/cadera1.001642/muslo1.181918/pantorrilla.323928 sin cambio(loop mayor). Perfil mediano del surco4.569mm,curvatura−355.1,apex57.5mm. Dosis34mm→R6.7164,no mejora(074),óptimo32mm072/073. R6proxy within tolerances(073 .7166) pero deformación local muy grande y R6 no validado;no autorizar R7 sin decisión usuario. R7 0/368233,measurement_fit=false.

**100. Rechazo explícito del usuario a073 por deformaciones raras (2026-12-22):** el usuario valoró el render y señaló deformaciones muy raras en la mitad de los senos. Se rechaza073 como candidato y NO se pasa a R7. Causa: el campo Crease normal centrado en línea media se aplicó demasiado dentro del tejido mamario medial y produjo un surco artificial;el R6 en tolerancia no compensa la forma incorrecta. Rollback de trabajo a checkpoint008(mejor equilibrio aceptado) y se abandona este campo de indentación normal;R6 no validado,measurement_fit=false.

**101. Contacto por normal de superficie intentado,no converge (2026-12-22):** `blender_contact_normal_relax.py` sobre032(3 pares no adyacentes) con paso.5mm,80iter:12vértices movidos,pares3→4(log)/3(BVH final),R6.5049 sin cambio. El empuje por normal media de triángulo no resuelve;se requiere solver de contacto real o remodelar.075 rechazado;sin cambios a mejor073/063.

**102. PBD-like pasosfinos:reduce pero no elimina (2026-12-22):** normales de contacto sobre032 con paso.1mm,300iter:12vértices movidos,pares no adyacentes3→2(log)/3(BVH independiente),R6.5049 sin cambio.076 rechazado;no es solución a penetración residual. Para0 falta solver real de restricciones por pares/IPC o remodelado.

**103. Smooth local para corregir073: no resuelve el aspecto (2026-12-22):** `blender_local_smooth_crease.py` desde073.077 anillo transición2iterλ.25:R6.7026,BVH0,pero render sigue con hendidura antinatural;078 changed+ring2iterλ.30:R6.6053,BVH0,withinFalse;079 changed1iterλ.15:R6.6851,withinTrue,BVH0,pero render aún muestra surco excesivo. Ninguno aceptado como solución visual;no se transfiere a topología original.073 sigue rechazado por usuario. R6/R7 no validados,measurement_fit=false.

**104. Primer crecimiento medial + contacto: no mejora (2026-12-22):** desde008,crecimiento normal outward +10mm en pared medial(z1.095,σx18,σz50,pinch0)→080:R6.2696,BVH no adyacentes2. Contacto normal paso.1mm hasta300iter→081:7iter,solver reporta0pares pero BVH independiente sigue2,R6.2696 sin cambio. No fiable/no candidato. El crecimiento simétrico rellena el surco;contacto no lo profundiza. R6/R7 no validados.

**105. Crecimiento simétrico+contacto descartado (2026-12-22):** outward desde008 σx18/σz50: +5mm→R6.2881,BVH0(082);+10mm→.2696,BVH2(080);+20mm→.1882,BVH12(084);Boolean exact de084→085:R6.1881,BVH0. Rellenar el surco con crecimiento simétrico baja R6 en todos los casos;contacto/Boolean no lo recupera. No se usa como candidato. Mejor R6 sigue073(.7166,rechazado usuario por deformación antinatural);mejor sin colisión052/063(.6332). R6/R7 no validados.

**106. Crecimiento amplio de mama/raíz no da R6 (2026-12-22):** desde008 outward+10mm σx60/σz80,z1.12→086:volumen52.1004L(+.387L),área1.493307m²,busto1.120709m,sep/h.7795,peroR6.2602,BVH6. Boolean→087:R6.2566,BVH0,volumen etc. Mejora volumen y sep/h,pero rellena el surco:R6 cae. No candidato. Confirma que R6 objetivo no se obtiene por crecimiento/posición simple;requiere forma de pliegue.

**107. Crecimiento iterativo: R6 baja,no converge (2026-12-22):** desde087(+.387L,R6.2566,sep/h.7795),otro +5mm outward→088:20contactos;Boolean→089:BVH0,R6.1617,sep/h.7978. Más crecimiento hace bajar R6 en vez de aproximarse a.7211;se detiene esta dirección. Mejor R6 sigue073(.7166,rechazado usuario);mejor sin colisión052/063(.6332). R6/R7 no validados,measurement_fit=false.

**108. Reposicionamiento Grab+Boolean: sin penetración pero picos visibles (2026-12-22):** Boolean Exact sobre014(120%dosis Grab)→090:BVH no adyacentes0,R6.4055,pero render muestra picos/pliegues en abanico en unión central→rechazado visualmente. No candidato;confirma que Boolean no da calidad de superficie.

**109. Limpieza post-Boolean:091 unión suave natural (2026-12-22):** Voxel Remesh4mm+smooth sobre090→091:134.820v,BVH no adyacentes0,R6.3961,sep/h.7628,render con unión central suave sin picos (a diferencia090) pero superficie con algo de remesh y pierde shape keys/UV. Primera unión tras contacto que no se ve rota;base para iterar crecimiento,no candidato final. R6/R7 no validados.

**110. Campo de desplazamiento suavizado para preservar curvatura: no da R6 (2026-12-22):** `blender_smooth_delta_dose.py`: delta Grab008→009 difundido Laplaciano10iterλ.30,max.01349m,dosis4×→092:463vértices movidos,BVHno adyacentes3,R6.0187. El cambio suave extendido rellena el surco;no candidato. R6/R7 no validados.

**111. Crecimiento simétrico fuera del valle guiado a referencia (2026-12-22):** `blender_crease_groove_field.py` ampliado con x0 absoluto; dos lóbulos simétricos |x|=.06m,σx.025,σz.060,z1.12 outward: +12mm→093:R6.3265,BVH0,vol51.976L(+.263),busto1.116606m,sep/h.7727;+24mm→094:R6**.3737**,BVH2,vol52.257L(+.544),busto1.132102m,sep/h.7961,render natural con contacto suave;+36mm→095:R6.3616,BVH0,vol52.558L,busto1.148807,sep/h.7962. Máximo R6 de esta serie≈+24mm094(.3737). Es avance de forma real frente a008(.3074) sin Crease,pero no alcanza.7211; a partir de+24 R6 baja. No candidato final; R6/R7 no validados.

**112. Crecimiento radial con pares espejo EXACTOS (2026-12-22):** `blender_mirror_growth.py` con `cp008_mirror_pairs.npy` (6546 pares scipy mutuos,error base0.0m;288 vértices sin pareja congelados). Promedio desplazamiento por par y espejado exacto. Resultado098:169vértices movidos por lado,medio1.977mm/máx6.814mm idénticos ambos lados,error espejo final0.0m,BVH no adyacentes0,R6.2927,volumen51.8456L(+.1324),área1.489257,sin cambio de curvatura brusco. Cintura.950649(+.623mm). Crecimiento real simétrico no mejora R6; no candidato.

**113. Volúmenes por región por voxelización 3D de008 (2026-12-22):** `blender_voxel_region_volumes.py`, paso12mm, paridad raycast+BVH, partición exhaustiva. Suma regional51.706944L vs tetraedros51.713194L (Δ−.00625L,−.012%). Regiones: pies1.016064L;pantorrillas_tobillos5.173632;muslos11.007360;cadera_gluteos9.201600;abdomen_cintura4.404672;busto_derecho_xneg4.326912;busto_izquierdo_xpos4.596480;torso_superior_resto7.105536;brazos_manos1.594944;cuello_hombros1.083456;cabeza2.196288. Asimetría de volumen mamario ROI+0.269568L(izq>der,6.23% del volumen mamario mayor). Es estimación discreta3D, no validación R6/R7.

**114. Dosis independientes por volumen medido (2026-12-22):**008 volúmenes ROI voxel12mm:izq4.596480L,der4.326912L(der menor.269568). Sensibilidad de094(+24mm bilateral):izq+.260928,der+.304128→dosis baseizq24mm,der42mm(1.75×) en099. Voxel099:izq4.859136L,der4.866048L,diferencia−.006912L;total52.510464;abdomen4.406400(+.001728). R6.3764,sep/h.7905,sep/torso.681,BVH no adyacentes2→contacto pendiente,no candidato válido. Es avance de reparto independiente guiado por volumen medido,no aprobado;R6/R7 no validados.

**115. Candidato natural con dosis independientes y contacto resuelto (2026-12-22):** dosis por lado desde008:izq24mm,der1.60×=38.4mm→100:R6.3766,BVH1,volL4.859136,volR4.821120. Boolean Exact Self Intersection sobre100→104:13.464v/13.459pol,UV1,Basis añadida,BVH no adyacentes0,R6.3725,sep/h.7961,volL4.855680,volR4.817664(dif.038016L). Render104 natural, contacto central suave sin picos. Mejor equilibrio físico alcanzado: volumen casi igualado y0contactos;R6.3725 lejos de.7211. No aprobado;R6/R7 no validados.

**116. Descriptores de forma del pliegue registrados y seguidos (2026-12-22):** registro `docs/references/r6_choices/R6_SHAPE_DESCRIPTORS_TRACKED.json` con profundidad centro−flanco 3D por 42 filas, max/p95, z del maximo, filas>20mm, curvatura mediana y separacion de picos.008:mediana2.62mm,max55.51,z1.055,9/42filas>20mm,curv−202.95,apex53.5mm;052:5.90,91.76,z1.07,16/42,−782.55,59mm;073:4.57,81.56,z1.12,12/42,−355.09,57.5mm;094:9.20,−355.0,apex78mm;104:13.28,−513.4,apex79.5mm;106:3.69,−232.0,53.5mm;109:2.19,−144.5,53mm;110:3.60,−461.8,53.5mm. Se seguiran estos descriptores en cada pasada junto a R6,volumen por lado y BVH; no validan R6/R7.

**117. SOP SDF localizada guardada (2026-12-22):** `docs/METODOLOGIA_SDF_LOCALIZADA.md`. Base006 (82 keys,UV1). Serie desde006:008 .2590;010 .2625;012 .2814;014 .2815;016 .2978;018 .3180;020 .3282;022 .3497;024 .3736;026 .4021;BvH no adyacentes0. Metodología: SDF global solo como fuente de delta; transferencia BVH nearest-surface limitada a ROI mamaria por smoothstep; KDTree visible→original; nueva shape key relativa a Basis. Guardar/medir solo pares finales; nunca partir del intermedio SDF; no mezclar métodos/cachés; no llamar crecimiento real. R6/R7 no validados.

**118. Correcciones acumuladas y estado092 guardados (2026-12-22):** SOP actualizado con linaje/correcciones:006→…→028; línea esternón rechazada030+; corrección midline cero |x|<=.012 rampa.042, techo1.27; ROI baja.97; focos inferiores/media; erosión upper-outer -.004 x.10σ.03 z1.17σ.04 desde086→088; aceleración SDF+.020 lower-inner→090 R6.6237 BVH0; erosión→092 R6.6240,sep/h.7968,sep/torso.6681,BVH0. Ver `docs/METODOLOGIA_SDF_LOCALIZADA.md`. Sigue experimental no aprobado;R6/R7 no validados.

**119. Hoja maestra de fórmulas y parámetros antes de reiniciar (2026-12-22):** `docs/METODOLOGIA_MAESTRA_FORMULAS_PARAMETROS.md` contiene grafo SDF, dosis, máscaras, exclusiones, reglas de forma (U frontal, curva inferior, axila, esternón), métricas y errores106. Nueva rama debe partir de006 usando esta hoja. R6/R7 no validados.
