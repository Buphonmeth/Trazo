/**
 * @file method.c
 * @brief Textos del método y notas de referencia.
 */
#include "method.h"

#include "figure.h"

static const Lesson LESSONS[] = {
    {
        "La línea de acción",
        "GESTO · 1",
        "Todo personaje empieza con una sola curva: la intención del cuerpo "
        "antes de la anatomía.",
        "Si empiezas por la silueta, el dibujo se vuelve rígido. La línea de "
        "acción decide hacia dónde se mueve el peso y qué cuenta la pose. En "
        "cómic y manga se lee en menos de un segundo: cázala primero.",
        {"Marca una curva continua de la cabeza al pie de apoyo.",
         "Coloca los hombros y la cadera perpendiculares a esa curva.",
         "Comprueba que la cadera y el hombro se inclinan en sentidos "
         "distintos.",
         "Solo entonces reparte las masas: tórax, pelvis y extremidades."},
        "Hacer una línea recta o muchas líneas sueltas. El gesto es una sola "
        "curva decidida.",
        "Dibuja diez gestos de 20 segundos con el mismo personaje: saltar, "
        "girar, empujar, caer. No dibujes detalles.",
        FIGD_GESTURE,
        ST_AMERICANO,
    },
    {
        "El canon de proporciones",
        "PROPORCIÓN · 2",
        "La cabeza es la unidad de medida. Seis, siete u ocho cabezas cambian "
        "el género y la edad percibida.",
        "El canon no es una regla escolar: es una herramienta para que la "
        "figura se lea como cómic heroico (8), manga juvenil (7) o novela "
        "gráfica naturalista (7,5–8). Decide el canon antes de detallar.",
        {"Dibuja la regla de cabezas al margen: de 6 a 9.",
         "Marca barbilla, hombro, pecho, cintura, cadera y rodilla.",
         "Comprueba que la entrepierna cae a la mitad del alto total.",
         "Ajusta hombros y cadera según el tipo de cuerpo, no al revés."},
        "Medir con la cabeza pequeña y luego agrandarla: todo el cuerpo se "
        "descuadra. Fija el canon desde el primer boceto.",
        "Dibuja el mismo personaje a 6, 7 y 8 cabezas manteniendo el rostro. "
        "Observa qué cambia en la lectura.",
        FIGD_PROPORTION,
        ST_NOVELA,
    },
    {
        "Construir la cabeza",
        "CABEZA · 3",
        "Esfera, planos de la mandíbula y ejes de los rasgos: la cara se "
        "construye, no se copia.",
        "La cabeza es lo primero que mira el lector. Un método estable permite "
        "cambiarla de ángulo sin perder parecido. El círculo de Loomis y la "
        "cruz de ejes son el equivalente a los andamios de un edificio.",
        {"Círculo para el cráneo y cruz vertical/horizontal.",
         "Recorta los planos de la mandíbula y redondea el mentón.",
         "Sitúa ojos en la línea media, nariz a 2/3 y boca a 3/4.",
         "Dibuja orejas entre la línea de ojos y la nariz; luego el pelo por "
         "mechones."},
        "Poner los ojos demasiado altos y el mentón en punta. La frente ocupa "
        "casi la mitad del cráneo.",
        "Dibuja la misma cabeza en frontal, 3/4 y perfil con la cruz de ejes "
        "visible.",
        FIGD_HEAD,
        ST_SHOJO,
    },
    {
        "Ojos que hablan",
        "ROSTRO · 4",
        "El párpado superior es la línea más expresiva del rostro: grosor, "
        "inclinación y apertura cambian la edad y el ánimo.",
        "En manga, el ojo se estiliza hasta casi desaparecer el blanco; en "
        "novela gráfica se mantiene la estructura real. En ambos casos el "
        "lector lee la mirada por la dirección de la pupila y el peso del "
        "párpado.",
        {"Dibuja la almendra y su eje horizontal.",
         "Coloca el iris ligeramente descentrado hacia el foco.",
         "Engrosa el párpado superior y añade una pestaña exterior.",
         "Baja el párpado inferior o súbelo para cerrar la expresión."},
        "Iris pegado al centro y párpados simétricos: mirada de muñeco. "
        "Descentra el iris y rompe la simetría.",
        "Dibuja el mismo ojo en cinco estados: neutro, sorpresa, cansancio, "
        "enojo y coqueteo.",
        FIGD_EYE,
        ST_SHOJO,
    },
    {
        "La expresión completa",
        "ROSTRO · 5",
        "Cejas, párpados y boca trabajan juntos; una sola pieza no hace una "
        "emoción.",
        "El rostro humano combina tres señales: la ceja (intención), el "
        "párpado (apertura) y la boca (tensión). Si las tres dicen lo mismo, "
        "la emoción se lee incluso en silueta.",
        {"Elige la emoción y escribe qué hace cada ceja.",
         "Ajusta la apertura de los ojos, no solo el tamaño.",
         "Decide la boca: comisuras, dientes o labios.",
         "Comprueba la expresión a tamaño miniatura."},
        "Sonreír con los ojos tristes. La boca y la mirada deben contar la "
        "misma historia.",
        "Dibuja una cuadrícula de cuatro emociones y tápala: ¿se reconocen sin "
        "texto?",
        FIGD_EXPR,
        ST_SHONEN,
    },
    {
        "Manos que sostienen",
        "ANATOMÍA · 6",
        "La mano es una caja con cuatro cilindros y un pulgar: simplifícala "
        "antes de dibujar dedos.",
        "Las manos cuentan la acción y la tensión. En cómic se exageran las "
        "articulaciones y el nudillo; en manga se alargan los dedos. Sin "
        "construcción, se convierten en un racimo de salchichas.",
        {"Caja de la palma y muñeca.",
         "Cuatro cilindros con dos falanges visibles.",
         "Pulgar como un cilindro opuesto, no paralelo.",
         "Entinta solo el contorno y dos o tres pliegues."},
        "Dibujar cinco dedos del mismo grosor y largo. El meñique es más "
        "corto y el pulgar nace más abajo.",
        "Dibuja la mano cerrada, señalando y sosteniendo un lápiz, en tres "
        "ángulos.",
        FIGD_HAND,
        ST_NOVELA,
    },
    {
        "Entintado y peso de línea",
        "TINTA · 7",
        "La línea no tiene un solo grosor: engorda en la sombra, en el apoyo y "
        "en el contorno exterior.",
        "El entintado ordena la lectura. Un contorno uniforme aplana la figura; "
        "variar el peso separa planos y dirige la mirada. El cómic americano "
        "carga la tinta; el manga la afina y usa tramas.",
        {"Entinta primero el contorno exterior con grosor medio.",
         "Engrosa el lado en sombra y los apoyos.",
         "Perfila los detalles internos: pliegues, pelo y cara.",
         "Deja respirar el blanco: no todo lleva línea."},
        "Mismo grosor en todo el dibujo. El ojo no sabe qué mirar primero.",
        "Entinta la misma figura tres veces: limpia, áspera y pesada. Compara "
        "la lectura.",
        FIGD_INK,
        ST_AMERICANO,
    },
    {
        "Sombra y trama",
        "VALOR · 8",
        "Elige un solo foco de luz y dos valores: base y sombra. La trama "
        "aparece solo en el tercer valor.",
        "La sombra explica el volumen y el material. El cel-shading del cómic "
        "usa bordes duros; la hachura de la novela gráfica modela con líneas; "
        "la trama del manga imita el gris de imprenta.",
        {"Decide la dirección de la luz antes de dibujar la sombra.",
         "Separa base y sombra con un borde limpio.",
         "Reserva la trama para la zona más oscura o para el fondo.",
         "Comprueba la silueta en blanco y negro."},
        "Sombrear con aerógrafo en un dibujo de línea: el volumen se ensucia. "
        "Elige un sistema y respétalo.",
        "Dibuja la misma figura con cel, hachura y trama; compara cuál cuenta "
        "mejor la pose.",
        FIGD_TONE,
        ST_NOVELA,
    },
    {
        "Composición de viñeta",
        "PÁGINA · 9",
        "Una viñeta es una decisión: qué entra, qué se corta y dónde mira el "
        "lector.",
        "El encuadre narrativo importa tanto como la anatomía. El plano "
        "general sitúa; el detalle detiene la lectura; la reacción acerca la "
        "emoción. La página se lee por recorrido, no por cajas.",
        {"Elige qué información necesita el lector en esa viñeta.",
         "Decide plano: general, medio o detalle.",
         "Coloca al personaje fuera del centro y deja aire hacia su mirada.",
         "Corta con el borde: el fuera de campo también narra."},
        "Centrar todo y llenar cada esquina. Sin aire no hay tensión.",
        "Dibuja tres viñetas de la misma escena: plano general, medio y "
        "detalle de las manos.",
        FIGD_PANEL,
        ST_SEINEN,
    },
    {
        "Del boceto a la página",
        "PROCESO · 10",
        "Gesto, maniquí, tinta y color: cuatro pasos que no se saltan.",
        "El proceso separa decisiones. Si mezclas construcción y acabado, "
        "corriges tarde. Trabaja por capas: primero la intención, después la "
        "estructura, luego la línea y al final el valor.",
        {"Gesto: una curva y el peso.",
         "Maniquí: masas y articulaciones.",
         "Tinta: contorno y detalles con peso.",
         "Valor: base, sombra y fondo."},
        "Empezar por la cara y luego inventar el cuerpo. La cabeza se ubica "
        "sobre la estructura, no al revés.",
        "Repite el proceso completo en 15 minutos con un personaje nuevo.",
        FIGD_PROCESS,
        ST_SHONEN,
    },
    {
        "Novela gráfica: la página como unidad",
        "REFERENCIA · A",
        "La novela gráfica hereda del cine y del grabado: pocas viñetas, mucho "
        "silencio y un dibujo que sostiene la lectura larga.",
        "Su lección no es un trazo concreto, sino la economía narrativa: "
        "encuadres que duran, fondos que informan y una línea que aguanta "
        "cien páginas. Autores como Mazzucchelli, Clowes, Moebius u Otomo "
        "trabajan la composición y el valor antes que el detalle.",
        {"Estudia el recorrido de la página antes de mirar el dibujo.",
         "Cuenta cuántas viñetas usan silencio y cuántas diálogo.",
         "Observa cómo el fondo cambia de valor según el momento.",
         "Robar estructura, nunca calco: analiza y dibuja tu propia escena."},
        "Copiar una página panel por panel. Se estudia la decisión, no la "
        "copia.",
        "Analiza una página muda y rehazla con tu personaje en tres viñetas.",
        FIGD_PANEL,
        ST_NOVELA,
    },
    {
        "Manga adulto: anatomía, luz y silencio",
        "REFERENCIA · B",
        "El manga adulto y el gekiga aportan claroscuro, anatomía madura y "
        "encuadres que no temen al silencio. Se estudia su técnica, no su "
        "contenido explícito.",
        "De Tatsumi a Urasawa o Matsumoto, la lección es la densidad: sombras "
        "profundas, cuerpos con peso y una cámara que observa. Este taller "
        "trabaja esas herramientas —hachura, anatomía adulta, luz dura— con "
        "personajes adultos y sin contenido sexual explícito.",
        {"Fija una luz dura y comprueba cómo cambia el volumen.",
         "Estudia la anatomía adulta sin idealizarla.",
         "Usa el negro como masa, no como relleno.",
         "Deja que el silencio de la viñeta también narre."},
        "Confundir técnica adulta con contenido explícito. Aquí se estudia el "
        "oficio: luz, cuerpo y composición.",
        "Dibuja un retrato adulto con una sola fuente de luz y tres valores.",
        FIGD_INK,
        ST_ADULTO,
    },
    {
        "Estudiar sin copiar",
        "REFERENCIA · C",
        "Referenciar es preguntar «¿por qué funciona?»; copiar es responder "
        "«lo pego tal cual».",
        "Todo dibujante aprende de otros. La diferencia está en el método: "
        "analizar proporciones, luz y decisión narrativa, y reconstruir con "
        "tus propias manos. Trazar o calcar una obra ajena no entrena el "
        "criterio y puede vulnerar derechos de autor.",
        {"Elige una obra y escribe tres decisiones que puedas explicar.",
         "Dibuja tu propia escena aplicando esas tres decisiones.",
         "Cambia personaje, encuadre y paleta: debe ser tuya.",
         "Firma y anota qué aprendiste."},
        "Publicar un calco o un derivado reconocible. La referencia se "
        "transforma, no se disfraza.",
        "Crea una ficha de estudio: obra, tres decisiones, tu versión.",
        FIGD_PANEL,
        ST_SEINEN,
    },
    {
        "Línea clara: el contorno constante",
        "REFERENCIA · D",
        "Un solo grosor de línea, color plano y siluetas legibles: la escuela "
        "franco-belga lleva la claridad por delante del detalle.",
        "La línea clara sistematiza el contorno de personajes, objetos y "
        "decorados con la misma pluma. El color es plano y la composición "
        "evita el ruido. Es una lección de legibilidad: si el dibujo se "
        "entiende en pequeño, funciona en grande.",
        {"Elige un solo grosor para todo el contorno.",
         "Separa planos con color, no con línea extra.",
         "Simplifica fondos y repite módulos.",
         "Comprueba la escena reducida a un tercio."},
        "Engordar el contorno en unas zonas y no en otras: rompe la unidad "
        "del sistema.",
        "Dibuja una escena de tres planos con un solo grosor y cuatro colores.",
        FIGD_INK,
        ST_LINEA,
    },
    {
        "Webtoon: lectura vertical",
        "REFERENCIA · E",
        "El formato vertical cambia el ritmo: cada viñeta es un paso de "
        "scroll y el aire también narra.",
        "El webtoon se lee en una tira continua. Eso permite alternar silencio "
        "y diálogo con una cadencia distinta a la página impresa. La línea "
        "fina y el color digital suave mantienen la lectura cómoda en "
        "pantalla.",
        {"Piensa la escena como una tira, no como una página.",
         "Deja un margen generoso entre viñetas.",
         "Usa el ancho completo solo en los momentos clave.",
         "Repite el color de fondo para dar continuidad."},
        "Llenar cada centímetro: en vertical, el vacío es respiración.",
        "Convierte una página de tres viñetas en una tira vertical de cinco "
        "pasos.",
        FIGD_PANEL,
        ST_WEBTOON,
    },
    {
        "Pliegues y gravedad",
        "ROPA · 11",
        "La tela cae desde los puntos de tensión: hombro, codo, cintura y "
        "rodilla. Un pliegue explica el cuerpo que hay debajo.",
        "No se dibujan todos los pliegues: se eligen los que describen el "
        "volumen y el movimiento. La gravedad tira hacia abajo; la tensión "
        "forma diagonales; el grosor de la tela decide cuántos pliegues "
        "aparecen.",
        {"Marca los puntos de tensión de la prenda.",
         "Dibuja primero los pliegues largos de gravedad.",
         "Añade dos o tres pliegues de compresión.",
         "Entinta solo los que explican la forma."},
        "Rellenar la ropa de arrugas sin dirección: el cuerpo desaparece.",
        "Dibuja el mismo abrigo con el brazo caído y con el brazo levantado.",
        FIGD_FOLDS,
        ST_NOVELA,
    },
    {
        "La figura bajo la ropa",
        "ESTUDIO · 12",
        "Antes de vestir, entiende el volumen: la prenda base histórica "
        "muestra dónde cae la cintura, la cadera y el pecho.",
        "Las prendas base —camisa, corsé, combinación, faja— son documentos de "
        "sastrería: explican cómo se construye la silueta de cada época. En "
        "Trazo se dibujan opacas y completas, como capa de estudio, para leer "
        "la anatomía debajo del vestuario sin contenido explícito.",
        {"Activa una base en Ropa y observa los hitos del cuerpo.",
         "Compara la base con la prenda exterior.",
         "Ajusta cintura, cadera y pecho para que la ropa caiga.",
         "Vuelve a la prenda y corrige los pliegues que marcan el cuerpo."},
        "Dibujar la ropa como una bolsa: sin cintura ni cadera, el cuerpo "
        "desaparece.",
        "Dibuja el mismo personaje con base 1900, 1950 y actual; compara la "
        "silueta.",
        FIGD_BASE,
        ST_NOVELA,
    },
    {
        "El volumen de la pose: método Brunet",
        "POSE · 13",
        "Cuatro colores para leer una pose: azul para las cajas de torso, "
        "cadera y pies; rojo para columna y articulaciones; verde para el "
        "volumen de brazos y piernas; amarillo para la cabeza Loomis.",
        "El método construye la pose como un maniquí de cajas y volúmenes antes "
        "de dibujar la silueta. La caja torácica y la pelvis se inclinan y "
        "rotan entre sí; la columna las une; los cilindros de brazos y piernas "
        "salen de las articulaciones; la cabeza se resuelve con círculo, cruz "
        "y mandíbula. En Foto, el esquema se superpone a cualquier imagen "
        "para leer el volumen antes de aplicar la pose.",
        {"Marca la caja del torso y la de la cadera en azul.",
         "Une las cajas con la columna roja y sitúa las articulaciones.",
         "Dibuja brazos y piernas como cilindros verdes.",
         "Resuelve la cabeza con el círculo y la cruz amarillos."},
        "Copiar el contorno sin entender las cajas: el escorzo se vuelve "
        "plano.",
        "Analiza una foto con el esquema Brunet y vuelve a dibujar la pose "
        "solo con cajas y volúmenes.",
        FIGD_PROCESS,
        ST_NOVELA,
    },
};

int method_count(void) { return (int)(sizeof(LESSONS) / sizeof(LESSONS[0])); }

const Lesson *method_at(int index) {
    if (index < 0 || index >= method_count()) return &LESSONS[0];
    return &LESSONS[index];
}
