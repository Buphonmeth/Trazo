# Reporte — 2026-12-25 — Base giratoria con jiggle horneado, reproducción nativa

## COMPROBACIÓN DE ALCANCE
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — vista animada del candidato editable.
- **Fase del PLAN_PRODUCTO:** `3`.
- **Historia de usuario / objetivo anatómico:** «genera la animación e intégrala» tras pedir base que gire y deje ver jiggle al rotar.
- **Entrega verificable:** render de36frames a480×640 con plataforma temporal en memoria,giro360 y muestreo de acción jiggle84,manifest;app con reproducción en bucle a12fps,Pausar,conservación de órbita manual y fallback si obsoleto. 
- **Prueba de aceptación:** AJ-1 secuencia36 PNG distintas/manifiesto; AJ-2 controles nativos de reproducción; AJ-3 build/selftest; AJ-4 prueba real en app de cambio de fotogramas y pausa; AJ-5 docs/límites. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Prueba en la app nativa:** abrir binario,clic reproducir,observar cambio de fotograma,clic pausar.
- **Método de medición de precisión:** no aplica; evidencia hashes,frame y timestamps. 
- **Medidas de la base:** T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Porcentaje esperado y fallos críticos:**5/5;fallo si no anima o presenta jiggle como físico/validado.
- **Herramientas reutilizadas:** rig jiggle horneado actual,Cycles,plat_now.
- **¿Usa relieve/hull/marcas de la elfa?** No. **Marcas2D:** no se tocan;R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea
`ANIMACION_BASE_GIRATORIA_CON_JIGGLE_REPRODUCIDA_Y_PAUSADA_EN_APP_NATIVA`

## Verificación
- [x] AJ-1:`tools/blender_t3_base_gira_jiggle.py` SHA`b3ebafb4…90a93`;render local Blender5.3 a partir de blend jiggle actual SHA`362f5f36…b1e6` verificado igual al candidato del manifiesto jiggle sincronizado con estado`be55f263…2f61`.36fotogramas PNG480×640,CyclesCPU4samples.Cada fotograma i:ángulo base=i/36×360°,acción=`round(1+i/36×83)` de `Trazo_Jiggle_Ligero_Demo`84cuadros.36SHA distintos. Evidencia `docs/media/3d/candidates/t3_editor_state/orbit/jiggle_spin/SPIN_JIGGLE_MANIFEST.json` SHA`241b201b…0d1e`. Plataforma temporal sólo en memoria:cilindro pizarra,aro dorado y12marcadores;gira con el rig.36renders terminaron23:15:00Z. Revisado frame_009:persona y base correctamente encuadradas.
- [x] AJ-2:`screens_modules.c`:estado animación0fija/1reproduciendo/2pausada,reloj monotónico plat_now,36frames a12fps,bucle3s. Al pulsar Reproducir carga frame por índice temporal;Pausar conserva último frame y reanuda desde ahí. Girar</>vuelven a órbita estática. Si el frontal es más nuevo que animación(tras apply),se vuelve a vista fija y no se muestra animación vieja. Etiqueta cuadroN/36. Se añadió botón `Reproducir`/`Pausar` junto a Girar< y Girar>.
- [x] AJ-3:binario final `dist/AvatarTrainingSuite.exe` SHA`90a6150f010484d2bfc05c431f5624292383314aacededf32e5580de1bdc1794`,buildrc0,selftest **OK**.
- [x] AJ-4:prueba nativa real con clic dirigido a ventana:clic Reproducir→captura `docs/media/ui/20261225_base_gira_jiggle_cuadro07.png` SHA`5e64ad7b…46e4` etiquetaBase giratoria+jiggle horneado·cuadro7/36,vista lateral/girada con plataforma y botónPausar. ~0.85s después captura `..._cuadro22.png` SHA`a9dac95d…f108`,etiquetacuadro22/36,vista trasera→el fotograma avanza y el modelo rota. Primer intento de pausa no se registró;segundo clic pausa captura `..._pausa.png` SHA`0ea3761b…b05`:etiqueta`Animación en pausa · cuadro 33/36`,botón vuelve aReproducir,se mantiene estable tras~1s. App quedó abierta en pausa.
- [x] AJ-5:reporte/estado actualizados. La animación corresponde al último candidato sincronizado guardado;los sliders de la UI podían mostrar cambios locales/guardados posteriores,no incorporados al jiggle hasta nuevo apply. No es viewport3D interactivo ni física:secuencia PNG480×640,36fotogramas,acción horneada84 muestreada y acelerada a12fps. Base sólo aparece en preview,no se añadió al modelo canónico/GLB. Para nuevos cambios hay que regenerar animación;actualmente igual que órbitas,no auto-regenerada. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.

