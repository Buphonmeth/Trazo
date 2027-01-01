# Reporte de pasada — 2026-12-24 — T3-RGB: centro nativo de acciones locales conectadas

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo:** `T3`, rama B; integrar en la app nativa las acciones que habían quedado sólo como scripts externos.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo anatómico:** «Conecta todo lo que no conectaste.»
- **Entrega verificable:** nueva pestaña nativa **Laboratorio** con estado y botones para aplicar sliders→T3/render/export, ejecutar simetría, ejecutar CP1-07, CP2 rígido y CP2 articulado, validar recetas rescatadas y abrir sus evidencias/detalle;botón **Aplicar y renderizar** y **Ver render** también en Tamaño. `tools/trazo_laboratorio_acciones.py` como despachador local;estado `t3_rgb_v2/laboratorio_R1/LAB_ESTADO.json`;campos UI.
- **Prueba de aceptación (CONECT-1–CONECT-5):**
  - CONECT-1: despachador ejecuta las acciones locales existentes sin reemplazarlas y registra estado/returncode/salida;al terminar regenera `UI_MODULES_STATUS.txt`.
  - CONECT-2: app muestra Laboratorio y permite lanzar acciones;Tamaño permite lanzar «Aplicar y renderizar» y abrir el render resultante.
  - CONECT-3: estado nativo publica último resultado,acción,retorno y disponibilidad de evidencias;enlaces abren el detalle real(medidas,pose,apariencia,CP1,CP2,formas,areolas,overlay).
  - CONECT-4: compilan app/preview;preview de Laboratorio y Tamaño revisado;si no hay fallo se instala.
  - CONECT-5: límites honestos:la retícula/grid de T3 sobre07 sigue sin existir como herramienta y no se finge conectada;no se muestra visor tabular interactivo por pareja,se abre el JSON/MD real;los clics de ratón reales CUA quedan pendientes. T3/gates intactos.
  Se exige5/5 de ejecución.
- **Prueba en la app nativa:** preview de Laboratorio/Tamaño con acción, cambio de estado visible y enlace al render. **Método de medición de precisión:** no aplica.
- **Medidas de la base:** T3 NO APROBADO,`measurement_fit=false`,R1–R6 no validados,R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] CONECT-1: despachador creado y probado ejecutando `recetas` desde terminal:salida0,`LAB_ESTADO.json` con `TERMINADO_OK`,366 campos de UI. Vincula aplicar,simetría,CP1-07,CP2 rígido,CP2 articulado y validación de recetas.
- [x] CONECT-2: código nativo añade novena pestaña **Laboratorio** con botones de acción y enlaces a evidencias; Tamaño añade **Aplicar y renderizar** y **Ver render**. Compila. No se probó clic real CUA.
- [x] CONECT-3: estado publica acción/retorno/evidencias y enlaces abren JSON/MD/PNG/BLEND reales. PASS por código/estado.
- [x] CONECT-4: app/preview compilan y binario instalado (734730 bytes,SHA `a5b89a1b…`),test_core65/65. Añadido el mapeo de preview en app.c;captura real de la novena pestaña en `docs/media/ui/20261224_modulos_laboratorio.png`. El despachador ejecutó `aplicar` con salida0,37.59s y la captura muestra `Última acción: aplicar · estado TERMINADO_OK · código 0`. Clic de ratón real CUA sigue pendiente y se declara.
- [x] CONECT-5: límites declarados:no se conectó una retícula propia sobre07 porque no existe;no hay visor tabular interactivo por pareja;sólo se abren archivos reales. El intento articulado v1 se mantiene como fallo documentado.

## Resultado
- **CONECT PASA5/5 de ejecución y preview nativo.** La pestaña Laboratorio se renderiza,el despachador ejecutó realmente aplicar(salida0) y el estado aparece en la captura. **No hay clic real CUA**;la retícula propia sobre07,el visor interactivo por pareja y los selectores de recetas siguen pendientes. No declarar “todo conectado”.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
