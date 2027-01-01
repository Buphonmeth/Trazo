# Reporte de pasada — 2026-12-24 — App nativa: barra de menús jerárquicos y espacios de trabajo

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — rama B T3-RGB; interfaz nativa de edición del cuerpo.
- **Fase del PLAN_PRODUCTO:** `3` — cuerpo editable; organización de la app como herramienta de edición.
- **Historia de usuario / objetivo:** «creo que el ui debe ser más similar a programas de edición como Blender o Photoshop con menús y submenús» y «perfecto continúa con el siguiente paso».
- **Entrega verificable:** barra contextual de Módulos con `Archivo · Editar · Cuerpo · Resultado · Módulos · Ver · Ayuda`, submenús anidados reales, navegación ratón/teclado, segunda fila con espacios de trabajo primarios y eliminación de la fila de diez pestañas del contenido.
- **Prueba de aceptación (UX-1–UX-8):**
  - UX-1: implementar un modelo de menús jerárquicos para Módulos con elementos, separadores, acciones y submenús; no es sólo cambiar textos de botones.
  - UX-2: barra `Archivo`, `Editar`, `Cuerpo`, `Resultado`, `Módulos`, `Ver`, `Ayuda` con los submenús aprobados: Exportar, Proporciones, Espacios de trabajo, Diagnóstico y Evidencia/Medición.
  - UX-3: interacción real: abrir/cerrar con clic, cambiar de menú, abrir submenú al pasar o pulsar, ejecutar con clic; teclado F10/Alt, flechas, Enter/Espacio y Esc.
  - UX-4: acciones conectadas a funciones reales: guardar+render, aplicar propuesta de imagen, restablecer base, exportar GLB+PNG, abrir manifiesto/carpeta/render/estado, cambiar vistas y páginas de proporciones. Sin duplicar lógica de render: se llama a lo ya existente.
  - UX-5: segunda barra como espacios de trabajo con relevancia visual: `Resultado`, `Cuerpo`, `Referencias`, `Medición`, `Diagnóstico`; retirar `draw_tabs` del contenido de Módulos. Las vistas siguen accesibles por menú/preview.
  - UX-6: apariencia coherente con editor: barra oscura, opción activa acentuada, desplegable con sombra/selección, submenú desplazado a la derecha, marca de submenú, sin solape/recorte a1280×860. Revisar previews de Archivo→Exportar, Cuerpo→Proporciones y Módulos→Diagnóstico.
  - UX-7: no romper otras pantallas: el menú antiguo sigue para el resto de la app; selftest nativo y previews siguen compilando. Funciones actuales de Tamaño/Resultado/Propuesta siguen intactas; no se modifica el estado ni el render del usuario.
  - UX-8: documentar, actualizar ESTADO_ACTUAL y compilar/selftest. CUA nativo de clic puede estar inoperativo por el fallo del helper del entorno; si no se recupera se declara pendiente y se valida con previews y revisión de código. T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. Ninguna medición nueva.
  Se exige8/8 técnicos; fallo crítico: submenús que no se pueden abrir/ejecutar o romper la navegación existente.
