# Informe de auditoría de la aplicación Trazo — 2026-12-21

## Resumen

> **Actualización Inicio limpio 2026-12-21:** la app ya no arranca en el antiguo `SC_REVIEW` ni muestra Estudio/Foto/2D/Galería/Método; arranca en `SC_HOME` con barra Inicio/Herramientas/Ayuda y accesos a TrazoReview, TrazoMeasure y TrazoCompare. Código 2D legacy conservado sin ruta visible. Capturas `docs/media/ui/inicio_limpio_20261221.png` y `menu_herramientas_20261221.png`; `dist/AvatarTrainingSuite.exe` reemplazado por la copia limpia (SHA-256 `daa1785e…`; copia `dist/AvatarTrainingSuite_ui_limpia.exe`).

> **Corrección 2026-12-21 — medidas:** la pantalla `SC_CHAR3D` integrada con base `mpfb_R5v4_R6_candidate_curve10.blend` quedó **bloqueada por medidas no validadas**: R6 parcial favorable y fit de anchuras no equivalen a validación completa R1–R6/R7. Ahora `measurement_fit` es requisito requerido y false; la entrada al personaje 3D muestra aviso de bloqueo y la pantalla es demo técnica interna. Auditoría: `docs/references/t4_measurement_validation_audit.json`; bitácora: `docs/pasadas/2026-12-21_bloqueo_personaje3d_medidas.md`. El siguiente trabajo es la base anatómica medida, no T8.

> **Actualización de limpieza UI:** el menú 3D ahora contiene solo “Personaje 3D”; el acceso 3D superior abre `SC_CHAR3D`; se retiraron Busto 3D, Exportar malla OBJ, Exportar job MakeHuman y la entrada 3D de Ver, más el duplicado Método de Ayuda. `screens_3d.c` permanece compilado como legacy sin ruta visible. Captura: `build/preview/char3d_clean_final.png`. Ver `docs/pasadas/2026-12-21_limpieza_ui_obsoletos.md`.

> **Actualización 2026-12-21 11:19–11:21 — integración nativa inicial:** luego de esta auditoría se añadió la pantalla `SC_CHAR3D` («3D → Personaje editable (T4–T7)») con preview combinada, estado y botones de pose/apariencia/outfit que llaman a `trazo_app_worker.py`. `build/preview.exe char3d` y tres capturas tras acciones confirman C1–C5; **C6 (clic en ventana real) está pendiente porque Computer Use no obtuvo consentimiento**. Ya no es correcto decir que T4–T7 no tienen ninguna interfaz nativa; sí es correcto que la integración es inicial/parcial y no suficiente de producto. Ver `docs/pasadas/2026-12-21_T4_integracion_nativa_personaje.md`.

La app nativa compila y pasa sus pruebas, pero **la mayor parte del generador
3D de la cola T1–T7 no está dentro de la app**. Lo que existe en la app para
medición y comparación funciona; `CharacterSpec3D`, edición de cuerpo,
apariencia, armario, pose y export GLB son prototipos externos Python/Blender.

En esta auditoría se corrigieron los registros que presentaban esos prototipos
como suficientes de producto, se añadió una puerta obligatoria de prueba en la
app nativa y se limpiaron duplicados del menú. La app fue recompilada y las
pruebas siguieron en verde.

## 1. Qué está realmente integrado en la app nativa

| Capacidad | Dónde | Estado |
|---|---|---|
| App C11/Win32: interfaz, generador 2D, galería, variantes, guardado 2D, fichas PNG | `app/src/main/c/` | Nativo, compilado |
| TrazoMeasure: máscara BiRefNet nativa, contorno, centroide, anchos y bandas | menú 2D → `plat_measure_native` → `TrazoMeasure.exe` | Integrado |
| TrazoCompare: IoU, borde, bandas, best_alignment y overlay | menú 2D → `plat_compare_views` → `TrazoCompare.exe` | Integrado |
| Reconstrucción 3D desde foto (malla/esqueleto/OBJ) | pantalla `SC_3D`; menú Ver → “Reconstrucción 3D (experimental)” | Antigua/experimental, **no es** el generador T4–T7 |
| Export “paquete 3D” | Archivo → “Exportar job MakeHuman (MPFB)” → `app_export_3d` | Genera un job para `makehuman_bridge.py`; no exporta el GLB del personaje editado |
| Guardar personaje 2D | Archivo / Personaje | Nativo; no guarda `CharacterSpec3D` |

