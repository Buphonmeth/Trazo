# Estándar transversal — toda pieza del motor T3-RGB y del prototipo sintético

**Fecha:** 2026-12-23. **Instrucción del usuario:** «no hay que dejar de vista
que todas las piezas cumplan con el mismo standard».

Este documento es una regla de control, no una nueva capacidad. Se aplica a
todo lo que se añada en la rama RGB (R1–R5), a lo ya conservado de T2 v2 y a
cualquier futura integración. **Ninguna pieza hereda el PASS de otra sólo por
estar en el mismo proyecto.**

## 1. Reglas duras por pieza

1. **Veredicto propio y predefinido.** Antes de ejecutar se escriben casos,
   denominador y umbrales en el reporte con puerta `PASA`. No se cambian tras
   ver resultados. Un PASS de auditoría no es un PASS de capacidad.
2. **Separar observación, estimación, validación y producto.** Una cobertura de
   landmarks no acredita proporciones; un IoU sintético no acredita anatomía;
   un CLI no acredita app nativa.
3. **Verdad fuera del ajuste.** En sintético se conoce la verdad; el estimador
   no la ve. En vídeo real no hay verdad anatómica: se reportan residuales,
   cobertura, estabilidad y abstención, nunca «proporciones verdaderas».
4. **Holdout real.** Toda mejora de estimación se mide en vistas retenidas,
   fotogramas/instantes no usados o estados frescos, no sólo en el ajuste.
5. **Malla real cuando haya malla.** Si una pieza produce geometría candidata:
   error máximo en mm medido con Blender sobre la malla evaluada y holdout de
   silueta con el umbral vigente. No se sustituye por una imagen o un número
   del surrogate.
6. **Incertidumbre y abstención.** Debe declarar cobertura, calidad/confianza,
   parámetros o regiones no identificables y cuándo abstenerse. Si falla el
   estrés, no puede presentarse como suficiente.
7. **Integridad y reproducibilidad.** SHA de fuentes y salidas, modelos locales
   sin red, sin sobrescribir originales, rerun determinista cuando el coste sea
   razonable, y rollback de lo que no pase.
8. **Sin invención de datos.** Occlusiones, landmarks ausentes, paneles no
   simultáneos o correspondencias no observadas quedan `UNAVAILABLE`/motivado.
   No se rellenan con interpolación, verdad sintética ni 23 landmarks como si
   fueran retícula interna.
9. **Puerta nativa.** Mientras no exista clic real en `AvatarTrainingSuite.exe`
   con persistencia/exportación, cualquier módulo CLI es prototipo externo, no
   producto.
10. **Gates de base intactos.** T3 activo NO APROBADO; `measurement_fit=false`;
    R1–R6 no validados; R7 0/368233. Ninguna prueba del motor los cambia.
11. **Prioridad cuerpo > cara (instrucción del usuario).** La puerta del motor
    de proporciones se centra en tronco, caderas, piernas, brazos y pose
    corporal. Los68 landmarks faciales de R0c se conservan archivados como
    segundo plano; no se usan para aprobar pose ni para la primera estimación
    de proporciones. La cara no bloquea el avance del cuerpo.
12. **No promediar tamaños como sustituto de medir (instrucción del usuario).**
    Cada observación (frame/panel/detección) conserva su valor y su
    incertidumbre. No se colapsan anchuras, longitudes ni proporciones a una
    media para "estimar" el tamaño. Primero se normaliza/calibra pose, escala y
    fuente; después se estima un parámetro de forma por observación y sólo se
    agregan observaciones heterogéneas mediante un modelo explícito
    (error/verosimilitud, robusto a outliers). Las medias/medianas de reportes
    son resúmenes diagnósticos, no el valor entregado. Los huesos del rig T3
    son valores exactos de la malla técnica, no un promedio anatómico real.
