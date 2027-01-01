# Reporte — 2026-12-25 — Ojos/accesorios siguen morphs y vista/ventana ampliadas

## COMPROBACIÓN DE ALCANCE
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — coherencia visual del candidato editado y presentación.
- **Fase del PLAN_PRODUCTO:** `3`.
- **Historia de usuario / objetivo anatómico:** al alargar abdomen los ojos no siguieron al modelo; vista demasiado corta, recomienda vista y ventana más grandes. No se cambia la anatomía ni el estado del usuario,se corrige propagación de morphs a mallas faciales secundarias y layout nativo.
- **Entrega verificable:** aplicador transfiere a eyebrow001,eyelashes01,high-poly una clave de seguimiento derivada de la deformación de la malla corporal (mismos valores actuales); comprobar world bounds siguen cráneo y ojos no quedan atrás;re-aplicar estado actual torso2.03,build app window1520×1000, art460×613,tarjeta760,botones reubicados;selftest y prueba nativa screenshot.
- **Prueba de aceptación:** EO-1 mallas accesorias con shape key correctiva y render;EO-2 reaplicado estado actual con backup;EO-3 UI amplia build/selftest;EO-4 prueba nativa;EO-5 docs/límites. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Prueba en la app nativa:** abrir binario nuevo y captura;ventana más grande verificable.
- **Método de medición de precisión:** correspondencia nearest-neighbor por distancia sobre malla en reposo para transferir desplazamiento;post-medición de bounds/gap accesorio-cuerpo antes/después. No es verdad anatómica.
- **Medidas de la base:** T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Porcentaje esperado y fallos críticos:**5/5;fallo si accesorios no deforman o app no muestra mejor vista.
- **Herramientas reutilizadas:** blender_t3_editor_apply,despachador,jiggle,screens_modules.c,main_win32.c.
- **¿Usa relieve/hull/marcas de la elfa?** No. **Marcas2D:** no se tocan;R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea
`OJOS_Y_ACCESORIOS_SIGUEN_MORPHS / VISTA_VENTANA_Y_ENCUADRE_AMPLIADOS_VERIFICADOS`

## Verificación
- [x] EO-1: `tools/blender_t3_editor_apply.py` SHA`52c96c61…9df4`:nueva `add_facial_follow_keys` después de fijar todas las claves corporales. Diagnóstico:body19.158v/86keys;accesorios separados `eyebrow001`124v,`eyelashes01`250v,`high-poly`1064v tenían armadura pero cero shape keys. Se crea en copia Basis+`trazo_seguir_cuerpo_morphs_v1` transferida por vértice corporal más cercano en reposo (dist máx transferencia8.03/11.19/23.07mm). Con estado torso2.03 desplazamientos transferidos máximos216.9893/216.0897/217.4043mm,medios216.2078/214.9512/214.9524mm;ya siguen cráneo. No se guarda clave en T3 fuente. Tras deformar bounds accesorios cejas z1.791–1.807,pestañas1.778–1.798,ojos/highpoly1.770–1.807,a la altura de la cabeza;render revisado muestra rostro completo con ojos integrados.
- [x] EO-2:backup `build/backup_pre_correccion_ojos_20261226/`91archivos SHA`0e5782fb…f517` estado usuario60c2…,blend anterior4c725f…. Reaplicado dos veces:mismo estado usuario`60c2fa79…34b6`,torso`2.03`;primera reaplicación verificó seguimiento pero captura reveló recorte por cámara fija. Añadido `render_framing` adaptativo ortográfico: bounds world z[.003514,1.891660],altura1.888146m,centro.947587m,coverage=max(altura,ancho/aspect)*1.12=2.114724m vs anterior1.714792;horizontalcoverage1.586m. Segunda reaplicación final rc0,laboratorioTERMINADO_OK incl.jiggle,54.74s,candidato`2052791385cb0b78b77e4ed3d147f7f987529400a69730db3e159ba1f4293e41`,render`d18e8e0bc9347358adeb4756a741404f5ef8dd733fa89687fcaa87a0080bde95`,GLB reimportOK[jiggle shape_key_counts86,2,2,2],jiggle sincronizado estado60c…. Render revisado900×1200:modelo completo desde cabeza a pies con margen;copia docs/media/3d/.../20261226_abdomen_2p03_encuadre_completo_ojos.png SHA`d18e8e0b…de95`. Estado usuario no fue alterado por el agente;contenido2.03 ya había sido guardado por usuario.
- [x] EO-3:`screens_modules.c` SHA`47c687f3…0d35`:tarjeta Resultado620→760px,preview360×480→460×613,rightrx+410→+510,ancho reajustado,botones Girar<140px,Girar>140px,Reproducir164px reubicados y reducidos no;rótulos/time reubicados. `main_win32.c` SHA`c9dced2e…9752`:ventana inicial1280×860→1520×1000 cliente. Binario final`35c666e6bb0ca7f38a45beb992776c1c240a7eeb7ef7e59c23bb276528299a7d`,buildrc0,selftest **OK**.
- [x] EO-4:app nativa abierta,window bounds reportados1522×1032(captura1536×1039 vs anterior1296×899);interfaz completa cabe:tarjeta mayor,preview460×613 (≈22% más ancho y≈23% más alto en píxeles mostrados),controles curados. Captura final nativa`docs/media/ui/20261226_app_grande_ojos_corregidos.png` SHA`e0dc1e71…8fe0` muestra cuerpo entero,rostro con ojos juntos,y todos los controles. Se cerró duplicado de launch. Órbitas regeneradas sobre blend final205279…,8vistas/manifiesto SHA`928e2e54…5d4`;rotación manual vuelve a estar vigente. La animación base+jiggle anterior queda obsoleta tras este apply y la UI la oculta hasta regenerarla;no se afirma regenerada en esta pasada.
- [x] EO-5:reporte/estado actualizados. Límites:transferencia es corrección de adherencia por vecino más cercano,no validación anatómica;desplazamientos≈217mm son consecuencia de torso2.03 muy por encima de dosis de diseño,extrapolación extrema;ojos se ven oscuros/rojos por material/iluminación,no se juzga estética. Futuro cambio de estado requiere Guardar y actualizar,reaplica corrección;órbita/animación deben regenerarse. App final abierta en Resultado ampliado mostrando render nuevo. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.

## Resultado y decisión
- **Técnico:**5/5. **Estado:** `ACCESORIOS_FACIALES_SIGUEN_CORRECTAMENTE_EL_CUERPO / VISTA_AMPLIADA_CON_ENCUADRE_ADAPTATIVO`.
- **Logrado:** ojos,cejas,pestañas y malla facial auxiliar ahora reciben deformación;ventana1520×1000,preview460×613,encuadre adaptativo muestra cuerpo completo. No se modificó manualmente estado. 

## Registro de alcance
- `PRODUCTO`: ojos/accesorios siguen deformación del cuerpo y presentación más grande.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
