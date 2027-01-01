# Reporte — 2026-12-25 — Vista giratoria del candidato en Resultado

## COMPROBACIÓN DE ALCANCE
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — observación del cuerpo editable desde varios ángulos.
- **Fase del PLAN_PRODUCTO:** `3`.
- **Historia de usuario / objetivo anatómico:** «el modelo debería girar para poder ver los cambios». El panel de Resultado era una imagen frontal fija y ocultaba cambios de profundidad/contorno. Se añaden ocho vistas orbitales reales y botones Girar ←/→ en la app nativa.
- **Entrega verificable:** renderizar candidato actual desde0°,45°…315° con cámara ortográfica orbitando e iluminación co-rotada; manifiesto SHA del candidato/modelo; UI nativa botones que cambian imagen y rótulo; compilar/selftest; prueba de clics reales si CUA disponible; evitar usar órbitas obsoletas tras un apply nuevo. No modificar geometría/estado/modelo. 
- **Prueba de aceptación:** VG-1 ocho PNG válidos distintos, manifiesto coincide blend candidato; VG-2 UI selecciona ruta por ángulo, botones cambian; VG-3 build/selftest; VG-4 prueba nativa de giro si se puede; VG-5 docs/estado. No es aprobación estética. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Prueba en la app nativa:** obligatoria: abrir binario final, Resultado, pulsar Girar y verificar imagen/rótulo cambian. 
- **Método de medición de precisión:** no aplica precisión anatómica; SHA de vistas, mtime posterior al render frontal, dimensiones900x1200. 
- **Medidas de la base:** T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Porcentaje esperado y fallos críticos:**5/5; fallo si sólo hay una vista, botones no cambian imagen o se muestra órbita vieja.
- **Herramientas reutilizadas:** Blender Cycles/cámara existente, `blender_t3_editor_apply.py` como referencia de cámara, app C `screens_modules.c`, `build_win.py`.
- **¿Usa relieve/hull/marcas de la elfa?** No. **Marcas2D:** no se tocan;R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea
`VISTA_ORBITAL_8_ANGULOS_NATIVA_VERIFICADA`

## Verificación
- [x] VG-1: `tools/blender_t3_turnaround.py` SHA`c8501fb7…4f03`; render real del candidato b1acf8a2…983a sin guardar/alterar blend. Salida `docs/media/3d/candidates/t3_editor_state/orbit/TURNAROUND_MANIFEST.json` SHA`989002e6…7dd5`,8 vistas0/45/90/135/180/225/270/315,900×1200,CYCLES CPU8samples,cámara existente ortográfica50mm a radio5.092m centrada z.779m,Key/Fill/Rim co-rotadas,8SHA distintos. Revisado turn_090.png: perfil correctamente iluminado. Generación total~? terminó11:06:10Z. Nada geométrico/JSON de modelo fue modificado por orbitar.
- [x] VG-2: `screens_modules.c` añade8 imágenes orbitales, `Girar <`/`Girar >` ID8220/8221, índice inicial0,rótulos0°/giros/perfil/trasera. Refresco por ruta y sello; si órbita es anterior al render frontal nuevo resetea a frontal en vez de mostrar obsoleta. Defecto inicial de flechas Unicode convertidas en recuadros corregido a etiquetas ASCII; segundo defecto de mtime sólo con ruta CWD reseteaba ángulo corregido buscando las tres rutas.
- [x] VG-3: binario final `dist/AvatarTrainingSuite.exe` SHA`d9f6f2b595dda5c3600da80d4b076dde2689f33e7ea3966342be320a1d19d747`;build rc0,selftest **OK**. Antiguas instancias sin ventana cerradas para desbloquear reemplazo; ningún modelo tocado por ello.
- [x] VG-4: prueba nativa real:CUA abrió binario final,clic Módulos entró a Resultado; captura frontal `docs/media/ui/20261225_vista_giratoria_frontal_app.png` SHA`faac2b93…ddec`; un clic real en Girar > produjo captura `docs/media/ui/20261225_vista_giratoria_45_app.png` SHA`af82d774…945d` mostrando vista girada+tres cuartos,rótulo `Giro +45° · render real del candidato editable`,y mensaje Vista:Giro+45°. El cuerpo renderizado cambió,no sólo el texto. App final quedó abierta en Resultado mostrando giro+45°;botones legibles.
- [x] VG-5: estado/documentación actualizados. Estado del candidato coincide b1acf…/37380a… y órbita manifiesta ese blend. No es viewport interactivo continuo: ocho posiciones discretas cada45°,punto de vista e iluminación rotan,el modelo no se guarda girado. Tras un apply nuevo la órbita queda obsoleta y la UI vuelve al frontal hasta regenerarla. No toca T3 fuente,estado,GLB/jiggle. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.

## Resultado y decisión
- **Porcentaje técnico:**5/5. **Estado:** `ROTACION_DE_VISTA_DISPONIBLE_Y_VERIFICADA_EN_APP_NATIVA`.
- **Logrado:** ocho vistas reales0°–315° y botones nativos que cambian a +45° en clic real. Queda pendiente,si se desea, regenerar automáticamente órbitas tras cada apply o un visor 3D interactivo continuo; esta pasada no lo afirma.

## Registro de alcance
- `PRODUCTO`: rotación de la vista del modelo candidato en la app; no modifica el cuerpo.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.

## Revisión posterior — rotación dejó de mostrarse tras apply del usuario
- Usuario avisó que el modelo ya no gira y pidió valorar base giratoria con jiggle visible. Diagnóstico:órbita manifiesto generada11:06Z sobre blend b1acf8a2…;candidato actual tras guardar/aplicar usuario `3e1db1daee59039588e692cc2501acab04a99d257e028feef97ef582639ca241`,frontal nuevo mtime23:03:07Z. La guardia mtime+hash de la app impidió mostrar órbita vieja,correcto. Estado actual `be55f263…2f61`,jiggle sincronizado,86shapekeys,169huesos,acción84cuadros disponible. 
- **Acción realizada:** regeneradas ocho vistas orbitales sobre blend actual3e1…,8hashes distintos,manifiesto actualizado SHA`87168366…9e99f`,órbita23:05:08Z>frontal23:03:07Z→botones vuelven a funcionar sin recompilar binario. No se modificó blend/estado.
- **Pendiente solicitado:** base giratoria con jiggle visible. Órbitas actuales son imágenes estáticas de cámara/luces; no reproducen tiempo ni jiggle. Siguiente pasada requiere animación de varias decenas de cuadros combinando rotación de plataforma con acción jiggle horneada; render/animated preview y control Play/Pausa en app (loader nativo actual es PNG estático). No se declara hecho todavía.