13. **Barridos locales y auditoría diferida (instrucción del usuario).**
    - Las pruebas paramétricas se ejecutan en local desde una configuración
      predeclarada (grid, semillas, presupuesto, métricas y criterio de parada)
      y sin intervención del LLM entre trials.
    - Cada trial deja una carpeta propia e inmutable con configuración, seed,
      hashes de entrada, stdout/stderr, validación y métricas. Los fallos y
      descartes también se registran; no se borran trials incómodos.
    - El **conjunto de test no se usa para rankear** ni repetir hasta acertar:
      se elige por validación o CV interno y se evalúa una sola vez el finalista.
      Un resultado ya visto en test deja de ser confirmatorio para nuevas
      variantes; debe señalarse como exploratorio.
    - Un agregador local escribe un resumen de todos los trials. El LLM revisa
      después el documento/índice consolidado, no cada ejecución intermedia.
    - Prohibido declarar éxito por haber probado muchos parámetros ni rebajar
      umbrales tras ver resultados; se informa el número total de trials y la
      selección. El ahorro de DeepSeek no altera el estándar de evidencia.
14. **Finalidad operativa: medición aproximada y transferencia de detalles,
    no calco (instrucción del usuario 2026-12-23).** El éxito del producto es
    lograr una representación editable *suficientemente parecida* y rica en
    detalles, no una reconstrucción milimétrica ni un trazado de píxeles.
    - Las medidas 2D/3D son **guías aproximadas** con incertidumbre para
      controlar la forma; no se exige una cinta métrica exacta ni precisión
      clínica como condición de todas las etapas.
    - «Copiar detalles» significa transferir a parámetros/activos editables:
      proporciones relativas, silueta, forma corporal aproximada, prendas y
      cortes, colores, materiales, brillo, patrones, cabello y otros rasgos de
      apariencia. No significa calcar píxeles ni copiar una imagen como textura
      proyectada sin modelo.
    - La similitud visual/geométrica (silueta, proporciones, apariencia en
      vistas retenidas) y la utilidad editable son criterios de producto
      válidos, distintos de R1–R6/R7. No se presentan como precisión anatómica.
    - Esto no autoriza inventar medidas: las cifras siguen teniendo
      incertidumbre y abstención; simplemente se usan para aproximar y poblar
      detalles, no como diagnóstico métrico.
15. **Detalles y valores reutilizables entre personajes (instrucción del
    usuario 2026-12-23).** El personaje (`CharacterSpec3D`) referencia una
    **biblioteca versionada de recetas**; no es un contenedor cerrado.
    - Cada receta tiene `id`, `version`, `kind`, `values`, `constraints`,
      `compatibility`, `provenance`, `confidence` y `license`.
    - Tipos de receta: morfos/parámetros corporales normalizados, tono de piel,
      ojos/cabello/colores, materiales/patrones, prendas y cortes, accesorios y
      poses. Se reutilizan valores y activos editables; no identidad biométrica
      ni recortes de píxeles de una persona.
    - Aplicar una receta a otro personaje exige comprobar base/topología/rig y
      respetar límites/conflictos. La composición de dos o más recetas debe ser
      determinista, con orden, clamp y trazabilidad de qué receta aportó cada
      valor; no se suman dosis ciegamente ni se supera el rango de morphs.
    - Un personaje nuevo puede generarse combinando presets de cuerpo,
      apariencia, ropa y pose de distintas fuentes. Cada combinación conserva
      linaje de recetas y permite edición posterior.
    - No se reutilizan datos biométricos/reconocibles de personas reales sin
      consentimiento; se prefieren rasgos de diseño y parámetros editables.
16. **Orden obligatorio de creación: cuerpo sin ropa → detalles → vestir
    (instrucción del usuario 2026-12-23).**
    - **Etapa 1 — cuerpo base:** se parte del personaje adulto **sin prendas**
      (base técnica T3 en pose neutra/A-pose/T-pose) y se ajustan primero forma y
      proporciones corporales mediante morphs/parámetros. Sin ropa no hay que
      adivinar si una anchura pertenece al cuerpo o al vestido.
    - **Etapa 2 — detallar el cuerpo/personaje:** sobre ese cuerpo ya fijado se
      afinan detalles y apariencia (piel, ojos, cabello, rasgos estilizados,
      accesorios de cabeza, etc.).
    - **Etapa 3 — vestir:** por último se eligen/añaden prendas, patrones,
      materiales y accesorios. La ropa se adapta al cuerpo ajustado, no al revés.
    - Las siluetas de referencias vestidas (Raphael/Gemini) describen
      **prenda+pose+estilo**, no la forma anatómica bajo la tela. Para estimar el
      cuerpo deben separarse las clases de ropa (p.ej.Sapiens2) o usarse una
      referencia/base sin prendas. Las medidas anatómicas no observadas por ropa
      no se presentan como medidas directas: se estiman con un estándar
      proporcional anclado al cuerpo (punto17) y se etiquetan como inferidas.
    - Las recetas reutilizables también se organizan por etapas: cuerpo,
      apariencia/detalle y vestuario/pose; un personaje nuevo siempre se compone
      en ese orden. Las mediciones previas hechas sobre siluetas vestidas
      (PROP/EST) quedan como descriptores del contorno vestido, no como medidas
      válidas del cuerpo desnudo.

