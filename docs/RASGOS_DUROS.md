# Rasgos duros acordados por el usuario

Estos rasgos son restricciones **no negociables** del modelo. No se cambian para
bajar un error de anchura, porcentaje o promedio. Cualquier candidato que mejore
una métrica empeorando uno de estos rasgos se marca `RECHAZADO_POR_USUARIO` /
`INVALIDO`.

> **Vigencia 2027-01-02 (v1.3):** R1–R6 quedan **retirados del contrato vigente**
> para el motor y las metas actuales y se conservan como histórico. R1–R3 eran
> objetivos cualitativos de la línea de referencia anterior al motor C de foto;
> R4–R6 eran reglas de curvas con movimiento simultáneo multi-región. **R7 sigue
> separado** y no se retira. Ver `CONTRATO_TARGETS_R1_R6.md` v1.3.

| # | Rasgo acordado | Cómo se mide/comprueba | Qué no se permite |
|---|---|---|---|
| R1 | **Busto grande, lleno y con caída natural** como en las referencias sin ropa | Volumen, perfil, caída del polo inferior, pliegue inframamario, altura del pezón; vistas frontal y lateral | Reducir cupsize/volumen/caída para estrechar una fila del torso |
| R2 | **Glúteos llenos y con proyección** | Volumen y proyección sagital en perfil; comparar con poses sin ropa | Reducir volumen o proyección para adelgazar la cadera vista de frente |
| R3 | **Muslos y pantorrillas con masa muscular/volumen**, no delgados | Contorno y ancho en varias alturas (alta, media, baja), perfil; comparar con poses sin ropa | Aumentar targets reductores de muslo/rodilla hasta adelgazarlos |
| R4 | **Cintura independiente** del nivel de curvas | Medidas de cintura por separado; control propio `--waist` | Que subir busto/cadera cambie la cintura |
| R5 | **La cadera no debe crecer tanto como las otras partes** (indicación expresa del usuario) | Comparar el crecimiento del ancho/contorno de pelvis con el de busto, glúteos y piernas entre curvas; vigilar cadera/hombro y ancho de pelvis | Que el ancho de cadera aumente al ritmo del busto, glúteos o muslos; que la figura se ensanche sobre todo de pelvis |
| R6 | **Los senos nunca están tan separados**: en las referencias están juntos/centrados, con plenitud interna y línea de escote continua | Medir la distancia entre centros de areola/pezón respecto del ancho del tórax y el hueco entre pechos a la altura de las areolas; comprobar que no aumenta con las curvas y que la línea de unión central permanece continua en frontal y 3/4 | Usar `breast-dist-incr` positivo, abrir la separación entre pechos o aplicar cambios asimétricos/«a ojo» en el busto sin medir |
| R7 | **Todas las marcas desde debajo de los senos hasta abajo se conservan sin excepción y se usan para modificar la malla** (indicación expresa del usuario 2026-12-21) | Inventario completo de marcas de la zona inframamaria→inferior en cada referencia; cada marca debe tener intervención geométrica/deformación o textura UV y aparecer en verificación | Filtrar marcas por contraste, tamaño, zona o criterio propio; borrar sombras/pliegues/pelo; conservar solo algunas; no usarlas en la malla |

## Cómo aplicar R5

- El crecimiento de las curvas altas (8x/10x/12x) debe repartirse principalmente
  en **busto, volumen/proyección de glúteos, muslos y pantorrillas**.
- El **ancho de pelvis/cadera** (p. ej. `hip-scale-horiz-incr`,
  `measure-hips-circ-incr` en lo que ensancha la pelvis) debe crecer mucho menos
  que esas partes o quedarse casi estable. No se debe volver a subir el target de
  cadera solo para supuestamente dar «más curvas».
- Los glúteos pueden ganar volumen/proyección sin que la cadera frontal se abra
  como consecuencia automática.
- Antes de aceptar una curva hay que presentar lado a lado 6x/8x/10x/12x y
  tablas de crecimiento por separado de busto, glúteo, muslo, pantorrilla y
  cadera. Si la cadera es la que más crece, el candidato no vale.
- Esta regla manda sobre cualquier proxy de silueta que sugiera ensanchar más la
  cadera.

## Cómo aplicar R6

- **Nunca** usar `breast-dist-incr` en positivo en los candidatos; ese target abre los
  senos y fue la causa del fallo. Si hace falta acercarlos, usar
  `breast-dist-decr` con una magnitud medida, no arbitraria.
- Medir en cada curva:
  - distancia horizontal entre los centros de areola/pezón
    (separación de centros / ancho de tórax);
  - hueco interno entre los bordes mediales de ambos pechos a la altura de las
    areolas (debe ser mínimo o nulo; los pechos se tocan en la línea central);
  - si el esternón queda como una franja ancha de piel entre ambos pechos.
- Comparar con las ocho poses sin ropa y las referencias azul/rosa: en ninguna
  las areolas están tan separadas como en el candidato anterior. Si un aumento de
  copa separa los centros, se compensa acercando el busto (`breast-dist-decr`) y
  manteniendo plenitud interna, no ensanchando los pechos hacia los lados.
- Verificar frontal y 3/4 de 6x, 8x, 10x y 12x; presentar las cuatro curvas juntas.
  No se acepta una sola vista ni una impresión visual.


## Cómo aplicar R7

