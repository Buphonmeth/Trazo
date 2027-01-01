# Reporte — 2026-12-26 — Retorno al motor geométrico primario: ajuste de dosis por silueta de malla

## COMPROBACIÓN DE ALCANCE
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — edición por ajuste geométrico dosis→malla→silueta.
- **Fase del PLAN_PRODUCTO:** `3`.
- **Historia de usuario / objetivo anatómico:** usuario ordenó revisar y corregir la deriva hacia IA/regresores como motor principal; las mallas3D deben ser primarias. Se implementa prueba de bucle geométrico puro con dosis desconocidas y silueta lateral objetivo sintética,sin modelos IA en el optimizador.
- **Entrega verificable:** exportación numérica de geometría mamas T3 real;`tools/trazo_motor_geometrico_mamas.py` que evalúa malla para cada vector de dosis,calcula silueta y optimiza;JSON de recuperación holdout dosis,residuos,iteraciones y comparación con dosis objetivo. 
- **Prueba de aceptación:** MG-1 datos geometría fieles;MG-2 objetivo holdout no OFAT;MG-3 recuperación sólo con malla;MG-4 límites honestos app/no real todavía. ≥3/4 técnico. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Prueba en la app nativa:** NÚCLEO todavía no llamado por botón nativo;no se declara producto nativo suficiente ni finalizado. Siguiente conectar como worker al botón y validar cámara real. 
- **Método de medición de precisión:** geometría shape keys native relative Basis;contorno anterior min y en rebanadas z con|x|<.24;mediana5;objetivo generado por combinación retenida de dosis;optimizador mínimo cuadrados caja0..1. Prueba de inversión sintética in-model;no validación anatómica ni precisión real.
- **Medidas de la base:** T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Porcentaje esperado y fallos críticos:**3/4 mínimo para considerar prueba geométrica;no es suficiente producto. 
- **¿Usa relieve/hull/marcas de la elfa?** No. **Marcas2D:** no se tocan;R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea
`PRUEBA_GEOMETRICA_NUCLEO_RECUPERA_3_DOSIS / DESCENSO_NO_IDENTIFICABLE / NO_APP_NI_MODELO_REAL`

## Verificación
- [x] MG-1:`blender_t3_exportar_geometria_mamas.py` exportó geometría real:NPZ`forward_senos/T3_GEOMETRIA_MAMAS_NATIVE.npz` SHA`5253071ce3503b70a5d004e5d013fcec7df43ae9978db94ff88e1808a738d8c8`,19158vértices Basis+deltas de5shape keys nativas relativas Basis. Metadata hermana defaults T3. No IA en optimizador. 
- [x] MG-2:`tools/trazo_motor_geometrico_mamas.py` SHA`275a4a61d536d22ec8de571cfba6636a7c1780a6d8aa38a7937d8c4f1ef325e7`. Objetivo dosis retenida [measure=.68,point=.17,volume-vert=.71,trans=.46] dist fijada. Optimizador recibe inicio[.90,.55,.25] no verdad. Primer intento con rebanadas móviles:RMSE2.20→4.34mm y dosis sesgadas,rechazado. Segundo con miembros fijos recuperó3dosis pero no trans:la envolvente agrupada por Z de referencia no observa desplazamientoZ;trans.30vsverdad.46. No se presenta como éxito total. 
- [x] MG-3:versión final limita incógnitas a3 controles observables por esta envolvente,fija trans=.46 y dist=.22667. `least_squares TRF`,bordes0..1,residuo diferencia contorno anterior suavizado enm;ningún RTMW/Sapiens/Ridge/polyfit en ajuste. InicioRMSE**2.2006mm**,solución exacta measure**.68**,point.17,volume-vert.71,errorrecuperación0en3,residualfinal0.0mm,7nfev,32evaluacionesmalla. Resultado`forward_senos/PRUEBA_MOTOR_GEOMETRICO_MAMAS.json` SHA`6fe8d68864bc22ae8186839e35624181458ea9c307f73b6f799800e168ca8e6e`,reproducible. Cero residual es coherencia inversa sintética con la misma malla,NO precisión anatómica real;varianza no interpretable. 
- [x] MG-4:corrección de dirección hecha en prototipo:las incógnitas son dosis→geometría→silueta→residuo,no una IA que adivina forma. Aún NO llamado por botón de app,NO ajustado a fotos reales:falta registro cámara/pose/escala de mallas2D observadas y rasterización triangulada para descenso. No se tocó estado e196…,dosis,modelo/app. Auditoría previa sigue vigente:otros scripts IA/lineales no son motor principal. T3NOAPROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.

## Resultado y decisión
- **Técnico:**3/4 (MG1–3);límite explícito MG4. **Estado:**`NUCLEO_MALLA_PRIMARIO_PROTOTIPO_SINTETICO / DESCENSO_Y_FOTO_REAL_PENDIENTES / NO_NATIVO`.
- **Logrado:**prueba de recuperación de tres dosis sólo con geometría;rechazo honesto de primer algoritmo y de dosis no observable. No es aún función terminada de la app ni modifica el modelo del usuario.

## Registro de alcance
- `PRODUCTO`: prototipo geométrico offline de ajuste de forma;no es IA ni validación real todavía.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.