17. **Estándar proporcional al cuerpo medido para lo no capturado (instrucción
    del usuario 2026-12-23).** Ninguna medida corporal que no pueda capturarse
    debe quedarse como hueco absoluto,cero ni sustituirse por un promedio de
    población en centímetros. Se estima con un **estándar proporcional anclado
    a medidas observadas de ese mismo cuerpo**:
    - anclas admisibles: altura observada, ancho de hombros, longitud de tronco,
      otro segmento visible o combinación de anclas disponibles;
    - razón/estándar `M ≈ r_M · ancla_body`,donde `r_M` proviene de relaciones
      proporcionales conocidas (T3/modelo paramétrico,individuo/referencia
      aprobada o tablas antropométricas adecuadas). Si hay varias,se conserva
      cada fuente/rango y no se promedian como verdad;
    - obligatorio distinguir `observado` de `inferido_estandar_proporcional`;
      guardar `valor`, `ancla`, `razón/estándar`, `fuente`, `rango/incertidumbre`
      y `estado=inferido`. Lo inferido sirve para aproximar forma y rellenar
      piezas del personaje,pero no cuenta como medida directa ni como verdad
      para validar un solver;
    - si la incertidumbre es grande,se devuelve rango/abstención de esa cifra;
      no se inventa precisión. Si hay ancla válida,el estándar proporcional se
      aplica y se etiqueta;no se deja simplemente `null` como respuesta final;
    - esto **sustituye la política anterior de no imputar absolutamente nada**:
      la imputación proporcional etiquetada está permitida para reconstrucción
      aproximada. Sigue prohibido presentarla como observada o usarla para
      inflar cobertura/validación. No cambia los gates R1–R6/R7 por sí sola.

18. **El tamaño y las proporciones son editables después; la estimación es una
    propuesta inicial (instrucción del usuario 2026-12-23).**
    - **Tamaño global:** escala uniforme (altura/tamaño general) que conserva
      las proporciones relativas. **Forma:** morphs locales que cambian partes
      concretas. Son controles distintos.
    - Ningún resultado del análisis desde imagen es un candado: cada parámetro
      guarda `valor_inicial`, `confianza/incertidumbre`, `valor_usuario`,
      `bloqueado`, `origen`. El usuario puede corregir,sobrescribir,dejar como
      estaba o ignorar cada valor estimado.
    - **Aplicación parcial obligatoria:** se puede usar sólo una parte de las
      medidas/morphs (p.ej.sólo pantorrilla o sólo escala global). Lo no
      seleccionado conserva el valor de la base,plantilla o receta previa,o un
      valor manual. No hay que aceptar todas las medidas ni las82 claves.
    - El personaje resultante se marca `personalizado` y conserva linaje
      (receta/referencia + overrides del usuario). La referencia/receta original
      queda reutilizable;cambiar el tamaño después no obliga a repetir el
      análisis ni invalida el personaje.
    - «Parecido a la referencia» y «edición válida del usuario» son criterios
      distintos. Los gates de investigación no impiden editar el personaje,
      pero tampoco se presentan como validación de una medida aproximada.

19. **Simetría bilateral como prior,no como borrado de diferencias (instrucción
    del usuario 2026-12-24).**
    - El cuerpo humano y la base T3 son aproximadamente simétricos: T3 tiene
      longitudes de huesos L/R iguales en su rest. Por defecto se usa un **prior
      de simetría bilateral** para forma,medidas y apariencia.
    - Si un lado no se puede capturar (oclusión,fuera de cuadro,poca confianza),
      puede inferirse del **lado contralateral observado** tras normalizar
      pose/encuadre anatómico y aplicar espejo;se guarda como
      `inferido_por_simetria_contralateral`,con lado fuente,transformación y
      confianza/incertidumbre. No es una observación directa.
    - Si ambos lados son observables,se mantienen separados y se contrasta su
      diferencia. Una diferencia pequeña compatible con ruido puede regularizarse
      hacia simetría;una diferencia robusta se **preserva** y se avisa,no se
      promedia ni se borra a ciegas. El usuario puede romper la simetría al editar.
    - Se aplica a longitudes/anchuras/grosores,controles L/R de morphs,apariencia
      de areolas y recetas reutilizables. Lo inferido por simetría no cuenta como
      observación directa ni sube cobertura/validación.
    - **Estado real:** T3 base y varios morphs son bilaterales;los sliders de
      Tamaño usan claves bilaterales/mundiales. Las mediciones Sapiens2/BODY2
      guardan L/R separados pero todavía no tienen conectado el relleno
      contralateral;tampoco el posefit CP2. Implementarlo será una pasada de
      solver,no algo ya hecho.

