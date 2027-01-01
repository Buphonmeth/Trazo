# Reporte de pasada — 2026-12-24 — Alternativa ligera: jiggle con huesos de resorte

> Nota de integración posterior: `2026-12-25_t3rgb_integrar_jiggle_app.md` conectó este activo al despachador, estado y menús de la app, y cambió el generador/manifiesto (validación contra manifiesto vigente). El candidato jiggle y los GIF de este reporte conservan sus hashes; los hashes del script/manifiesto fueron actualizados en aquella pasada.


## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `PRODUCTO` — variante experimental de animación secundaria para el cuerpo T3 editable.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — edición/anatomía T3; rama de animación ligera derivada.
- **Fase del PLAN_PRODUCTO:** `3` — cuerpo editable.
- **Historia de usuario / objetivo anatómico:** tras rechazar el Soft Body físico inestable, el usuario pidió «agrega la alternativa ligera». Se añade movimiento secundario con huesos de resorte horneado, no soft body físico.
- **Entrega verificable:** nuevo candidato derivado con huesos de resorte para busto (`breast.L/R` existentes reforzados) y glúteos (`trazo_jiggle_glute.L/R` nuevos), animación horneada de rebote amortiguado que responde al movimiento de la armadura, GLB con animación si la exportación lo permite y muestra visual de cuadros. El candidato estático no se sobrescribe.
- **Prueba de aceptación (JL-1–JL-8):**
  - JL-1: conservar el candidato estático principal y el archivo T3 fuente sin cambios; trabajar sobre copia derivada.
  - JL-2: añadir dos huesos de glúteo y pesos de deformación en busto/glúteos; el resto del cuerpo no recibe pesos nuevos.
  - JL-3: hornear una animación secundaria amortiguada con los huesos siguindo el movimiento de la armadura; sin NaN, sin desplazamientos masivos y con reposo/retorno.
  - JL-4: comprobar geométricamente que el busto y los glúteos se mueven respecto a la misma pose sin jiggle, que el resto no se deforma por los huesos nuevos y que la amplitud es acotada (milímetros, no cientos).
  - JL-5: guardar/reabrir el `.blend` derivado y verificar que conserva acción, huesos, grupos y 84 shape keys.
  - JL-6: exportar GLB con animación; si el importador no permite comprobar la animación se documenta exactamente qué se verificó y qué no.
  - JL-7: renderizar muestra visible de frente y espalda en varios cuadros y revisar que no hay explosiones; entregar hoja/GIF de la muestra.
  - JL-8: documentar que es una aproximación de cinemática secundaria, no validación anatómica y no reemplaza al Soft Body; actualizar estado y reporte. CUA inoperativo se declara pendiente.
- **Prueba en la app nativa:** esta alternativa se entrega como activo derivado experimental; la UI actual reproduce imagen renderizada no animación. Si no se integra un reproductor o botón, no se declara producto nativo completo: queda como prototipo externo de animación ligera.
- **Método de medición de precisión:** desplazamientos geométricos en milímetros contra la misma pose estática; inspección visual de cuadros.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. No cambia el activo canónico.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 8/8 técnicos; fallo crítico: deformación descontrolada, pérdida del archivo estático o animación que no reproduce.
- **Herramientas existentes que reutilizo:** armadura T3 con `breast.L/R`, candidato de84 claves, ciclos de render Blender, PIL para hoja/GIF.
- **¿Usa relieve/hull/marcas/referencias de la elfa?** No.
- **Integración en el generador:** activo derivado alternativo; el candidato estático y la app existente no se modifican en esta pasada.
- **Marcas 2D — prioridad y estado:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`CINEMATICA_SECUNDARIA_LIGERA_EXPERIMENTAL_NO_SOFT_BODY`

## Plan

1. Script nuevo `tools/blender_t3_jiggle_rig.py`: añade huesos/pesos y hornea jiggles con osciladores amortiguados forzados por la aceleración de la armadura.
2. Salida en `assets/models/candidates/t3_jiggle_v1/` y evidencias en `build/prueba_jiggle_ligero/`.
3. Medir desplazamiento jiggle vs misma pose estática; guardar/reabrir; exportar; renderizar cuadros y montar muestra.
4. No congelar ni reemplazar el candidato principal.

## Verificación — iteración final: glúteos reforzados

