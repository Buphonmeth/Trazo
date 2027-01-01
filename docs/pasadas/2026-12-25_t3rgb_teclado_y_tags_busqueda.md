# Reporte de pasada — 2026-12-25 — Teclado en campos de búsqueda y alta de tags

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — usabilidad del editor de búsqueda de referencias de la app nativa.
- **Fase del PLAN_PRODUCTO:** `3` — producto de referencias/medición.
- **Historia de usuario / objetivo anatómico:** «la aplicación no me deja escribir con el teclado y tampoco me deja agregar tags de búsqueda».
- **Diagnóstico inicial:** lectura de `main_win32.c`,`app_char`,`app_key`,`menu_key`,`ui_text_field`. `app_key` llamaba `menu_key` antes del foco: con cualquier menú abierto —la captura del usuario muestra Inicio desplegado— todas las letras se consumían y no llegaban al campo. Prueba CUA con teclas físicas reales `a b c 1 . x` en el quinto sitio mostró `abc1.x` cuando el menú estaba cerrado. Tags: `MAX_SITES` era8 y `tags[8]`; la configuración del usuario ya tiene8 tags, por lo que `ntags<MAX_SITES` impedía mostrar «+ Añadir tag». 
- **Entrega verificable:** prioridad de foco de texto antes de atajos/menú; no abrir menú por Alt/F10 mientras se escribe; WM_CHAR de retroceso no duplicado; capacidad independiente de hasta32 tags; compilar/selftest y prueba nativa real de escritura incluyendo teclas con espacio y de añadir/editar/guardar tags sin pérdida de configuración del usuario.
- **Prueba de aceptación (TX-1–TX-6):**
  - TX-1: reproducir teclado físico real en campo con menú cerrado; documentar que sí entraba `abc1.x`. Identificar intercepción con menú abierto.
  - TX-2: `app_key` atiende edición cuando `ui.focus` antes de `menu_key`; un campo enfocado puede escribir letras,números,espacio,guion,bajo,punto; Escape sale del campo. Proteger que atajos sigan sin foco.
  - TX-3: WM_CHAR de backspace no se encola dos veces; teclas especiales continúan por `app_key`.
  - TX-4: tags con MAX_TAGS32 independiente de sitios8; con8 existentes aparece «+ Añadir tag», se puede crear uno nuevo, editar y guardar más de8; no truncar los existentes.
  - TX-5: prueba nativa real final: escribir con teclado de sistema en sitio/tag aunque antes se haya abierto/cancelado un menú; añadir tag; guardar; verificar archivo y parser; restaurar el estado de archivo del usuario previo a la prueba (no el backup antiguo). No pulsar búsqueda ni aplicar nada. Compilar/selftest/captura.
  - TX-6: actualizar estado/reporte; límites; T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Prueba en la app nativa:** obligatoria, CUA con `useSystemInput:true` para teclas físicas. La app actual está abierta con config del usuario SHA `2a25685b…f9fff9a` y tag `full body reference`; no sobrescribir con backup viejo.
- **Método de medición de precisión:** no aplica; corrección de entrada, sin cambiar medidas ni modelo.
- **Medidas de la base:** T3 NO APROBADO; measurement_fit=false; R1–R6 no validados; R7 0/368233; esta pasada no modifica ni valida la base.
- **Porcentaje esperado y fallos críticos:**6/6 técnicos; fallo si texto no aparece con teclado real, si un menú lo roba, o si no se pueden guardar >8 tags.
- **Herramientas reutilizadas:** `app.c::app_key/app_char`, `menu.c::menu_key`, `ui.c::ui_text_field`, `screens_search.c`. 
- **¿Usa relieve/hull/marcas de la elfa?** No. **Marcas2D:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`TECLADO_CON_FOCO_Y_ALTA_DE_TAGS_VERIFICADOS_EN_APP`

## Verificación

