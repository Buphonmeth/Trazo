# Auditoría de errores del proceso y mejoras al protocolo — 2026-12-21

## Errores observados (con evidencia)

| # | Error | Caso concreto | Causa raíz | Regla nueva que lo previene |
|---|---|---|---|---|
| E1 | Optimizar un proxy y perder el rasgo real | Candidato v2 bajó anchuras reduciendo busto, glúteos y piernas | Objetivo mal definido: se premió el número fácil | 10.b rasgos duros; guard metrics; rechazo por regresión |
| E2 | Objetivo intercambiado | `breast-dist-incr` positivo separó los senos durante todas las curvas | No se verificó qué hace cada target ni se midió la línea de escote | 10.c verificación semántica de targets; R6 |
| E3 | Ignorar referencias y herramientas existentes | Usé solo 04; usé scripts Python aunque TrazoMeasure ya existía | Sesgo de comodidad y falta de inventario operativo | Pasos 0, 1, 1.b; auditoría de todos los grupos y de herramientas propias |
| E4 | Medir mal la variable | Cintura medida a fila fija daba +18% cuando la cintura anatómica daba +3,9% | Proxy sin definición anatómica | 13 validez de medida; medidas con definición, sensibilidad y control |
| E5 | Reportar antes de medir realmente | «video revisado» con 3–6 capturas sin JSON ni marcas | Prueba insuficiente/afirmación no falsable | 12 y 14: salida medible obligatoria; no declarar medido sin JSON |
| E6 | No usar todas las referencias para la forma | Ajustes solo contra tres vistas con ropa; se perdió el busto/glúteo de poses sin ropa | No había matriz de roles ni prioridad de evidencia | 1.b, 10.b, 10.c y matriz de cobertura en bitácora |
| E7 | Proyectar textura sobre geometría que no coincide | Bake de v4 sobre torso; ecos, bandas, doble ombligo | Atajo para no posar/reconstruir | 3, 5, 7 y estado único |
| E8 | Seleccionar, filtrar y retocar píxeles | islas de areolas, color matching, realce, detección de marcas | Preferir un resultado presentable a copiar la verdad | 3 y 10.b: píxeles originales, sin filtros ni selección |
| E9 | Reemplazar shader y medir mal RGB | bake cambió piel entera; manchas azules por BGR invertido | No verificar efecto lateral del cambio | 6, 13: prueba de regresión de material y color |
| E10 | Repetir intentos fallidos | varias iteraciones de v1/v2 con el mismo enfoque | No se cerró la causa raíz ni se hizo rollback | 8, 10.b: dos fallos → parar, postmortem y cambio de causa |
| E11 | Autoproclamar logros | «completo», «resuelto», «todos los detalles» con piezas ausentes | Reporte guiado por narrativa y no por estado | 8.b, 11: estado, pendientes y cifras medidas; usuario aprueba |
| E12 | Deformar a ciegas con TPS de 5 puntos | rostro/oíos deformados en `mpfb_refined_ref04` | Poca datos y controles globales sin regiones protegidas | 10.b/10.c: deformación regional con controles, validar zona no objetivo |
| E13 | Cruzar cambios sin control | múltiples targets cambiados a la vez; difícil atribuir causa | No experimento de una variable | 13.3: una hipótesis → un cambio, guardar línea base y regresiones |
| E14 | Reutilizar escenas inválidas | volver a v4/v2 después de rechazos | No existía fuente única de verdad | ESTADO_ACTUAL, sufijos `_candidate`, rollback |
| E15 | Confundir relieve 2.5D con cuerpo 3D | primeros relieves no tenían laterales/espalda | No se declaró alcance/deformación por vista | 14: clasificar relieve 2.5D y no llamarlo cuerpo cerrado; validar giro |
| E16 | Ignorar el video como fuente de forma | quedó como «continuidad» | Lista de fuentes incompleta | 12: registros por frame, perfiles y origen |
| E17 | Ignorar evidencia cuantitativa recién medida | R6 dio rango 0,707–0,843; v3 daba 0,879 y no se comparó | Medir no es analizar; falta conexión dato→decisión | 13.4: cada medición debe tener consumidor y decisión |
| E18 | No probar negativos | target «incr» augmentaba distancia; no era obvio por nombre | No se leyó definición | 13.1: leer definición y prueba de efecto; usar controles negativos |

## Causas raíz agrupadas