## Resultado y decisión
- **Técnico:**5/5. **Estado:** `BASE_GIRATORIA_CON_JIGGLE_HORNEADO_INTEGRADA_Y_VERIFICADA`.
- **Logrado:**secuencia real de360°con plataforma y movimiento jiggle,reproducida en bucle y pausada desde la app nativa. Limitación honesta:jiggle es cinemática horneada de demostración,no física;secuencia se regenera por CLI cuando cambie el candidato.

## Registro de alcance
- `PRODUCTO`: preview animado experimental de plataforma rotatoria y cinemática secundaria horneada.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.

## Corrección solicitada — raíz vertical fija y bucle realmente periódico
- Usuario pidió arreglar la irregularidad mediante raíz vertical fija y bucle periódico. Nuevo generador `tools/blender_t3_jiggle_periodico_lateral.py` SHA`0b1ad565…cf99`;produce derivado separado `assets/models/candidates/t3_jiggle_periodico_v1/trazo_t3_jiggle_periodico_lateral.blend` SHA`23536799…cfa1` y GLB`bcfde43d…e83c`;no modifica rig original ni candidato. Acción nueva `Trazo_Jiggle_Periodico_Lateral`,72cuadros24fps,duración3s,3ciclos exactos de excitación **lateral X pura ±18mm a1Hz**,raíz Z=0. Solución forzada estacionaria de los mismos osciladores,sin fase de impulso ni reposo. Validación rig:zmax raíz=0.0m,error de roundtrip estado=0.0. Amplitudes laterales estacionarias:senos15.063715mm c/u,glúteos32.942391mm c/u,muslos14.265618mm c/u,pantorrillas9.529553mm c/u. Manifiesto`JIGGLE_PERIODICO_LATERAL.json`.
- `blender_t3_base_gira_jiggle.py` SHA final`f51ba686…5e30`:acepta acción periódica,mapea con `af=round(start+i*(end+1-start)/frames)`→1+2i.36frames playback12fps3s:cuadros fuente exactos**1,3,…,71**(dos fuentes por salida,uniforme),ángulos**0…350°** pasos10°(120°/s),base+rig giran juntos,raíz Z fija. Render final terminado2026-12-26T04:32:16Z,36hashes distintos. Manifiesto preview SHA`62c5e0ed…7124`,status`PREVIEW_BASE_GIRATORIA_JIGGLE_LATERAL_PERIODICO_EXPERIMENTAL_NO_APROBADO`,source235…/sin cambios.
- Evidencia independiente del bucle:altura de silueta de primer plano en los36frames mín=máx635px,rango0px;top0/bottom634constantes. Diferencias medias absolutas RGB entre cuadros consecutivos normales rango3.4211–6.1003(media4.7972);salto visual último→primero5.3191,razón1.109×media normal,dentro del rango normal→sin pico de discontinuidad. La continuidad exacta de posición/velocidad es del modelo analítico estacionario horneado,no pretensión de física real.
- Integración nativa:no requirió cambiar el binario`90a6150f…1794` porque el reproductor ya consume36frames a12fps. La app existente recogió archivos nuevos por sello. Prueba real:clic Reproducir→captura cuadro28/36 `docs/media/ui/20261225_base_gira_periodica_lateral_cuadro28.png` SHA`c97fd3d0…3425`,base y persona giradas;segundo clic Pausar→captura estable`docs/media/ui/20261225_base_gira_periodica_lateral_pausa10.png` SHA`7c7fa4fd…1583`,etiquetaAnimación en pausa·cuadro10/36,botónReproducir. Quedó abierta en pausa. Límite:es jiggle lateral puro de osciladores horneados;no añade balanceo vertical;no es física de tejidos. Sólo preview derivado;modelo canónico/estado no tocados. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
