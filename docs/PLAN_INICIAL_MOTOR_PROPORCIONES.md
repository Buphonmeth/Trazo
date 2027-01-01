# Plan inicial aprobado de Trazo — Motor de proporciones por cotejo 3D ↔ 2D

**Fecha:** 2026-12-23 · **Revisión 2 aprobada por el usuario.**
Sustituye la orientación «producto primero» de la revisión 1 y reorganiza el
proyecto alrededor del núcleo pedido por el usuario.

**Estado:** APROBADO como documento de ruta; ejecución centrada en el estimador.
Las **Partes 0–2 están verificadas**; la **Parte 3/T2 v1 quedó cerrada como
prototipo NO SUFICIENTE (4/6)**. El usuario precisó después que se necesita un
estimador con mejores capacidades: se abre **T2 v2** en diagnóstico/diseño,
conforme a [`ESTIMADOR_PROPORCIONES_REQUISITOS_V2.md`](ESTIMADOR_PROPORCIONES_REQUISITOS_V2.md).
No se pulirá el Powell v1 ni se abre aún la Parte 4. Evidencia en
[`pasadas/2026-12-23_parte0_reinicio_alcance_motor_proporciones.md`](pasadas/2026-12-23_parte0_reinicio_alcance_motor_proporciones.md)
y [`pasadas/2026-12-23_parte1_banco_sintetico_3d_2d.md`](pasadas/2026-12-23_parte1_banco_sintetico_3d_2d.md)
y [`pasadas/2026-12-23_parte2_cotejador_cuantitativo_3d_2d.md`](pasadas/2026-12-23_parte2_cotejador_cuantitativo_3d_2d.md)
y [`pasadas/2026-12-23_parte3_estimador_proporciones_sintetico.md`](pasadas/2026-12-23_parte3_estimador_proporciones_sintetico.md).
La Parte 4 y siguientes no se inician sin nuevo visto bueno. Este documento es
la referencia de ruta; el estado vivo se consulta en
[`ESTADO_ACTUAL.md`](ESTADO_ACTUAL.md).

## 1. Idea central propuesta por el usuario

Trazo debe construirse alrededor de un ciclo cerrado:

> **modelo 3D rigado → proyectar su malla/retícula → comparar con fotogramas 2D
> → medir la discrepancia → corregir las proporciones del modelo → volver a
> proyectar y comprobar.**

El modelo de partida no se esculpe a ciegas. Se usa un modelo 3D conocido con
malla, rig y morphs; se renderiza con su retícula y se coteja con referencias
2D del mismo modelo y, después, con los fotogramas de un vídeo. El resultado
buscado es un modelo 3D con las **proporciones estimadas del vídeo**, no una
nube de puntos ni una silueta 2D.

Esto convierte al cotejo 3D↔2D en el motor del proyecto. Las mediciones,
wireframes y visores existentes pasan a servir a ese motor; no son fines
propios.

## 2. Límites que hay que reconocer desde el principio

- **No se puede reconstruir geometría 3D exacta de la nada con un vídeo
  cualquiera.** El vídeo da información aparente, sin escala absoluta y con
  oclusión, ropa, pelo y movimiento. Lo alcanzable es ajustar las proporciones
  relativas de un modelo 3D paramétrico que ya tiene topología, rig y morphs.
- Por eso la primera prueba será **sintética y de verdad conocida**: el mismo
  modelo 3D, sus propios renders con retícula y su proyección exacta. Ahí se
  sabe qué proporción se introdujo y cuánto debe recuperar el motor.
- La retícula ilustrativa de Gemini es una imagen generada, no una malla 3D ni
  una fuente de coordenadas exactas. Se puede usar como observación 2D de
  entrada, pero **la verdad geométrica del banco sintético será la proyección
  calculada de la malla real**.
- No se promete identidad de una persona ni reconstrucción forense. Se estiman
  proporciones para un personaje de Trazo.
- Si el vídeo no muestra suficientes vistas/poses fiables, el motor debe
  responder **INSUFICIENTE** con motivos. No rellenar zonas ocultas ni inventar
  medidas.

## 3. Base de desarrollo que hace posible el motor

Se necesita un único modelo inicial completo y editable. La base MPFB/T3 ya
rigada y con morphs es la candidata natural porque permite modificar
proporciones sin reconstruir la topología en cada iteración. Se marcará siempre
como **activo de desarrollo NO APROBADO**, con `measurement_fit=false`.

El laboratorio de escultura SDF 006–014 y la búsqueda de R6/R7 quedan congelados
y fuera de esta ruta: no tienen rig ni constituyen un activo completo. No se
borran; simplemente no bloquean ni dirigen el motor.

> **Decisión necesaria:** confirmar que el entregable del motor es un modelo
> 3D rigado y editable derivado de T3 con proporciones ajustadas, y no una malla
> nueva generada desde cero píxel a píxel.

