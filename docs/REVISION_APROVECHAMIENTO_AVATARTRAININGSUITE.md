# Revisión de aprovechamiento de AvatarTrainingSuite

**Fecha:** 2026-12-23. **Objetivo:** inventariar qué de la aplicación nativa anterior sirve para el flujo actual de Trazo (cuerpo primero → detalles → vestir, con medición aproximada y recetas reutilizables). No se modificó la app.

## Dictamen corto

**AvatarTrainingSuite vale la pena conservarla como cáscara nativa, centro de estado y puente de ejecución.** No conviene empezar otra aplicación desde cero. Pero **el motor nuevo T3-RGB no está dentro de ella**: lo que se ve hoy son la base de referencias, el hub de módulos heredados y enlaces a resultados. La pantalla de personaje 3D existe como prototipo bloqueado y no es accesible desde la navegación visible actual.

## 1. Qué es el binario actual

| Dato | Valor |
|---|---|
| Ejecutable | `dist/AvatarTrainingSuite.exe` |
| Tamaño | 711 329 bytes |
| Fecha | 2026-12-22 16:56:47 |
| SHA-256 | `48fecebff77ea31203221761ec701e94069301022b814e556858356beb4bbf42` |
| Fuente vigente | `app/src/main/c/` (C11/Win32, GDI soft render, sin Electron) |
| Compilación | `tools/build_win.py` |
| Navegación superior visible | **Inicio · Módulos · Ayuda** |
| Registro documentado | selftest 54 fotogramas y 65 tests de núcleo en la última verificación de la pasada; esta auditoría no recompiló ni modificó la app |

El paquete `dist/AvatarTrainingSuite-source.zip` es anterior al ejecutable actual: se conserva como evidencia histórica, pero la fuente que debe revisarse es la carpeta del proyecto.

## 2. Qué sigue funcionando de verdad en la app nativa

### Inicio: un botón para construir la base

- `screens_home.c` muestra un botón primario («Preparar/Actualizar base de referencias»).
- Llama a `plat_prepare_reference_db()`, que inicia en segundo plano `tools/trazo_reference_db.py`.
- La app lee `docs/references/reference_database/DB_BUILD_STATUS.txt` para enseñar progreso y resultado.
- El estado muerto muestra la base ya generada: **12/12 imágenes admitidas, 16 paneles, 64 candidatos, 16/16 wireframes, 16/16 mallas densas y topológicas, 24 vistas de calibración**.
- Salida: `REFERENCE_DB.json/.sqlite`, admisiones locales, wireframes, revisión y estado agregado.

**Valor para hoy:** es el ejemplo correcto de acción asíncrona + estado persistente + resultado. Se puede reutilizar para tareas nuevas si en vez de un solo flujo legado se añade un panel de trabajos del motor nuevo.

### Módulos: hub nativo de seis pestañas

`app/src/main/c/screens_modules.c` contiene:

1. **Resumen** — tarjetas de estado de referencias, medición/wireframe, malla topológica, calibración sintética, modelo de prueba y Perchance.
2. **Referencias** — estado de la base; botones «Abrir TrazoReview», «Abrir REFERENCE_DB.json», «Abrir carpeta de revisión».
3. **Mallas** — estado de wireframes v1/v2/v3.1 y enlaces a overlay, plan, anotaciones y carpeta.
4. **Calibración** — cifras de calibración sintética; botones para autoverificar retícula 3D y medir volumen por regiones.
5. **Prueba 3D** — estado del hull de prueba y enlaces a preview, GLB, manifiesto e informe.
6. **Perchance** — edición/eliminación/activación de consultas y generación en cuarentena.

Además hay botones globales «Actualizar datos» (`trazo_ui_status.py`) y «Solver restringido» (`trazo_constrained_deform.py`).

**Lo útil:** la estructura de hub + lectura de estado clave=valor + lanzamiento de herramientas es reaprovechable. **Lo débil:** buena parte de sus botones sólo abren documentos; la pestaña de resultados no ejecuta ni muestra el motor T3-RGB nuevo; `UI_MODULES_STATUS.txt` es del 22 de diciembre y no contiene Anny, Multi-HMR, estado unificado, fusión, solver de alineación, PROP/EST, Sapiens2, BODY1/BODY2 ni pointmap.

### Herramientas nativas empaquetadas

- `dist/measure/TrazoMeasure.exe`: medición nativa de máscara/contorno, anchos y bandas.
- `dist/compare/TrazoCompare.exe` y `dist/TrazoCompare.exe`: comparación de vistas, IoU, borde, bandas y overlay.
- `dist/TrazoSolver.exe`: solver restringido experimental; resultado registrado **NO PASA**.
- `trazo_reference_db.py`, `trazo_intake.py`, `trazo_wireframe.py`, etc.: flujo local de referencias aislado de Internet.

Estos instrumentos **siguen siendo útiles** para la base de referencias y la medición/visualización. No son el estimador morfológico nuevo y no deben presentarse como tal.

## 3. Piezas valiosas que están a medias

### Prototipo de personaje 3D (`SC_CHAR3D`)

- Archivo: `app/src/main/c/screens_character.c`.
- Título interno: «Personaje 3D — demo técnica bloqueada».
- Muestra una preview `trazo3d/preview.bmp` y texto de estado.
- Botones que lanzan `tools/trazo_app_worker.py --action ...`:
  - pose: `pose_relaxed`, `pose_rest`;
  - ropa: `outfit_casual`, `outfit_sports`;
  - apariencia: `look_fair_green`, `look_tan_blue`;
  - `refresh`.

**Lo útil:** el patrón pantalla → worker → `CharacterSpec3D` guardado → render → vista previa es exactamente la base que necesita el flujo nuevo. Se puede extender en vez de inventar otra UI.

