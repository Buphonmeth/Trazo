# Reporte — 2026-12-26 — Medición mamaria v3 geométrica sin RTMW

## COMPROBACIÓN DE ALCANCE
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — medición proporcional lateral;control de dependencia de anclas.
- **Fase del PLAN_PRODUCTO:** `3`.
- **Historia de usuario / objetivo anatómico:** usuario pidió continuar lo faltante en orden recomendado. No existe segundo modelo pose local;se avanza con observador geométrico Sapiens2 puro indicado como alternativa en v2. No se afirma segundo modelo neural.
- **Entrega verificable:** `tools/trazo_forma_mamas_v3_geometrico.py`;JSON v3 ancla-libre;comprobación contra observador O2 v2 y dosis sin cambiar. 
- **Prueba de aceptación:** V3-1 ausencia pesos;V3-2 detector anclas máscara;V3-3 proporciones sin RTMW;V3-4 comparación/reproducibilidad;V3-5 límites/siguiente. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Prueba en la app nativa:** no aplica esta pasada analítica CLI;no se declara producto nativo.
- **Método de medición de precisión:** máscara Sapiens2 classe22;área y extrema anterior por fila;mediana5;ápice máximo global de frontera anterior torso;ventana superior .208×sqrt(área) y búsqueda pliegue .267×sqrt(área). Toda escala normaliza por sqrt(área torsal);sin RTMW. 
- **Medidas de la base:** T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Porcentaje esperado y fallos críticos:**4/5 técnico;fallo si aún depende de RTMW o no es reproducible. 
- **¿Usa relieve/hull/marcas de la elfa?** No. **Marcas2D:** no se tocan;R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea
`MEDICION_V3_SAPIENS_SIN_RTMW_REPRODUCIDA / NO_SEGUNDO_MODELO_POSE`

## Verificación
- [x] V3-1:segunda búsqueda local:cache usuario onnx/pt/pth/tflite/task/pb≥1MB sólo coincidencia YOLOX detector;Programs/pip vacías para modelos;torchvision/ultralytics/cv2 presentes pero sin pesos pose alternos. No se descargó nada. No hay DWPose/RTMPose/OpenPose/ViTPose/MediaPipe local. Se elige observador geométrico Sapiens2 sin RTMW,sin llamarlo segundo modelo neural.
- [x] V3-2:`tools/trazo_forma_mamas_v3_geometrico.py` SHA`53f963fba249798e50b93d7ad7ffbb5e2f7e18cef4c8cdd635967bc6edf284c2`. Sólo máscara Sapiens2 clase22:área36898→sqrt192.088px;extremo derecho por fila+mediana5. Máximo anterior x304 meseta filas272–293→centro ápice282. Ventana superior.208×sqrtárea=39.954px→y242,x274;radio búsqueda pliegue.267×sqrtárea=51.288→primer mínimo en y322,x271. Sin usar RTMW en ninguna detección,ventana o escala.
- [x] V3-3:JSON`docs/references/motor_proporciones/t3_rgb_v2/forward_senos/MEDICION_FORMA_MAMARIA_V3_GEOMETRICA_SIN_RTMW.json` SHA`9bbd596d5dbc78ec5e3539adc146c08d414cf15699019207b57cbd30a59112c1`. Proporciones sobre sqrtárea Sapiens:proyección**.16613**,relieve.41647,polosuperior/inferior.20824/.20824,ápice.5,razón longitudes1.0,área superior.46079/inferior.53921. Crudos? incluidos en JSON (consultar). No se aplicaron dosis.
- [x] V3-4:repetido dos veces salida idéntica SHA. Comparado O2 v2 con RTMW:proyección.16614→v3.16613(diferencia redondeo.00001),relieve.41647 igual,polos.20824 igual,ápice.5 igual,áreas iguales. Demuestra que en esta foto Sapiens2 no necesita RTMW para construir proporciones;pero O2/O3 comparten contorno Sapiens2→acuerdo NO es evidencia independiente del contorno. Diferencia18.21% entre color y Sapiens sigue vigente.
- [x] V3-5:no se cambió estado e196…,dosis,modelo ni app. Cierre del tramo posible sin datos externos:Sapiens2 puro funciona,pero falta segundo modelo neural de pose o más fotos;no se puede fabricar independencia repitiendo escala/heurística del mismo contorno. Próximo orden:si usuario aporta/carga localmente pesos DWPose/RTMPose (sin Internet en tarea) ejecutar ensemble anclas;o aportar más frontales/laterales reales para dispersión entre fotos. Después calibración lateral3D/holdout. T3NOAPROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.

## Resultado y decisión
- **Técnico:**5/5 observador geométrico. **Estado:**`OBSERVADOR_GEOMETRICO_SAPIENS_SIN_RTMW_OPERATIVO / FALTA_SEGUNDO_MODELO_NEURAL_O_FOTOS_REPETIDAS`.
- **Logrado:**se eliminó la dependencia de RTMW para el observador Sapiens2 y se reprodujo su medición. No aumentó la evidencia independiente;proyección lateral sigue con rango18.2% entre contornos. No se tocaron dosis.

## Registro de alcance
- `PRODUCTO`: observador geométrico alternativo,no segundo modelo neural ni validación.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
