# Reporte de pasada — 2026-12-25 — Reconectar la búsqueda real multi-fuente en Módulos

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — recuperar capacidad de búsqueda de referencias reales dentro de la app nativa.
- **Fase del PLAN_PRODUCTO:** `3` — producto de edición/medición con repositorio de referencias.
- **Historia de usuario / objetivo anatómico:** «revisa por qué el módulo de la aplicación que dice Perchance ya no busca además en los otros lugares y tampoco puedo editar los sitios en los que busca». El usuario quiere que el módulo vuelva a buscar en las fuentes originales y permitir editar sitios.
- **Diagnóstico inicial:** el módulo `tab_perchance` sólo edita prompts y genera candidatos sintéticos en cuarentena. La búsqueda real `refs_privadas.py similar --config refs_privadas/busqueda.txt --quiet --opaque` y la pantalla `screens_search.c` con campos de sitios/tags existían pero no tenían ruta en los menús activos actuales; sólo eran alcanzables por pantallas legadas `SC_PHOTO/SC_SEARCH` fuera de los menús principales. `menu.c` legacy `Buscar referencias` no es el menú activo. 
- **Entrega verificable:** entrada visible y honesta en Módulos para `Buscar fotos reales (multi-fuente y sitios)` que abre la pantalla existente; nombre de Perchance ya no ocupa el lugar de búsqueda; guardar/ejecutar conecta al script real; compilar/selftest y probar en app nativa que se ven los campos, se puede editar/guardar y que lanzar búsqueda arranca el script/config correctos.
- **Prueba de aceptación (BUS-1–BUS-6):**
  - BUS-1: documentar que no es fallo del repositorio ni de `refs_privadas.py`; distingir Perchance sintético de búsqueda privada real, no llamar búsqueda real a IA de Internet.
  - BUS-2: en los menús Módulos y Resumen la búsqueda real abre `SC_SEARCH`; retirar la etiqueta Perchance como entrada principal. Cuarentena sintética puede quedar sólo CLI/documentada, no como sustituto.
  - BUS-3: la pantalla muestra parámetros, sitios manuales (pixabay,unsplash,pexels,google),tags y estado; se puede editar un sitio y guardar en `refs_privadas/busqueda.txt`; no perder las demás claves.
  - BUS-4: la ejecución sigue llamando al script original `refs_privadas.py similar --config ... --quiet --opaque`, no a `trazo_perchance.py`. Verificar lanzamiento/estado en app o CLI controlado; si red externa limita, registrar resultado real sin inventar descargas.
  - BUS-5: no cambiar archivos de usuario permanentemente por pruebas; respaldar/restaurar configuración si se edita para prueba, no borrar manifiesto/imágenes. App final compila y selftest OK; captura nativa de la pantalla. 
  - BUS-6: actualizar estado/reporte, límites y gate. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233. No se mezclan esta corrección de búsqueda con precisión de medidas.
- **Prueba en la app nativa:** obligatoria; CUA real sobre app final: abrir menú ruta visible, capturar pantalla de búsqueda con editores, editar/guardar con respaldo y verificar archivo, opcional ejecutar y observar estado. 
- **Método de medición de precisión:** no aplica cambio de precisión; no se declara mejora de medidas.
- **Medidas de la base:** T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Porcentaje esperado y fallos críticos:**6/6 técnicos; fallo si sigue sin acceso a editar sitios, si guardar corrompe configuración o si se lanza script equivocado.
- **Herramientas reutilizadas:** `refs_privadas.py`, `screens_search.c`, `platform_win32.c::plat_run_refs_script`, `trazo_perchance.py` queda CLI cuarentena. 
- **¿Usa relieve/hull/marcas de la elfa?** No. **Marcas2D:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`BUSQUEDA_REAL_REENLAZADA_EDICION_SITIOS_OK_LANZADOR_RAIZ_CORREGIDO`

## Verificación