- [x] TX-1: reproducción en app real abierta por usuario: pantalla Búsqueda mostraba el menú `Inicio` desplegado; `app_key` llamaba `menu_key` antes de `if (ui.focus)`, por lo que con cualquier menú abierto las letras se consumían en vez de enviarse al campo. Con el menú cerrado, clic físico en el quinto sitio y teclas de sistema reales `a b c 1 . x` mostraron `abc1.x`. La escritura de letras funciona; el fallo es la prioridad del menú. 
- [x] TX-2: `app.c` SHA `2b2ed052…1550` mueve el bloque `if (a->ui.focus)` antes de `menu_key`. F10/Alt no abren menú mientras se escribe; Escape sale del campo; sin foco los atajos globales siguen igual. Prueba nativa final en binario `36b6f061…0677`: se enfocó un sitio, se pulsó F10 real y luego teclas/espacio; **F10 no desplegó el menú** y el texto llegó al campo. Evidencia `docs/media/ui/20261225_teclado_campo_con_foco.png` SHA `3a1d3b9e…a387`.
- [x] TX-3: `app_char` ignora WM_CHAR de retroceso(8) porque `app_key` ya encoló el código negativo -8; evita doble borrado. Las teclas especiales de edición siguen llegando sólo por `app_key`. Se verificó compilación/selftest; no se hizo una prueba dedicada de contar caracteres tras mantener retroceso físico.
- [x] TX-4: `screens_search.c` SHA `a922a2c3…da81` separa `MAX_SITES=8` de `MAX_TAGS=32`; `tags[32][64]` y carga/añadir usan MAX_TAGS. Con la configuración actual del usuario —ya con8 tags, incluido `full body reference`— se abrió la búsqueda final, se bajó al bloque de tags y **apareció `+ Añadir tag`**. Clic real lo creó como fila9; se escribió `foto real` con teclado y se pulsó Guardar. Captura `docs/media/ui/20261225_tag9_guardado.png` SHA `abadfdaa…6ed8`. Antes de restaurar, el archivo real contenía `tag=foto real` y `read_config` devolvió **9 tags** en orden, del1al9, sin perder los8 previos. También es posible editar los existentes; el fallo de alta era el límite oculto de8. 
- [x] TX-5: la prueba nativa también guardó en memoria el sitio temporal con texto tecleado; después se restauró `refs_privadas/busqueda.txt` desde el respaldo fresco `build/backup_busqueda_teclado_tags_20261225.txt` SHA `2a25685b7623fcc4ae3f20d4186635542db275092dd1540c823764809f9fff9a` (config actual del usuario con `full body reference`, no el backup antiguo). Se cerró la app de prueba para no dejar esos valores temporales en memoria ni riesgo de guardar sobre el original. Estado final verificado: config SHA `2a25685b…f9fff9a`, manifiesto real SHA `c4303d79…30c59` sin cambios,110 archivos reales. No se pulsó búsqueda/ejecutar ni se tocó el modelo. Binario final `dist/AvatarTrainingSuite.exe` SHA `36b6f061830d849b7cfd8dd8c3204e85e34452d585b3424d3cc6e8388a980677`,775301B;selftest **OK**; sin proceso abierto al terminar.
- [x] TX-6: `docs/ESTADO_ACTUAL.md` actualizado. Límites: la entrada física del texto se comprobó con CUA de sistema; el número de tags se limita ahora a32, no ilimitado. F10 de prueba y primer carácter muy inmediato pueden tener particularidades de automatización; no se usó para afirmar error adicional. T3 NO APROBADO; measurement_fit=false;R1–R6 no validados;R7 0/368233.

## Resultado y decisión

- **Porcentaje técnico:**6/6(100%). **Estado:** `TECLADO_TEXTO_PRIORITARIO_Y_TAGS_AMPLIADOS_VERIFICADO`.
- **Causa:** con menú abierto, los atajos interceptaban las letras; un campo enfocado no tenía prioridad. Los tags estaban limitados a8 y ya estaban todos ocupados, por eso el botón de añadir desaparecía.
- **Entregado:** campo enfocado recibe letras antes que menús; +Añadir tag reaparece con8 existentes y se guardó un noveno. Configuración del usuario restaurada sin perder sus cambios. App cerrada al terminar la prueba.

## Registro de alcance

- `PRODUCTO`: arreglo de teclado y alta de tags en búsqueda; no se modifica el modelo ni se descargan fotos.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