- Zona obligatoria: desde el **borde/pliegue inframamario hacia abajo** (abdomen, ombligo, línea central, pliegues laterales, cintura, caderas, pubis, glúteos si son visibles, muslos y piernas hasta el borde inferior de la referencia). Todo lo observado entra; no hay excepciones.
- Primero se enumera el inventario completo de marcas de esa zona en la referencia maestra y en las otras poses vestidas/desnudas según corresponda. Las marcas anatómicas ocultas por ropa se complementan con las poses desnudas, pero la forma 3D se trabaja con video/vestidas (regla 17).
- Cada marca se usa para **modificar la malla**: como desplazamiento/relieve o en la textura UV horneada cuando sea pigmento; debe quedar reflejada en el mesh y no solo en una lista. No se permite decidir que una línea «es sombra» y descartarla.
- Verificación obligatoria: conteo de marcas de entrada = marcas atendidas; recortes/overlays lado a lado y vistas frontal/girada; no puede faltar ninguna. Si falta una, el estado es NO PASA.
- Las marcas de la referencia 04 no están aplicadas a ninguna malla válida actual: los relieves `ref04_relief*` quedaron fuera de alcance y las MPFB R5 no las contienen. La próxima pasada debe aplicarlas desde la geometría base correcta.

## Otros requisitos ya acordados

- La referencia visual es la verdad y se revisan todas: tres vistas, azul, rosa,
  ocho poses sin ropa y el video. El video ya tiene registro temporal en
  `docs/references/video_measurements.json`.
- Primero geometría/pose; después textura UV real sin filtros ni selección de
  marcas. Ver `PROTOCOLO_COPIA_REFERENCIAS.md`.
- No se reduce el alcance ni se cambia de foto maestra sin decisión expresa del
  usuario.

## Evidencia medida disponible (actualizada 2026-12-21)

- R4–R5 multi-pose: medianas de `docs/references/elfa_poses_auto.json`: cadera/hombro 0,687; torso/hombro 1,644 (poses válidas excluida 07).
- R6: `docs/references/breast_separation_reference_metrics.json` — separación de centros de areola/pezón / distancia entre hombros, siete poses sin ropa válidas: mediana **0,759**, rango **0,707–0,843**; 07 excluida por perfil/ocluida. Método automático de picos rosados con ROI de torso, incertidumbre aproximada ±10 px.
  Contraste del candidato R5 v4: 0,774 (6x)→0,758 (12x), dentro del rango y cerca de la mediana; R5 v3 llegaba a 0,879 (fuera). Datos: `docs/references/mpfb_R5v4_R6_breast_separation_metrics.json`.
- Video: `docs/references/video_measurements.json` — frames clave 1,25,49,97,145,191; 12 paneles; frame25 perfil: profundidad de busto máx **236 px** (y150) vs cintura mín **208 px** (y300), ratio **1,135**; glúteo/vestido máx **249 px** (y420), ratio **1,197**. Incluye vestido y brazos donde solapan; no es circunferencia anatómica.
- Tres vistas: `docs/references/reference_measurements.json` 155 landmarks, 51 medidas, 7 curvas; azul/rosa: 64/19 y 75/26 landmarks/medidas. Todos los 12 originales verificados contra SHA-256 del índice.
- Estado de la malla: R5 v4 es candidato no aprobado; sin textura. El mapeo de forma con video/poses es cualitativo en varias zonas tapadas y no sustituye la validación de pose/silueta con la maestra 04.


## Asignación de fuentes (aclaración del usuario)

Las referencias desnudas sirven para extraer los detalles anatómicos faltantes que las referencias vestidas/video no muestran; **no** para intentar reconstruir el 3D. El 3D se hace con el video y las referencias vestidas. Los relieves `ref04_relief*` quedan INVALIDOS/fuera de alcance.

## Contrato de objetivos histórico (2026-12-22)

La evidencia numérica/proxy y el estado de cada regla están en `docs/references/anatomy_targets/R1_R6_TARGETS.json`; la auditoría basal T3 en `T3_BASELINE_AUDIT.json`. R1–R3 siguen cualitativas sin target numérico aprobado; R4/R5 solo proxy hip/shoulder; R6 tiene discrepancia de normalización y no está validado. **Calibración de morphs bloqueada** hasta cerrar targets/tolerancias; no se aplicó ningún morph. Ver protocolo §29.

## Contrato vigente desde 2027-01-02 (v1.3)

El contrato de targets anatómicos y el de herramienta están separados:
[`CONTRATO_TARGETS_R1_R6.md`](CONTRATO_TARGETS_R1_R6.md) y
[`CONTRATO_HERRAMIENTA_T3_RGB_C.md`](CONTRATO_HERRAMIENTA_T3_RGB_C.md).
El contrato de 2026-12-22 y `R1_R6_TARGETS.json` son evidencia histórica de
partida.

- **R1–R3: retirados del contrato vigente** por observación del usuario
  (2027-01-02): «r1 a r3 son reglas para cuando la aplicacion no media fotos ni
  tenia un modelo base 3d como el actual creo que tambien estan arcaicas». Son
  objetivos cualitativos de la línea de referencia anterior al motor C de foto,
  sin target numérico; no se evalúan, no reciben PASS/FAIL y no bloquean.
- **R4–R6: retirados** en v1.2 por ser reglas de curvas con movimiento
  simultáneo en varias regiones; no se evalúan ni bloquean.
- **R1–R6** se conservan como histórico en la tabla original de arriba y en
  `R1_R6_TARGETS.json`.
- **R7** sigue separado y vigente: 0/368233.
- La puerta de aprobación de la base y `measurement_fit` quedan pendientes de
  nueva definición del usuario; hoy `measurement_fit=false` y T3 NO APROBADO.