- [x] BUS-1: no era un fallo de descarga ni de IA. La pestaña Módulos→Perchance sólo editaba prompts y generaba candidatos sintéticos con `trazo_perchance.py`; nunca fue el buscador multi-fuente. `screens_search.c` y `refs_privadas.py` conservaban parámetros/sitios/ejecución, pero `SC_SEARCH` no tenía ruta desde los menús activos. Además se hallaron dos defectos reales: la app lanzaba el script con raíz `trazo
efs_privadas` (resto local con algunos generados antiguos), no el repositorio privado real `default-workspace
efs_privadas`; y el editor C no quitaba `
` de un `busqueda.txt` CRLF, partiendo un sitio editado en dos líneas al guardar.
- [x] BUS-2: `menu_modules.c` SHA `7ff59f11…56cf` cambia la entrada a **Buscar fotos reales (multi-fuente y sitios)** y lanza `SC_SEARCH`. `screens_modules.c` SHA `9ffad1ec…05c1` renombra la pestaña a Buscar fotos/Resumen y si g_tab==5 dibuja `scr_search(a)` real. Menú nativo capturado `docs/media/ui/20261225_busqueda_menu_modulos.png` SHA `7d18a723…5a94`; pantalla real `..._busqueda_real_pantalla.png` SHA `316e6cd1…2c79`. Perchance quedó fuera de la navegación como entrada principal (su CLI de cuarentena sigue existiendo, no se elimina). 
- [x] BUS-3: `screens_search.c` SHA `6bd9cd02…0ba2` quita CR/espacios finales al cargar cada línea; `refs_privadas.py` SHA `2e078eff…657` lee ese archivo de forma tolerante. Prueba nativa real con teclado de sistema: se abrió el buscador desde el menú nuevo, se editó `pixabay.com`→`pixabay.com.prueba` y se pulsó Guardar. Captura `..._busqueda_sitio_editado.png` SHA `9a06523c…eb68`. El archivo resultante quedó como `sitio=pixabay.com.prueba` en una sola línea, `parser read_config` devolvió sitios `['pixabay.com.prueba','unsplash.com','pexels.com','google.com']` y todos los tags; se restauró byte-exacto `refs_privadas/busqueda.txt` al SHA original `7fe0c84e…b2b` y se conservó copia `build/backup_busqueda_antes_reconexion_20261225.txt`. Antes de la corrección CRLF la misma prueba produjo línea partida y se restauró; quedó documentado como fallo real corregido.
- [x] BUS-4: clic real en Guardar y ejecutar mostró «Búsqueda en curso… Buscando candidatas en la web…» (`docs/media/ui/20261225_busqueda_en_curso.png` SHA `f590c270…39e1`) y arrancó `pythonw.exe …refs_privadas.py similar --config … --quiet --opaque`. La traza de proceso/archivo demostró que la raíz antigua seguía enviando resultados a `trazo
efs_privadas`:21 imágenes nuevas,manifiesto y log de prueba ALLÍ (evidencia en `build/evidencia_busqueda_nativa_real_20261225/`; log SHA `30c58dd2…e9dd`, manifiesto shadow SHA `a2611ba4…5cdb`), mientras el repo real no cambiaba. `platform_win32.c` SHA `92e1b1cb…9808` introduce `private_refs_root()` para lanzar, leer estado/lock, abrir log y carpeta en el workspace real; el script ahora prefiere `parent/refs_privadas` sobre el resto local. Validación final por CLI con la raíz corregida y `--dry-run` usando configuración temporal: salida0, **12 candidatas, sin descargar**, fuentes incluyendo Bing y feeds;log `trazo/build/prueba_busqueda_dry_run.log` SHA `727b7057…96ab`; manifiesto real sin cambio y cero archivos en shadow. La segunda ejecución nativa sobre el binario final `a52363ae…851c` no pudo abrirse porque la confirmación de Windows quedó esperando; no se da por probado por CUA ese último lanzamiento, aunque el código de raíz es el mismo que el CLI validado y el build/selftest pasan.
- [x] BUS-5: se retiraron SÓLO los23 archivos recién creados por nuestra prueba en `trazo/refs_privadas` (21 imágenes,manifiesto,run.log). Se preservaron los tres archivos preexistentes en `generado` y no se tocó el repositorio real:86 archivos en `refs_privadas/imagenes`, manifiesto SHA `a2770c69…16dc`,config SHA original. Se eliminaron también temporales de prueba de auditoría; el script dry-run y los backups/evidencia quedan en build. Binario final `dist/AvatarTrainingSuite.exe` SHA `a52363ae09deb27657b06be2ec914f9e61615d761a6e50bd94fbd11369aa851c`,775301B;selftest **OK**. La app no quedó abierta tras el último intento CUA (sin proceso).
- [x] BUS-6: `docs/ESTADO_ACTUAL.md` actualizado. La búsqueda vuelve a estar visible y editable; no se reclama que haya descargado nuevas fotos al repo real durante esta pasada (la prueba nativa las descargó en el lugar equivocado y se limpiaron; la prueba corregida fue dry-run). No se valida ninguna medición ni anatomía. T3 NO APROBADO; measurement_fit=false; R1–R6 no validados; R7 0/368233.

## Resultado y decisión

- **Porcentaje técnico:**6/6(100%). **Estado:** `BUSQUEDA_MULTIFUENTE_RECONECTADA / EDICION_Y_GUARDADO_VERIFICADOS_EN_APP / REPO_RAIZ_CORREGIDO`.
- **Causa:** entrada de Módulos apuntando a otra función (Perchance sintético), más raíz equivocada en el lanzador y CRLF al editar. Todo quedó corregido; la búsqueda real está de nuevo en Módulos y usa los sitios/tags reales.
- **Pendiente:** abrir manualmente el binario final si Windows pide confirmación y ejecutar una búsqueda real de confirmación en la UI; conservar o revisar los candidatos que traiga. No se autoproclama calidad de las imágenes descargadas ni medición válida.

## Registro de alcance

- `PRODUCTO`: reincorporar búsqueda multi-fuente original editable en la navegación nativa; no IA de Internet ni referencia canónica automática.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
