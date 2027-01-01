# Reporte — 2026-12-26 — Órbitas automáticas después de cada cambio aplicado

## COMPROBACIÓN DE ALCANCE
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — vista rotatoria del modelo editable.
- **Fase del PLAN_PRODUCTO:** `3`.
- **Historia de usuario / objetivo anatómico:** «después de hacer cambios en el modelo ya no gira». La órbita pertenecía al candidato anterior;la guardia la ocultaba pero era necesario regenerarla manualmente. Se automatiza la regeneración en la cadena posterior al apply.
- **Entrega verificable:** nueva acción`orbitas` en trazo_laboratorio_acciones cmds y deps["aplicar"] tras jiggle_ligero. Cada apply real regenera ocho vistas sobre blend final con cámara adaptativa,frescas. Probar ejecutando apply del estado actual sin alterarlo;verificar manifiesto coincide candidate,mtimes;app nativa Giro. 
- **Prueba de aceptación:** OA-1 entrada orbitas;OA-2 apply final rc0 con auto jiggle+orbitas;OA-3 manifiesto órbita coincide blend y más nuevo que frontal;OA-4 prueba nativa de giro postapply;OA-5 docs/límite animación. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Prueba en la app nativa:** tras auto-orbitas,clic Girar> y captura cambio. 
- **Método de medición de precisión:** no aplica; SHA,mtimes,ocho ángulos.
- **Medidas de la base:** T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Porcentaje esperado y fallos críticos:**5/5;fallo si órbita vieja o apply falla por etapa añadida.
- **Herramientas reutilizadas:** blender_t3_turnaround.py,trazo_laboratorio_acciones.py.
- **¿Usa relieve/hull/marcas de la elfa?** No. **Marcas2D:** no se tocan;R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea
`ORBITAS_AUTOMATICAS_TRAS_APPLY_VERIFICADAS_EN_APP_NATIVA`

## Verificación
- [x] OA-1:`tools/trazo_laboratorio_acciones.py` SHA`7ddaae1a03ea524be613f81193fcfe737b6dcd9d9e3e29b18982d790b6f8c88b`:añadida cmds["orbitas"]=Blender background candidate→blender_t3_turnaround.py outdir orbit samples8;deps["aplicar"] ahora recetas,informe,review,jiggle_ligero,orbitas. Si etapa previa falla no continúa. No se añadió dependencia a otras acciones.
- [x] OA-2:ejecutado `trazo_laboratorio_acciones.py aplicar` real sobre estado actual`6bf8be660945b95234f04bcbb670dbd27453b2885fe42829f3646c1665103b88` sin cambiar dosis. Salida0,wall127.2s,laboratorioTERMINADO_OK,auto_statusOK,returncodes[(recetas0,.08),(informe0,.2),(review0,.25),(jiggle_ligero0,14.21),(orbitas0,73.98)]. Evidencia`build/aplicar_con_orbitas_auto.log`;jiggle sincronizado estado6bf. 
- [x] OA-3:candidate blend final`a170525fe95efdbabf8c00fb854ea37c3fff6c2684d989816634af8767f4fed7`;órbita fuente coincide exactamente;8hashes distintos;manifiesto`TURNAROUND_MANIFEST.json` SHA`fe64213a144cb71e466a8bf57ac14292ecbca0888a74560e9798f7e6d84bc955`,generado2026-12-26T08:56:28Z;frontal render SHA`8c0e80709aa251977585cc6ac3fd58c78ffd79923ab3b12a3ec5d1b337026f6f`mtime08:55:26Z;órbita posterior→frescura cumple. State sigue6bf8be66…,distancia0.0.
- [x] OA-4:app nativa con binario final`da685114…a2b8` ya abierta detectó archivos nuevos;clic dirigido a ventana:Módulos→Resultado mostró frontal fresco,captura `docs/media/ui/20261226_giro45_tras_orbitas_automaticas.png` SHA`a90372ad…8cd5`:tras clic Girar> aparece vista girada a+45°,rétuloGiro+45°,render real candidato. Confirmado que gira tras el apply sin intervención manual. La app quedó abierta en esa vista. No se guardó nueva dosis. 
- [x] OA-5:reporte/estado actualizados. Alcance:se automatizan las ocho vistas orbitales estáticas. La animación360°+jiggle lateral periódico es otro derivado aparte que aún debe regenerarse tras cada nuevo apply;la UI la oculta si queda obsoleta. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.

