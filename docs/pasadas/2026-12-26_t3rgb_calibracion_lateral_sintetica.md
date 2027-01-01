# Reporte — 2026-12-26 — Calibración lateral sintética de morphs mamarios T3

## COMPROBACIÓN DE ALCANCE
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — calibración forward dosis→forma lateral para futura propuesta.
- **Fase del PLAN_PRODUCTO:** `3`.
- **Historia de usuario / objetivo anatómico:** usuario pidió seguir con calibración lateral sintética de morphs. Se varía una dosis nativa cada vez en T3 base no aprobada,se mide contorno lateral real de malla evaluada y se ajustan sensibilidades;no se valida anatomía ni se cambia el estado.
- **Entrega verificable:** `tools/blender_t3_calibrar_perfil_lateral.py`;raw en docs;`tools/trazo_calibrar_perfil_mamas.py`;JSON `CALIBRACION_LATERAL_SINTETICA_T3.json` con matriz,interceptos,RMSE,R²,predicciones;identificar C3 no confirmada. 
- **Prueba de aceptación:** CS-1 26 muestras reales;CS-2 features/linealidad;CS-3 matriz/calidad;CS-4 hallazgos sobre dosis;CS-5 límites. ≥4/5 técnico. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Prueba en la app nativa:** no aplica calibración CLI;no se modifica interfaz/estado/modelo. No se autodeclara producto nativo terminado.
- **Método de medición de precisión:** Blender evalúa main mesh con shape keys;contorno anterior min y por rebanadas z de.002m con |x|<.24m;mediana móvil5;features:exceso máximo sobre plano y=−.16m,área excedente,centroide y desviación vertical,fracción bajo ápice. OFAT dosis0,.25,.5,.75,1,restantes en defaults T3. Ajuste lineal por mínimos cuadrados,residuos y R² in-sample. 
- **Medidas de la base:** T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233;T3 sólo laboratorio sintético no verdad anatómica.
- **Porcentaje esperado y fallos críticos:**4/5 técnico y ningún resultado se declara validación;fallo si raw irreproducible o se usa como precisión real. 
- **¿Usa relieve/hull/marcas de la elfa?** No. **Marcas2D:** no se tocan;R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea
`CALIBRACION_FORWARD_LATERAL_SINTETICA_AJUSTADA / SIN_HOLDOUT / C3_NO_CONFIRMADA`

## Verificación
- [x] CS-1:`tools/blender_t3_calibrar_perfil_lateral.py` SHA`05019528dd9b1b3be201527ccec1a9c89f05989b71692a47f25fa8f37c91551d` ejecutado Blender5.3 base T3 rigged,rc0. Evalúa main mesh con shape keys armadura;defaults medidos measure-bust1.0,point.4,volume-vert.366667,trans.8,dist.226667. 26muestras:baseline+5controles×dosis0,.25,.5,.75,1 OFAT. Salida raw`forward_senos/CALIBRACION_LATERAL_SINTETICA_RAW.json` SHA`f51190f638db71231cd2d7b940f7c65c663951d511a66098090d4c03f6547c51`;gradilla z.98–1.40m paso.002;cada contorno211ordenadas anteriores miny con|x|<.24m para excluir brazos. Restauran defaults. 
- [x] CS-2:`tools/trazo_calibrar_perfil_mamas.py` SHA`d9529ae00db8bb3c373d82c2150dd5aa03a0f43f4ac30ec5203d3837987c08b6`;mediana móvil5;ROI z1.04–1.38;features SI:exceso máximo sobre plano y=−.16m;área excedente m²;centroide z ponderado;desviación z;fracción bajo ápice;z ápice. Predicción defaults:exceso.042283m,área.004274m²,centroide1.14662m,spread.035567m,fracciónbajoápice.42850. Contorno de vértices tiene outliers de rebanada;momentos suavizados estables,features bajo ápice más ruidosos.
- [x] CS-3:JSON`forward_senos/CALIBRACION_LATERAL_SINTETICA_T3.json` SHA`faca6bf1303202b1dab0cdc8608eb06628387259f030502a718ae6b39a8991a1`,reproducido idéntico. Pendientes por dosis,interceptos,rmse,R² in-sample y predicciones incluidos. Sensibilidades lineales principales:proyección exceso `measure-bust`+12.30mm/unidad R²1.0;`point-decr`−8.00mm/unidad R²1.0;`volume-vert`+0.762mm/unidad R².99914;`dist-decr`+3.50mm/unidad R²1.0;`trans-down` sin cambio del máximo. Áreas:measure+2048.51mm²/u R².99691;point−1037.61mm²/u R².99926;volume+575.98mm²/u R².99372;dist+522.19mm²/u R².99164;trans pendiente20.13mm²/u R².175 NO lineal. Spread z:measure+10.108mm/u R².99769;volume+3.593mm/u R².99531;point−1.746mm/u R².94395 limítrofe dudoso. 
- [x] CS-4:hallazgos.`breast-trans-down` es control fuerte de descenso:centroide−31.876mm/u R².99982;zápice−32.00mm/u R²1.0;proyección sin cambio. `breast-volume-vert-down`:centroide−7.956mm/u R².99465,zápice−13.6mm/u R².98973,spread+3.593mm/u,área+576mm²/u,proyección+.762mm/u;en métrica fracciónbajoápice pendiente−.04338/u R².9698→disminuye fracción pese a bajar centroide y ensanchar. Por tanto regla C3 aplicada(.435)como aumento de predominio inferior NO está confirmada por calibración;no usar nombre del morph como prueba. `point-decr` apenas cambia centroide R².039. `dist-decr` también aumenta proyección y área→los controles no son ortogonales. 
- [x] CS-5:no se cambió estado e196…,dosis,modelo ni app;propuesta actual sigue provisional. Faltan todavía:calibración cruzada con dosis diagonales/holdout fuera de entrenamiento;alinear métrica malla(plano fijo) con métrica foto(cuerda);posible validación con render real(no sólo geometría);regularización/resolver inverso restringido;no afirmar precisión real ni clínica. Resultado útil:mapa forward local y descartar dirección C3 como supuesta. T3NOAPROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.

## Resultado y decisión
- **Técnico:**5/5 primera calibración forward; **holdout:**pendiente. **Estado:**`CALIBRACION_FORWARD_LATERAL_T3_AJUSTADA / C3_HEURISTICA_NO_CONFIRMADA / SIN_HOLDOUT`.
- **Logrado:**barrido real26muestras,sensibilidades cuantitativas con R²,acoplamientos detectados. Cambio importante:no seguir usando volume-vert-down como si calibrara predominio inferior;trans-down es el control vertical fuerte. No se aplicaron nuevas dosis.

## Registro de alcance
- `PRODUCTO`: calibración sintética exploratoria dosis→perfil;no aplica cambios ni valida morfología real.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