## Continuación — rasterización triangulada e identifiabilidad
- Usuario pidió continuar siguiente paso. `blender_t3_exportar_geometria_mamas.py` reexportó NPZ schema2 SHA`9b570a478ed4aa224dcb69e28bdc5a9be7e1b1b27dd6df357609abf1c8bdea01` con **36972 triángulos reales loop_triangles** además de19158vértices y5deltas. `trazo_motor_geometrico_mamas.py` SHA`11e13c0627c0a3573cc5287c8f27d4e150a6265d5b65a929564bcc3349cd0db1` reemplaza la envolvente de grupos fijos por rasterización cv2 de **25521 triángulos centrales** |centroide x|<.24,resolución.25mm/px raster2000×1880,proyección lateral yz. El desplazamientoZ de trans-down ahora sí mueve la silueta.
- Optimizador final: Powell sin gradiente,bounds0..1,tres arranques distintos,4dosis desconocidas objetivo[.68,.17,.71,.46],dist fija. Resultados:inicioRMSE**3.0716mm**;arranque1→[.666394,.167951,.619005,.439655]RMSE.0634mm;arranque2→[.674323,.166035,.618627,.45003]RMSE.0662;arranque3→[.669741,.172089,.673762,.440086]RMSE.0634.710 evaluaciones totales. Mejor recupera measure error.0136,point.00205,trans.02035,volume error.0910. trans-down pasó de no identificable a aproximado±.02. 
- **No-identifiabilidad:** volumen-vert recuperado varía.6186–.6738 frente verdad.71 con RMSE casi idéntico. Diferentes combinaciones compensan la misma silueta exterior;no se puede afirmar dosis única ni escoger la más cercana a verdad sin otra observación. Necesario: contorno frontal independiente,correspondencias interiores/triangulares,área/curvatura de superficie u otra vista;no regularizar hacia la verdad sintética. Resultado JSON`PRUEBA_MOTOR_GEOMETRICO_RASTER.json` SHA`49c963c22211abf0a2aa59bd36ed0a7fdf991a3b6302c0c79a95efa2de0d4a9e`;salida reproducible en valores pero no byte a byte porque incluye tiempos de ejecución distintos. Estado sin cambios e196…;ninguna dosis/modelo/app tocados. Sigue siendo prueba sintética offline,NO foto real,NO integrada al botón. T3NOAPROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Estado actualizado:** `RASTER_TRIANGULADO_RECUPERA_APROX / SILUETA_SOLA_NO_IDENTIFICA_VOLUMEN_UNICAMENTE / SIGUIENTE_VISTA_FRONTAL_O_CORRESPONDENCIAS`.

## [INVÁLIDO POR ERROR DE SIGNO VERTICAL — no usar cifras de esta sección] Cotejo real ejecutado — malla3D T3 proyectada contra malla2D lateral observada
- Usuario ordenó ponerse a hacer lo omitido. Se implementó cálculo exploratorio real (provenance en JSON) usando el NPZ T3 con36972triángulos y la malla2D privada lateral actual con10967aristas. Objetivo:41filas y238–318,cada2px,borde anterior derecho por intersección de aristas. Predicción:raster T3 real,malla deformada4dosis,fija dist0;registro isotrópico imagen `y=yref+s*(zref−z)` inverso `z=zref+(y−yref)/s`,x=tx+s*d,zref1.14;7incógnitas[dosis4,s,tx,yref],Powell bounds. Sin IA dentro del ajuste.
- Inicio[dosis measure1,point0,volume.435,trans.8,s600,tx182,yref280]RMSE11.6489px. Resultado tras319eval:measure.966741,point.026852,volume.624033,trans.991976,s652.395px/m,tx181.988,yref292.795→RMSE**7.8007px**,max18.1769px. Observado rango x269.5–307.75 relieve38.25px;predicho rango≈287.68–298.44 relieve≈10.76px casi plano. Error máximo≈mitad del relieve→**NO ACEPTABLE,NO REGISTRADO**. No se aplican dosis. Resultado`forward_senos/COTEJO_REAL_T3_MALLA2D_LATERAL.json` SHA`e447e050e4a3e2242e7fde502962eee882dd2e4b14d9572c2a1be41e7da4878a`. 
- Veredicto:aunque la reducción inicial es real,el conjunto de cuatro morphs nativos con esa cámara/pose simple no reproduce el peor perfil real. No puede afirmarse superación del motor geométrico en foto real. Faltan morphs locales/representación de forma más amplia,pose/cámara registradas y validación independiente;la malla2D observada aún depende de Sapiens2(IA auxiliar),por lo que tampoco es verdad externa. Estado/dosis/modelo no tocados. T3NOAPROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.

## [INVÁLIDO POR ERROR DE SIGNO VERTICAL — no usar cifras de esta sección] Ampliación controlada con deformación radial existente — también insuficiente
- Exportada `T3_GEOMETRIA_MAMAS_CANDIDATE.npz` SHA`ef1302a8c0c560c84e8a15021c00483883db0852e1d882bc8f452efb44f4517b` incluyendo delta real custom`trazo_breast_scale_v1`. Ajuste real contra misma frontera malla2D41filas;8incógnitas:4nativas+custom∈[0,3]+s,tx,yref. Powell646nfev/650eval. InicioRMSE11.321px→**6.885px**,max**16.377px**;relieve observado38.25px,sigue predicho casi plano. Solución tentativa medida≈0,point.998,volume.988,trans.035? custom**2.877**cercatecho3. Controles al límite y todavía fracaso. NO APLICADO. JSON`forward_senos/COTEJO_REAL_GEOMETRIA_AMPLIADA.json` SHA`49e61ae58bca029558e5e565c8ba7f422d08793dcd85468c4d982616d2e60fc7`.
- Próximo paso de representación: nueva clave correctiva local mamaria (campo de deformación controlado),validación sintética de recuperación y prueba real retenida,con regularización de suavidad/volumen. No seguir empujando dosis actuales más allá de límites. Estado e196…,modelo/dosis/app sin tocar. T3NOAPROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