## Resultado y decisión
- **Técnico:**5/5. **Estado:** `ROTACION_AUTOMATICA_POST_APPLY_OPERATIVA`.
- **Logrado:**cada apply real regenera jiggle y luego ocho órbitas;candidato y manifest coinciden;giro +45 verificado en app tras el proceso. Tiempo añadido≈74s al apply. No requiere recompilar binario. 

## Registro de alcance
- `PRODUCTO`: automatización de vistas orbitales tras aplicar cambios;no animación jiggle.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.

## Segunda corrección — tras apply deben quedar disponibles tanto Girar como Reproducir
- Usuario:«sigue sin girar o reproducir cuando se le aplican cambios». Diagnóstico real:su apply iniciado08:58:52Z aún ejecutaba orbitas cuando se consultó;frontal nuevo09:00:07Z,mientras turn_000/045 se estaban sobrescribiendo;varias vistas mostraban mtimes de dos procesos de apply solapados. `LAB_ESTADO` quedó últimamente en EJECUTANDO/ERROR transitorio y algunos PNG quedaron mezclados. Además la animación nunca estuvo en la cadena automática:sólo se regeneró una vez04:32 y la UI la ocultaba correctamente como obsoleta. 
- `tools/trazo_laboratorio_acciones.py` SHA`ba38c7fd…ef` después de importar os en lock(primer intento falló0.1s `name'os'not defined`,corregido antes de tocar modelo). deps aplicar ahora recetas→informe→review→jiggle_ligero→orbitas→jiggle_periodico→animacion_giratoria. nuevos cmds Blender background:periodic rig desde jiggle blend;animación desde rig periódico con outdirjiggle_spin. Lock exclusivo `build/trazo_aplicar.lock` impide dos cadenas concurrentes;si existe devuelve aviso APLICAR_YA_EN_CURSO y no lanza renders. Se comprobó lock ausente al final.
- `screens_modules.c` SHA`7e81a383812a73747c9fe5bcff30f973ddb09e933a5882ea14a8800a0ac86a3d`:orbit freshness ya no depende de PNG individual sino `TURNAROUND_MANIFEST.json` final escrito tras todas las vistas;anim freshness usa `SPIN_JIGGLE_MANIFEST.json` final. Mientras se regeneran,archivos viejos/parciales no se muestran;al completar ambos son posteriores al frontal y se habilitan. Binario final`791f5f55dd88944b03eb9bde25aeb49040b69fd647c4177d27c8684f6877129f`,buildrc0/selftestOK.
- Prueba real cadena completa final:estado actual746e4562…;salida0,TERMINADO_OK,wall211.4s,auto_statusOK. Pasos devueltos0:recetas.08s,informe.19s,review.25s,jiggle_ligero13.39s,orbitas67.13s,jiggle_periodico11.19s,animacion_giratoria83.7s. Bloqueo eliminado al final. Candidato final35bd0dbd…8000,render frontal nuevo35b88b7a…ab3d;TURNAROUND_MANIFEST fuente coincide,mtime09:05:07Z;SPIN manifest mtime09:06:42Z posterior al frontal,acciónTrazo_Jiggle_Periodico_Lateral,período3s,3ciclos,fuente derivada e12c613c…5f01. Rig periódico fuente jiggle b64d…actual coincide,zmax0,error roundtrip0. Evidencia `build/aplicar_con_animacion_auto.log`. 
- Límite de cierre:se intentó lanzar binario791f por CUA,timeout20s sin dejar proceso;no se pudo hacer captura nativa final de esta cadena. La verificación es por salidas reales del despachador/manifiestos mtimes y build/selftest;las pruebas nativas anteriores sí confirmaron botones con archivos actualizados. Para el usuario:tras pulsar Guardar y actualizar debe esperar a que termine toda la cadena(≈3.5min medidos);durante ese intervalo la app mantiene vistas viejas ocultas y al finalizar aparecen Girar y Reproducir del candidato nuevo. Si Guardar se pulsa dos veces,segunda llamada no inicia otro render. App no quedó abierta al cierre por timeout. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