**Límites actuales:** sólo botones predefinidos, no sliders de morphs; seis morphs en el estado (no los 82 de T3); es una demo; está bloqueada por `measurement_fit=false`; en el menú superior actual sólo existen Inicio/Módulos/Ayuda, por lo que esa pantalla no tiene entrada visible hoy y se alcanza únicamente por funciones de selftest/preview.

### `CharacterSpec3D` y worker de personaje

- Estado real en `assets/characters/t4_mpfb_base/character.json`: esquema `trazo.character/1`, base GLB, **6 morphs**, apariencia con tintes, dos prendas MPFB, pose `arms_relaxed`, aprobación falsa.
- `tools/trazo_character.py`: crear estado, evaluar gates, fijar morphs.
- `tools/trazo_look.py`, `trazo_wardrobe.py`, `trazo_pose.py`, `trazo_app_worker.py`: prototipos de apariencia, armario, pose y render.

**Lo útil:** es el germen directo del estado editable y del futuro sistema de recetas. **Lo que falta:** ampliar de seis a todos los parámetros necesarios, añadir recetas referenciables/versionadas y permitir composición entre personajes.

### Generador/editor 2D antiguo

- Módulos C: `screens_studio.c`, `screens_photo.c`, `screens_avatar2d.c`, `screens_gallery.c`, `screens_variants.c`, etc.
- Funciones: cuerpo/rostro/pelo/ropa en 2D, aleatoriedad, variantes, guardado 2D y fichas PNG.
- **Sigue compilado, pero está oculto de la navegación visible desde la limpieza de UI.**

**Lo útil:** ideas de UX, paleta y guardado/variantes; puede servir como taller rápido de bocetos. **Lo que no:** no es una malla 3D, no sirve como evidencia de proporciones reales ni debe volver a ser la ruta principal sin decisión explícita.

## 4. Qué no conviene reutilizar como núcleo

| Pieza | Motivo |
|---|---|
| `screens_3d.c` / «Reconstrucción 3D desde foto» | Antigua/experimental; no es el generador de personaje ni la malla T3 rigada |
| Exportar job MakeHuman/MPFB | Genera un trabajo para otro programa; no exporta el GLB del personaje editado actual |
| Pantallas legacy de galería/método/IA 2D | Fuera de la ruta visible y sin relación con cuerpo-medido primero |
| Wireframes 2D como “modelo 3D” | Son mallas de imagen (v1/v2/v3.1), no anatomía tridimensional |
| Estado `UI_MODULES_STATUS.txt` actual | Está congelado en datos del 22; no refleja los módulos nuevos |
| Enlaces que sólo abren JSON/PNG | Son documentación navegable, no integración funcional |
| Paquete fuente ZIP | Desactualizado respecto al binario y a la fuente viva |

## 5. Riesgos técnicos encontrados

- La app resuelve scripts con rutas relativas `trazo\\tools\\...` y archivos de estado mediante rutas predefinidas; funciona en esta máquina, pero es frágil para portabilidad.
- `CharacterSpec3D` actual sólo guarda seis morphs y el worker de personaje sólo expone presets.
- La UI de Módulos lee un archivo generado por `trazo_ui_status.py`, no el informe local nuevo. Aunque el generador de informe ya audita 33 etapas, la app no las enseña.
- La notificación de fin de proceso existe en scripts locales (`trazo_notificacion.py`), pero la app no consume todavía ese registro.
- Varias pruebas de clic real con Computer Use quedaron pendientes en pasadas anteriores; no deben darse por aprobadas.

## 6. Qué conservaría y cómo lo integraría

### Prioridad alta — reutilizar

1. **Shell Win32**: ventana, navegación, render de imágenes, widgets y compilación C.
2. **Patrón de trabajos asíncronos**: acción → script/worker → archivo de estado → refresco visual. Extenderlo con el registro de notificaciones actual.
3. **Hub Módulos**: añadir una pestaña o pantalla **“Motor T3-RGB”** que lea `informe_local/INFORME_LOCAL_T3_RGB.json` y muestre las 33 etapas, validaciones y enlaces.
4. **`CharacterSpec3D` + `trazo_app_worker.py`**: convertirlos en el editor del personaje nuevo. Añadir pasos visibles:
   - **Cuerpo** (sin ropa): referencia sin ropa → medición/estimación aproximada → morphs;
   - **Detalles**: apariencia y rasgos;
   - **Vestir**: prendas/materiales/accesorios.
5. **Recetas**: extender el esquema con biblioteca versionada de recetas de cuerpo/apariencia/ropa/pose para crear personajes nuevos combinándolas.
6. **TrazoReview/Measure/Compare**: conservarlos como visores y verificadores de observaciones, no como estimadores.

### Prioridad media — conservar como laboratorio

- Wireframes v1/v2/v3.1 y sus overlays.
- Calibración sintética, consenso y datos de pose.
- Generador 2D legacy como banco de ideas/bocetos.

### Lo que no llevaría a la ruta principal

- Reconstrucción 3D antigua y export MakeHuman.
- Promocionar como integrado un botón que meramente abre un JSON.
- Reactivar la navegación 2D antigua sin decisión del usuario.

## 7. Conclusión

**AvatarTrainingSuite no es basura ni un callejón sin salida: es una muy buena capa de interfaz y orquestación local que quedó desconectada del motor nuevo.** El siguiente esfuerzo de integración debería ir a:

```text
cáscara nativa existente
   + hub de estado que lea informe de 33 etapas
   + pantalla de trabajos/avisos
   + editor de personaje por etapas (cuerpo → detalles → ropa)
   + biblioteca de recetas reutilizables
```

No se modificó la app ni sus activos en esta revisión. `measurement_fit=false`; T3 NO APROBADO; R1–R6 no validados; R7 0/368233.
