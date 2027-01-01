# Alcance del producto — Trazo / Avatar Training Suite

## Revisión vigente 2026-12-23 — el núcleo es el motor de proporciones 3D↔2D

El usuario aprobó que el proyecto se base en el **cotejo del modelo 3D con su
retícula contra referencias 2D** y que, tras validarlo con verdad sintética, use
un vídeo para estimar proporciones y producir una variante 3D rigada del modelo
base. El plan por partes está en
[`PLAN_INICIAL_MOTOR_PROPORCIONES.md`](PLAN_INICIAL_MOTOR_PROPORCIONES.md) y
la cola vigente al inicio de [`ORDEN_HERRAMIENTAS.md`](ORDEN_HERRAMIENTAS.md).

- El objetivo final sigue siendo un **generador de personajes editables,
  vestibles, persistentes y exportables**.
- La base de trabajo del motor es
  `assets/models/base_t3/trazo_base_t3_v01_rigged.blend` (SHA-256
  `d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6`), un
  **activo de desarrollo NO APROBADO**. El usuario autorizó expresamente su uso
  en desarrollo con ese aviso; `measurement_fit=false`, R1–R6 no validados, R7
  0/368233. No se presenta como base final aprobada.
- La investigación de escultura/relieves/volumen SDF y R6/R7 queda **congelada
  fuera de la ruta crítica**, conservada como laboratorio. El generador ya no
  depende de terminarla antes de construir el motor.
- Las demás reglas éticas, de preservar originales, de evidencia y de no
  declarar aprobado lo no aprobado siguen vigentes.

Lo que sigue es el **antecedente de alcance al 2026-12-21**. Las frases que
presentan la línea anatómica como ruta principal obligatoria o que prohíben
toda pantalla de desarrollo con base no validada se leen con la excepción
explícita anterior. El historial se conserva íntegro.

**Antecedente 2026-12-21 (segunda corrección).** El proyecto tiene dos capas
inseparables. No son objetivos rivales:

1. **Producto:** generador de personajes editables y vestibles a gusto.
2. **Activo base:** construir una **base anatómica femenina completa y
   reutilizable**, que es el cuerpo sobre el que se crean nuestros personajes.

El relieve, el hull y las marcas de las referencias de la elfa son **trabajo
activo y necesario** para completar esa base femenina. No son el personaje final
ni el producto entero, pero tampoco están fuera de alcance.

## Flujo real del proyecto

**Referencias → forma y medidas anatómicas (relieve/hull/marcas) → base femenina
completa, editable y reutilizable → integración en el generador → el usuario crea,
cambia cuerpo/apariencia, viste, posa, guarda, reabre y exporta.**

La línea de anatomía es **I+D de activo base**. Su salida debe poder usarse en
el generador. El producto es la experiencia editable y de vestido; no se sustituye
por un render ni por una persistente investigación sin entrega integrada.

## Principio de avance: los detalles son información; las marcas 2D son prioridad

**Cuantos más detalles reales tenga el modelo, más fácil es avanzar.** Cada marca,
pliegue, ombligo, línea del abdomen, mancha, cambio de contorno o detalle de
superficie que se incorpora a la malla da una referencia medible para comprobar
forma, iluminación, textura y correspondencia entre vistas. Un modelo vacío o
genérico obliga a adivinar; uno con detalles reales permite comparar y corregir.

Por tanto, en la línea de base anatómica:

- **aplicar todas las marcas 2D a la malla es prioridad operativa**, no un
  acabado cosmético ni una fase que se pueda posponer indefinidamente;
- se aplican **todas**, empezando por conservar sin excepción todas las marcas de
  la zona inferior (R7) y las demás marcas visibles de las referencias 2D;
- las marcas se usan para modificar la malla o su UV real, no para una lista
  aparte ni para una superposición de pantalla;
- no se filtran por contraste, tamaño, zona o criterio propio; no se descartan
  sombras, pliegues ni pelo;
- una pasada de base anatómica debe declarar el inventario de marcas 2D y cuántas
  quedan aplicadas; si quedan pendientes, debe justificarlo y dejarlo como
  siguiente acción prioritaria;
- primero se necesita la alineación geométrica mínima para que las marcas caigan
  en su sitio, pero una vez alcanzada esa alineación no se posponen las marcas
  por tareas de pulido que no añaden información.

## Qué es el producto

Trazo es un **generador de personajes editables para cómic, manga y novela
gráfica**. El usuario crea un personaje propio, lo ajusta por partes y lo viste
a su gusto. Debe poder:

1. crear un personaje nuevo (o partir de una galería/aleatorio);
2. cambiar el cuerpo de forma controlada y guardar los cambios;
3. cambiar cara, ojos, piel y pelo;
4. vestirlo con prendas combinables: prenda superior, inferior, exterior, calzado,
   accesorios y colores;
5. cambiar la pose y ver cómo la ropa sigue al cuerpo;
6. guardar el personaje, reabrirlo y seguir editando sin perder nada;
7. exportar el personaje (ficha PNG y un activo 3D utilizable) con sus texturas,
   malla y ropa elegidas.

