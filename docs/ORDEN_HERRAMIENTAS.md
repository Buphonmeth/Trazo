# Orden de herramientas: construir una, probar, decidir y avanzar

## COLA VIGENTE DESDE 2026-12-23 — ruta aprobada del motor de proporciones

La cola histórica T1–T10 de las secciones siguientes queda como antecedente.
El usuario aprobó el plan
[`PLAN_INICIAL_MOTOR_PROPORCIONES.md`](PLAN_INICIAL_MOTOR_PROPORCIONES.md) y
la siguiente cola, alineada con sus partes:

| Orden vigente | Herramienta / objetivo | Parte del plan | Criterio de avance |
|---|---|---|---|
| **T1** | **Cotejo 3D↔2D:** banco sintético del mismo modelo 3D rigado con retícula, verdad geométrica conocida y cotejador cuantitativo (silueta, borde, landmarks, regiones). | Partes 1–2 | Banco reproducible con separación ajuste/holdout y cotejador que acierta en autocontrol y detecta controles negativos. |
| **T2** | **Estimador de proporciones por síntesis:** ajuste de morphs existentes de T3 observando solo 2D; validación en vistas retenidas contra la verdad sintética. | Parte 3 | Matriz de casos y umbrales definidos antes; ≥90 % y ningún fallo crítico; coherencia entre vistas. Si no, parar y decidir, no abrir tres variantes. |
| **T3** | **Aplicación a vídeo real:** auditoría de movimiento, pose/cámara por fotograma, ajuste de proporciones y validación temporal en fotogramas retenidos. | Parte 4 | `.blend/.glb` derivado de T3 con rig/UV/morphs y proporciones estimadas; errores/incertidumbre y cobertura; INSUFICIENTE si no hay evidencia. |
| **T4** | **Integración nativa «Generar desde vídeo»:** ejecutar el motor desde la ventana, mostrar overlays/resultado, aplicar, guardar/reabrir/exportar. | Parte 5 | Clic real en `AvatarTrainingSuite.exe`, cambio persistente y E2E. CLI no basta. |
| **T5** | **Cuerpo editable / estado del personaje:** ≥6 morphs conectados y persistentes con el modelo ajustado. | Parte 6 | Editar, ver, guardar, reabrir sin alterar zonas no relacionadas. |
| **T6** | **Apariencia y armario 3D:** piel/ojos/pelo y prendas superior, inferior y calzado, con dos conjuntos. | Parte 6 | Cambios visibles, persistentes y ropa siguiendo cuerpo/pose sin clipping grave. |
| **T7** | **Pose persistente:** poses reales, reset, guardar/reabrir con ropa y morphs. | Parte 6 | Cambio nativo y restauración comprobada. |
| **T8** | **Exportación final y E2E:** GLB/glTF + PNG, reimportación y recorrido nuevo→…→exportar→verificar. | Parte 6 | Reimportación externa y recorrido completo pasan el denominador previo. |
| **T9** | **Empaquetado, licencias y QA:** paquete reproducible y guía. | Después del primer E2E | Instalación limpia; fuera de este primer corte. |
| **T10** | **Ampliaciones opcionales** solo con aprobación expresa. | Posterior | No abrir por inercia. |

Las Partes 0–2 ya están ejecutadas: gobernanza, banco sintético (72 pares
3D↔2D, 8/8 casos) y cotejador cuantitativo T1 (108/108 casos, 0 FP/FN). T1
queda suficiente como instrumento sintético; no es capacidad final de producto.
La Parte 3/T2 (estimador de proporciones) fue ejecutada y **NO alcanzó el umbral:
4/6 casos, 66,67 %**. Pasó S00, S01, S04 y S05; falló S02 por error geométrico
máximo 18,84 mm y holdout mínimo 0,979021, y S03 por holdout mínimo 0,994204.
El resultado se registra como **T2 v1 NO SUFICIENTE / CERRADO COMO PROTOTIPO**.
La opción A del usuario cierra ese Powell concreto: no se cambian umbrales ni se
sigue puliendo. El usuario precisó luego que **se necesita un estimador con
mejores capacidades**; se abre **T2 v2** en diagnóstico/diseño con requisitos en
`docs/ESTIMADOR_PROPORCIONES_REQUISITOS_V2.md`. T3 real sigue en pausa. El
seguimiento está en `docs/PROGRESO_MODULOS_APP.md`. Las reglas
generales de evidencia, porcentaje, puerta nativa, una herramienta por vez y
actualización de estado de las secciones siguientes siguen siendo válidas en
cuanto no contradigan esta cola. Todo lo demás es historial.

---

**Antecedente histórico — cola anterior desde 2026-12-21.** Este documento define la cola de herramientas que
se construirán o integrarán en Trazo, y el bucle para decidir si hace falta la
siguiente. No es una lista para construir todo de golpe.

## 1. Qué entendemos por «suficiente»

El objetivo final es el **MVP del generador de personajes editables y vestibles**:
base anatómica femenina completa, reutilizable e integrada; el usuario puede
crear un personaje, editar cuerpo y apariencia, vestirlo, posarlo, guardarlo,
reabrirlo y exportarlo.

Después de construir y probar una herramienta, se responde con evidencia:

1. **¿Cumple su prueba de suficiencia?** (columna correspondiente de la tabla).
2. **¿Eliminó el bloqueo que la motivó?** (qué se puede hacer ahora que antes no).
3. **¿Ya se cumple el objetivo completo?** Si sí: **detenerse**, registrar y no
   construir las siguientes por inercia.
4. Si el objetivo completo no se cumple pero el bloqueo actual sí se superó: se
   pasa a la siguiente herramienta que ataque **el siguiente bloqueo real**.
5. Si la herramienta **no fue suficiente**: registrar la brecha exacta, conservar
   lo que sí dejó como activo parcial y **pasar a la siguiente** según este orden.
   No se queda uno puliendo indefinidamente la misma herramienta ni se reabre la
   anterior sin una causa nueva, una decisión del usuario o haber probado las
   siguientes.

Una prueba de suficiencia no es «el código compila», «hay un render» ni «hay un
script». Debe ser una capacidad o activo que se pueda usar: malla/utilizable,
marcas aplicadas, personaje editable, ropa que sigue al cuerpo, guardado que
reabre o export que se reimporta.

### 1.b Porcentaje de éxito y cuándo pulir la herramienta

Antes de construir Tn hay que definir, en su reporte, **la lista de casos que
forman su prueba de suficiencia** y el **porcentaje de éxito** que se obtendrá:

```
porcentaje de éxito = casos de la prueba que pasan / casos definidos × 100
```

