# Reporte de pasada — 2026-12-23 — T3-RGB: aprovechar la app nativa y limpiar duplicados obsoletos

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; aprovechamiento de `AvatarTrainingSuite` como cáscara nativa para el motor nuevo y primera limpieza de artefactos obsoletos.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Aprovéchala y elimina lo que no sirve o está al nivel de nuestra aplicación.» Se interpreta como: usar la app nativa existente para enseñar/operar el motor T3-RGB y retirar de `dist/` copias antiguas que sólo confunden;no borrar referencias ni activos que la app aún necesita.
- **Entrega verificable:** nueva pestaña nativa **T3-RGB** en `SC_MODULES` (la séptima),soportada por campos nuevos en `UI_MODULES_STATUS.txt`;botones para **regenerar informe local**,verlo y abrir índice/notificaciones;preview real y build alterno. Además manifiesto de hashes y eliminación de los ejecutables variantes obsoletos y ZIP fuente desactualizado de `dist/`,dejando sólo el ejecutable principal actual y el solver independiente.
- **Prueba de aceptación (APPT3-1–APPT3-6):**
  - APPT3-1: `trazo_ui_status.py` añade metadatos reales del informe local de33 etapas,estado unificado,fusión,solver,BODY2,pointmap y última notificación,sin eliminar campos que la UI actual usa.
  - APPT3-2: `screens_modules.c` añade pestaña6 «T3-RGB» con estado real,lectura desde `UI_MODULES_STATUS.txt`,y acciones conectadas:Regenerar informe local,Ver informe,Ver índice,Ver notificaciones. `app.c`/preview admite `modules_t3rgb`;compila app y preview.
  - APPT3-3: captura nativa del preview `build/preview/modules_t3rgb.png` muestra la séptima pestaña y cifras reales;se revisa visualmente. Todo click de ratón real en ventana sigue pendiente si no se prueba CUA;no declarar producto completo.
  - APPT3-4: limpieza de `dist/`:se guarda antes un manifiesto con nombres,bytes,SHA-256 de los retirados;se eliminan las8 copias `AvatarTrainingSuite_*.exe` antiguas y `AvatarTrainingSuite-source.zip` +`.sha256`;se conservan `AvatarTrainingSuite.exe`,`TrazoSolver.exe`,`TrazoMeasure`,`TrazoCompare` y todos los assets/referencias. No se borra código fuente todavía:la app actual lo compila y retirarlo exige refactor mayor;se deja documentado como deuda.
  - APPT3-5: recompilar app principal en copia alterna,verificar al menos preview nuevo y tests de infraestructura;si compila correctamente respaldar el binario anterior en `build/` e instalar el nuevo `dist/AvatarTrainingSuite.exe` actualizando SHA. Si falla,no reemplazar principal.
  - APPT3-6: límites/integridad:la pestaña lee reportes/estructuras locales,no habilita personaje3D aprobado ni R3;`measurement_fit=false`;T3/assets intactos;las notificaciones de la app son del proceso local existente,no DSH;se actualiza informe local si procede y validación de integración.
  Se exige6/6 de ejecución;la prueba nativa de clic real se informa aparte.
- **Prueba en la app nativa:** se compila el shell Win32 y se renderiza la séptima pestaña con el mismo `app_render_screen` del preview;se inspecciona BMP/PNG. No se declara clic real sin prueba.
- **Método de medición de precisión:** no aplica;integración UI/status.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**6/6 de ejecución. **Reutiliza:** shell Win32 de AvatarTrainingSuite,screens_modules,plat_start_tool,trazo_ui_status,informe local,notificaciones. **Referencias de la elfa:** no se tocan.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] APPT3-1: `trazo_ui_status.py` añade campos `t3rgb_*` con informe,observación,fusión,solver,BODY2,pointmap y aviso real;filtra selftests sintéticos de la UI. Estado con341 campos. PASS.
- [x] APPT3-2: `screens_modules.c` añade séptima pestaña **T3-RGB**;`app.c` y el preview admiten `modules_t3rgb`;app y preview compilan OK. PASS.
- [x] APPT3-3: captura nativa `build/preview/modules_t3rgb.png` (1280×860) revisada: muestra pestaña,34 etapas,hashes/consistencia OK,cifras A/B/C,solver,BODY2,pointmap y aviso. PASS de preview;clic real pendiente.
- [x] APPT3-4: manifiesto de retirada guardado;se eliminaron8 EXE variantes+ZIP fuente+`.sha256`=11 archivos. Se conservan ejecutable principal,TrazoSolver,TrazoMeasure/TrazoCompare y todos los assets/referencias. PASS.
- [x] APPT3-5: app/preview compilados OK;`test_core.exe` **65/65 OK**. Binario anterior respaldado en `build/AvatarTrainingSuite_pre_t3rgb_20261223.exe`;nuevo principal instalado con SHA `92d4a3d9…` y717526 bytes. PASS.
- [x] APPT3-6: ningún gate abierto;`measurement_fit=false`;sin cambios a T3/referencias;límites documentados. PASS.

### Resultado material

- **Nueva pestaña nativa:** Módulos → T3-RGB. Lee `UI_MODULES_STATUS.txt` generado con datos reales.
- **Resumen visible:**34 etapas del informe,hashes OK,consistencia OK,T3 OK;887 detecciones/186 siluetas/186 emparejadas;fusión A53/B701/C133;solver IoU0,6789→0,7220,landmarks25,07→17,39 px;BODY2 55 anchuras;pointmap2 poses;último aviso `informe_listo OK`.
- **Acciones:** «Regenerar informe local» inicia `trazo_rgb_informe_local.py`;«Ver informe»,«Ver índice JSON» y «Ver notificaciones» abren artefactos reales. Se comprobó el script y el render del botón;no se probó clic real CUA.
- **Informe local:**ahora **34 etapas**;34/34 hashes OK,34/34 validaciones consistentes;SHA T3 OK;`measurement_fit=false`.
- **Limpieza:** `dist/` queda con `AvatarTrainingSuite.exe` (nuevo) y las herramientas principales;se retiraron copias antiguas y ZIP fuente desactualizado. Manifiesto en `docs/archivo/avatartrainingsuite_limpieza_20261223/REMOVED_DIST.json`.
- **Integración registrada:** `t3_rgb_v2/app_integracion_t3rgb_R1/{APP_T3RGB_INTEGRACION.json,VALIDACION_APPT3.json}` → **APPT3 6/6**,dictamen `INTEGRACION_NATIVA_PARCIAL`.

**Deuda que no se puede disfrazar:** el código fuente legacy sigue compilado porque `app.c` lo referencia y retirarlo exige un refactor de dependencias mayor. Esta pasada retira del producto las copias viejas de `dist/` e integra la primera vista funcional del motor nuevo; **no** conecta aún el editor `SC_CHAR3D` al flujo cuerpo→detalles→ropa ni prueba ratón real.

## Resultado
- **APPT3 PASA6/6 de ejecución.** AvatarTrainingSuite se usó como shell real:la app nativa ya muestra el motor T3-RGB y puede regenerar su informe. Binario nuevo SHA `92d4a3d9727e89dc4386784b305253034e99e59e51facadffd7c891580a56438`;se retiraron11 artefactos obsoletos de `dist/`. Clic real CUA y editor de personaje por etapas siguen pendientes;no se declara producto completo. T3/R3 intactos;`measurement_fit=false`.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
