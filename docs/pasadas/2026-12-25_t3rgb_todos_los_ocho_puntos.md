# Reporte — 2026-12-25 — Participación de los ocho anchos medidos: modo exploratorio

## COMPROBACIÓN DE ALCANCE
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — modificación del candidato T3 a partir de anchos medidos.
- **Fase del PLAN_PRODUCTO:** `3` — cuerpo editable.
- **Historia de usuario / objetivo anatómico:** «ahora quiero que el modelo se vea modificado en todos los puntos que se mide»: las ocho salidas del forward deben participar.
- **Entrega verificable:** apoyo exploratorio etiquetado para la salida sin señal y piso de peso;8/8predictions movidas;propuesta r_a080 aplicada;estado/render/jiggle verificados;backup y límites honestos.
- **Prueba de aceptación:** ocho pesos positivos;ocho predicciones no nulas;aplicación rc0;estado nuevo sincronizado;no presentar cambio como validado.
- **Prueba en la app nativa:** se usó la app;actividad concurrente obligó a cerrar para congelar y aplicar directo con guardia.
- **Método de medición de precisión:** ningún grado de precisión clínica;modo exploratorio penalizado.
- **Medidas de la base:** T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Porcentaje esperado y fallos críticos:**8/8 técnicos;fallo sería afirmar fiabilidad anatómica.
- **Herramientas reutilizadas:** traductor R2,optimizador,despachador aplicar.
- **¿Usa relieve/hull/marcas de la elfа?** No. **Marcas2D:** no se tocan;R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea
`TODOS8_APLICADO_EN_MODO_EXPLORATORIO_NO_VALIDADO`

## Verificación
- [x] Auditoría de r_a080: siete salidas cambiaron, right forearms tenía confianza y J idénticamente cero; some tiny.
- [x] Apoyo nuevo `forward_R2/forward_completo_R2/APOYO_EXPLORATORIO_FORWARD_R2.json` SHA `d87b697f…7a43`: Ridge lambda1 sin selección por skill para lower_arm:right. trainRMSE .034121 vs baseline .036478; CV skill≈−.031 (empeora ~3%). J principal R2 SHA `a2075c4b…ecea2` intacto, confianza0 intacta. No es modelo validado.
- [x] `tools/trazo_medidas_a_modelo.py` SHA `93fbb6a8…cf1`: predict usa apoyo sólo para salida sin J principal; modo `TODOS_LOS_PUNTOS_CON_PISO_EXPLORATORIO`, piso .05×fiabilidad. Quedan8/8 pesos positivos. Salida del peso no oculta confianza original.
- [x] Translator r_a080 estado36acc:8 válidas directas,8 con peso,14 controles; pérdida .50078→.40209; mejora19.7078% (bajó de20.14%), exploratoria rightforearm. Predicciones antes→después: upper_armL+.013776;upper_armR−.001579;lower_armL+.033620;lower_armR+.017465;upper_legL+.062167;upper_legR+.062867;lower_legL+.001686;lower_legR+.000638. Todas ocho no nulas, pero las dos derechas superiores/muslo? son pequeñas; no garantizado cambio visual perceptible en cada zona.
- [x] Aplicación final verificada contra estado actual36acc y plan r_a080 SHA `67e2a980…4dbd`: rc0,42.28s, previo36acc→**nuevo845da0b45a5f94710345d27f5b83ad431e327f5bc082e89a7d207579a9a2648e**,render_changed true,GLB ok,15cambios respecto base,0 dosis cambiadas respecto al estado previo porque ese estado ya coincidía con las dosis objetivo a causa de actividad concurrente. Se escribió estado nuevo/render nuevo `fdd71398…508b`,blend`78244337…52da`,GLB`be917e41…949f6`,jiggle sincronizado con845…,84keys169bones. App se cerró para congelar concurrencia; quedó sin proceso abierto. Evidencia `build/aplicacion_todos8_r_a080_20261225/`; vueltaUI no capturada tras aplicación directa. Captura previa del modo en curso `docs/media/ui/20261225_todos8_exploratorio_aplicando.png`; captura con BUENA COBERTURA corresponde a una propuesta concurrente de otra imagen y **no debe usarse** como evidencia de r_a080 ni de calidad de esta propuesta.
- [x] Backup original pre-r080 `build/backup_pre_aplicar_foto_real_r_a080_20261225/` estado bbd; backup intermedio capturado `build/backup_pre_todos_puntos_20261225/` resultó contener b7a (estado ya intervenido por actividad concurrente), no487; backup `build/backup_pre_todos8_garantizado_20261225/` contiene36acc previo a la aplicación directa final. No se restauró nada; cambio autorizado persistente.

## Advertencia
El modo obliga a participar a salidas sin confianza y un J alternativo sin skill. Sirve para que el optimizador y el render respondan en los ocho puntos, no demuestra que la forma sea correcta, fiable o visiblemente mejor en cada zona. r_a080 es asimétrica y sus anchos son extrapolación fuerte. Algunos movimientos predichos son ~.0006, por lo que «participa» no equivale a «visible cambio independiente». Resultado experimental reversible con backups; T3 fuente intacta.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