## 4. Arquitectura del motor

1. **Entrada de vídeo local.** Fotogramas, orientación, cuadro y auditoría de
   movimiento. Sin Internet ni IA remota.
2. **Extracción 2D por fotograma.** Máscara de silueta con TrazoMeasure local,
   landmarks RTMW con score y cobertura; sin confundir máscara con anatomía.
3. **Estimación de cámara/pose por fotograma.** Con landmarks, rig y geometría
   del modelo; guardar transformación y error. Si no es fiable, el fotograma se
   excluye con motivo.
4. **Proyección real del modelo 3D.** Vértices, aristas y retícula visibles con
   la cámara estimada. `app_wireframe_selfcheck.py` ya proyecta la malla real
   con la cámara activa; falta el cotejo automático y la estimación de
   parámetros.
5. **Cotejo 3D↔2D.** Silueta, bordes y landmarks; desviaciones por zona y
   fotograma. Debe distinguir un ajuste bueno de una deformación falsa.
6. **Optimizador de proporciones.** Modifica solo controles/morphs corporales
   permitidos del modelo, en pasos acotados, y se detiene con criterio
   predefinido. No añade píxeles ni esculpe mallas nuevas.
7. **Validación fuera de entrenamiento.** Fotogramas/ángulos no usados para
   ajustar deben seguir cumpliendo; además, las proporciones deben ser
   coherentes entre vistas y no solo la silueta de un único encuadre.
8. **Salida y evidencia.** Modelo `.blend`/`.glb` con rig, UV, morphs y valores
   estimados; informe de error por fotograma/vista, cobertura, incertidumbre y
   overlay de comparación. Después, pantalla nativa para ejecutarlo y exportarlo.

## 5. Plan por partes

| Parte | Qué se construye o ejecuta | Entregable y aceptación | Si falla |
|---|---|---|---|
| **0. Acta y línea base** | Registrar esta nueva prioridad; congelar la línea de escultura; fijar la base T3 rigada de desarrollo por ruta y SHA-256; actualizar los documentos rectores que se contradigan. | Acta aprobada, reporte de alcance en PASA y manifiesto del activo. Sin modificar mallas ni features. | Se corrige el documento; no se abre código ni geometría. |
| **1. Banco sintético de verdad conocida** | Renderizar el mismo modelo 3D en estados de proporciones conocidos (base y variantes controladas con morphs existentes), varias vistas y una secuencia tipo giro; guardar además máscara, landmarks, cámara, vértices/aristas proyectados y parámetro verdadero. | Un banco reproducible con pares «modelo 3D + su 2D», separación explícita de vistas de ajuste y de holdout. Se comprueba que la geometría/pose/cámara de cada par es exactamente la registrada. | Si la verdad sintética no es reproducible, no se pasa a vídeo real. |
| **2. Cotejador cuantitativo** | Extender la proyección actual para comparar la retícula renderizada del modelo contra las referencias 2D: IoU de silueta, error de borde mediano/p95, error de landmarks y desviación por regiones; overlay. | Una llamada devuelve un dictamen reproducible. Autocontrol exacto contra su propia proyección y detección de controles negativos (pose/proporción cambiada debe empeorar de forma medible). | Se corrige el medidor; no se interpretan números ni se optimiza nada todavía. |
| **3. Estimador de proporciones sobre verdad sintética** | Ajustar un conjunto pequeño y declarado de morphs corporales existentes por síntesis: renderizar/proyectar → comparar → corregir → repetir. La función objetivo solo ve imágenes 2D y cámara/pose permitidas, nunca los parámetros verdaderos. | Antes de probar se fija matriz de casos, umbrales y porcentaje. Se valida en vistas/fotogramas retenidos: el modelo recuperado debe aproximarse a la verdad geométrica y a la silueta en holdout. No basta un buen IoU medio si la forma o la coherencia entre vistas falla. | Detenerse tras dos intentos enfocados por la misma causa; registrar la brecha y decidir, sin abrir tres ramas alternativas. |
| **4. Prueba con vídeo real** | Aplicar el motor ya validado sintéticamente a un vídeo local autorizado. Auditar movimiento por fotograma, estimar pose/cámara y proporciones con los fotogramas fiables. | `.blend`/`.glb` derivado del modelo base con las proporciones estimadas y rig/UV/morphs conservados; errores y overlays por fotograma; validación en fotogramas retenidos; límites e incertidumbre visibles. Si la evidencia no alcanza, estado INSUFICIENTE motivado. | No se fuerza un resultado; se conserva el banco sintético y se decide si falta otra fuente de vídeo o más vistas. |
| **5. Integración nativa del motor** | Una pantalla local «Generar desde vídeo»: elegir archivo, progreso, resultados, overlays, aplicar/save/reopen/export. | Prueba de usuario dentro de `AvatarTrainingSuite.exe` con clic real, estado observable y persistencia. Que el módulo funcione solo por consola no es producto suficiente. | Se integra antes de añadir otra función. |
| **6. Continuar el generador** | Una vez validado el motor, retomar cuerpo editable, apariencia, armario, pose y exportación como capacidades del personaje. | Flujo completo de usuario con el modelo ajustado por vídeo. | Cada capacidad conserva su propia prueba y puerta; no se abre por inercia. |