Comprobación: `Select-String` sobre `app/src/main/c/*.c,*.h` no encuentra
referencias a `trazo_base3d`, `trazo_marks2d`, `trazo_body_integrator`,
`trazo_character`, `trazo_look`, `trazo_wardrobe`, `trazo_pose` ni
`CharacterSpec3D` (`native_matches=0`).

## 2. Qué quedó mal y se corrigió

### 2.1 Falso “suficiente de producto”

T4–T7 se probaron como núcleos CLI/Blender, pero sus casos de UI nativa quedaron
falsos: T4 C8, T5 C7, T6 C9 y T7 C7. Aun así, los reportes/estado/cola seguían
presentándolos como nuevas fases conseguidas y avanzando hacia T8.

Corregido:

- [`ORDEN_HERRAMIENTAS.md`](ORDEN_HERRAMIENTAS.md): T4–T7 son
  `PROTOTIPO_EXTERNO_NO_INTEGRADO / NO_SUFICIENTE_PRODUCTO`; **no se pasa a T8**;
  el siguiente trabajo obligatorio es integrar T4 en la app nativa.
- [`ESTADO_ACTUAL.md`](ESTADO_ACTUAL.md): estado del MVP corregido a “motores
  T1–T7 fuera de la app; integración nativa pendiente”.
- Resultados T3–T7: añadidos `product_integrated_in_app=false`,
  `product_sufficient=false`, `product_status` y `core_success_percent`; sus
  decisiones ya no son `SUFICIENTE`/`AVANZA` de producto.
- La regla de porcentaje sigue existiendo para el núcleo técnico, pero **no puede
  saltar la prueba nativa**.

### 2.2 Puerta nativa ausente

Añadido:

- protocolo sección **15 Puerta de producto nativo**;
- `AGENTS.md` con la regla obligatoria;
- plantilla de reporte con campo **“Prueba en la app nativa”**;
- `tools/check_scope.py`: una pasada `PRODUCTO` sin ese campo devuelve
  `BLOQUEADO_POR_ALCANCE`.

La prueba nativa debe indicar pantalla/menú de `AvatarTrainingSuite.exe`,
acción ejecutada, cambio observado, guardar/reabrir y evidencia. Un JSON, GLB,
`.blend`, render o script suelto es motor externo candidato, no producto.

### 2.3 Duplicados y etiquetas engañosas del menú

| Hallazgo | Acción |
|---|---|
| `3D → Reconstrucción desde foto` y `Ver → Reconstrucción 3D` abrían la misma pantalla (`app_go(SC_3D)`) | Eliminada la entrada duplicada del menú 3D; queda una sola ruta en Ver |
| `Archivo → Exportar paquete 3D` y `3D → Exportar paquete MakeHuman` llamaban ambas a `app_export_3d` | Eliminada la entrada 3D duplicada; la de Archivo queda como **“Exportar job MakeHuman (MPFB)”** |
| El nombre “Reconstrucción 3D” podía confundirse con el generador T4–T7 | Renombrada a **“Reconstrucción 3D (experimental)”** y aviso en pantalla: “no es el editor de personaje/armario” |
| La app no tenía ninguna de las herramientas T4–T7 | Registrado como brecha principal; no se simula una integración inexistente |

Los duplicados de atajo —Guardar personaje en Archivo/Personaje, Galería en
Ver/2D/barra, Método en Ver/Ayuda, 3D en barra/Ver— se conservan porque son
atajos al mismo destino, no acciones contradictorias; se documentan aquí para no
confundirlos con los duplicados eliminados.

## 3. Defectos/redundancias que siguen pendientes

1. **Integración nativa T4–T7 (prioridad 1).** La app no abre `character.json`,
   no muestra el visor/estado, no permite cambiar morphs/apariencia/ropa/pose,
   no guarda ese estado ni exporta su GLB.