- [x] JL-1: candidato estático principal intacto SHA `9725ecb5…f63e`; T3 fuente intacta `d2d1d05d…f3e6`. La variante ligera sigue separada en `assets/models/candidates/t3_jiggle_v1/`.
- [x] JL-2: `tools/blender_t3_jiggle_rig.py` SHA `9711ec67…949c`. Mantiene los seis huesos nuevos de la versión anterior y reutiliza `breast.L/R`. En esta iteración **sólo se modificó glúteos**: `GLUTE_ADD` 1,00→1,20 (peso máximo nuevo0,96491 en163/167 vértices) y drive del oscilador 5,4→10,0. Busto, muslos y pantorrillas conservan sus parámetros; armadura de169 huesos. A mayor glute, el límite superior del muslo recibe algo más de arrastre en la zona de transición, natural al estar conectado.
- [x] JL-3: misma acción horneada `Trazo_Jiggle_Ligero_Demo` de84 cuadros a24 fps: frames1–48 dos ciclos de armadura±18mm lateral/±24mm vertical a1 Hz;49–84 asentamiento. Glúteos:2,52 Hz, ζ0,22, drive10,0; máximo programado del hueso60,849 mm. Residuo final medido en glúteos: medio0,00345 mm/máximo0,00984 mm, factor0,024 % del pico medio. Sin NaN ni deriva.
- [x] JL-4: auditoría contra la misma pose sin jiggle. Glúteos pico frame8: media**14,325 mm**, máximo**29,881 mm** (antes14,645 máximo y6,855 medio): **×2,04 el máximo y ×2,09 la media**. Busto sin cambios: pico20,680 mm máx/10,132 medio. Pantorrillas8,031 mm máx. Muslos: máximo de zona18,755 mm por arrastre añadido en el límite superior glúteo-muslo; media del tejido muscular4,715 mm, prácticamente igual que antes (4,780). Piel ajena a los huesos nuevos: máx2,427 mm, sin cambios. Registro `AUDITORIA_MOVIMIENTO.json` SHA `eb2d70c8…1715`.
- [x] JL-5: `trazo_t3_jiggle_candidate.blend` SHA `cda83ea7…144c`,10638712 bytes; reabre con84 shape keys,169 huesos, seis nuevos presentes y acción1–84 a24 fps.
- [x] JL-6: `trazo_t3_jiggle_candidate.glb` SHA `c399ef1f…cb61`,22200184 bytes; reimporte OK con1 armadura de169 huesos,84 claves y acción `Trazo_Jiggle_Ligero_Demo`. No probado en visor glTF externo.
- [x] JL-7: renders reales Cycles480×640,1 muestra,42 cuadros por vista. Revisados reposo/pico/asentamiento de frente y espalda; el aumento del rebote de glúteos es visible y no muestra roturas. `docs/media/ui/20261225_jiggle_ligero_frente.gif` SHA `688d633c…55d5`; `..._espalda.gif` SHA `3a70b9e0…c3e3`; hoja `..._jiggle_ligero_muestras.png` SHA `09836908…ca07`; stills pico `..._frente_cuadro009.png` SHA `b3f6d455…bb12d` y `..._espalda_cuadro009.png` SHA `746ca288…cf33`.
- [x] JL-8: manifiesto `TRAZO_JIGGLE_MANIFEST.json` SHA `8636bc71…b7b`. Iteraciones: huesos discretos→más amplitud→añadir muslos/pantorrillas→glúteos «falta bastante»→esta versión final. La app no cambió (SHA `c95a522e…af6f3`) y no reproduce animación; sigue siendo prototipo derivado externo y cinemática secundaria ligera por huesos de resorte, no soft body físico. Sin validación R1–R6/R7; CUA pendiente.

## Resultado y decisión

- **Porcentaje técnico:**8/8 del activo derivado/muestras. **Producto nativo:** `PROTOTIPO_EXTERNO_ANIMACION_LIGERA_NO_INTEGRADO_EN_REPRODUCTOR`.
- **Entregado:** jiggle de busto, glúteos, muslos y pantorrillas; glúteos reforzados aproximadamente al doble de amplitud; `.blend`/`.glb` animados y GIF frente/espalda actualizados.
- **Límites:** no es simulación de tejido blando física; la ganancia alta de glúteos es una demostración elegida para visibilidad y deberá moderarse en uso real. El candidato estático principal, sliders y app permanecen intactos.

## Registro de alcance

- `PRODUCTO`: aproximación ligera de movimiento secundario; no es soft body físico ni aprobación anatómica.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
