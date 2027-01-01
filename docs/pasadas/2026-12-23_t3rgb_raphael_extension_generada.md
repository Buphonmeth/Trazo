# Reporte de pasada — 2026-12-23 — T3-RGB: registro de lámina generada de cinco poses Raphael

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; admisión de una **referencia generada adicional** para extraer observaciones corporales, sin tratarla como original canónico ni verdad anatómica.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Mando a generar esta lámina basada en la imagen de tres posiciones de Raphael para tener más poses de las que extraer información; regístrala y comprueba qué información local se puede extraer, con sus límites.»
- **Entrega verificable:** copia íntegra de la adjunta normalizada en `refs_privadas/generado/` con SHA; `tools/trazo_raphael_extension_register.py`; `t3_rgb_v2/raphael_extension_R0/` con manifiesto, landmarks RTMW133 por pose, cobertura y validación. No modifica originales canónicos,T3,R3 ni app.
- **Prueba de aceptación (RX-1–RX-5):**
  - RX-1: registrar adjunto1344×756,SHA `850c472a…` en `refs_privadas/generado/raphael_extension_5poses_850c472a.jpg`;copia byte-idéntica;marcar `synthetic_generated:true,canonical:false,eligible_for_ground_truth:false`.
  - RX-2: describir las5 poses visibles y ordenarlas por posición x con etiquetas: Tres cuartos (Frente),En movimiento,Sentada,Tres cuartos (Espalda),Pose de gala.
  - RX-3: ejecutar RTMW Wholebody ONNX local CPU sobre la lámina;guardar todas las detecciones con133 xy/score,in_frame;comprobar número de personas y cobertura de23.
  - RX-4: reportar por pose válidos≥0,30/≥0,50 de23,media score,bbox y 12 índices del rig;controlar que cada detección se asigna a una pose distinta por orden x.
  - RX-5: límites:generado por IA,no es Raphael original ni una captura real; consistencia de identidad/proporciones entre paneles no está garantizada; sirve como **pose ampliada cualitativa/candidata**,no como verdad para medir ni para desbloquear R3. No se promedian tamaños. T3/app/banco/v1 intactos.
  Se exige5/5. No se declara que la lámina sea un sujeto real ni se entrena modelo con ella sin auditoría.
- **Prueba en la app nativa:** no aplica;admission/observación CLI local.
- **Método de medición de precisión:** cobertura/score de landmarks;no medidas anatómicas reales.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**5/5 de registro/extracción;utilidad como verdad no se afirma. **Reutiliza:** RTMW Wholebody local;imagen adjunta del usuario. **Referencias de la elfa:** no se tocan.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] RX-1: adjunto normalizado1344×756,124 854 bytes,SHA `850c472a…` copiado byte-idéntico a `refs_privadas/generado/raphael_extension_5poses_850c472a.jpg`; marcado sintético/no canónico/no verdad. PASS.
- [x] RX-2: cinco poses rotuladas y ordenadas por columna: Tres cuartos (Frente),En movimiento,Sentada,Tres cuartos (Espalda),Pose de gala. PASS.
- [x] RX-3: RTMW Wholebody local detectó **5/5 personas**;guardadas133 xy/score por pose;cada detección cae en su columna. PASS.
- [x] RX-4: **23/23 landmarks con score≥0,50 y12/12 índices del rig en las cinco poses**;scores medios0,8576–0,9232. PASS.
- [x] RX-5: límites de generación IA documentados;no se usó como verdad,T3/app/R3 intactos. PASS.

| Pose | xmedia detección | Válidos≥0,50 de23 | Índices rig válidos | Score medio23 |
|---|---:|---:|---:|---:|
| Tres cuartos (Frente) |167,62 |23 |12 |0,9014 |
| En movimiento |419,53 |23 |12 |0,8927 |
| Sentada |644,53 |23 |12 |0,8952 |
| Tres cuartos (Espalda) |932,97 |23 |12 |0,8576 |
| Pose de gala |1186,03 |23 |12 |0,9232 |

Alta detección no equivale a verdad anatómica: RTMW puede detectar con seguridad un cuerpo generado y aun así sus proporciones entre paneles no ser coherentes. La lámina es útil para **probar cobertura/pose en más configuraciones** (incluida espalda,sentada y tres cuartos) y para evaluar un prior como Anny; no como sujeto real ni como ground truth.

## Resultado
- **RX PASA5/5.** Lámina generada registrada y cinco poses observadas localmente con RTMW133. Evidencia `t3_rgb_v2/raphael_extension_R0/{RAPHAEL_EXTENSION_MANIFEST.json,VALIDACION_RX.json,landmarks_raphael_extension_generado.npz}`;manifiesto SHA `23ef0a46…`.
- **Uso permitido:** referencia ampliada **sintética/candidata** para pruebas de pose,cobertura y prior corporal; útil especialmente por incluir espalda y postura sedente. **No permitido aún:** tratarla como Raphael original,verdad morfológica,calibración,T3/Anny ground truth,ni entrenar con ella sin auditoría de coherencia entre paneles. No desbloquea R3;no se promedian tamaños.
- **Siguiente prueba razonable:** usar estas cinco poses como banco cualitativo para el prior Anny/Multi-HMR,no para afirmar identidad o medidas;o pedir/verificar coherencia de proporciones entre paneles antes de usarlas como pares de entrenamiento.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
