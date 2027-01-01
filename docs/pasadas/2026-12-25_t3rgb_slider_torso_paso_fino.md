# Reporte — 2026-12-25 — Slider de longitud del torso con avance fino

## COMPROBACIÓN DE ALCANCE
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — edición fina de longitud del torso.
- **Fase del PLAN_PRODUCTO:** `3`.
- **Historia de usuario / objetivo anatómico:** «los pasos que tiene el slider para alargar el abdomen generan dosis excesivas». Se reduce sensibilidad del slider de torso,no el rango amplio. wg_slider absoluto actual cuantiza.01 y cada píxel salta≈.02 unidades.
- **Entrega verificable:** nuevo widget de arrastre relativo fino para índice15: sensibilidad10%, paso.001, formato%.3f;usado en Resultado y Tamaño; restantes sliders sin cambio. Build/selftest,prueba nativa de gesto pequeño,screenshot;no guardar modelo. 
- **Prueba de aceptación:** SP-1 widget fino y enlace sólo idx15;SP-2 estimación de dosis/desplazamiento y UI;SP-3 build/selftest;SP-4 prueba nativa;SP-5 docs/límites. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Prueba en la app nativa:** abrir final,ventana grande Resultado,arrastrar suavemente slider torso,ver incremento pequeño y tres decimales;descartar sin guardar.
- **Método de medición de precisión:** no validación anatómica; sensibilidad previa≈102.8mm desplazamiento máximo por unidad; con paso.001 ≈.10mm por paso;con 10% y pista~349px≈.0017unidad/px≈.18mm/px. 
- **Medidas de la base:** T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Porcentaje esperado y fallos críticos:**5/5;fallo si paso sigue grueso o valor salta.
- **Herramientas reutilizadas:** widgets.c/h,screens_modules.c.
- **¿Usa relieve/hull/marcas de la elfa?** No. **Marcas2D:** no se tocan;R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea
`SLIDER_TORSO_FINO_COMPILADO_Y_SELFTEST_OK / PRUEBA_NATIVA_PENDIENTE_POR_TIMEOUT_CUA`

## Verificación
- [x] SP-1:`widgets.c/h`:nuevo `wg_slider_fine` de arrastre relativo. Al pulsar,ancla valor actual y x;cada píxel aporta (mx-start_x)*(hi-lo)/track.w*sensitivity;cuantiza a step;no salta al punto del ratón. `screens_modules.c` `size_slider`:sólo idx15 `torso-scale-vert-incr` usa fine con step.001,sensibilidad0.10,formato%.3f;demás sliders conservan wg_slider step.01. Tanto Resultado como Tamaño usan size_slider→mismo modo fino. Mensaje específico «Longitud del torso ajustada con paso fino (0.001); pulsa Guardar cambio».
- [x] SP-2:cálculo con pista≈413px en ventana ampliada:pendiente=6/413×0.10≈0.00145unidad/px,cuantizado.001→aprox.0.001–0.0015 por píxel de arrastre. Efecto medido previo≈102.8mm desplazamiento máximo/unidad→≈0.10mm por paso.001,y≈0.1–0.15mm/píxel. Un arrastre de10px≈0.015unidades≈1.5mm máx,vs modo absoluto anterior≈0.02unidades/píxel≈2mm/píxel sin ancla. Para recorrer todo el rango−3…+3 haría falta arrastre relativo largo o varios gestos:es intencionalmente fino. Rango amplio −3…+3 se conserva;otros controles no cambian. No validación anatómica.
- [x] SP-3:`widgets.c` SHA`23f6112254b7abfbeaef8a6e36b7b0a0bce02921c863217641da66492d18d6bd`,screens_modules SHA`2f3444afa3ec5d9473d8ab7d7632df3974f20313c87067ee6ab9f8a8ec7bf4ad`;build rc0,binario final`8f7df235505a2f1d1435487caa065801aa2d9fd409df7195a6e14623fa932ba0`,selftest **OK**. py build log`build/build_paso_fino_torso.log`,selftest`build/selftest_paso_fino_torso.log`.
- [ ] SP-4:NO SE COMPLETÓ prueba visual/gesto nativo. Tras compilar,CUA launch expiró25s;consulta de procesos no mostró ningún AvatarTrainingSuite abierto. Se reintentó getApp/launch una vez más y expiró sin proceso. No se usó shell para arrancar app ni se afirmó gesto verificado. Queda pendiente abrir binario y arrastrar el slider unos píxeles para confirmar visualmente tres decimales e incremento pequeño. No se guardó nada;estado en disco no modificado por esta pasada.
- [x] SP-5:reporte/estado actualizados. Binario anterior35c…reemplazado por8f7…;app no quedó abierta al terminar por fallo de lanzamiento CUA. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.

## Resultado y decisión
- **Implementación/build/selftest:**4/5 casillas técnicas; **prueba nativa pendiente**. **Estado:**`SLIDER_TORSO_FINO_COMPILADO / PRUEBA_VISUAL_PENDIENTE_TIMEOUT_CUA`.
- **Logrado:** sensibilidad al10%,paso.001,tres decimales,arrastre relativo sin salto;mismo rango amplio. Prueba pendiente por timeout de automatización,no por error de compilación.

## Registro de alcance
- `PRODUCTO`: control fino de dosis;no cambia estado ni modelo.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