2. **Ruta absoluta fija en `app_export_3d`.** `app.c:842–870` escribe y abre
   `C:\Users\Jesus\Documents\deepseek-harness\default-workspace\refs_privadas\...`.
   Funciona en esta máquina, pero no es portable; debe sustituirse por rutas
   resueltas desde la app/proyecto. Queda pendiente de la integración nativa.
3. **Paquete fuente desactualizado.** `dist/AvatarTrainingSuite-source.zip` es de
   las 05:46 y no incluye los cambios de la tarde; el ejecutable actual es de las
   11:07. Regenerar el ZIP y su `.sha256` cuando se cierre la integración.
4. **Dos conceptos de pose no conectados.** El “Editor de poses” 2D y la
   biblioteca T7 externa comparten nombre pero no estado; unificarlos dentro de
   T4–T7 nativo.
5. **La app no exporta el GLB del personaje editado.** El export actual de
   MakeHuman es un job, no el GLB T3/T6; T8 sigue pendiente y no se abre antes de
   integrar T4–T7.
6. **Base anatómica de referencia incompleta.** El hull frame0 remesh v2 pasa la
   silueta (0,9825/0,9848/0,9802) pero no tiene anatomía fina; la candidata
   `_uvfront_` tiene 13 098 caras texturizadas y 41 052 neutras; R7 sigue sin
   aplicar al hull (capa preparada). La base MPFB de T3/T6 es un candidato
   técnico para el integrador, no reemplaza ni aprueba esa línea. `r7_marks`
   sigue bloqueando promoción en el manifiesto.

## 4. Verificación de esta auditoría

- App recompilada: `tools/build_win.py --app --preview` →
  `dist/AvatarTrainingSuite.exe` (668 155 bytes, 2026-12-21 11:07:45).
- `build/test_core.exe`: **65 pruebas** OK.
- `dist/AvatarTrainingSuite.exe` con `TRAZO_SELFTEST=1`:
  **selftest OK: 54 fotogramas, 1280×860, 1280.0 dp**.
- `python tools/check_scope.py docs/pasadas/2026-12-21_auditoria_correcciones_responsabilidad.md`:
  `SCOPE_GUARD: PASA · PRODUCTO · fase 2`.
- Pasada de auditoría: **5/5 casos = 100 %** (inventario, estados corregidos,
  puerta nativa, redundancias corregidas/clasificadas, informe).
- No se modificaron mallas, GLB, hull, referencias ni R7 en esta pasada.
  No hay personaje aprobado ni MVP terminado.

## 5. Siguiente paso obligatorio

Volver a **T4 (integración nativa)** y construir una primera pantalla real en la
app que abra `CharacterSpec3D`, muestre la preview, permita cambiar al menos un
morph, apariencia, outfit y pose con los motores existentes, guarde/reabra y
pruebe el recorrido **dentro de `AvatarTrainingSuite.exe`**. Solo después se
revisan T5–T7 desde la app y se podrá hablar de T8.

## Evidencia y rutas

- Pasada: [`docs/pasadas/2026-12-21_auditoria_correcciones_responsabilidad.md`](pasadas/2026-12-21_auditoria_correcciones_responsabilidad.md)
- Cola corregida: [`docs/ORDEN_HERRAMIENTAS.md`](ORDEN_HERRAMIENTAS.md)
- Estado: [`docs/ESTADO_ACTUAL.md`](ESTADO_ACTUAL.md)
- Reglas: [`AGENTS.md`](../AGENTS.md), [`docs/PROTOCOLO_COPIA_REFERENCIAS.md`](PROTOCOLO_COPIA_REFERENCIAS.md)
- Plantilla y puerta: [`docs/pasadas/PLANTILLA_REPORTE.md`](pasadas/PLANTILLA_REPORTE.md), [`tools/check_scope.py`](../tools/check_scope.py)
- Menú: [`app/src/main/c/menu.c`](../app/src/main/c/menu.c) (líneas 48, 67)
- Pantalla 3D antigua: [`app/src/main/c/screens_3d.c`](../app/src/main/c/screens_3d.c) (líneas 26–28)
- Export antiguo y ruta fija: [`app/src/main/c/app.c`](../app/src/main/c/app.c) (`app_export_3d`, líneas 842–870)
