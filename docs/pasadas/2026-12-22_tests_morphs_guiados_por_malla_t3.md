# Reporte de pasada — 2026-12-22 — Pruebas controladas de morphs T3 guiadas por la malla

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T1` medición + `T2` morphs de la base.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «R1–R3 me parece correcto lo que indicas y debe ser aplicado como dices, pero veo que estamos dejando de lado la malla como guía de posición espacial. Todo lo demás está perfecto como lo estás proponiendo, solamente hay que seguir el protocolo ajustado a lo que ahora sabemos.»
- **Antecedente:** §29 dejó objetivos parciales y calibración bloqueada. El usuario aprueba el enfoque de pruebas R1–R3 y pide que la malla T3 sea la guía de posición espacial, no solo renders o ratios aislados.
- **Entrega verificable:** `tools/blender_t3_morph_tests.py` que evalúa la **malla T3 evaluada** (19.158 vértices; 82 shape keys) y fija bandas por geometría de la T3 base: busto, cintura, cadera/glúteo, muslo, pantorrilla; mide anchos/profundidades/proyecciones en esas bandas antes y después de perturbar **una shape key cada vez** sobre copia en memoria, incluyendo control de cintura y morphs de busto/cadera/glúteos/muslos/pantorrillas; registra test de repetición/ruido, sensibilidad al grosor/posición de banda y cambios antes/después. Salidas `docs/references/morph_tests/T3_MORPH_TESTS.json`, CSV y `build/t3_morph_tests/` (sin sobrescribir T3 canónica). No se presenta candidate aprobado ni se valida R1–R6.
- **Prueba de aceptación (casos definidos antes de probar):** **7 casos**:
  C1 T3 evaluada con shape keys; origen/SHA verificado; z de bandas calculado sobre la malla base (busto=candidato máximo central en rango torácico; cintura=mínimo central; cadera=máximo central; muslo/pantorrilla por ancho unilateral) y documentado en z y fracción de altura; mismas cotas para todos los morphs.
  C2 medición de repetición (misma malla 3 veces) y sensibilidad de banda (desplazar la banda de cintura ±unos mm) registradas; no se confunde ruido con efecto del morph.
  C3 cada morph se perturba aislado sobre copia en memoria; baseline y post se miden con la misma malla guía; se registra valor anterior→después de la shape key y no se guarda como blend canónico.
  C4 control positivo de cintura (`measure-waist-circ-incr` +delta) debe mover el ancho/depth de cintura; si no se mide, el test no es sensible.
  C5 pruebas de sensibilidad R4 con morphs que no son de cintura (busto, cadera, glúteos, muslo, pantorrilla); se registra cambio de cintura en mm/px/% frente a baseline y se compara con ruido/sensibilidad de banda; no se fija tolerancia aprobada por el agente.
  C6 proxies R1–R3 antes/después: proyección anterior de busto, proyección posterior de glúteo, ancho de muslo y pantorrilla; se observa si algún morph ajeno reduce una propiedad dura; no se sustituye la revisión visual ni se declara R1–R6 validado.
  C7 protocolo §30, estado/cola/AGENTS/DB/UI, `measurement_fit=false`, R7 0, T8 bloqueado; tests/scope.
  Éxito ≥90 % (7/7). Si un test no detecta control positivo o hay efectos inesperados, se registra como hallazgo, no se oculta.
- **Método de medición de precisión:** Blender 5.3 headless, malla evaluada `Mujer_Base_MPFB` con shape keys, vértices en coordenadas de mundo; bandas z de T3 base, corte transversal por vértices dentro de ventana z; ancho X central (|x|≤0.25), profundidad Y; proyección anterior=−min(y) y posterior=max(y) en banda; muslo/pantorrilla unilateral lado derecho; unidades metros/coordenadas 3D de la malla (convertibles a mm), no px de una foto. Z guía fijado en baseline. Una shape key por prueba. 3D mesh≠anatomía clínica validada.
- **Medidas de la base:** `measurement_fit=false`; R1–R6 sin validar; R7 0/368 233 px; T8 bloqueado.
- **Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** Usa T3 (candidato técnico de la base) y morphs MPFB; no modifica la canónica ni referencias.
- **Integración en el generador:** resultados de tests como evidencia para fijar tolerancias R4 y checks R1–R3; no se aplican a la base canónica ni a producto hasta decisión.
- **Marcas 2D — prioridad y estado:** R7 sin cambios: 368 233 px inventariados, 0 aplicadas. El usuario pidió no dejar de lado la malla como guía espacial; R7 se aplicará cuando geometría esté estable.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 7 casos; ≥90 % (7/7).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`TESTS_GUIADOS_POR_MALLA_EJECUTADOS / TOLERANCIA_R4_PENDIENTE_DE_REVISION / 7 de 7 casos` — cotas z de T3 fijadas; controles y acoplamientos medidos; ningún morph aprobado ni guardado.

## Pedido literal

> «r1-r3 me parece correcto lo que indicas y debe ser aplicado como dices pero veo que estamos dejando del lado la malla como guia de posicion espacial. todo lo demas esta perfecto como lo estas proponiendo solamente hay que seguir el protocolo ajustado a lo que ahora sabemos»

## Cambio único

- Pruebas controladas de morphs T3 usando cotas espaciales derivadas de la propia malla; sin modificar la T3 original.

## Resultado

## Resultado

- **C1** true: T3 evaluada 19.158 vértices/82 shape keys, fuente SHA 48455da3…; guía espacial: H1.55890 m; busto z1.09513/u.7025, cintura z.97042/u.6225, cadera/glúteo z.79894/u.5125, muslo z.71320/u.4575, pantorrilla z.40921/u.2625. Torso = cluster x central (huecos>.015 m; cadera .030 m) para no incluir brazos; pierna unilateral derecha; todas las cotas congeladas del baseline.
- **C2** true: repetibilidad 3 medidas=0,0 mm; la medición geométrica es determinista. Sensibilidad a desplazar banda de cintura ±0.5/1 % H hasta 35,7 mm de ancho → la cota z debe estar congelada; se documenta como sensibilidad de posición, no como tolerancia. Se corrigieron fallos locales de filtro de brazos/cluster NaN/banda fuera de key/clamp de key antes de dar por válido el test.
- **C3** true: 9 tests de una key aislada en memoria (control + busto decr + breast-trans-down + hips + hip horiz + hip depth + buttocks + muslo + pantorrilla). No se guardó blend; restauración de keys/vertices exacta (diff0). 
- **C4** true: control positivo `measure-waist-circ-incr` .16→.21 movió cintura +0,79 mm ancho y +1,125 mm profundidad. El test es sensible.
- **C5** true: acoplamientos R4 reales: busto circ decr −.32 mm ancho/−.575 depth; breast-trans-down 0/+12.354; hip-scale-horiz +.62/0; hip-scale-depth 0/+.172. Sin cambio de cintura: hips-circ, buttocks-volume, thigh-circ, calf-circ (0.0 exacto). Tolerancia NO aprobada; propuesta para revisión ≤0.1 mm ancho/depth (los no acoplados=0; control=.79/1.125), a aprobar por usuario.
- **C6** true: proxies R1–R3 antes/después: busto circ decr ancho −3.09 mm/proyección −.645; breast-trans-down no ancho/proyección pero +12.354 depth cintura; hips-circ glúteo+1.08/ancho cadera+3.29/muslo+1.13; hip-depth glúteo+.738; buttocks glúteo+.795; muslo+.40; pantorrilla+.158. No hay caída de proxies en estos tests, pero NO se declara R1–R3/R6 validado; falta revisión de forma/volumen y R6.
- **C7** true: protocolo §30, AGENTS, reporte, estado/cola, DB y UI (112 campos) con guías z, repetibilidad, control, acoplamientos y tolerance_approved=0. `measurement_fit=false`, R7 0, T8 bloqueado; tests/selftest previos OK; check_scope PASA. Ningún candidato ni blend canónico modificado.
- **Resultado 7/7** de la pasada. Próximo paso: revisar con el usuario la tabla de acoplamientos R4 y fijar tolerancia; recién entonces un morph por pasada sobre copia segura, midiendo con estas cotas. No se aplicó ningún morph a la base.
