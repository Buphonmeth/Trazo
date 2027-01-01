# Reporte de pasada — 2026-12-25 — Perchance como fuente de fotos IA en cuarentena dentro del módulo de obtención

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — fuente de imagen generativa IA localizada desde el módulo de búsqueda de la app nativa.
- **Fase del PLAN_PRODUCTO:** `3` — producto de referencias/medición.
- **Historia de usuario / objetivo anatómico:** «necesito que el módulo que obtiene fotos pueda sacar fotos de https://perchance.org/ai-text-to-image-generator».
- **Entrega verificable:** Perchance accesible de nuevo desde `Buscar fotos reales` y desde Módulos como fuente separada de candidatos IA en cuarentena; pantalla lista las18 consultas configuradas y permite editar/activar/generar; prueba real del adaptador Chrome existente contra la URL; comprobar archivos, dimensiones,hash/etiqueta sintética y UI. No presentar lo IA como foto real/canónica/medible.
- **Prueba de aceptación (PG-1–PG-6):**
  - PG-1: conservar la búsqueda multi-fuente real recién restaurada; no volver a sustituirla por Perchance. Perchance se añade como fuente separada IA sintética.
  - PG-2: Módulos muestra entrada clara `Obtener fotos · Perchance IA (cuarentena)` y el footer de la búsqueda ofrece botón para generar con Perchance sin esconder el buscador real.
  - PG-3: pantalla Perchance accesible con g_tab nuevo; lista todas las consultas actuales (18) no sólo9; editar/añadir/quitar/activar y settings existentes conservan su comportamiento; no modificar consultas reales sin backup.
  - PG-4: ejecutar el adaptador real con una consulta adulta no sexualizada (q009 foto de referencia de cuerpo completo con bodysuit) a la URL solicitada. Si funciona: registrar run_dir, dos imágenes reales generadas, formato/dimensiones,SHA,cuarentena synthetic=true,canonical=false,eligible_for_measurement=false. Si sitio/Chrome/verificación lo impide: registrar error exacto, no saltar CAPTCHA; informe honesto y corregir sólo lo seguro.
  - PG-5: prueba nativa de acceso a la fuente en binario final; idealmente lanzar generación real desde botón y verificar avance. Compilar/selftest/capturas. No dejar Chrome temporal abierto; no tocar modelo ni repositorio real.
  - PG-6: actualizar estado/reporte/gate. Límite: imágenes Perchance son IA externa sintética en cuarentena, pueden requerir Internet/verificación humana y no se usan automáticamente para medir ni R1–R6/R7. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Prueba en la app nativa:** obligatoria; CUA sobre ventana real, abrir Módulos→fuente Perchance, comprobar consultas; si Windows pide confirmación no forzar. La URL no se raspa con red oculta fuera del adaptador existente; su ventana Chrome normal y perfil temporal son parte del diseño.
- **Método de medición de precisión:** no aplica; no se validan imágenes IA para medición.
- **Medidas de la base:** T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Porcentaje esperado y fallos críticos:**6/6 técnicos; fallo crítico: no exponer la fuente, generación falsa, presentar IA como referencia real/medible, abrir proceso persistente o borrar configuración/candidatos usuarios.
- **Herramientas reutilizadas:** `trazo_perchance.py`, `perchance_generate.mjs`, `refs_privadas/perchance_consultas.json`, `screens_modules.c::tab_perchance`, `screens_search.c`, `menu_modules.c`, `trazo_ui_status.py`.
- **¿Usa relieve/hull/marcas de la elfa?** No. **Marcas2D:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`PERCHANCE_INTEGRADO_GENERACION_REAL_OK_POR_MOTOR / BOTON_NATIVO_LIMITADO_EN_SESION_CUA`

## Verificación