## Base anatómica femenina: línea activa

La base no es «la elfa» como personaje final: es un **cuerpo femenino adulto
completo** que servirá para muchos personajes. Las referencias de la elfa aportan
la información necesaria para su forma, volumen y detalles.

### Papel de cada referencia

- **Video de giro y referencias vestidas (tres vistas, azul, rosa):** forma,
  proporciones, perfil, volumen 3D y apariencia de la base.
- **Ocho poses sin ropa:** solo para obtener los **detalles anatómicos
  faltantes/tapados por la ropa**; no son plantilla de reconstrucción 3D por sí
  solas (sección 5 del protocolo).
- **Relieves, hulls y texturas experimentales:** sirven para llevar esa anatomía
  a una base femenina completa; se validan con la app y se integran como activo.
  No se presentan como personaje final ni se descartan por ser «de referencia».

### Criterios de la base femenina completa

- malla adulta completa y coherente, con topología útil, no un muñeco de silueta
  sin anatomía;
- busto, torso, cintura, caderas, glúteos, piernas, brazos, cuello/cabeza y
  superficies necesarias para vestir y posar;
- morfos/parámetros que el generador pueda editar y guardar;
- las marcas anatómicas solicitadas, incluidas las de debajo de los senos, se
  conservan y se usan para modificar la malla; no se filtran ni se borran;
- textura/superficies de piel y detalles completos donde corresponda;
- el activo queda integrado y disponible como base para crear personajes, con
  ficha técnica y pruebas de uso.

R1–R7 son **restricciones de esta línea de referencia anatómica** mientras se
construye la base; no obligan a que todo personaje final conserve exactamente
esas proporciones, porque serán editables. No se permite sacrificar los rasgos
para bajar un número.

## Qué NO es

- No es **únicamente** reconstruir la elfa como personaje final.
- No es un clonador fotorrealista de una persona real ni un sistema de deepfake.
- No es una app de retoque fotográfico.
- No es aceptable abandonar el relieve/hull/marcas como si sobraran: son la vía
  de I+D del activo anatómico base.
- No es aceptable quedarse eternamente en la investigación anatómica sin
  convertirla en un activo que el generador use y el usuario pueda editar.

## Criterio de éxito del producto

Un usuario puede completar esta secuencia dentro de la app:

**Nuevo personaje → editar cuerpo → elegir cara, pelo y piel → vestir con una
prenda superior, una inferior y calzado → cambiar la pose → guardar → cerrar →
reabrir → comprobar que cuerpo, ropa, colores y pose siguen igual → exportar
GLB/GLTF (o el formato 3D que se apruebe) y PNG → abrir el export y comprobar
que malla, rig, texturas y ropa están todas.**

Criterios mínimos:

- cambiar un parámetro no altera zonas no relacionadas y se refleja en la vista
  previa y en el export;
- la ropa sigue el cuerpo y la pose, sin atravesar piel ni quedar flotando;
- el guardado/reabrir conserva todas las decisiones;
- el export se puede abrir en otro programa y contiene todos sus recursos;
- existe prueba automatizada de ese recorrido, no solo capturas o documentación;
- el usuario es quien aprueba el resultado del producto.

## Evidencia y puerta de alcance

Toda pasada debe declarar su capa y destino para no volver a desviarse:

- **`PRODUCTO`:** historia de usuario del generador, entrega y prueba de punta a
  punta en la app.
- **`BASE_ANATOMICA`:** activo/anatomía femenina que mejora la base, con
  descripción de cómo se integra en el generador y qué queda reutilizable. Debe
  declarar si la pasada deja malla, morfos, textura, marcas o base utilizable.

Ambas capas son legítimas y necesarias. La puerta no bloquea el hull, relieve o
marcas; bloquea que se pierda el objetivo: una pasada debe avanzar **la base
femenina reutilizable** o **la experiencia editable del generador**. Si no encaja
en ninguna, hay que parar y pedir decisión.

## Estado de partida (no aprobado)

- Mejor geometría de hull de referencia: `video_hull_frame0_remesh_v2_candidate.blend`
  (54 152 vértices; silueta 3 vistas: 0,9825 / 0,9848 / 0,9802). Es un envoltorio
  de silueta, aún sin anatomía fina, textura ni marcas.
- Hay relieves 2.5D y texturas de referencia que fallaron al girar; son
  experimentos, no base completa.
- MPFB realista y VRM anime/cómic son laboratorios de cuerpo/vestido parciales.
- Existe una prueba `TEST_ONLY` exitosa de transferencia UV de marcas inferiores;
  falta aplicarlas a una malla 3D válida de la base femenina.

## Decisión pendiente más importante

Para el primer MVP hay que escoger la representación canónica de la base femenina
—MPFB realista editable, VRM anime/cómic o la base nueva derivada de la línea
anatómica— y conectar el activo base al sistema de personajes, vestuario y
export. La elección se registra en `PLAN_PRODUCTO.md` y `ESTADO_ACTUAL.md`.
