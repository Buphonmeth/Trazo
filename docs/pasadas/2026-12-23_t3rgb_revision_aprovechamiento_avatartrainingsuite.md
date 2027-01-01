# Reporte de pasada — 2026-12-23 — T3-RGB: revisión de aprovechamiento de AvatarTrainingSuite

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; auditoría de lo que queda utilizable en la app nativa existente `AvatarTrainingSuite` para integrar los módulos recientes.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Revisa la aplicación que se tenía antes llamada AvatarTrainingSuite y ve qué queda ahí útil.»
- **Entrega verificable:** informe `docs/REVISION_APROVECHAMIENTO_AVATARTRAININGSUITE.md`;sin cambiar código,binarios ni datos. Inventario estático de `app/src/main/c`,`tools/`,`dist/`,estado de UI y límites.
- **Prueba de aceptación (AAR-1–AAR-5):**
  - AAR-1: registrar binario actual,hash,tamaño,fecha y fuente/entrada de compilación;distinguir documentación histórica de estado actual de código.
  - AAR-2: enumerar capacidades nativas que siguen conectadas hoy:Inicio,y pantalla Módulos con sus6 pestañas,botones y herramientas que lanzan (y cuáles sólo abren documentos).
  - AAR-3: identificar piezas parcialmente reutilizables para el nuevo flujo:shell Win32,worker asíncrono,base de referencias,TrazoMeasure/TrazoCompare,wireframes,CharacterSpec3D/prototipo de personaje,etc.
  - AAR-4: marcar código legacy oculto/experimental y riesgos:rutas/hashes fijos,dependencia de archivos de estado,paquete fuente desactualizado,interfaz de personaje no accesible hoy,datos recientes ausentes de la UI.
  - AAR-5: priorizar qué reutilizar y qué no,con una propuesta de integración compatible con:informe de33 etapas,aviso best-effort,cuerpo primero sin ropa,detalles reutilizables y vestir al final. Sin declarar PRODUCTO suficiente ni cambiar gates.
  Se exige5/5 documental.
- **Prueba en la app nativa:** revisión estática de la app existente y su binario;no se modifica ni se requiere clic nuevo. Cualquier prueba futura de usuario sigue siendo obligatoria para declarar capacidad.
- **Método de medición de precisión:** no aplica;auditoría de software.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**5/5. **Reutiliza:** app/src/main/c,tools/trazo_app_worker.py,trazo_character.py,dist. **Referencias de la elfa:** no se tocan.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] AAR-1: registrado binario actual (711 329 bytes,SHA `48fecebf…`,2026-12-22),fuente C viva y compilador;ZIP fuente marcado desactualizado. PASS.
- [x] AAR-2: inventariadas las capacidades visibles:Inicio con botón único de base local;Módulos con6 pestañas y acciones concretas/enlaces. PASS.
- [x] AAR-3: identificadas piezas reutilizables:shell Win32,worker asíncrono,flujo de referencias,TrazoMeasure/TrazoCompare,SC_CHAR3D,worker de personaje,CharacterSpec3D. PASS.
- [x] AAR-4: separados legacy oculto/experimental,enlaces sin acción,estado de UI desactualizado y riesgos de rutas/estado limitado. PASS.
- [x] AAR-5: entregada prioridad de integración respetando cuerpo primero,detalle después,vestuario al final y recetas reutilizables. PASS.

### Entrega

`docs/REVISION_APROVECHAMIENTO_AVATARTRAININGSUITE.md`: conclusión = conservar AvatarTrainingSuite como cáscara nativa,centro de estado y puente de ejecución;reutilizar hub/worker/`CharacterSpec3D` como germen del editor por etapas;no presentar el motor T3-RGB como integrado. La app y el binario no se modificaron.

## Resultado
- **AAR PASA5/5 documental.** La aplicación antigua sigue siendo valiosa como interfaz Win32 y orquestador local,pero el motor nuevo está desconectado de ella. La mayor oportunidad es convertir el prototipo `SC_CHAR3D` bloqueado y el hub de módulos en un editor por etapas que lea el informe local de33 etapas y el registro de trabajos/notificaciones. No se tocó el ejecutable ni ningún activo.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