La Parte 0 es inmediata. Cada parte termina con evidencia y visto bueno antes de
abrir la siguiente.

## 6. Reglas para no volver al bucle anterior

1. **Una sola dirección:** el motor de proporciones por cotejo 3D↔2D. No se
   añade otra herramienta de escultura o de volumen si no es necesaria para
   esta tubería.
2. **Verdad antes que impresión:** primero contra verdad sintética conocida;
   después contra vídeo real. No se promedia silueta con anatomía ni se
   confunde IoU con proporciones recuperadas.
3. **Sujeto correcto:** en el banco sintético, 3D y referencias 2D son del
   mismo modelo, misma pose y misma cámara; en el vídeo real, el modelo 3D se
   ajusta a lo observado y se comprueba en retención.
4. **No alucinar profundidad:** si una proporción no se observa en los
   fotogramas fiables, queda sin determinar. No se inventan zonas ocultas.
5. **No esculpir a mano ni acumular dosis:** se modifican parámetros/morphs
   declarados del modelo; toda intervención es reversible y auditable.
6. **Un objetivo por pasada**, con casos y denominador escritos antes de
   probar. Si el resultado no llega o no avanza tras el límite, se registra y
   se detiene; no se abre otra solución colateral.
7. **La app manda en PRODUCTO:** un avance solo es entregable cuando se puede
   ejercer en la ventana nativa, guardar/reabrir y verificar. Los scripts son
   núcleo de desarrollo hasta entonces.
8. **Hechos antes que documentos:** el inventario y los antiguos estados son
   mapas, no pruebas. Se verifica archivo/SHA/ejecución real.

## 7. Partes 0–2 cerradas; Parte 3 evaluada sin suficiente

La Parte 0 quedó registrada y aprobada por el usuario: se actualizaron los
documentos rectores, se identificó el activo de desarrollo T3 rigado por ruta y
SHA-256 y se congeló la línea de escultura fuera de la ruta crítica. No se tocó
ninguna malla ni se añadió código funcional de la app.

La Parte 1 fue aprobada y ejecutada: el banco sintético de verdad conocida
3D↔2D está en `docs/references/motor_proporciones/benchmark_v01/` (6 estados ×
12 vistas = 72 pares; 36 fit / 36 holdout). La validación previa al cierre dio
**8/8 casos**. El banco conserva la triangulación evaluada real de cada estado;
las 72 siluetas proyectadas tienen IoU medio 0,99682652 y mínimo 0,99647040
frente al alfa del render. El activo T3 no cambió.

La Parte 2 (cotejador cuantitativo) fue aprobada y ejecutada sobre ese banco:
`tools/trazo_proportion_compare.py suite` obtuvo **108/108** casos correctos
(72 positivos, 30 negativos de proporción, 6 de vista/pose), con 0 falsos
positivos, 0 falsos negativos y 0 fallos críticos. Positivos: IoU mínimo
0,99647040, borde mediano máximo 0,0 px, p95 máximo 1,0 px. Negativos: IoU
máximo 0,99176614. T1 queda verificado como instrumento sintético de cotejo.

La Parte 3 (estimador de proporciones, T2) fue aprobada y ejecutada con matriz
predefinida de 6 estados; el resultado fue **4/6 = 66,67 %, NO SUFICIENTE**.
Pasaron S00, S01, S04 y S05; fallaron S02 caderas (error geométrico máximo
18,84 mm; holdout mínimo 0,979021) y S03 piernas (holdout mínimo 0,994204 bajo
el umbral 0,995; su geometría 2,156 mm sí pasaba). No se cambiaron umbrales.
Conforme a la regla de parada, no se abrió el vídeo real ni otra rama
experimental; el seguimiento vive en
[`PROGRESO_MODULOS_APP.md`](PROGRESO_MODULOS_APP.md).

**Decisión del usuario:** después de elegir A para el prototipo concreto,
precisó: «hay que tomar en cuenta que necesitamos un estimador con mejores
capacidades». Por tanto A cierra **T2 v1** y su optimizador; no cierra el
objetivo de estimación. T2 v2 parte de requisitos de capacidades superiores y
de un diagnóstico nuevo, no de repetir el Powell anterior. La Parte 4 sigue en
pausa.