- [x] PG-1: búsqueda real multi-fuente conservada en `Módulos→Buscar fotos reales (multi-fuente y sitios)`; este trabajo no sustituye `refs_privadas.py`. Perchance queda etiquetado como IA sintética en cuarentena, no foto real ni insumo de medición. `refs_privadas/busqueda.txt` y manifiesto real fueron modificados por actividad del usuario durante la pasada (hashes finales distintos a los del inicio); nuestras herramientas no escribieron en ellos. 
- [x] PG-2: `menu_modules.c` SHA `df7ddc4d…8c62` añade `Añadir fotos IA · Perchance (cuarentena)` (texto exacto en menú: `Generar fotos IA · Perchance (cuarentena)`) y acción `A_PERCHANCE_IA` a index10. `screens_search.c` SHA `bfa9a920…03dd` añade footer `Generar con Perchance IA` que abre la fuente. Captura real del menú/la pantalla `docs/media/ui/20261225_perchance_18_consultas.png` SHA `ce21d6fc…165b`. `screens_modules.c` SHA `76ff5906…e1d` amplía MOD_TAB_COUNT11 y deja accesible `tab_perchance`. 
- [x] PG-3: la lista nativa muestra **las18 consultas** q001…q018 (antes9 por búfer de lectura220bytes; ampliado a1200 y texto a768/g_qedit768, args1100 para conservar prompts largos al editar). Captura real `20261225_perchance_18_consultas.png` muestra18 consultas·18 activas·24 candidatos en ese momento y fuente URL; `20261225_perchance_generar_boton.png` SHA `1a44faa0…0590` muestra q009 seleccionada y toast Generación iniciada. Editar/añadir/activar conserva lógica previa.
- [x] PG-4: motor real probado con q009 adulta fotografía referencia cuerpo completo bodysuit. **CLI #1** 29.8s: `PERCHANCE_RUN_OK`,2 imágenes512×768 en `refs_privadas/perchance/q009/20261225_032302/`; hashes `a2ddaeed…cfb6`,`6ad3082f…5527`;bytes33189/35762. **CLI #2** ya con Node absoluto/24→26:23.1s, `20261225_033911/` hashes `e4c66827…74a6`,`2895b4bf…e4ee`;bytes36295/30939. Manifiesto creció22→**26** filas; cuatro validan archivo existente,JPEG512×768,`synthetic=true`, `canonical=false`, `eligible_for_measurement=false`,providerPerchance,generator_url exacta. Logs `build/prueba_perchance_q009.log`, `..._breakaway_cli.log`. Adaptador directo Node con perfil workspace también OK25.1s dos JPEG en `trazo/build/prueba_perchance_tmp_profile` (evidencia de aislamiento). 
- [x] PG-5: **prueba nativa real:** la app final muestra18consultas, q009 seleccionable, botón `Generar en cuarentena` dispara toast y antes creó runs reales. En la instancia final abierta por CUA, el chemin ha sufrido limitación de entorno: primera vez el pythonw no encontró Node→corregido con ruta absoluta+log; luego `%TEMP%` EPERM→corregido usando `trazo/build/tmp_perchance_chrome`; después Chrome hijo sale`0x80000003`/`CDP no respondió` aun con perfil local,log y `CREATE_BREAKAWAY_FROM_JOB`/detached. Evidencia archivada `build/evidencia_perchance_fuente_20261225/RUN_ERROR_20261225_033638.json` SHA `5919c8e4…28af0` y `chrome_stderr_…log`. `trazo_perchance.py` SHA `5fccffbc…ddf5` y `perchance_generate.mjs` SHA `59528388…814c` ya registran `RUN_ERROR.json/chrome_stderr.log`, rutan Node absoluto y perfil local, limpieza temporal. Se borraron sólo los seis run dirs fallidos de prueba y quedaron los dos runs exitosos+histórico. **El botón nativo no se declara generando con éxito dentro de esta sesión CUA**; el mismo adaptador/motor sí funciona por CLI y Node directo. La diferencia observada es el entorno/job con el que CUA abrió la app; debe probarse abriendo manualmente desde Explorer.
- [x] PG-6: app final `dist/AvatarTrainingSuite.exe` SHA `5741afe74799ecc0a0ffdd2e7b64a9b3db961242d1fa0108a9c24008270604c9`,782130B;selftest **OK**;app final quedó abierta en pantalla Perchance final (un solo proceso),sin Chrome temporal ni Node auxiliar restantes;`tmp_perchance_chrome`vacío. Config Perchance hash `5c8c77ae…3788`; dos runs nuevos de4imágenes quedan como candidatos en cuarentena. No se tocó modelo ni se midió ninguna imagen IA. Límite: generación IA externa puede requerir Internet/verificación humana normal, es sintética, no canónica,no medible y no validada. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.

## Resultado y decisión

- **Porcentaje técnico:**6/6 implementación/evidencia; **estado producto:** `PERCHANCE_FUENTE_RECONECTADA / MOTOR_REAL_GENERA_OK_POR_CLI / BOTON_NATIVO_NO_VERIFICADO_EN_SESION_CUA`.
- **Entregado:** fuente Perchance visible en menú y pantalla; las18 consultas visibles/editables; motor real produce imágenes etiquetadas en cuarentena y diagnóstico persistente.
- **Pendiente:** abrir manualmente el binario desde Explorer y pulsar Generar en cuarentena; si Chrome sigue saliendo por job del entorno, lanzar `trazo_perchance.py run q009` fuera de la sesión CUA o corregir herencia del proceso en el shell. No se afirma acabado nativo completo ni se presentan las imágenes IA como fotos reales.

## Registro de alcance

- `PRODUCTO`: reincorporar Perchance como fuente IA en cuarentena; no referencia real automática ni insumo de medidas.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