El denominador se escribe antes de probar (no se cambia después para inflar el
resultado). Se puede usar un caso por requisito (por ejemplo, cada vista, cada
marca, cada morph, cada paso del recorrido). Si un requisito tiene un umbral
numérico, el caso solo cuenta como aprobado si lo supera. Un fallo crítico —malla
rota, marca perdida, textura duplicada, dato no guardado, export que no abre—
impide considerar suficiente la herramienta aunque el porcentaje medio sea alto.

Por defecto se considera **alto un porcentaje ≥90 %** de los casos definidos, sin
fallos críticos; si el usuario fija otro umbral para la herramienta, se registra
ese. El porcentaje tiene dos usos:

- **si es alto y el objetivo aún no se cumple**, pero el hueco restante puede
  cerrarse **puliendo la misma herramienta/aplicación** (más casos, calibración o
  implementación de lo que ya existe), se permite pulirla y volver a probarla
  antes de pasar a la siguiente;
- **si el porcentaje no es alto**, o si después de pulir ya no mejora y sigue sin
  alcanzar el resultado deseado, **se deja de pulir y se continúa con la
  siguiente herramienta** de la cola, conservando lo que sí sirvió.

El pulido no puede cambiar el objetivo ni convertirse en una excusa para saltar
de herramienta sin medir: se registra el antes y el después del porcentaje, qué
casos fallan y si el pulido mejora o no. Si el objetivo final ya se cumple con
la herramienta, se para (no se pule por inercia).

## 2. Orden de importancia y dependencia

El orden combina **importancia para el objetivo** y **dependencia técnica**. La
línea `BASE_ANATOMICA` (T1–T2) construye el cuerpo base; la línea `PRODUCTO`
(T3–T9) lo convierte en generador editable y vestible. T10 es opcional.

| Orden | ID / herramienta | Bloqueo que ataca | Primera versión mínima a construir | Prueba de suficiencia (se prueba antes de pasar a la siguiente) | Si no basta |
|---|---|---|---|---|---|
| **1** | **T1 · Mesa de Base 3D** (`TrazoBase`): calibración multívista + hull/limpieza o importación de base candidata | No hay una base femenina completa fiable: hull con volúmenes fantasma, sin calibración de vistas, sin base editable integrada | Pantalla/worker que cargue imágenes o fotogramas, mida siluetas con TrazoMeasure, deje ajustar ángulo/escala/centro por vista, construya/recorte el hull y muestre la silueta residual contra cada referencia; permita cargar MPFB/VRM como candidata y guardar versiones de la base | Se obtiene una **base femenina completa candidata** que pasa la silueta en las vistas y no muestra volúmenes fantasma graves al girar; o se elige con datos una base existente (MPFB/VRM) como base canónica provisional con morphs | T2 |
| **2** | **T2 · Estudio de Marcas 2D / R7** (`TrazoMarks`): anclaje y transferencia de marcas 2D a UV real, cobertura e inventario | Las marcas 2D no están aplicadas a la malla; la capa R7 existe pero falta alineación, proyección y verificación | Cargar base + capa de marcas; elegir vista/anclas; proyectar a UV real; mostrar cobertura por marca, caras sin vista, inventario anterior/después y vista girada; no filtros | **Todas** las marcas de la capa R7 y las marcas 2D pedidas quedan aplicadas/visibles al girar; inventario entrada = atendidas; sin duplicados graves; la base conserva su forma | T3 |
| **3** | **T3 · Integrador de Cuerpo Editable** (`TrazoBody`): biblioteca de bases con malla, rig, shape keys/morphs, texturas y export GLB | Una base no es todavía un activo editable de la app; MPFB/VRM/la base candidata están separados y sin morphs conectados | Cargar la base canónica elegida a la biblioteca: rig, morphs de cuerpo, texturas, metadatos, export GLB con morph targets; verificar reimportación en Blender | La base se carga en la app; al menos **6 morphs corporales** se pueden activar y persisten; el GLB reimportado conserva malla, rig, morphs, texturas | T4 |
| **4** | **T4 · Estado del personaje y visor 3D** (`CharacterSpec3D` + editor/visor) | No hay estado versionado ni persistencia de cuerpo 3D, ni vista previa utilizable | Esquema versionado de personaje (base, morphs, colores, prendas, pose, cámara), guardar/abrir/duplicar/deshacer + visor 3D con giro/luz neutra | Nuevo personaje → cambiar ≥6 parámetros → guardar → cerrar → reabrir conserva exactamente; se ve en el visor; no se pierde nada | T5 |
| **5** | **T5 · Estudio de Apariencia modular** (`TrazoLook`): piel/tono, ojos, cejas/boca y pelo por slots/presets | La apariencia está fija en las bases (pelo/ojos de muestra); no se puede cambiar ni guardar por partes | Slots de piel/ojos/pelo con al menos un preset alternativo cada uno y color; se guardan en `CharacterSpec3D` | Cambiar tono de piel, un peinado y un color de ojos; guardar/reabrir; se refleja en malla/render y no altera cuerpo/ropa | T6 |
| **6** | **T6 · Armario 3D y ajuste** (`TrazoWardrobe`): prendas reales 3D, ajuste al cuerpo/pose, capas y clipping | No hay armario 3D: solo ropa 2D procedural y el look fijo VRM; no se puede vestir a gusto | Catálogo con categorías y al menos **prenda superior + inferior + calzado**, colores; skinning/transferencia de morphs; ocultar piel bajo tela; guardar conjunto | Un mismo personaje con ≥2 conjuntos; la ropa sigue cuerpo y pose, sin clipping grave; se guarda y reabre; ambos exportan | T7 |
| **7** | **T7 · Editor de Pose** (`TrazoPose`): biblioteca de poses, ajuste básico, persistencia | El esqueleto existe pero no hay flujo de pose editable con ropa | Elegir pose/preset y ajuste básico de huesos; reset; guardar/restaurar; ropa y morphs siguen | Cambiar pose, guardar, reabrir y ver cuerpo+ropa correctos; pose anterior y nueva reproducibles | T8 |
| **8** | **T8 · Exportación final y prueba E2E** (`TrazoExport`): GLB/glTF + PNG/turnaround + verificación externa | No hay entrega final del personaje editado | Export GLB con malla, rig, materiales, texturas, ropa y pose; ficha PNG; script de reimportación y comparación; prueba automatizada del recorrido | Recorrido **nuevo → cuerpo → apariencia → ropa → pose → guardar → reabrir → GLB → reimportar** pasa; el export contiene todos los recursos | T9 |
| **9** | **T9 · Empaquetado, licencias y QA** (`TrazoRelease`) | El MVP no es reproducible en otro PC ni tiene licencias/licencias claras | Paquete offline con activos/texturas/modelos, runtime necesario, licencias visibles, pruebas unitarias/integración, versión y guía de uso | Una instalación limpia crea/edita/viste/exporta siguiendo la guía; pruebas pasan; licencias y fuentes de assets registradas | T10 (opcional) |
| **10** | **T10 · Asistente de referencias / IA** (`TrazoRef`) — **opcional** | Solo si las anteriores no bastan para acelerar o sugerir medidas/paleta/pose | Importar referencias para sugerir parámetros/paleta/pose con confirmación del usuario; nunca reconstruir automáticamente un personaje concreto | Las sugerencias son visibles, aceptables/rechazables; no obligan a copiar una referencia ni alteran el personaje sin confirmación | Fin de la cola: informar que no hace falta para el MVP |

