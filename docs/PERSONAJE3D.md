# Revisión de Personaje-3d-main

Proyecto Android Kotlin/Compose revisado en
`Personaje-3d-main/Personaje-3d-main`. Su pieza aprovechable es
`engine3d/AnatomicalHumanBuilder.kt` (73 KB): un generador procedural de malla
humana continua, con skinning LBS, músculos, cara, orejas, manos con pulgares,
pies y 17 articulaciones.

## Lo que se reutilizó

1. **Modelo de proporciones** (`BodyProportions`): 11 parámetros numéricos
   independientes — altura, cabeza, hombros, profundidad de pecho, cintura,
   cadera, largo y grosor de brazos, largo y grosor de piernas y definición
   muscular. Más los estilos MANNEQUIN, ATHLETIC, SLENDER y HEROIC.
2. **Curva femenina**: el builder calcula `hipToShoulder` y una máscara
   `feminineCurve` para dar silueta de caderas/cintura. Se tomó como idea para
   las variantes MPFB Esbelta/Natural/Curva/Robusta.
3. **Poses**: `PosePresets.kt` contiene rotaciones articulares (A-pose, walking,
   contrapposto, heroic, running…). Es directamente portable.
4. **Exportación OBJ**: `ObjExporter.kt` usa `HumanRig` y escribe grupos,
   vértices, normales y caras.

Para comprobarlo se portó el builder a JVM de escritorio:

- `tools/personaje3d_port/` contiene copias de `AnatomicalHumanBuilder.kt`,
  `HumanRig.kt`, `ObjExporter.kt`, `MeshPrimitives.kt`, `PosePresets.kt`.
- `Models.kt` es un subconjunto mínimo de los modelos sin Firebase.
- `android/opengl/Matrix.kt` es un stub de las operaciones 4×4 que necesitaba
  el builder para correr fuera de Android.
- Se compiló con el `kotlinc` instalado con Android Studio y el JBR de Android
  Studio (Java 25).
- `Runner.kt` generó cinco OBJ en `build/personaje3d/`: cuatro variantes en
  A-pose y una caminando.

`tools/blender_personaje_import.py` importa esos OBJ en Blender y los
renderiza con Cycles. La prueba está en `app/src/main/assets/anatomia/p3d_natural.png`.

## Hallazgo de calidad

El builder sí produce una malla 3D paramétrica real, pero **en su estado actual
el resultado se ve peor que MPFB**: cuello facetado, hombros con costuras
triangulares, rostro muy esquemático y pies/piernas toscos. La unión de las
partes y el acabado no alcanzan el render MPFB. Por eso:

- **se mantiene MPFB** como base visual de la app y sus cuatro variantes como
  las variantes mostradas en Validación anatómica;
- el OBJ del builder **no sustituye** la malla MPFB;
- sí se aprovechan el modelo de parámetros, las poses, el exportador y la idea
  de curvatura femenina.

## Lo que no se portó

- `HumanRenderer.kt` y `HumanGlSurfaceView`: OpenGL ES 2.0 de Android; no
  corren en Win32 C.
- Compose (`StudioScreen`, paneles de proporciones/poses).
- Firebase/Firestore y proyectos (`ProjectsSheet`, `LocalProjectStore`).

## Ruta que habilita

El modelo de `BodyProportions` es la mejor referencia para transformar los
sliders de la app en morphs de MPFB: altura, cabeza, hombros, pecho, cintura,
cadera, brazos y piernas. El siguiente paso es mapear esos 11 parámetros a los
targets de MPFB y renderizar bajo demanda; las poses de `PosePresets` ya se
pueden aplicar al rig de MPFB cuando se le añada armature.

Los archivos de este port son experimentales y no se compilan con la app; no
se distribuyen en `dist/` salvo como fuente dentro del ZIP.
