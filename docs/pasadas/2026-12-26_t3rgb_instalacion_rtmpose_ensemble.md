# Reporte — 2026-12-26 — Instalación local de RTMPose y ensemble 2×2 de anclas/contornos

## COMPROBACIÓN DE ALCANCE
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — medición proporcional;segundo modelo de pose local.
- **Fase del PLAN_PRODUCTO:** `3`.
- **Historia de usuario / objetivo anatómico:** usuario ordenó «instala los pesos» tras autorizarse la falta de segundo modelo de pose. Se instala peso público rtmlib RTMPose-m body7 por descarga de archivo de modelo;las fotos privadas permanecen locales y no se envían a servicios.
- **Entrega verificable:** ONNX local verificado;inferencias RTMPose lateral/frontal privadas;registro de instalación URL/hash/tamaño;v2 actualizado con cuatro observadores O1/O2 RTMW y O3/O4 RTMPose;JSON mediana/rango;informe.
- **Prueba de aceptación:** EN-1 descarga/hash/carga ONNX;EN-2 detecciones privadas;EN-3 matriz2×2 y dispersión;EN-4 reproducibilidad;EN-5 límites. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Prueba en la app nativa:** no cambia interfaz;artefacto medición CLI externo. No se afirma producto nativo terminado.
- **Método de medición de precisión:** RTMPose-m COCO17 y RTMW wholebody COCO-ish;hombros índices5/6,caderas11/12;normalización por y-span. Dos contornos independientes color vs Sapiens2 y dos sistemas de anclas. Reporte rango/mediana,sin afirmar verdad3D.
- **Medidas de la base:** T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Porcentaje esperado y fallos críticos:**4/5 técnico;fallo si peso no carga/no detecta o no se distingue fuentes. 
- **¿Usa relieve/hull/marcas de la elfa?** No. **Marcas2D:** no se tocan;R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea
`RTMPOSE_INSTALADO_LOCALMENTE / ENSEMBLE_2X2_GENERADO / DOSIS_SIN_REASIGNAR`

## Verificación
- [x] EN-1:instalado mediante `rtmlib.Body(mode=balanced,backend=onnxruntime,device=cpu)` el peso público RTMPose-m body7 pt-body7 420e. URL `https://download.openmmlab.com/mmpose/v1/projects/rtmposev1/onnx_sdk/rtmpose-m_simcc-body7_pt-body7_420e-256x192-e48f03d0_20230504.zip`. ONNX local en caché `C:\Users\Jesus\.cache\rtmlib\hub\checkpoints\rtmpose-m_simcc-body7_pt-body7_420e-256x192-e48f03d0_20230504.onnx`,54,330,655bytes,SHA`5c0a4bf67953e6d2ac43ce15e77dc9d5d354ae18430a47d2c5963a7bc5683e3c`. Carga/ejecución comprobadas en ONNX Runtime CPU;reutiliza YOLOX-m ya instalado. Registro `forward_senos/POSE_WEIGHTS_INSTALADOS_RTMPOSE_20261226.json` SHA`583ac1e9876da933dd2d9c4373d94fc5af64dacc1bffa53e90401763fa90183d`. Solo se descargó el archivo de modelo;fotos privadas procesadas localmente,no enviadas. No se instaló paquete pip nuevo;ya existía rtmlib.
- [x] EN-2:RTMPose bruto COCO17. Lateral privada `rtmpose_lateral_izquierdo.json` SHA`9ddeaf735e23dc2d11e4c3f1858cb12ae73e03a6c910507a461600b0fe368bf2`:1det score medio.655708;hombros y184.96/183.21→media184.085 (RTMW185.839),caderas y488.51/488.51→media488.51 (RTMW470.960),torso**304.421px** vs RTMW**285.120px**,diferencia+6.77%. Scores hombros.724/.801,caderas.688/.690. Frontal `rtmpose_frontal.json` SHA`ca1816aa87fcca1778fcf16cbdaa5d050251d30ed38395b414db8babdfb987bd`:1det;hombros y188.56/186.68≈RTMW invertido;caderas438.21/438.21 vs RTMW436.33/432.58,span RTMPose≈249.59 vs RTMW≈246.84 (+1.1%);coincide razonablemente en frontal. Las fotos/outputs RTMPose permanecen privados en build.
- [x] EN-3:v2 actualizado a schema/2 con matriz:O1 color+RTMW,O2 Sapiens2torso22+RTMW,O3 color+RTMPose,O4 Sapiens2+RTMPose. Denominadores por modelo renombrados genéricamente torso_length para no atribuir ambos a RTMW. Resultados proyección/torso:O1.13436,O2.11193,O3.13067,O4.11038→mediana**.12130**,rango.02398,**19.77% relativo**. Proyección/sqrtárea Sapiens:O1.19943,O2.16614,O3.20708,O4.17493→mediana**.18718**,rango.04094,**21.87%**. Relieve/torso valores.27357,.28058,.26608,.27265→mediana.27311,rango5.31%. Área polo inferior.55384,.53921,.53656,.51521→mediana**.53788**,rango7.18%. Ápice.5128,.5,.5309,.5181→mediana.51545,rango5.99%. En todas las combinaciones el polo inferior supera algo la mitad,pero el predominio es menor y más incierto que v1. La proyección además depende del contorno más que del pose estimator;el segundo modelo aporta dispersión real de anclas. Dos contornos×dos pose models son4 combinaciones,no4 modelos neurales independientes.
- [x] EN-4:`tools/trazo_forma_mamas_v2_interobservador.py` SHA`b7279ececb403654fd2b99378ed4bcc407baed2d4232043fbd1d66a36687d96b`;JSON `forward_senos/MEDICION_FORMA_MAMARIA_V2_INTEROBSERVADOR.json` SHA`32e16ffd859fe1f66f0fc8a676d77761929af20a31ed1feaf547b9a4c257dd6a`,dos ejecuciones idénticas. Registro de pesos SHA`583ac1e9876da933dd2d9c4373d94fc5af64dacc1bffa53e90401763fa90183d`. v3 Sapiens puro sigue igual y no incluye RTMPose,no se altera.
- [x] EN-5:no se tocó estado e196…,dosis,modelo ni app. Medición v2 más informativa pero no más precisa aún:dispersión de proyección aumentó al considerar anclas alternas. No se reasigna C2/C3 desde v2 automáticamente. Siguiente orden:repetir varias fotos reales para dispersión entre fotos;calibrar lateral con geometría3D conocida y holdout. Sin escala física no hay cm. T3NOAPROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.

## Resultado y decisión
- **Técnico:**5/5. **Estado:**`RTMPOSE_PESOS_INSTALADOS_Y_VERIFICADOS / ENSEMBLE_2X2_DISPERSION_REAL / FALTA_MULTIFOTO_Y_CALIBRACION`.
- **Logrado:**segundo modelo neural local operativo,inferencias privadas con hashes,ensemble anclas×contornos reproducible. Proyección lateral mediana.1213 con rango19.8%;predominio inferior leve mediana53.79%;no se afirma verdad3D ni se cambia el modelo.

## Registro de alcance
- `PRODUCTO`: instalación de pesos y ensemble medición;no aplica dosis ni valida anatomía.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