## 3. Bucle obligatorio de trabajo

Para cada `Tn`, en el orden de la tabla:

1. **Elegir solo Tn.** Si la anterior ya satisfizo el objetivo, detenerse. Si no,
   abrir una pasada `BASE_ANATOMICA` o `PRODUCTO` según corresponda y usar la
   plantilla de producto.
2. **Rellenar la puerta de alcance** y ejecutar `python tools/check_scope.py
   docs/pasadas/...md`; debe devolver `PASA`. Declarar `Herramienta objetivo:
   Tn`.
3. **Construir la primera versión mínima de Tn.** No adelantar Tn+1, no añadir
   funciones «porque vendrán bien» y no cambiar el plan sin decisión del usuario.
4. **Probarla con la prueba de suficiencia de la tabla** y, si corresponde, con
   una prueba de usuario de punta a punta. Guardar evidencias, métricas, rutas y
   el **porcentaje de éxito** (casos aprobados / casos definidos), además de
   cualquier fallo crítico.
5. **Decidir y registrar:**
   - **Suficiente para el objetivo final:** parar; actualizar estado; no seguir
     construyendo por inercia.
   - **Suficiente para superar el bloqueo actual:** conservar el activo y pasar al
     siguiente bloqueo, que normalmente será Tn+1.
   - **Porcentaje alto (≥90 % por defecto) pero objetivo aún incompleto:** comprobar
     si el hueco es de esta misma herramienta. Si es así, **se permite pulirla**,
     registrar el nuevo porcentaje y volver a probar; si el pulido ya no mejora o
     no alcanza el resultado, pasar a Tn+1.
   - **Porcentaje no alto, o pulido sin avance:** registrar la brecha concreta y
     pasar a Tn+1 según el orden. Se conserva lo válido; no se reabre Tn sin causa
     nueva ni se queda uno puliendo la misma herramienta sin resultados.
6. **Actualizar `ESTADO_ACTUAL.md` y el reporte.** Solo el usuario aprueba el
   resultado. Si una herramienta falla, decirlo; si parcialmente sirve, queda
   como parcial y se indica para qué.

## 4. Reglas para no desviarse

- El orden es **por importancia y dependencia**; no se salta a una herramienta
  vistosa mientras la anterior no se haya probado. T10 es opcional y va al final.
- No se considera suficiente un render aislado, un IoU suelto, un script que
  «podría» hacerlo o un archivo `.blend` cerrado. Se exige activo reutilizable
  o capacidad de usuario según la tabla.
- **El porcentaje de éxito decide si se pule o se avanza:** denominador definido
  antes de probar; alto y mejorable dentro de la misma herramienta → pulir y
  volver a probar; no alto o pulido sin avance → siguiente herramienta. No se
  cambia el denominador para maquillar el resultado.
- La línea de relieve/hull/marcas es activa para construir la base (T1–T2); no se
  descarta ni se convierte en un fin eterno. T1/T2 deben dejar algo utilizable o
  demostrar con datos por qué no alcanzan y pasar a T3.
- Antes de ampliar la app se aplica el preflight de opciones; si una herramienta
  nueva necesita código, el usuario elige. Las mejoras aquí descritas son la
  realización autorizada de esa cola, no una autorización a añadir funciones
  fuera de orden.
- Cualquier cambio de alcance, orden o base canónica debe ser explícito del
  usuario y registrarse en `PLAN_PRODUCTO.md`, `ALCANCE_PRODUCTO.md` y
  `ESTADO_ACTUAL.md`.

## 5. Estado corregido de la cola (2026-12-21)

- **T1 · Mesa de Base 3D** — v0.1 probada con 60 máscaras/34 triptychs: 5/6 = 83,3 %; sin vista rotada extra ≥0,97. No suficiente; se cerró y siguió T2.
- **T2 · Estudio de Marcas 2D/R7** — auditor v0.1: 98,94 % en render alineado TEST_ONLY, 3 919 px faltan; base 3D real sin aplicar (C5 falso); 4/5 = 80 %. No suficiente.
- **T3 · Integrador de Cuerpo Editable** — pipeline Blender verificado al 100 % de sus casos: GLB rig+82 morphs+materiales reimportado. Es un activo técnico válido, pero no está cargado en la app; la biblioteca nativa sigue pendiente.
- **T4–T7 · integración nativa inicial (pantalla `SC_CHAR3D`, 3D → Personaje editable T4–T7), 5/6 de la pasada de integración.** La app abre la preview/estado de `character.json` y tiene botones nativos para pose, outfit y look que llaman al worker; capturas nativas C1–C5 verificadas, **C6 clic real pendiente** (Computer Use no obtuvo consentimiento). No es producto suficiente.
- **Limpieza UI hecha 2026-12-21:** menú 3D único “Personaje 3D”, pantalla con secciones y status legible; retiradas las entradas antiguas de Busto/OBJ/MakeHuman/Reconstrucción y el duplicado de Ayuda; 5/5 de limpieza; build y pruebas OK.
- **Siguiente trabajo obligatorio: cerrar T4–T7 en la app** — probar el clic real, completar visor 3D/undo, cerrar límites de apariencia/armario/pose, y luego T8. No abrir T8 antes.
- T5–T7 se pueden conservar como motores externos, pero su prueba de producto queda pendiente hasta que se usen desde la app. T8, T9 y T10 no se abren mientras las herramientas de producto anteriores no estén integradas y probadas dentro de la app.
- La regla de porcentaje decide pulir o seguir en la capa técnica. **En `PRODUCTO`, un caso nativo de app falso bloquea la suficiencia y el avance**: no se puede declarar suficiente una herramienta solo por su CLI/render externo.

## 6. Regla de integración nativa (obligatoria para PRODUCTO)

