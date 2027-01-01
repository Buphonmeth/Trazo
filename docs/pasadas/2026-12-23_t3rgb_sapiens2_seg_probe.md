# Reporte de pasada — 2026-12-23 — T3-RGB: prueba local de segmentación anatómica Sapiens2

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; siguiente paso tras EST: añadir segmentación anatómica densa para separar partes y mejorar las proporciones2D.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Continúa: prueba Sapiens2 para segmentar29 partes del cuerpo en local; si funciona en esta máquina, servirá para medir brazos,torso,piernas y ropa por separado y para separar la variación por pose.»
- **Entrega verificable:** clon/commit y pesos Sapiens2 seg0.4B con SHA; `tools/trazo_sapiens2_probe.py`; `t3_rgb_v2/sapiens2_seg_probe/{SAPIENS2_PROBE.json,VALIDACION_SAP.json,prediccion_*.npz}`. Red sólo para descargar código/pesos; inferencia local CPU.
- **Prueba de aceptación (SAP-1–SAP-5):**
  - SAP-1: registrar repo/licencia Sapiens2 y checkpoint `sapiens2-seg-0.4b` con tamaño/hash;entorno aislado.
  - SAP-2: intentar cargar el modelo en CPU (torch local2.16 CPU) y ejecutar sobre al menos **una imagen/panel de referencia**;documentar error real si falla por memoria/dependencias/CUDA. No declarar éxito si no corre.
  - SAP-3: si corre,obtener mapa de clases29 y reportar qué partes anatómicas/ropa se detectan: conteo de píxeles por clase,cobertura de las partes de interés (brazos,torso,piernas,clothing),y guardar predicción.
  - SAP-4: comparar visualmente/cuantitativamente la máscara de segmentación con la silueta R2 existente del mismo panel (cobertura/foreground):sólo como consistencia,no verdad.
  - SAP-5: límites/integridad: si falla=>`NO_PROBADO_POR_HARDWARE_ENTORNO`;si corre=>sólo `SEGMENTACION_ANATOMICA_DISPONIBLE_PRELIMINAR`,no medición ni forma/T3/R3;licencia Sapiens2 revisada;no se modifica T3/app.
  Se exige5/5 de ejecución/reporte honesto. **Riesgo:** modelo0.4B en CPU;no se promete tiempo.
- **Prueba en la app nativa:** no aplica;prueba local de prior de segmentación.
- **Método de medición de precisión:** cobertura de clases/consistencia con silueta;no anatomía real.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**5/5 intento;ejecución condicional. **Reutiliza:** imagen original Raphael/Multi-HMR/R2. **Referencias de la elfa:** no.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] SAP-1: repo Sapiens2 commit `7e5bae88…` y checkpoint oficial `facebook/sapiens2-seg-0.4b`1 626 451 404 bytes,SHA `b85fdb50…`;deps aisladas en `build/vendor/sapiens_deps`. PASS.
- [x] SAP-2: modelo seg0.4B cargado y ejecutado en CPU sobre un panel Raphael (207×640);≈27,26 s. PASS.
- [x] SAP-3: mapa29 clases guardado;presentes13 clases. PASS.
- [x] SAP-4: foreground Sapiens2 vs máscara R2 del mismo panel: **IoU0,967938**,precisión0,9866,recall0,9808. PASS.
- [x] SAP-5: licencia Sapiens2 propia anotada;un solo panel;no forma/T3/R3;T3/app intactos. PASS.

### Resultado

`SEGMENTACION_ANATOMICA_DISPONIBLE_PRELIMINAR`. El modelo corre localmente en CPU y reconoce el foreground con IoU≈0,968 contra R2.

Clases presentes: Background,Apparel,Face_Neck,Hair,Left_Foot,Left_Hand,Left_Shoe,Lower_Clothing,Right_Hand,Right_Shoe,Torso,Upper_Clothing,Lower_Lip,Upper_Lip.

En este panel,el foreground se reparte:

- **ropa+apparel:30 145 px (51,15 %)**
- **clases de piel/cuerpo:21 775 px (36,95 %)**
- fondo:73 546 px

La carne visible se clasifica sobre todo como **Torso** (7978 px),manos/cara/pies;los brazos y piernas **no aparecen como clases anatómicas separadas** porque el vestido los cubre. Por tanto Sapiens2 separa ropa y piel expuesta,pero **no recupera las partes anatómicas ocultas por ropa**. Sigue siendo útil para:

- separar torso desnudo de vestido;
- obtener clases de ropa y contorno;
- medir anchuras de partes visibles con máscara semántica;
- como base para probar pointmap/depth en una siguiente fase.

La licencia Sapiens2 es propia y con condiciones;se registró para revisión,no se asumió comercial.

## Resultado
- **SAP PASA5/5.** Evidencia `t3_rgb_v2/sapiens2_seg_probe/{SAPIENS2_PROBE.json,VALIDACION_SAP.json,panel_f000_0_seg.npy,panel_f000_0.png}`;SHA manifiesto `ef02288d…`.
- **Lectura:** Sapiens2 seg0.4B es viable en CPU local (~27 s/imagen) y su foreground coincide con R2. Pero en Raphael el vestido ocupa la mayor parte de los píxeles y las clases de brazos/piernas no aparecen;la segmentación anatómica visible es limitada por la ropa. Útil para separar **Torso/ropa** y siluetas,no para obtener todavía todas las anchuras anatómicas. No valida forma,R3 bloqueado,T3/app intactos.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
