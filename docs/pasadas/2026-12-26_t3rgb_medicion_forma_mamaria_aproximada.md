# Reporte — 2026-12-26 — Medición aproximada de forma mamaria desde fotos aportadas

## COMPROBACIÓN DE ALCANCE
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — medición de proporciones del busto para edición futura.
- **Fase del PLAN_PRODUCTO:** `3`.
- **Historia de usuario / objetivo anatómico:** el usuario pidió generar una medición de forma mamaria aproximada usando las fotos que aportó. Es medición geométrica 2D para una futura propuesta; no copia textura ni aplica dosis.
- **Entrega verificable:** herramienta reproducible `tools/trazo_forma_mamas_perfil.py`;JSON de medida en `docs/references/motor_proporciones/t3_rgb_v2/forward_senos/MEDICION_FORMA_MAMARIA_APROX.json`;anclas RTMW y censo privados sólo en build;reporte. No se afirma integración nativa ni precisión clínica.
- **Prueba de aceptación:** FM-1 fuente y separación privada;FM-2 contorno/anclas;FM-3 cocientes de forma;FM-4 reproducibilidad y límites;FM-5 docs. Se define ≥4/5 técnico y ningún resultado se declara validación anatómica. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Prueba en la app nativa:** no aplica a esta pasada de medición externa;no se modificó interfaz,estado ni modelo. Resultado de producto: `PROTOTIPO_EXTERNO_NO_INTEGRADO / NO_SUFICIENTE_PRODUCTO`;se requiere integrar y probar clic/persistencia en pasada posterior.
- **Método de medición de precisión:** máscara por diferencia con fondo,componente mayor,cierre3×3;frontera anterior máxima por fila;mediana móvil5;anclas RTMW;ROI y puntos definidos en código;cocientes adimensionales. Es perfil visible 2D,no profundidad ni verdad 3D;se reporta fiabilidad cualitativa y no se usa para desbloquear gates.
- **Medidas de la base:** T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233. La base técnica no se presenta como personaje aprobado ni se desbloquea UI por esta medición.
- **Porcentaje esperado y fallos críticos:**4/5 técnico y ningún resultado se declara validación;fallo si no es reproducible o se confunde 2D con 3D. 
- **¿Usa relieve/hull/marcas de la elfa?** No. **Marcas2D:** no se tocan;R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea
`MEDICION_FORMA_MAMARIA_2D_APROX_GENERADA_NO_CALIBRADA_NO_APLICADA / PROTOTIPO_EXTERNO`

## Verificación
- [x] FM-1:se usaron las dos fotos privadas aportadas por usuario:frontal JPEG512×768 SHA`14ff3285…1cfb` (ya usada por canal frontal) y tríptico JPEG1280×720 SHA`1968e87c…14b3`. Tríptico separado en build privado en paneles de426/427 px;se usó lateral izquierdo PNG426×720 SHA`edf1b9fb…9bcb`;no se copiaron imágenes explícitas a docs públicos. Fondo medido mediana primeras40 filas≈[36,36,34];máscara diferencia>22,cierre3×3,componente mayor87463px. Se usó sólo la silueta lateral y anclas;no el panel trasero ni el tres cuartos.
- [x] FM-2:RTMW Wholebody local sobre lateral:1det,elegida score medio`0.5990`;hombros y190.23/181.45,caderas472.71/469.21→y medio hombro185.839,hip470.960,largo torsal ancla**285.120px**. Frontal RTMW1det score? y hombros187.62→largo246.834px:escala lateral no se asume igual (285.12/246.83),cada vista se normaliza por su torso. Frontera anterior suavizada mediana5px:ápice meseta y276–280,x303→centro y278. Polo superior provisional y238,x269 (ventana geométrica .14×torso sobre ápice;NO landmark anatómico). Pliegue inferior y316,x261 (mínimo contorno tras ápice). Cuerda entre extremos y proyección perpendicular x−base.
- [x] FM-3:proyección máxima**38.308px**→0.13436 del torso;relieve vertical**78px**→0.27357. Polo superior**40px**(0.14029 torso),inferior**38px**(0.13328),razón inferior/superior**0.95**,ápice en relieve**0.5128** (casi mitad,ligeramente bajo). Área proyección superior1027.1px²,inferior1275.0px²→fracciones**0.4462 / 0.5538**. Inclinaciones promedio dx/dy superior0.85,inferior-1.1053. Lectura aproximada:perfil redondeado,ápice cerca del medio,discreto predominio de área en polo inferior. No es clasificación clínica.
- [x] FM-4:`tools/trazo_forma_mamas_perfil.py` SHA`7ae0951eee69911bc41bce31926fabe6e65b5fe7689b6eef25f4a7fa5fb40669` creado y ejecutado dos veces sobre mismas entradas,en dos salidas;ambas SHA256`e740ca0e8591c2b733ddecb3cc539bf8293afa404d9c9e6d0e70613e1cdeb68f`→reproducible byte a byte. JSON público`docs/references/motor_proporciones/t3_rgb_v2/forward_senos/MEDICION_FORMA_MAMARIA_APROX.json` guarda trazabilidad,valores y confianza. Anclas originales RTMW privadas en`build/pruebas_multivista/privadas/rtmw_*.json`. 
- [x] FM-5:se mantiene`aplicada=False` y controles sin cambios;medición es prototipo externo CLI no integrada. No se midió precisión contra verdad3D/calibración;score lateral.599,foto única,ángulo del panel quizá no90°,polo superior heurístico,máscara sensible a luz/sombras. El JSON frontal conserva ancho crudo.834001 pero normalizado objetivo.775776 está saturado(over calibración elegibilidad.60);no interpretarlo como tamaño exacto. Próximo paso:calibrar salidas de perfil con renders laterales OFAT del T3 usando el morph mamario y resolver una propuesta lateral;no hay aún AFC validada ni dosis mamaria nueva. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.

## Resultado y decisión
- **Técnico:**5/5 reproducción; **Producto nativo:**NO integrado,`PROTOTIPO_EXTERNO_NO_INTEGRADO / NO_SUFICIENTE_PRODUCTO`. **Estado:**`MEDICION_FORMA_MAMARIA_2D_APROX_GENERADA / NO_CALIBRADA / NO_APLICADA`.
- **Logrado:**medida lateral aproximada reproducible con proyección,extensión vertical,posición del ápice y distribución de área entre polos. Sin cambios de malla,sliders,estado ni app. No usar todavía como objetivo3D ni verdad morfológica.

## Registro de alcance
- `PRODUCTO`:medición aproximada para estimar forma mamaria;prototipo externo no integrado;no la aplica ni valida precisión clínica.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