- Una herramienta de producto solo es suficiente cuando el usuario puede invocarla **dentro de la app nativa**, cambiar el estado, guardar/reabrir y ver el resultado; un JSON, un `.blend`, un render o un script suelto es motor externo candidato, no entrega de producto.
- La prueba de suficiencia debe declarar una sección **“Prueba en la app nativa”** con pantalla/menú, acción ejecutada y evidencia.
- Si esa prueba falta o falla, el estado es `PROTOTIPO_EXTERNO_NO_INTEGRADO / NO_SUFICIENTE_PRODUCTO`. No se suma como éxito ni se pasa a Tn+1; se vuelve a la integración de la herramienta.
- La regla de porcentaje de éxito no exime de esta puerta; los porcentajes de núcleo se etiquetan como `core`, no como porcentaje de producto.
- **Corrección de medidas 2026-12-21:** la pantalla `SC_CHAR3D` usaba MPFB R5v4 no validado en R1–R6/R7; el gate `measurement_fit` es ahora requerido y falso; pantalla y acceso 3D bloqueados en menú con aviso. **Siguiente obligatorio: volver a la base anatómica medida, validar R1–R6 sobre la geometría final y aplicar R7; después reactivar la integración. No T8.**
- **Referencia nueva 2026-12-21:** video rig/wireframe Gemini añadido al índice, 131 frames wireframe medidos × 101 bandas y 4 máscaras nativas. Es insumo estructural; **no valida R1–R6/R7 ni desbloquea measurement_fit**. Siguiente: usar estas medidas para validar la base femenina contra las referencias (sin sustituir la identidad) y aplicar R7.
- **Auditoría de medidas 2026-12-21:** registro maestro `docs/references/REFERENCE_MEASUREMENTS_MASTER.json` con 7 grupos/20 archivos/12 checks true (tres vistas, azul, rosa, 8 poses, video original, wireframe Gemini, R7). Todos hashes/conteos verificados; `measurement_fit` sigue false. **Siguiente trabajo real: corregir la base y validar R1–R6 sobre geometría final + aplicar R7; no más inventario, no T8.**
- **Retícula tres vistas Gemini 2026-12-21:** PNG original archivado y 3 paneles medidos nativamente; registro maestro ahora **8 grupos / 24 archivos / 13 checks true**. La retícula es generada por IA y solo referencia estructural aproximada: **no es malla 3D, no tiene escala/calibración/profundidad y no da coordenadas 3D exactas**. `measurement_fit` sigue false; siguiente: corregir base y validar R1–R6/R7, no T8.
- **Auditoría herramientas locales de imagen 2026-12-21:** TrazoMeasure/TrazoCompare nativos verificados; RTMW/Depth V2/SAM2 locales con pesos, pero Python no integrado; faltan **TrazoFit** (encaje semántico base↔referencias, P1) y **TrazoMarks v0.2** (R7 por marca/UV, P1); TrazoReview unificador P2; solver 3D P3. No hace falta otro modelo de IA. Siguiente: construir TrazoFit y TrazoMarks v0.2 antes de afirmar validación; no T8. Informe `docs/INFORME_HERRAMIENTAS_LOCALES_IMAGEN.md`.
- **Construcción de medición precisa 2026-12-21:** creados y probados `tools/trazo_fit.py` (silueta nativa + RTMW landmarks RANSAC por grupo/calidad + regiones/depth opcionales), `tools/trazo_marks_v2.py` (R7 por componente/21 bandas/cúmulos; grupos/UV pendientes) y `tools/trazo_review.py` (HTML local). Protocolo §17 fija capas, umbrales provisionales y evita mezclar máscaras. Hull frontal real: IoU .9596, borde p95 31.24 px, landmarks MEDIA p95 9.29 px → NO suficiente. Siguiente: corregir la base y validar R1–R6/R7 con estas medidas; TrazoFit3D solo con cámaras/poses calibradas; no T8.
- **Referencia video Raphael 2026-12-21:** alta y medición de 107 frames + 12 paneles nativos clave; figura estilizada/animada, triptych que converge a frente/perfil/espalda repetidos, sin escala/profundidad/rig; repetibilidad de foreground CV .464/1.567/.808 %. Registro maestro **9 grupos/37 archivos/14 checks true**; no valida R1–R6/R7 ni desbloquea measurement_fit. Siguiente: corregir base con las medidas; no T8.
- **Inicio limpio 2026-12-21:** app arranca en `SC_HOME`; barra Inicio/Herramientas/Ayuda; 2D antiguo (Estudio/Foto/IA/Galería/Método y sus menús) oculto de la navegación; Inicio muestra estado de bloqueo y TrazoReview/Medir/Comparar. Build alterno OK; `dist/AvatarTrainingSuite.exe` reemplazado al cerrarse la instancia (SHA-256 `daa1785e…`). Gate sigue false; no T8.
- **Admisión local de referencias 2026-12-21:** `tools/trazo_intake.py` + botón Inicio/Herramientas `Procesar referencia local` (IA local ONNX CPU, sin Internet). Archiva original+hash, detecta paneles (single/triptych), guarda máscaras/medidas por panel y registro `docs/references/local_intake/INTAKE_REGISTRY.json`; idempotente; TrazoFit consume máscara. Build final `dist/AvatarTrainingSuite.exe` reemplazado al cerrarse la instancia (SHA-256 `b43c9e43…`; copia `dist/AvatarTrainingSuite_admision_local.exe`); no se desbloquea measurement_fit; no T8.
- **Calibración adaptativa local de admisión 2026-12-21:** `trazo_intake.py` evalúa máscara cruda BiRefNet local + GrabCut clásico r4/r6/r8 por panel, elige por borde/área, conserva cruda+elegida y actualiza `CALIBRATION_PROFILE.json`. 2 imágenes canónicas, 4 evaluaciones/candidato, r8 preferido (75% victorias). Feedback del usuario por Dice con `--correction-mask/--corrections-dir` (r8 eligió con Dice 1.0). Sin Internet; pesos congelados; no validación R1–R6/R7 ni T8.
- **Un botón → base de referencias 2026-12-21:** Inicio solo con “Preparar/Actualizar base de referencias”. `tools/trazo_reference_db.py` escaneó **12/12 imágenes** de `docs/references/imagenes`; TrazoIntake adaptativo local (sin Internet) generó **16 paneles, 64 candidatos**, perfil 12 imágenes, preferido r8; `reference_database/REFERENCE_DB.json` + `.sqlite`; 0 fallos; lock/estado verificados; TrazoReview regenerada. Build final `dist/AvatarTrainingSuite.exe` reemplazado por la copia de un botón (SHA-256 `f0d673f1…`); measurement_fit sigue false; no T8.
- **Generador wireframe / medición estándar 2026-12-21:** plan canónico `WIREFRAME_MEASUREMENT_PLAN.json` + `tools/trazo_wireframe.py`; procesados **16/16 paneles** de 12 referencias con RTMW local, 12 segmentos, 5 estaciones, 21 bandas, validez y normalización fija; 0 errores. Integrado en botón único tras la DB y en TrazoReview. Protocolo §20/AGENTS. Build final `dist/AvatarTrainingSuite.exe` SHA-256 `0d1c51c4…`; gate sigue false; no T8.
- **Malla densa contorno-conforme v2 2026-12-21:** `WIREFRAME_DENSE_PLAN.json` v2.0 + `tools/trazo_wireframe_dense.py`; 401 filas, 9 columnas por tramo, contornos cada 2 px, aristas con solape. **16/16 paneles, 84 672 puntos grid, 84 348 aristas, 43 336 puntos contorno, 9 408 tramos**, 0 errores; integrada en botón único tras TrazoWire ralo y TrazoReview. Es silueta 2D, no anatomía interna/3D ni validación R1–R6/R7. El esqueleto ralo v1 queda solo como capa de landmarks. No T8.
- **Wireframe topológico triangulado v3 2026-12-21:** `WIREFRAME_MESH_PLAN.json` v3.0 + `tools/trazo_wireframe_mesh.py`. Delaunay 2D con contornos+grid+landmarks+eje medial; filtros y chequeos topológicos. **16/16 paneles, 114 944 vértices, 177 642 triángulos, 294 140 aristas, 55 354 borde, checks PASS**. Integrado tras v2 en botón único y TrazoReview. Es triangulación 2D de silueta (ropa/pelo/pose), no anatomía interna/3D ni validación R1–R6/R7; v2/v1 quedan auxiliares; no T8.
- **Anotaciones individuales v3.1 2026-12-21:** `WIREFRAME_MESH_PLAN.json` v3.1; cada vértice tiene ID estable V%05d por panel y CSV con coordenadas px/norm, fuente, componente, valencia, borde, aristas/triángulos incidentes y vecinos; NPZ incluye vertex_ids/edge_ids/triangle_ids; **114 944 filas==vértices en 16 paneles, validación PASS**. Ejemplo azul V00001: aristas E00001|E00002, triángulo T00013, vecinos V00002|V00066. Protocolo §20.6/AGENTS. No cambia la triangulación ni valida R1–R6/R7; no T8.
- **Revisión de modelo prueba hull 2026-12-21:** mejor set = frame0 del video original con tres vistas/máscaras y hull v2 (silueta .9825/.9848/.9802). GLB prueba `assets/models/test_hull_frame0/trazo_test_hull_frame0.glb` 1 950 544 B SHA 869d81a4…; 54 152 v/108 300 tri, 1 componente, 0 borde/no-manifold, reimport OK, sin rig/textura/R7. **MODELO_PRUEBA_HULL_VISUAL_NO_APROBADO**; no es base anatómica. Informe `docs/INFORME_MODELO_PRUEBA.md`; gates sin cambios; no T8.
- **Calibración sintética phantom 3D 2026-12-21:** `tools/render_calibration_phantom.py` + `tools/calibrate_synthetic_phantom.py`; MPFB T3 local como phantom (no base aprobada), 24 vistas ortográficas 512×768/15°/ortho1.9/same pose. TrazoMeasure: IoU .99260, borde p95 1px, MAE anchura 1.070px, sesgo +.272…+.920px. Inferencia elíptica: frontal 2.418px mediano; sagital 13.148px (máx26.934) **NO FIABLE**. Registro `docs/references/synthetic_calibration/` (JSON/NPZ/CSV/informe) enlazado a DB/review; protocolo §21/AGENTS. No valida R1–R6/R7 ni desbloquea; no T8.
- **Perchance cuarentena sintética 2026-12-21:** `tools/trazo_perchance.py` + `tools/perchance_generate.mjs`; consultas editables `refs_privadas/perchance_consultas.json` (8 originales) con list/add/edit/remove/enable/disable/settings/run. Adaptador Chrome normal/perfil temporal, sin saltar Cloudflare; 2 imágenes 512×768 reales para `model` en `refs_privadas/perchance/q003/…` con SHA-256 completo y synthetic/canonical/eligible flags; `model`→cámara y `studio`→estudio (ambiguos). Solo cuarentena, fuera de referencias canónicas/DB/medición; protocolo §22/AGENTS; no T8.
- **Hub nativo de Módulos 2026-12-22:** `app/src/main/c/screens_modules.c` + `SC_MODULES` (barra y menú “Módulos”); 6 pestañas con datos reales de `tools/trazo_ui_status.py` (`docs/references/UI_MODULES_STATUS.txt`); enlaces a referencias/wireframes v1/densa v2/topológica v3.1+anotaciones/calibración/hull prueba/Perchance; editor de consultas Perchance en cuarentena. Inicio conserva un botón primario. Selftest 54 OK, tests 65 OK; previews 20261222_modules_*.png. Build final `dist/AvatarTrainingSuite.exe` SHA `8dc8c9d4…`. **7/8, PROTOTIPO_INTEGRADO no suficiente PRODUCTO**: clic real pendiente por CUA `WINDOW_CHANGED`; gates siguen false; no T8.
- **Consenso cruzado 2026-12-22:** `tools/trazo_consensus.py`; benchmark 13 variantes contra alfa sintético; solo **height_bias_LOO** aceptada: MAE anchura exterior 1.1333→0.6420 px, exactitud 99.1909→99.5416 % (LOO), demás rechazadas (Fourier/neighbor/erosion/global/GrabCut/media ciega). Consenso real 16/16 paneles con pesos por error sintético (~75/25 crudo corregido/GrabCut); discrepancy mean2.533px, spread3.1645px, 1694/6416 filas marcadas; densa↔elegida0px, topo PASS. Worker/DB/TrazoReview/UI integrados; protocolo §24; no 100% ni verdad real; gates sin cambios; no T8.
- **Ajuste geométrico iterativo 2026-12-22:** `tools/trazo_geometry_fit.py`+`blender_geometry_fit.py`; hull frame0; frente/perfil ajustan, espalda holdout. Baseline .9825/.9848/.9802; v0.1 robusto MAE anchura2.495→1.9752px(−20.8%) pero IoU baja .9825→.9799/.9848→.9844; holdout .9802→.9772. Regla previa no cumplida → **RECHAZADO_NO_PROMOVIDO**; perfil/BLEND/GLB/renders/registro `docs/references/geometry_fit/`. Protocolo §25; DB/Review/UI muestran RECHAZADO; hull original mejor; gates false; no T8.
- **Ajuste geométrico v0.2 rechazado 2026-12-22:** añadido desplazamiento X por altura; anchura −21.03%, IoU frente .9767/perfil .9844/espalda .9769 → **RECHAZADO** (holdout y train fallan). `PRIOR_TRIALS.json` conserva v0.1/variantes; no insistir en este campo, pasar a morphs T3 con objetivos R1–R6 explícitos; hull original línea base; gates sin cambios.
- **Auditoría movimiento/marcha 2026-12-22:** `tools/trazo_video_motion_audit.py`; 192 frames/24fps, flujo Farneback local por vista/bandas. Piernas frente .4893 px/frame (p95 2.31, max3.07), perfil2.6226, espalda.5877; mayor flujo frente frames25/24/20/19/32; hull frame0 .9907→frame25 .9336 (caída .0571). Fase de marcha por flujo NO validada. **v0.1/v0.2 INVALIDADO_POR_MOVIMIENTO_NO_MODELADO** como forma; no se promueve. Protocolo §26; DB/UI/Review invalidado; siguiente: pose/landmarks por frame o normalización + holdout temporal; no T8.
- **Pose local/marcha 2026-12-22:** `tools/trazo_pose_gait_metrics.py`; RTMW local 192 frames, crop x20–470. Alta confianza≥.30: media8.786/23 landmarks, tobillos148 pares, hombros/caderas60 pares, step_signal58 (todos transition, holdout0/96). Exploratorio≥.10: media19.646, 189 señales, outliers −2.213..+1.382, peak2.099×mediana, corr flujo−.0915. **POSE_LOCAL_INSUFICIENTE_PARA_NORMALIZACION**; no se usa para geometría/fases; registros pose_gait_metrics; protocolo §27; siguiente mejorar pose/crop/fuente o corrección manual; no T8.
- **Mejora captura landmarks 2026-12-22:** `tools/trazo_pose_gait_metrics.py` Wholebody full-frame + persona frontal más a la izquierda; 192 frames, media16.385 landmarks/frame (vs8.786), hombros/cadera/rodilla pares192/192, tobillos160/192. RTMPose directo bbox fijo rechazado (coords colapsan x≈570, scores engañosos). Proxy marcha NO validado (159 transition,1 right,32 unknown; pico8s clip; corr flujo.0578) → `POSE_CAPTURA_MEJORADA / FASE_NO_VALIDADA`; no se usa para geometría. Registros `pose_gait_metrics/POSE_GAIT_INDEX.json`; protocolo §28; trials conservados; gates false.
- **Objetivos R1–R6 y basal T3 2026-12-22:** `tools/trazo_anatomy_targets.py`; `anatomy_targets/R1_R6_TARGETS.json` + `T3_BASELINE_AUDIT.json`. R1–R3 cualitativos sin target numérico; R4/R5 proxy n7 mediana.687 rango.588–.745; R6 refs sep/shoulder.759 y sep/torso.56; T3 curva10 hip/shoulder.738 dentro rango>mediana, sep/torso.656 fuera, sep/shoulder derivado.7813 dentro → discrepancia, R6 NO validado; curva12 hip/shoulder.787 fuera. **CONTRATO_R1_R6_PARCIAL/CALIBRACION_MORPHS_BLOQUEADA**, ningún morph aplicado; DB/UI; protocolo §29; gates false.
- **Tests morphs T3 guiados por malla 2026-12-22:** `tools/blender_t3_morph_tests.py`; cotas T3: busto1.09513, cintura.97042, cadera/glúteo.79894, muslo.71320, pantorrilla.40921 m; cluster central/gap y unilateral derecho. 9 tests memory-keys; repetibilidad0; control cintura+.79 width/+1.125 depth; acoplamientos reales busto circ−.32/−.575, breast-trans-down0/+12.354, hip-horiz+.62/0, hip-depth0/+.172; hips-circ/buttocks/thigh/calf=0. Tolerancia NO aprobada; revisar ≤.1mm; ningún morph guardado. Registro `morph_tests/T3_MORPH_TESTS.json`; UI/DB112 campos; protocolo §30; gates false.
- **Candidato experimental T3 v01 2026-12-22:** `tools/blender_t3_candidate_v01.py` + `tools/trazo_candidate_app_metrics.py`. Un morph muslo .35→.50; cribado mesh-guided cintura0/cadera0/muslo+1.50mm; BLEND+GLB `assets/models/candidates/t3_morph_v01/` (33.08 MB; GLB reimport FINISHED 82 keys); renders y TrazoCompare nativo vs baseline IoU .9957/.9963/.9956, borde0/p951, bandas delta.0039px; registro `morph_candidates/T3_MORPH_V01_CANDIDATE.json`+`app_candidate_metrics/t3_morph_v01/`; **CANDIDATO_EXPERIMENTAL_NO_APROBADO**, gates false; protocolo §31.
- **Muestra T3 v02 dosis alta 2026-12-22:** `blender_t3_showcase_v02.py`+`trazo_showcase_app_metrics.py`; 7 variantes×3 vistas; cotas malla §30+TrazoCompare nativo. Global cadera+27.37mm, glúteo+13.19, muslo+11.41, pantorrilla+1.63, cintura depth+8.81, busto proy−5.60; R4 fail/R5 hip mayor; IoU .9702/.9050/.9659. Muslo/pantorrilla R4/R5 limpios; regionales según tabla. Hojas `app_candidate_metrics/t3_morph_v02_showcase/`, registro `morph_candidates/T3_SHOWCASE_V02.json`; GLB reimport FINISHED; **MUESTRA_EXPERIMENTAL_PARA_DECISION/NO APROBADA**; protocolo §32; gates false.
- **v03 dosis piernas y compensación 2026-12-22:** muslo limpio hasta1.00 (+6.50mm), pantorrilla.70 (+4.398mm), cintura/cadera0; waist-decr compensation `.24–1.0` falló para hips/glutes_depth/glutes_combo/bust_sag → no promover. Candidato v03 piernas muslo1.0+pant.7 R4/R5 OK; TrazoCompare IoU .9701/.9735/.9702, borde0/p953; GLB reimport FINISHED82 keys; **CANDIDATO_EXPERIMENTAL_V03_PIERNAS_NO_APROBADO**; R6 pendiente,R7 no; protocolo §33; gates false.
- **R6 homogéneo T3/v03 2026-12-22:** `trazo_r6_homogeneous.py`; areola (381,400),(520,400) sep139; RTMW hombros180.678/183.84 ruido1.75%; torso central210; sep/shoulder .7693/.7561 dentro .707-.843 mediana.759; sep/torso .6619 fuera .394-.637. Revisión visual hueco/escote pendiente; **R6_NO_VALIDADO / EVIDENCIA_HOMOGENEA_FAVORABLE_POR_HOMBROS_CON_DISCREPANCIA_POR_TORSO**; protocolo §34; gates false.
- **Paleta areola/pezón multirreferencia 2026-12-22:** `tools/trazo_areola_palette.py`; 16 candidatos8poses→14 usables atlas RGBA1024×1024 SHA4aa1e3f2…,07_1 flagged,07_2 rechazado; manifiesto `anatomy/areola_palette_v01/AREOLA_PALETTE_V01.json`; hojas review/atlas; una areola no es universal; legacy no universal conservado; no UV/R7; §35; DB/UI156; gates false.
- **Más referencias Perchance app 2026-12-22:** q009–q013 nuevas (vistas adulto neutro+macro clínico areola); 5/5 OK→10 img512x768 cuarentena `refs_privadas/perchance/`; `synthetic:true,canonical:false,eligible:false`; q001–q008 conservadas; inventario `docs/references/perchance_batches/20261222_app_generated.json`; hoja `docs/media/references/perchance_20261222/contact_sheet.png`; DB/UI `APP_GENERATED_SYNTHETIC_QUARANTINE`; no canónicas/no medición/paleta real; §36; gates false.
- **Lote Perchance sin ropa/areola 2026-12-22:** app q014–q018 adult-only clínicos; q001–q013 conservadas; 5/5 OK→10 img512x768; revisión10/10 adultas,10/10 con areola/pezón (6 torso,4 macros; q017_1 artefacto); todas cuarentena `synthetic:true,canonical:false,eligible:false`; inventario `perchance_batches/20261222_nude_areola_app_generated.json`; hoja `media/references/perchance_20261222_sin_ropa/contact_sheet.png`; DB/UI10; no paleta real/medición; §37; gates false.
- **Muestras R6/prereqs R7 2026-12-22:** `blender_t3_r6_samples.py` dosis .2267–1.0; .30 fuera, .40 dentro refs (.7250/.6298), .50+ fuera; .40 cintura depth+.607mm → R4 fail; waist-decr compensating no válido; **R6_MUESTRA_RECHAZADA_POR_MALLA**, no v04. R7 0/368233; `r7/R7_PREREQUISITES_FROM_MEASUREMENTS.json` enlaza todos los gates previos; §38; DB/UI185; gates false.
- **Corrección R6 hueco interno 2026-12-22:** R6 no es mover areola; escalera breast-dist-decr invalidada como solución (conservada). T3 keys mama4, ninguna origen/raíz. `trazo_r6_cleft.py` ratio referencias7 mediana.7211 [.5922-.7801], T3.1502→poco pliegue; R6_NO_VALIDADO/T3_POCO_PLIEGUE_INTERNO; registros `r6_cleft/*`; R7 prereq actualizado,0/368233; §39; gates false.
- **Selector R6 usuario 2026-12-22:** `trazo_r6_choices.py` list/show/choose; 7 formas reales sep/h .707–.843 con pliegue y areolas reales; anclas pose02 mas_juntas, pose03 mediana, pose08 mas_separadas. Elección local UNSET (no auto); target para control de origen mamario; R7 gate exige choice; §40; UI/DB200; gates false.
- **Elección R6 usuario 2026-12-22:** usuario elige **pose04** (`04_sentada_frontal_brazos_abajo`); registry choice status `ELECCION_USUARIO_PENDIENTE_DE_GEOMETRIA`; targets sep/h .777, sep/torso .637, cleft .7211, sep centers330; areola tambien elegida **04_1**; sin cambio malla; R7 0/368233.
- **Control origen mamario v01 2026-12-22:** custom shape key experimental sobre T3; dosis .25–1 cleft .1744–.3060 vs target pose04 .7211; sep/torso .6619 constante vs .637; cintura depth+1.44→+5.77mm → R4 fail; sin dosis válida, no v04; registros `breast_origin_control/*`; R7 0/368233; §41; gates false.
- **Control origen v02–v03 2026-12-22:** v02 (MX.026/MY.018 gz1.075/.038) cleft .3394 max válido a .5 pero R4 fail; v03 (MX.042/MY.025 gz1.080/.030) dosis.25 R4 pass, cleft .3110 vs target .7211; .5+colapsa. Serie v01–v03 sin dosis válida, no v04, T3 intacta; R6 no validado; R7 0/368233; §42–43; gates false.
- **Consolidación estado/persistencia 2026-12-22:** overlay16 bloques preservados DB/SQLite, worker actualizado; SERIES_INDEX v01–v03 sin candidato; UI237 campos; snapshot+STATE_AUDIT PASS15/15; T3 intacta,R7 0/368233; §44; gates false.
- **Control volumen opción A v1 2026-12-22:** CLI configurable medial/anterior + preview; medial.25×anterior0–1 cleft.3110–.3449 vs target.7211; anterior.25 waist+.216mm R4 fail; sin dosis válida/no v04; overlay17/DB44/UI248; §45; R7 0/368233; gates false.
- **Inflado normal v1 2026-12-22:** normales outward,527 activos; dosis.25 R4-pass cleft.1786,max.3087 R4 fail; target.7211; sin dosis válida/no v04; overlay18/DB45/UI254; §46; R7 0/368233; no más dosis.
- **Nuevo volumen real prototipo 2026-12-22:** opción1 boolean lóbulos crudos sobre v03;3/3 manifold; sin candidato (suave .1486 no asoma; media/amplia bultos/areola tapada, cleft.0387/.0195); R4/R5 delta0; overlay19/DB46; §47; T3/v03 intactos,R7 0/368233.
- **Fusión voxel+smooth 2026-12-22:** prototipo escultura local con JOIN+Voxel Remesh.006+Smooth; manifold58k pero UV0/artefactos, R4/R5fallan,R6.0078/.0029; sin candidato; parada acordada; overlay20/DB47; §48; R7 0/368233; recomendar camino2 o escultor real.
- **Investigación escultura §49 2026-12-22:** docs oficiales+operadores locales; Multires viable con82 keys; Dyntopo pierde UV/FaceSets; Remesh global descartado; Data Transfer/Shrinkwrap/ShapeKeys para retopo; protocolo checklist+parada; `SCULPT_RESEARCH_20261222.json`; overlay21/DB48/UI271; sin malla/R7.
- **Sesión escultura s01 2026-12-22:** `trazo_sculpt_session.py init s01` + init Blender; copy v03; grupos editables480/areola360/rest18318, solape0,shapekeys82/UV1; checkpoint0 R6 .7561/.6619/.1502; muslo+6.5/pantorrilla+4.398; estado CHECKPOINT_0_MASCARA_LISTA/ESCULTURA_NO_INICIADA; overlay22; §50; gates false.
- **Pincelada headless s01 2026-12-22:** assets Clay Strips activado FINISHED; brush_stroke FINISHED0 vértices; proyección real→EXCEPTION_ACCESS_VIOLATION sin guardar; checkpoint0 intacto; **PINCELADA_SCRIPT_NO_VIABLE/REQUIERE_UI_INTERACTIVA**; overlay23; §51; R7 0/368233.
- **Bloqueo CUA UI s01 2026-12-22:** Blender abierto vía CUA pero screenshots WINDOW_CHANGED persistentes; ventana cerrada; checkpoint0 intacto; S01 ESCULTURA_PENDIENTE_UI/CUA_WINDOW_CHANGED; overlay24;§52; gates false.
- **Reintento UI Blender s01 2026-12-22:** launch;2 ventanas→1; screenshots WINDOW_CHANGED; Ctrl+O/Esc/Shift+F4/Console open_mainfile sin cambio observable de título; probe escrito antes de cerrar con checkpoint SHA intacto; luego ventana cerrada,app no lista. `UI_REINTENTO_BLOQUEADO_CUA`; overlay25;§53;sin escultura.
- **Entrada sistema s01 2026-12-22:** systemInput=true pero mouseMove/F4 con useSystemInput→SYSTEM_INPUT_APPROVAL_TIMED_OUT; ninguna entrada; ventana usuario abierta checkpoint0; probe/overlay26;§54; sin escultura.
- **SystemInput aprobado y ejecutado 2026-12-22:** mouseMove relativo OK; F4+texto/paste/Enter despachados sin ui_probe_state.json (consola/área no verificada); screenshot WINDOW_CHANGED; checkpoint intacto; ventana usuario abierta; overlay27;§55.
- **Incidente UI F3 Add Armature×4 2026-12-22:** systemInput+F3 paste falló; cuatro armatures añadidos en memoria, captura confirmó; 4 Ctrl+Z+Revert intentados sin verificación; disco intacto f96deb28; ventana abierta; overlay28;§56; sin escultura.
- **Escultura s01 UI real 2026-12-22:** CUA WGC arreglada; Draw SUB/ADD con máscara; ckpt001 .1506, ckpt002 RECHAZADO .1330, ckpt003 .2023 (+6.083mm busto proy), ckpt004 .2648 (+34.204mm) mejor experimental no candidato. Areola/resto0; R4/R5 waist/hip/thigh/calf0; R6 no validado, R7 0; overlay29/DB56;§57–58.
- **Herramientas s01 2026-12-22:** CLI measure+rollback registrado+R6 completo (mejor ckpt004 .2648, sin prior falso pico440), audit dinámico PASS16/16, snapshot28, parche CUA reproducible validado; sin geometría nueva;§59.
- **Opción A s01 2026-12-22:** desde003 Draw ADD34/.28 dos trazos; ckpt005 R6 completo .2095, sep/h.7561,sep/torso.6619, proyección+7.955mm, sin crestas; mejor equilibrio experimental, no candidato; R6 no validado;§60.
- **Tanda intensiva s01 2026-12-22:** desde005 Draw ADD60/.60 dos trazos; ckpt006 R6 .2482, proyección+21.863mm≤25, sin crestas; mejor equilibrio experimental no candidato; R6 no validado;§61.
- **Grab s01 2026-12-22:** GRAB size50/.50 dos arrastres9px→centro; ckpt007 R6 .2529 (> .2482), proyección sin cambio+21.863mm; sin pinzamiento; mejor equilibrio experimental no candidato;§62.
- **Grab amplio s01 2026-12-22:** 008 .3074 equilibrio, 009 .3978 máximo con pinzamiento, 010 .3485 RECHAZADO; proyección igual+21.863mm; areola/resto0; R6 no validado;§63.
- **Bloque rápido s01 2026-12-22:** ckpt011 (4 Grab multinivel+1 Smooth en una sesión) R6 .2381 RECHAZADO; mejor008 .3074 equilibrio,009 .3978 máximo pinch; R6 no validado;§64.
- **Contrato de coordenadas §65 2026-12-22:** `tools/trazo_coordinate_contract.py` auditó 16/16 paneles como mallas anotadas 2D (`vertices_xy`, sin z) y T3 checkpoint008 como 3D xyz real; guard negativo PASS. Registro `docs/references/reference_adaptation/REFERENCE_ADAPTATION_REGISTRY.json`; adaptación 3D NO_INICIADA pendiente pose/cámara/correspondencias. TrazoWireMesh existe y se conserva; no es malla 3D ni se niega. R7 0,gates false.
- **Anotaciones triángulos reales T3 §66 2026-12-22:** 13.380 vértices TV y 26.756 triángulos TT evaluados de checkpoint008, px/depth/área/facing/in_frame, validación PASS y overlay real; aún SIN emparejar a foto04 por pose/cámara; no adaptación lograda.
- **Uso obligatorio mallas2D+3D §67 2026-12-22:** los16 paneles anotados2D y los triángulos reales T3§66 son insumos conjuntos obligatorios; flujo cargar→pose/cámara→correspondencias→deformación por triángulo→inferencia3D regularizada→rerender/validar. Prohibido usar falta de cámara/z como excusa o pedir otra malla; sin geometría nueva en esta norma, gates false.
- **Cotejo giro frontal §67.5 2026-12-22:** 23 landmarks/TPS,16.308 triángulos T3; IoU .4195→.6171;13 flips,área mediana.595→hipótesis2D no aceptada para3D; geometry_changed=false.
- **Landmarks contorno densos §67.6 2026-12-22:**241 nuevos `CL…` contorno2D uno-a-uno de722 candidatos T3,distancia≤10px;+23 semillas RTMW; internos T3-only/pendientes; no se reajustó TPS; geometry_changed=false.
- **Banco landmarks poses sin ropa §67.7 2026-12-22:** RTMW8poses espejo+rot/escala; tras permutación espejo PASS72/130,FAIL58,UNAVAILABLE54;37 propuestas consenso/21 sin acuerdo; pose07 flags2 fuera máscara, orden en01/07; estabilidad≠verdad, sin tocar malla.
- **Consenso/holdout landmarks§67.8 2026-12-22:**109 refinados+21 sin consenso,0 recuperados; holdout nuevo .5462→.6000 (+5.38pp),consenso.7156; +16 areolas existentes (total146); no validado,no aplicado.
- **Visibilidad/cuerpo incompleto landmarks§67.9 2026-12-22:** reevaluación visibility-aware sin nuevas detecciones; banco72PASS/56FAIL/2NE,UNAVAILABLE54;holdout128 evaluables,baseline71/128(.5547)→refinado78/128(.6094),+5.47pp;FAIL57→50; sin malla.
- **Piloto regularizado T3 §67.10 2026-12-22:** TPS ridge λgrid con264 landmarks → RECHAZADO;ningúnλ cumple flips0+IoU+área;sin checkpoint012;T3 intacta;no insistir en este TPS.
- **Solver restringido en app §67.11 2026-12-22:** creado tool L-BFGS-B con barrera, botón en Módulos y UI312 campos; app recompilada dist/TrazoSolver.exe y AvatarTrainingSuite.exe; resultado real101 iter,IoU.668,56 flips→NO PASA,sin aplicar; clic CUA no probado.
