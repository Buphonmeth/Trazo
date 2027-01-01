# Reporte de pasada — 2026-12-21 — Retirar navegación 2D antigua y crear Inicio claro

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T4` — Estado del personaje/visor; limpieza de navegación de la app nativa hacia el trabajo actual de base/PRODUCTO.
- **Fase del PLAN_PRODUCTO:** `2` — base editable e integrada / interfaz comprensible.
- **Historia de usuario / objetivo anatómico:** «Como usuario no entiendo cómo usar la app porque sigue llena de cosas 2D viejas: quiero abrirla y ver una pantalla inicial clara, con el estado real y solo las herramientas útiles actuales; el 2D antiguo no debe seguir apareciendo en menús, pestañas ni barra de estado.»
- **Entrega verificable:** pantalla nativa `SC_HOME` como inicio real; barra superior reducida a Inicio/Herramientas/Ayuda; sin pestañas 2D antiguas ni atajos Azar/Guardar/Ficha PNG en la barra; Inicio con estado de bloqueo y botones a TrazoReview, Medir referencia nativa y Comparar vistas; 2D antiguo conservado en código pero fuera de la navegación; `plat_open_project_doc` para abrir el HTML local; preview/captura y build.
- **Prueba de aceptación (casos definidos antes de probar):** **6 casos**:
  C1 la app arranca en `SC_HOME`, no en `SC_REVIEW`/Estudio;
  C2 la navegación visible solo muestra Inicio, Herramientas y Ayuda; sin 2D/Foto/Galería/Método/Estudio/Personaje/Editar antiguos;
  C3 Inicio renderiza estado claro y botones actuales;
  C4 Herramientas y botones llaman a `plat_measure_native`, `plat_compare_views` y abren `docs/review/index.html`;
  C5 código 2D antiguo permanece compilado pero fuera de la navegación; no se toca malla/R7/medida;
  C6 build, 65 tests, selftest 54 y gate de alcance PASA; sin ratón real → se declara límite.
  Éxito alto ≥90 % (6/6).
- **Prueba en la app nativa:** build `--app --preview`; captura de `build/preview.exe home`; pruebas/selftest. La prueba con ratón real en ventana sigue pendiente por falta de consentimiento CUA (no se finge).
- **Método de medición de precisión:** no aplica como medición de base; esta pasada es UI. No se cambian umbrales ni se re-mide la malla.
- **Medidas de la base:** base sigue `BLOQUEADO_POR_MEDIDAS`; `measurement_fit=false`; R1–R6 no validados, R7 0 aplicadas. La app no puede presentar el personaje 3D como producto y se mantiene el aviso de bloqueo.
- **Marcas 2D — prioridad y estado:** R7 368 233 px en capa, 0 aplicadas; sin cambios.
- **Herramientas existentes que reutilizo:** TrazoMeasure/TrazoCompare nativos, TrazoReview `docs/review/index.html`, `plat_open_file`, `plat_measure_native`, `plat_compare_views`, helpers de pantalla, arnés de preview nativo.
- **Integración en el generador (obligatoria):** Inicio pasa a ser la puerta de entrada; el 2D antiguo no compite con la base medida ni con el personaje 3D.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6 casos; umbral ≥90 % (6/6).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`INICIO_LIMPIO / 6 de 6` — app arranca en Inicio, navegación solo actual, 2D antiguo oculto; `dist/AvatarTrainingSuite.exe` reemplazado por la copia limpia y verificado por SHA-256.

## Pedido literal

> «con todas las cosas 2d viejas en la aplicacion no se entiende como usar la misma»

## Cambio único

- Nueva pantalla Inicio, navegación reducida a herramientas útiles actuales y apertura de TrazoReview; 2D antiguo fuera de menús/pestañas/barra. No se corrige malla ni se desbloquea el personaje 3D.

## Resultado

## Resultado

- **C1** true: `app_new()` inicializa `a->screen = SC_HOME`; `build/preview.exe home` abre la pantalla nueva, no `SC_REVIEW` ni `SC_STUDIO`. 
- **C2** true: `MENUS[]` tiene exactamente **Inicio, Herramientas, Ayuda**; `TABS[]` solo **Inicio**; no aparecen Estudio/Foto/2D/Galería/Método/Personaje/Editar en la navegación. Los botones rápidos antiguos Azar/Guardar/Ficha PNG se reemplazaron por Revisión local/Medir/Comparar. Código legacy 2D sigue compilado en pantallas y arreglos no usados, pero fuera de la UI visible.
- **C3** true: captura `docs/media/ui/inicio_limpio_20261221.png`: título Trazo, aviso grande “El personaje editable 3D está bloqueado hasta validar las medidas”, pills `measurement_fit:false`, R7 0/368233, T8 bloqueado, y tres tarjetas compactas con descripciones completas (TrazoReview, TrazoMeasure, TrazoCompare).
- **C4** true: enlace de Inicio/Herramientas usan `plat_open_project_doc("docs\\review\\index.html")` (nueva función con fallback relativo al ejecutable y stub host); Medir llama a `plat_measure_native()` y Comparar a `plat_compare_views()`. Menú Herramientas capturado en `docs/media/ui/menu_herramientas_20261221.png` con solo esas tres opciones.
- **C5** true: no se borró el código 2D antiguo ni se tocaron malla, GLB, R7, registros de medidas o protocolo; no se declaró desbloqueada la base.
- **C6** true: `build_win.py --app --preview --app-name AvatarTrainingSuite_ui_limpia.exe` terminó **OK**; 65 tests `TODO OK`, selftest 54 frames OK. Primero `dist/AvatarTrainingSuite.exe` estaba bloqueado por la instancia abierta PID 11744 (no se cerró ni se forzó); mientras tanto se compiló `dist/AvatarTrainingSuite_ui_limpia.exe` (674 992 bytes). Cuando la instancia se cerró, se **reemplazó `dist/AvatarTrainingSuite.exe` por la copia limpia**; ambos tienen SHA-256 `daa1785e82b50b5d7897e58abe3c8a82b37f06e32a6b8b30aba3525b661fb5cd`. La prueba con ratón real sigue pendiente por CUA; el arnés de preview es el mismo código de la pantalla nativa y `check_scope` PASA.
- **Resultado 6/6 = 100 %** de la limpieza de navegación. El 2D viejo queda fuera de la interfaz; el siguiente paso real sigue siendo corregir la base y validar R1–R6/R7, no T8.
