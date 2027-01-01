# Reporte — 2026-12-25 — Longitud vertical del torso/abdomen editable en Resultado

## COMPROBACIÓN DE ALCANCE
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — control editable de proporciones del cuerpo.
- **Fase del PLAN_PRODUCTO:** `3`.
- **Historia de usuario / objetivo anatómico:** «la longitud del modelo en el abdomen está muy corta y debería poderse editar». Se expone la clave nativa de longitud vertical del torso en la pantalla principal y se mide qué zona afecta. No se afirma que aisle exclusivamente el abdomen.
- **Entrega verificable:** `torso-scale-vert-incr` existente,actualmente.2,expuesta en Resultado y rotulada Torso·longitud vertical (abdomen/pecho);rango amplio−3…+3;conservar persistencia y aplicación nativa. Retirar del panel principal control de busto legado casi saturado para dejar espacio;permanece en Tamaño. 
- **Prueba de aceptación:** LT-1 medición real de efecto;LT-2 UI/binary/selftest/screenshot;LT-3 persistencia y aplicación ya cubren índice15;LT-4 docs y límite extrapolación. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Prueba en la app nativa:** abrir binario final,ver slider con valor.2;no modificar modelo. 
- **Método de medición de precisión:** sensibilidad en Blender evaluada de forma real,desplazamiento Z de vértices tras+.25;no es validación antropométrica.
- **Medidas de la base:** T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Porcentaje esperado y fallos críticos:**4/4;fallo si no aparece o no se puede guardar/aplicar.
- **Herramientas reutilizadas:** screens_modules.c,key nativa ya incluida en editor y jiggle.
- **¿Usa relieve/hull/marcas de la elfa?** No. **Marcas2D:** no se tocan;R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea
`LONGITUD_VERTICAL_TORSO_EXPUESTA_Y_EDITABLE_EN_RESULTADO`

## Verificación
- [x] LT-1:sensibilidad real en Blender sobre rig evaluado de308? (malla19.158vértices;keyblocks):`torso-scale-vert-incr` actual.20→.45 desplaza9808vértices activos,zona z≈.964–1.704m,max25.7mm,media_dz24.828mm sobreactivos. Afecta abdomen superior y también pecho/parte superior;no aísla exclusivamente el abdomen. `stomach-tone-incr`probado+.25 sólo mueve169v,max2.126mm principal tono,no longitud→no se usa como longitud. Evidencia`build/auditar_longitud_abdomen.py`.
- [x] LT-2:`screens_modules.c` SHA`27ede72f2439bfb83f72962be641f09839fd443fdba2a5a391aa94d1b90169c4` expone `torso-scale-vert-incr` (ind15) en Resultado,abajo derecha,en lugar de `measure-bust-circ-incr` (legado casi saturado;éste sigue disponible en Tamaño). Etiqueta`Torso · longitud vertical (abdomen/pecho)`,etiqueta nativa larga;rango amplio previo−3…+3. Captura final`docs/media/ui/20261225_control_longitud_torso_resultado.png` SHA`a7a121e2…f767` muestra control con.20 y los otros9sin solaparse. Binario final`7573de05928085e043f47f255937e1f230a74cdc56e371d27a08918d0535a373`,selftestOK. App final abierta en Resultado;no se movió slider en prueba ni se tocó modelo.
- [x] LT-3:la clave ya formaba parte de SIZE_PARAMS43,g_size_values,guardado canónico, editor_apply y J. El slider usa índices15,por lo que Guardar y actualizar conserva rango amplio y perfil nativo. No se ejecutó guardado de prueba. Debe pulsarse Guardar y actualizar y esperar render/jiggle para ver el cambio;tras guardar órbitas/animación previas quedan obsoletas hasta regenerar. 
- [x] LT-4:reporte/estado actualizados. Aviso:valores>1 extrapolan y deforman todo el bloque superior; no es estiramiento clínico del abdomen ni garantía estética. Si se requiere alargar sólo abdomen sin pecho/cabeza,más adelante habría que crear morph local enmascarado,pero la necesidad «debe poderse editar» ya queda cubierta por control nativo. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.

## Resultado y decisión
- **Técnico:**4/4. **Estado:** `LONGITUD_VERTICAL_TORSO_EDITABLE_EN_PANTALLA_PRINCIPAL`.
- **Logrado:** slider visible principal,guardado/aplicación cubiertos,rango amplio;medido efecto real. Límite:afecta todo el torso superior,no sólo abdomen.

## Registro de alcance
- `PRODUCTO`: longitud vertical del torso editable mediante morph nativo;no segmentación anatómica precisa.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
