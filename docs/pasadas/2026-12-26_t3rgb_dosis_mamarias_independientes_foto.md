# Reporte — 2026-12-26 — Dosis mamarias independientes derivadas de la medición aproximada

## COMPROBACIÓN DE ALCANCE
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — edición mamaria mediante dosis separadas.
- **Fase del PLAN_PRODUCTO:** `3`.
- **Historia de usuario / objetivo anatómico:** «ahora aplica esas medidas en dosis independientes para que con cada foto podamos hacer más preciso el proceso». Se separan tres canales de medición con un control asignado y se aplica una propuesta exploratoria a copia,con backup reversible;no se afirma ortogonalidad de efectos ni calibración lateral validada.
- **Entrega verificable:** herramienta `tools/trazo_dosis_mamarias_independientes.py`;registro de dosis por foto en `forward_senos/DOSIS_MAMARIAS_FOTO_20261226.json`;backup del estado;estado actualizado sólo en tres controles mamarios;apply real y artefactos;reporte.
- **Prueba de aceptación:** DM-1 tres canales y trazabilidad;DM-2 dosis calculadas;DM-3 backup/estado sólo tres cambios;DM-4 apply y sincronía;DM-5 límites/documentación. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Prueba en la app nativa:** no se afirma nueva captura nativa en esta pasada si CUA no responde;núcleo se verifica por estado/aplicador/manifiestos. Resultado de producto no se autodeclara suficiente sin clic/persistencia.
- **Método de medición de precisión:** propuesta heurística basada en perfil2D aprox. La dosis de tamaño usa rango OFAT frontal;proyección usa dirección geométrica nativa y estimación neutral directa;predominio inferior usa fracción de área lateral. No hay precisión clínica ni modelo lateral entrenado.
- **Medidas de la base:** T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233. No se desbloquea presentación como personaje aprobado.
- **Porcentaje esperado y fallos críticos:**4/5 técnico;fallo si cambios se aplican fuera de copia reversible o se presentan como precisión validada. 
- **¿Usa relieve/hull/marcas de la elfa?** No. **Marcas2D:** no se tocan;R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea
`DOSIS_MAMARIAS_INDEPENDIENTES_POR_FOTO_APLICADAS_EXPLORATORIAS / SIN_VALIDACION_LATERAL`

## Verificación
- [x] DM-1:`tools/trazo_dosis_mamarias_independientes.py` SHA`58ce8a2ee34be44349fafba23a787a096ee4275a0b2f1d515a37a62978e59820` creado;errores corregidos antes de ejecutar dosis(variable local `low` no definida en main).Ledger`docs/references/motor_proporciones/t3_rgb_v2/forward_senos/DOSIS_MAMARIAS_FOTO_20261226.json` SHA`d046acaf13da76e7dd4b6599e749dc9bd1f187eaf296067c51ba1757e1526b92`.Tres canales con fuente,unidad,control,dosis,fórmula,calidad y conservados. Independencia es de libro mayor:una entrada y un control asignado por canal;se declara que efectos de morphs nativos se solapan.
- [x] DM-2:C1 tamaño frontal entrada normalizada.775776;curva OFAT ya existente dosis0/.6565556,dosis1/.7548688;objetivo real grande satura→dosis1.000. C2 proyección medida.13436 vs referencia neutral T3 geométrica aprox.101;dirección nativa point-decr positiva mueve hacia atrás y reduce relieve→dosis mínima0.000 (el1.92 manual era reducción extrema). C3 área polo inferior.5538>mitad;neutro volumen.36667+(.0538×1.27)=.435. Reglas C2/C3 heurísticas provisionales,no calibración entrenada lateral.
- [x] DM-3:backup nuevo `build/backup_pre_dosis_mamarias_independientes_20261226/` con estado/aplicar/lab previos. Estado previo80032871…7c. Cambiados SÓLO:measure-bust-circ-incr .999236→**1.000**;breast-point-decr1.92→**0.000**;breast-volume-vert-down.61→**.435**. Conservados:trazo_breast_scale_v1.55,breast-trans-down.80,breast-dist-decr.0 y resto del cuerpo. Estado nuevo`e196ce7f9ae76ffdab44ee6ee794da3361313d15ebc0a5da546bfc2efa579220`,metadato dosis_mamarias_independientes con ledger hash/anterior/aplicado.
- [x] DM-4:apply real por despachador,exit0,laboratorioTERMINADO_OK,241.25s;auto pasos recetas/informe/review/jiggle_ligero14.48s,orbitas79.19s,jiggle_periodico12.81s,animacion_giratoria95.93s todos0. Estado manifiesto coincide e196…;blend final`201f1a21b275592118e8528d1ad83033a0bbfbf3e262b541614fd7fed9730ebe`;frontal`24723b1aa8ccfc91c3b141a722c021e92298b5c7594d44c129c7a89fe65f86e5`. Lectura real de seis controles mamarios confirma tres dosis y tres conservados. Jiggle sincronizado estado actual,GLBimportOK[86,2,2,2]. Evidencia log`build/aplicar_dosis_mamarias_foto.log`.
- [x] DM-5:esta pasada no hizo prueba nativa de clic/pantalla nueva;resultado PRODUCTO no se autodeclara suficiente sin esa prueba,queda propuesta exploratoria aplicada a copia. No se afirma mejor precisión ni semejanza aún:falta generar vistas laterales del modelo resultante y medir la aproximación con reglas calibradas/repetir fotos;histéresis/medias y confianza por foto pendientes. dosis point0 no ocasiona deformación imposible por rango nativo;frontal dosis1 dentro de rango;volume.435 moderada. La escala radial.55 manual puede confundir proyección pero se conserva por decisión. No validación médica;T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.

## Resultado y decisión
- **Técnico:**5/5 registros;prueba nativa nueva no ejecutada. **Estado:**`DOSIS_POR_FOTO_APLICADAS_EN_COPIA / CANALES_INDEPENDIENTES_DE_LIBRO_MAYOR / CALIBRACION_LATERAL_PENDIENTE`.
- **Logrado:**medición lateral ya produce tres dosis separadas y éstas están aplicadas al candidato actual con backup;tamaño saturó1,proyección bajó1.92→0,volumen inferior.61→.435. Próximo avance real:cada nueva frontal actualiza sólo C1 y cada lateral C2/C3,con mediana/dispersión por fotos,y calibrar con render lateral para verificar que la forma se acerca en vez de suponerlo.

## Registro de alcance
- `PRODUCTO`: propuesta mamaria exploratoria separada por canales;no validación ni independencia física.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