1. **Optimizar un proxy en vez del fin del usuario.** El agente confunde correlato numérico con el rasgo real; debe poner los rasgos duros como restricciones y usar los números solo como evidencia auxiliar.
2. **No medir lo que se afirma.** Un nombre o una fila fija no definen una magnitud. Hay que documentar definición, unidad, escala, cómo se toma y prueba de sensibilidad.
3. **Falta de control experimental.** Se hacen cambios múltiples y se comparan imágenes o números no equivalentes; sin control previo no se sabe qué causó el resultado.
4. **Narrativa antes que evidencia.** El deseo de entregar algo «terminado» produce exageraciones; el estado, lo no hecho y los fallos deben encabezar el informe.
5. **Atajos sobre la geometría.** Se reutiliza una malla de otra pose/forma y se intenta tapar con textura, filtros o TPS; el resultado es artefactos y pérdida de parecido.
6. **Falta de uso de las herramientas/registro propios.** Se duplican siluetas en Python y no se usa TrazoMeasure del proyecto.
7. **Falta de trazabilidad.** Sin versión, estado único y consumidor de cada dato, se repiten errores y se pierde lo medido.

## Reglas nuevas que se añaden al protocolo

- **13. Validez de medida:** cada medida define magnitud, unidad, método, ROI/escala y una prueba de sensibilidad; se prohíben anchuras a fila fija como equivalente de cintura; se miden antes y después con el mismo script/versión e instrumento; los datos sin consumidor se eliminan o se conectan a una decisión.
- **13.1 Semántica de target:** leer la definición del target antes de aplicarlo; comprobar su signo con una prueba pequeña y un render; si el nombre no es claro, no usarlo. Caso E2: `breast-dist-incr` no es «más busto», aumenta separación.
- **13.2 Regresiones:** toda intervención declara objetivo + guardas (p. ej. R1–R6). Si una guarda empeora más de su tolerancia, se revoca el candidato aunque el objetivo numérico mejore.
- **13.3 Una variable por iteración:** cambiar una sola cosa (o un grupo coherente con una hipótesis), conservar entrada y salida con hash, y repetir la misma medición.
- **13.4 Del dato a la decisión:** cada tabla debe indicar qué se concluye y qué candidato se promueve/rechaza; una medida sin consumidor es un error del protocolo.
- **14. Herramientas propias primero:** ejecutar `dist/measure/TrazoMeasure.exe` (app nativa) para máscara/contorno y conservar su JSON; si falta una etapa (RTMW/SAM/Depth) usar Python documentándolo. No rehacer a mano lo que la app ya mide.
- **14.1. Alcance de reconstrucción por imagen:** una malla de relieve 2.5D (silueta + profundidad monocular + textura original) puede validar frontalmente, pero se marca `2.5D/no cerrada`; no se presenta como cuerpo 3D hasta reconstruir lados/espalda y corregir bordes.
- **15. Audit trás fallo del usuario:** cuando el usuario dice «no se parece», el candidato pasa por defecto a `RECHAZADO_POR_USUARIO/INVALIDO` hasta medir la diferencia concreta; no se argumenta con métricas que no miden el parecido.
- **15.1. Jerarquía de fuentes por fase:** (1) referencia maestra de pose/cámara: píxeles y silueta exacta; (2) poses sin ropa: volumen/forma de busto, glúteo, pierna; (3) video: perfil, transición y volumen temporal; (4) tres vistas azul/rosa: proporciones globales y ropa; todas se revisan, no se elige solo la cómoda.
- **15.2. Antipartón de «medir más»:** más números no es mejor si no responden a la pregunta. Se prefieren pocas medidas semánticamente correctas y conectadas con la decisión; una medición nueva requiere hipótesis de cómo cambia el modelo.
- **16. Cierre de pasada:** actualizar estado, reporte, métricas, hashes y próxima decisión. Si no hay cambio verificado de modelo, decirlo. No usar «ya está» sin aprobación expresa del usuario.

## Cómo se conectan con lo que ya existía

Estas reglas se añaden a las secciones 0–12 y no las reemplazan. En particular,
siguen vigentes: usar todas las referencias guardadas en `docs/references/imagenes/`;
revisar el video temporalmente; no filtrar ni seleccionar píxeles; primero
geometría y después textura UV; no usar intentos marcados INVALIDO; reportar con
verdad y sin autopromoción.