## 2. Matriz de piezas: qué acredita cada PASS y qué no

| Pieza | Evidencia que ya tiene | Veredicto de su puerta | Lo que NO acredita |
|---|---|---|---|
| Banco sintético/T1 | 72 pares, cotejador108/108 | instrumento sintético verificado | anatomía real, proporciones ni producto |
| T2 v2 A1 landmarks | 72 vistas,1656/1656 score≥0,5 & in_frame | observación cubierta | que esos landmarks estimen morphs |
| T2 v2 A2 retícula interna |72 NPZ, recall≥0,9984,IoU≥0,9831 | observación sintética cubierta | retícula extraíble de vídeo RGB |
| B objetivo fino×8 | verdad>v1 en6/6 soft/hard, diff0,0 | objetivo alineado | que exista estimador |
| C estimador inverso |18/18 estados sintéticos, geom máx0,00438687 mm, holdout108/108≥0,995 | prototipo sintético v2 confirmado en T3/morphs | vídeo real, otras personas, generalización anatómica |
| D incertidumbre | D1–D6, estrés7/7,12/12 frescos alta,0 falsas | política de confianza/abstención en su dominio | probabilidad calibrada ni dominio real |
| E corpus fresco |144 vistas nuevas,12/12 pasa,0 fallos críticos | generalización a estados nuevos del mismo T3 | otro modelo/persona/vídeo |
| F0/F1 auditorías | PASA6/6 y5/5;3 vídeos inventariados | auditoría de bloqueo | estimación real: C no se aplica a RGB |
| **R0 observador ONNX** |491 frames,100 %cobertura≥1 persona,887 detecciones con hasta3 personas | observación real cubierta | pose3D/cámara, sincronía, precisión de proporciones, app |
| R1 pose/cámara | **PENDIENTE** | — | — |
| R2 silueta densa RGB | **PENDIENTE** | — | — |
| R3 objetivo/estimador RGB | **PENDIENTE** | — | — |
| R4 validación real | **PENDIENTE** | — | — |
| R5 salida/app | **PENDIENTE** | — | — |

## 3. Aplicación inmediata a R1–R3

- R1 deberá reportar error de pose/cámara por frame/panel y excluir no fiables;
  cobertura de landmarks no equivale a pose3D correcta.
- **Landmarks RTMW = prior de pose/cobertura, no descriptor suficiente de
  forma.** Son23 puntos de articulaciones; no describen contorno, anchuras ni
  volumen y A1 mostró sólo1,5–2,3px de desplazamiento medio entre estados.
  La pose articulada R1c deberá comprobarse también con silueta y no sólo por
  residual de landmarks.
- R2 deberá guardar máscara/silueta y sus límites; no se llamará retícula
  interna ni verdad de morphs.
- R3 deberá fijar objetivo, umbrales de acierto y validación retenida antes de
  estimar; si sólo hay coherencia visual, dirá `NO_SUFICIENTE` y no inventará
  verdad anatómica. La salida `.blend/.glb` requerirá R4 superado.
- Ninguna tabla/resumen podrá contar R1–R5 como logrados hasta que existan
  evidencia, validación y reporte propios.

## 4. Control de estado

Los avances se registran en [`PLAN_ACCION_T3_RGB.md`](PLAN_ACCION_T3_RGB.md),
[`ESTADO_ACTUAL.md`](ESTADO_ACTUAL.md) y
[`PROGRESO_MODULOS_APP.md`](PROGRESO_MODULOS_APP.md). Este estándar refuerza
los documentos rectores ya vigentes; no cambia el objetivo ni da por aprobada
ninguna base.