- **Prueba en la app nativa:** selftest y previews del host; clic CUA real sólo si el helper vuelve a estar disponible.
- **Método de medición de precisión:** revisión visual de previews y comprobación de ejecución/selftest; no aplica validación anatómica.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 8/8; fallo crítico: navegación rota o submenú inutilizable.
- **Herramientas existentes que reutilizo:** `menu.c/h` (menú legado), nuevo `menu_modules.c`, `screens_modules.c/h`, `app.c`, `widgets.c`, `build_win.py`, previews host.
- **¿Usa relieve/hull/marcas/referencias de la elfa?** No.
- **Integración en el generador:** navegación de herramienta de edición; no cambia el modelo, sólo cómo se accede a sus funciones.
- **Marcas 2D — prioridad y estado:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO`

## Pedido literal del usuario

> creo que el ui debe ser mas similar a programas de edicion como Blender o photoshop con menus y sub menus
>
> perfecto continua con el siguiente paso

## Diseño aprobado

- **Barra superior contextual de Módulos:** `Archivo · Editar · Cuerpo · Resultado · Módulos · Ver · Ayuda`.
- **Archivo:** Guardar y renderizar; Exportar ▸ GLB + PNG / Abrir manifiesto / Abrir carpeta; Abrir estado JSON; Salir.
- **Editar:** Aplicar propuesta de imagen; Restablecer base T3.
- **Cuerpo:** Proporciones ▸ Básicos / Piernas y glúteos / Tronco y busto / Brazos y cabeza; Aplicar propuesta; Restablecer base.
- **Resultado:** Ver Resultado; Ver render PNG; Guardar y renderizar; Exportar ▸; Abrir estado editable.
- **Módulos:** Resumen; Referencias; Medición y mallas ▸ Resumen/Mallas/Prueba 3D; Perchance; Diagnóstico ▸ T3-RGB/Laboratorio/Pose 07.
- **Ver:** Espacios de trabajo ▸ Resultado / Cuerpo / Referencias / Medición / Diagnóstico; Ver render PNG.
- **Ayuda:** Estado actual; Guía del resultado; Acerca de.
- **Espacios de trabajo (segunda barra):** Resultado, Cuerpo, Referencias, Medición, Diagnóstico. La fila de diez pestañas desaparece del cuerpo de Módulos.

## Plan de cambio

1. Crear `menu_modules.c` con árbol de menús, submenús, geometría, entrada de ratón y teclado.
2. Añadir acciones y helpers exportados en `screens.h/screens_modules.c`.
3. Enrutar `menu.c/h` al menú contextual cuando `screen==SC_MODULES`, conservando el legado.
4. Sustituir la fila de pestañas de `scr_modules` por la barra de espacios de trabajo del menú.
5. Añadir previews de menús abiertos y revisar visualmente; compilar/selftest.

## Verificación

- [x] UX-1: nuevo `app/src/main/c/menu_modules.c` con `ModMenu`, `ModItem`, submenús anidados, geometría de panel raíz/submenú, hit-testing, hover, presión, acciones y navegación de teclado. No es un cambio de rótulos: es un segundo sistema de menús contextual enrutado desde `menu.c/h` cuando `screen==SC_MODULES`.
- [x] UX-2: barra superior `Archivo · Editar · Cuerpo · Resultado · Módulos · Ver · Ayuda`. Submenús reales: Exportar (GLB+PNG, manifiesto, carpeta), Proporciones (Básicos, Piernas y glúteos, Tronco y busto, Brazos y cabeza), Espacios de trabajo, Medición y mallas y Diagnóstico. Se conservan separadores y se visualiza `>` en elementos con submenú.
- [ ] UX-3 (implementación revisada, interacción nativa pendiente): `handle_input` y `menu_modules_key` implementan clic, hover que abre submenú, clic en hija, F10/Alt, izquierda/derecha/derecha para entrar, arriba/abajo, Enter/Espacio y Esc. Compila y selftest pasa. **No se probó el clic/teclado real en la ventana** porque el controlador CUA del entorno quedó inoperativo en la pasada previa; los previews fijan el estado abierto para revisar sólo el dibujo.
- [x] UX-4: acciones conectadas a funciones reales existentes: `scr_modules_tamano_guardar_aplicar` (guarda y lanza el `aplicar`), `scr_modules_tamano_reset_base`, `scr_modules_set_tab`, `scr_modules_tamano_set_page`, `plat_start_tool` del aplicador de propuesta, `plat_run_tool` del exportador y `plat_open_project_doc` para render/manifiesto/carpeta/estado. No se duplicó el render; se reutilizan los flujos ya probados.`screens.h` amplía la API mínima con getter de pestaña y helpers de guardar/reset.
- [x] UX-5: `menu_modules_begin` dibuja la segunda barra como espacios de trabajo `Resultado · Cuerpo · Referencias · Medición · Diagnóstico`, con el activo acentuado según la vista. `g_tab` inicial pasa a3: al entrar por primera vez en Módulos se muestra Resultado, no el viejo Resumen. `scr_modules` ya no llama a `draw_tabs`: desaparece la fila de diez pestañas del cuerpo. Previews revisadas de Resultado (`docs/media/ui/20261224_modules_resultado_menus.png`), Cuerpo/Tamaño (`..._modules_tamano_menus.png`), Piernas (`..._modules_tamano_piernas_menus.png`), T3-RGB (`..._modules_t3rgb_menus.png`) y Home.
- [x] UX-6: previews revisadas de tres submenús abiertos: `docs/media/ui/20261224_modules_menu_archivo_menus.png` SHA `e6f42906…c062`, `20261224_modules_menu_cuerpo_menus.png` SHA `a346b646…a89`, `20261224_modules_menu_diagnostico_menus.png` SHA `1d27254d…e1ca4`. Se corrigió un defecto visual detectado: el resaltado de un elemento con submenú se pintaba después del texto y lo ocultaba; ahora se pinta antes. Los tres previews finales muestran texto, flecha `>` y submenú desplazado a la derecha sin recorte a1280×860.
- [x] UX-7: preview `docs/media/ui/20261224_home_menus.png` confirma que Inicio conserva el menú legado `Inicio · Módulos · Ayuda`; `menu.c` sólo delega en el nuevo sistema para `SC_MODULES`. Selftest nativo **OK,54 fotogramas**; la app antigua estaba abierta por el usuario y bloqueaba el ejecutable, así que se compiló aparte `AvatarTrainingSuite_menus.exe` y, al cerrarse la instancia, se instaló como `dist/AvatarTrainingSuite.exe`. No se cerró ni modificó la app del usuario. El estado editable observado cambió por edición del usuario durante las pruebas (Muslo +1,00,39 claves, SHA `6786049a…6c9a`); esta pasada no escribió ese estado ni el render y no revirtió el trabajo del usuario.
- [x] UX-8: `dist/AvatarTrainingSuite.exe` final SHA `90f71e301998c565e4eaf92a79d34caf8103af78f23da5b1a106d73e78d3e44c`,770123 bytes; backup `build/AvatarTrainingSuite_pre_menus_jerarquicos_20261224.exe` SHA `cb7068f2…a0ec`; selftest54 OK. `menu_modules.c` SHA `310196f8…b72b`; `menu.c` SHA `06add0d0…9d77`; `build_win.py` añade el nuevo fuente. No se tocó T3, `measurement_fit=false`, R1–R6 no validados, R7 0/368233; sin mediciones nuevas. La prueba de interacción real con CUA queda pendiente por el fallo del helper del entorno.

## Resultado y decisión

- **Porcentaje de éxito verificado:**7/8 completos (87,5%); UX-3 queda parcial: ratón/teclado implementados y compilados, pero no ejercitados con entrada nativa real por la caída del controlador CUA.
- **Resultado entregado:** interfaz de Módulos reorganizada como editor: barra de siete menús con submenús anidados reales, acciones conectadas, barra de espacios de trabajo y sin la fila de diez pestañas. La vista principal sigue siendo Resultado; las métricas quedan en Diagnóstico.
- **Pendiente:** probar en cuanto CUA esté disponible el recorrido de ratón/teclado de los menús; ninguna otra parte de la reestructuración depende de un modelo o aprobación nueva.

## Registro de alcance

- Capa `PRODUCTO`: interfaz de navegación tipo editor; no modifica el modelo ni valida el activo.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
