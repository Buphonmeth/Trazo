# Reporte — 2026-12-26 — Medición mamaria v2: dos observadores independientes de contorno y escala proporcional

## COMPROBACIÓN DE ALCANCE
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — medición de proporciones;v2 interobservador exploratoria.
- **Fase del PLAN_PRODUCTO:** `3`.
- **Historia de usuario / objetivo anatómico:** usuario pidió buscar scripts existentes que ya hicieran medición multipropuesta y,si faltan,comenzar orden recomendado. Se auditan piezas existentes,se añade segundo contorno Sapiens2 local y doble normalización;no se modifica estado,dosis ni modelo.
- **Entrega verificable:** `tools/trazo_forma_mamas_v2_interobservador.py`;JSON `forward_senos/MEDICION_FORMA_MAMARIA_V2_INTEROBSERVADOR.json`;segmentación privada local en build;informe de scripts reutilizados/no equivalentes y brecha segundo modelo de pose.
- **Prueba de aceptación:** V2-1 inventario de scripts;V2-2 observadores local;V2-3 proporciones y dispersión;V2-4 reproducibilidad y límites;V2-5 siguiente etapa documentada. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Prueba en la app nativa:** no aplica nueva pantalla;artefacto CLI externo. No se declara PRODUCTO nativo terminado.
- **Método de medición de precisión:** O1 frontera por color+RTMW;O2 máscara Sapiens2 classe22+RTMW;escala primaria longitud hombro-cadera RTMW,secundaria sqrt(área torsal Sapiens). Mediana y rango de dos valores;sin verdad3D. 
- **Medidas de la base:** T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233;no usar como verdad ni desbloquear gates.
- **Porcentaje esperado y fallos críticos:**4/5 técnico;fallo si se promedian píxeles sin normalizar o se confunde dispersión con precisión. 
- **¿Usa relieve/hull/marcas de la elfa?** No. **Marcas2D:** no se tocan;R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea
`MEDICION_V2_DOS_OBSERVADORES_GENERADA / PROYECCION_DISPERSA / DOSIS_SIN_REASIGNAR`

## Verificación
- [x] V2-1:inventario293scripts .py. Existentes relacionados:`trazo_consensus.py` es variantes de máscara/anchuras con verdad sintética T3,no ensemble pose mamario;`trazo_landmark_consensus_refine.py` consenso de transformaciones del mismo RTMW;`trazo_simetria_foto.py` normalización/simetría contralateral de anchuras corporales,no forma sagital;`trazo_multihmr_pose_silhouette.py` malla Multi-HMR para IoU,preexistente no este flujo. Sólo RTMW localmente en caché junto a YOLOX;`rtmlib`,torch,onnxruntime,ultralytics instalados;DWPose/RTMPose/mediapipe/mmpose sin pesos locales. No descargas Internet. Sapiens2 seg local1626MB y BirefNet224MB disponibles;se reutiliza Sapiens2.
- [x] V2-2:Sapiens2 local ejecutado RC0 sobre panel lateral privado426×720→`build/pruebas_multivista/privadas/seg_lateral/lateral_izquierdo_seg.npy` SHA`4b888cffb210e269736e73033a441d6c2ec469fb88d9ba806e79ae8b894f53c2`;clases presentes incl.torso22 área36898px. O1 color threshold22+cierre3×3+componente mayor,anclas RTMW. O2 Sapiens2 clase22 frontera derecha por fila+suavizado mediana5,mismas anclas para escala primaria. Contornos métodos distintos,no calibrados como verdad. `trazo_forma_mamas_v2_interobservador.py` SHA`f419f2a08c5103d7af53af63babf2a0c267219ed74db8051a63db6efce3c6f17` creado.
- [x] V2-3:O1vsO2 crudos:proyección38.308vs31.913px (mediana35.110);ápice y278 vs282;pliegue y316 vs322;relieve78 vs80px;polos40/38 vs40/40;áreas superior1027.1vs866.75,inferior1275vs1014.25. Proporción proyección/torso RTMW (285.12px):**.13436 vs .11193**,mediana**.12315**,rango.02243→**18.21% relativo**. Escala alternativa sqrt(área Sapiens)=192.088px:proyección.19943 vs.16614,mediana.18279,rango18.21%. Relieve/torso .27357vs.28058,mediana.27707,rango2.53%. Ápice en relieve .5128vs.5,mediana.5064,rango2.53%. Área polo inferior .55384vs.53921,mediana**.54652**,rango2.68%. Razón longitudes polo inf/sup .95vs1.0,mediana.975,rango5.13%. Distribución vertical estable;proyección dispersa→NO presentar.13436 ni dosis0 como valor preciso;ambos observadores aún superan referencia neutral aproximada. Curvas normalizadas completas en JSON.
- [x] V2-4:`docs/references/motor_proporciones/t3_rgb_v2/forward_senos/MEDICION_FORMA_MAMARIA_V2_INTEROBSERVADOR.json` SHA`7c6ab9100498e9b4aabd19fce6ccf007648b05c99b5db0045d7f7a57d3895da3`;dos ejecuciones en docs y build SHA idéntico. Reporta por observador,mediana,rango,escalas,faltantes y límites. Sin foto explícita en docs,copia privada en build.
- [x] V2-5:NO se modificó estado,dosis,modelo,app. Estado sigue e196… de pasada anterior;dosis actuales derivadas v1 se conservan provisionalmente,no se reasignan solas. Segundo pose estimator sigue faltando:la escala primaria RTMW es compartida por O1/O2,por lo que el acuerdo vertical no convierte anclas en verdad independiente;la escala alternativa Sapiens no depende de RTMW pero sólo se dispone un ancla pose. Próximo:obt ener/localizar DWPose/RTMPose u otro observador de pose,repetir varias fotos para dispersión entre fotos y calibrar lateral contra geometría3D conocida/holdout. Dos contornos no son intervalo de confianza potente ni validación clínica. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.

## Resultado y decisión
- **Técnico:**5/5 exploratorio;ninguna validación aprobada. **Estado:**`MEDICION_V2_DOS_OBSERVADORES_GENERADA / PROYECCION_RELATIVAMENTE_DISPERSA / FALTA_SEGUNDO_POSE_MODEL`.
- **Logrado:**reutilización identificada;Sapiens2 añade observador independiente de contorno/escala;v2 reproducible con incertidumbre. Se inicia orden recomendado pero no se completan aún dos pose estimators independientes,repetibilidad multifoto ni calibración lateral3D.

## Registro de alcance
- `PRODUCTO`: medición v2 interobservador exploratoria;no aplica dosis,no valida anatomía.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
