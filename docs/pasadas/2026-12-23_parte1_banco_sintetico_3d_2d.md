# Reporte de pasada — 2026-12-23 — Parte 1: banco sintético de verdad conocida 3D↔2D

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T1` — Cotejo 3D↔2D: banco sintético del mismo modelo 3D rigado con retícula, verdad geométrica conocida. Esta pasada ejecuta solo la **Parte 1 (banco)**; no implementa todavía el cotejador de la Parte 2.
- **Fase del PLAN_PRODUCTO:** `0` — construir la referencia sintética y representación verificable del motor bajo el plan aprobado el 2026-12-23.
- **Historia de usuario / objetivo anatómico:** «Necesito pares 2D y verdad 3D exacta del mismo modelo para probar el motor de proporciones sin autoengaño: imágenes del modelo con retícula proyectada, cámara, estados de proporciones conocidos y vistas de ajuste/holdout separadas.»
- **Entrega verificable:** `tools/blender_proportion_benchmark.py` y `tools/trazo_proportion_benchmark_validate.py`; banco en `docs/references/motor_proporciones/benchmark_v01/` con 6 estados de proporciones × 12 vistas = 72 pares RGBA PNG de 512×768, máscara de silueta, proyecciones exactas de vértices/aristas/triángulos, topología, geometría 3D por estado, parámetros de cámara, vector completo de 82 shape keys por estado, splits fit/holdout, manifiesto y validación.
- **Prueba de aceptación (8 casos definidos antes de generar; umbral 8/8 y ningún fallo crítico):** C1 el `.blend` fuente conserva su SHA-256 y no se guarda ningún blend; C2 existen 6 estados × 12 vistas = 72 pares; C3 cada render es RGBA 512×768 no vacío y todos los vértices evaluados quedan dentro del encuadre; C4 están registradas las 82 claves por estado, solo se sobrescriben las declaradas y cada variante mueve la malla >1 mm con la base en 0; C5 por estado hay 6 vistas fit y 6 holdout disjuntas; C6 las proyecciones guardadas son finitas y coinciden con la geometría evaluada; C7 la máscara geométrica rasterizada de la proyección 3D coincide con el alfa del render en IoU≥0,995 para las 72 vistas; C8 el manifiesto y los archivos/hash declarados están completos. Un fallo de C1, C4, C5 o C7 invalida el banco; no se cambia el denominador después.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** No aplica todavía: la Parte 1 es infraestructura sintética de desarrollo y no declara una capacidad de usuario en la app. La prueba de clic real queda exigida para T4 (integración nativa).
- **Método de medición de precisión (obligatorio si `BASE_ANATOMICA`):** No es una pasada de validación anatómica. La verdad sintética es el render alfa del T3 de desarrollo y la proyección exacta de su malla evaluada. No se usa como R1–R6/R7 ni como verdad real.
- **Medidas de la base (obligatoria si `PRODUCTO`):** T3 rigado es un **activo de desarrollo NO APROBADO**; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. El banco no valida la base ni el producto.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 8 casos / 8 = 100 %; fallo crítico permitido 0. Los casos se describen arriba antes de ejecutar.
- **Herramientas existentes que reutilizo:** `render_calibration_phantom.py` (cámara ortográfica, alfa, 512×768), `app_wireframe_selfcheck.py` (proyección de malla evaluada), `blender_multiview_samples.py` (órbita), convenciones de `blender_t3_triangle_annotations.py`; Blender 5.3 local; Python en `C:\Users\Jesus\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe` con numpy/cv2/PIL para la validación. La extensión nueva solo sirve al banco aprobado.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No; usa el activo de desarrollo T3 rigado y variantes de sus shape keys existentes. No toca referencias originales ni la línea congelada de escultura.
- **Integración en el generador (obligatoria si `BASE_ANATOMICA`):** No aplica; salida del motor pendiente. El banco será el fixture de verdad de las partes T2/T3.
- **Marcas 2D — prioridad y estado (obligatorio si `BASE_ANATOMICA`):** No aplica. R7 continúa 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`EN_CURSO_PRODUCTO` — Parte 1: banco sintético 3D↔2D; activo de desarrollo T3 NO APROBADO; sin estimación de proporciones todavía.

## Pedido literal del usuario

> apruebo

(aprobación a iniciar la Parte 1 descrita en el plan rector aprobado el 2026-12-23).

## Qué herramienta/producto mejora esta pasada

- **Capacidad que se prepara:** T1, banco sintético de verdad conocida 3D↔2D. No se amplía la app ni se agregan herramientas fuera de la ruta aprobada.
- **Opciones presentadas:** en la Parte 0 se ofrecieron A/B/C y el usuario fijó el motor de proporciones por cotejo; aprobó la Parte 0 y ahora la Parte 1 descrita en el plan. No hay una decisión nueva de producto en esta pasada.

## Punto de partida

- **Fase, capa y archivos afectados:** herramientas de banco y datos bajo `docs/references/motor_proporciones/benchmark_v01/`; reporte y estado. No se modifica ningún `.blend` fuente.
- **Escena/archivo base y versión:** `assets/models/base_t3/trazo_base_t3_v01_rigged.blend`, 10 585 473 bytes, SHA-256 `d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6`; verificado con 19 158 vértices de objeto, 82 shape keys, 1 UV, armature 163 huesos. La malla EVALUADA por la app/rig es 13 380 vértices, 13 378 polígonos, 26 756 aristas y 26 756 triángulos.
- **Estado en `docs/ESTADO_ACTUAL.md`:** Parte 0 cerrada, Parte 1 pendiente; activo de desarrollo T3 no aprobado.
- **Bloqueo o intento anterior conocido que se evita:** no se reabre escultura SDF/R6; la medición sintética antigua calibraba solo máscara/anchura. Aquí se crea un banco con parámetros corporales conocidos y retícula real para estimar proporciones, sin tocar mallas fuente ni presentar 2D como 3D.

## Cambio único

- **Qué se cambia:** se añaden dos scripts de banco/validación y sus datos reproducibles en una carpeta nueva `benchmark_v01`; se actualiza el estado. No se toca la malla T3, su rig, morphs, texturas, app, pruebas nativas ni la línea congelada.
- **Qué no se toca y por qué:** ningún `.blend`, `.glb` fuente ni archivo de la app; el banco se genera en memoria y salidas nuevas. No se implementa optimizador ni cotejador todavía.
- **Parámetros o valores concretos:** seis estados con los morphs existentes:
  - S00 base: sin overrides.
  - S01 cintura ancha: `measure-waist-circ-incr=0.80`, `measure-waist-circ-decr=0.0`.
  - S02 caderas/glúteos llenos: `measure-hips-circ-incr=0.92`, `hip-scale-horiz-incr=0.55`, `hip-scale-depth-incr=0.45`, `buttocks-volume-incr=1.0`.
  - S03 piernas llenas: `measure-thigh-circ-incr=0.95`, `measure-calf-circ-incr=0.75`, `measure-thigh-circ-decr=0.0`, `measure-calf-circ-decr=0.0`.
  - S04 torso superior reducido: `measure-bust-circ-incr=0.40`, `measure-shoulder-dist-decr=0.75`.
  - S05 global compacto: `measure-waist-circ-incr=0.55`, `measure-waist-circ-decr=0.0`, `measure-hips-circ-incr=0.75`, `measure-thigh-circ-incr=0.70`, `measure-calf-circ-incr=0.45`, `measure-bust-circ-incr=0.70`.
  Todos los demás valores de las 82 claves parten del vector original de T3. Vistas: 12 azimuts cada 30° (0…330°), cámara ortográfica fija centrada a z=0.8535, R=5, `ortho_scale=1.9`, 512×768, misma pose. Split por estado: `fit` = az 0,60,120,180,240,300; `holdout` = az 30,90,150,210,270,330. En total 72 vistas, 36 fit y 36 holdout.
- **Copia de seguridad/rollback:** activo fuente intacto y respaldo de recuperación fuera de `trazo/`; todas las salidas nuevas viven en `docs/references/motor_proporciones/benchmark_v01/` y pueden regenerarse desde el script. No se sobrescribe ningún resultado aprobado.

## Verificación

### Si `PRODUCTO`

- [x] Crear/elegir personaje: no aplica; no hay UI nueva.
- [x] Editar la propiedad objetivo: no aplica.
- [x] Guardar, cerrar y reabrir: no aplica; el `.blend` no se modifica ni se guarda.
- [x] Exportar/comprobar fuera: no aplica todavía.
- [x] No se ha perdido otra propiedad del personaje: no aplica.
- [x] Pruebas automáticas ejecutadas: `tools/blender_proportion_benchmark.py` (corrida completa, exit 0, 69,66 s) y `tools/trazo_proportion_benchmark_validate.py` (exit 0, 16,9 s); resultado **PASA 8/8**.

### Si `BASE_ANATOMICA`

No aplica.

Capturas, rutas y valores medidos:

- **Antes:** no existía banco sintético con morphs verdaderos para el motor; solo estaban la calibración de silueta/anchura y utilidades de proyección aisladas.
- **Después:** `docs/references/motor_proporciones/benchmark_v01/` contiene el banco validado: **6 estados × 12 vistas = 72 pares**, 512×768 RGBA, **36 fit + 36 holdout**; 72 proyecciones NPZ (13 380 vértices por vista), 72 overlays de retícula, 72 máscaras GT y 72 máscaras rasterizadas; `topology.npz`, `truth_geometry.npz`, `RAW_INDEX.json`, `BENCHMARK_VALIDATION.json`, `BENCHMARK_MANIFEST.json` y hojas de contacto. Tamaño del banco: **49,15 MiB** en 367 archivos.
- **Evidencia C1:** SHA-256 de T3 antes, después y recalculado = `d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6`; `source_saved=false`.
- **Evidencia C4 (desplazamiento máximo vs base):** S00 0,0 mm / 0 vértices; S01 24,738 mm / 812; S02 33,493 mm / 1 182; S03 14,588 mm / 904; S04 26,428 mm / 5 361; S05 17,710 mm / 2 472. Cada estado tiene sus 82 valores de shape keys; solo difieren las claves declaradas.
- **Evidencia C7 (alfa del render vs triángulos proyectados del mismo estado):** 72/72 vistas ≥0,995; **media 0,99682652**, mínimo **0,99647040** en `S03_piernas_llenas__az030`, máximo 0,99714030. El rasterizado usa cobertura subpíxel ×8 y umbral 0,5 frente a alfa>127; es control geométrico sintético, no validación anatómica.
- **Evidencia C8:** manifiesto `BENCHMARK_MANIFEST.json` con 366 artefactos registrados por ruta, tamaño y SHA-256 (72 renders, 72 proyecciones, 72 overlays, 144 máscaras, topología, geometría, RAW, validación y hojas); todos los hashes recompuestos coinciden.
- **Incidencia durante la construcción (corregida antes de aceptar):** las caras no planares de la malla evaluada pueden cambiar su diagonal de triangulación al deformarse, de modo que una topología triangular única no servía para todos los estados. Se guarda y usa la triangulación evaluada real de cada estado. También se corrigió la lista de nombres de arrays de geometría en los metadatos; se regeneró el banco completo desde cero y la corrida final es la que pasó 8/8. No se rebajó el umbral C7.
- **Regresión o fallo residual:** ninguno en los 8 casos del banco. Siguen pendientes el cotejador automático (Parte 2), el estimador de proporciones (Parte 3), el vídeo real (Parte 4), la app (Parte 5) y la validación anatómica/producto. `measurement_fit=false`.

## Resultado y decisión

- **Qué queda realmente aplicado y qué queda pendiente:** aplicado el banco sintético de verdad conocida 3D↔2D de la Parte 1, validado y con manifiesto de hashes. Pendiente expresar el cotejador cuantitativo sobre este banco (Parte 2), el estimador de proporciones (Parte 3), la prueba con vídeo real (Parte 4), la integración nativa (Parte 5) y la continuación del generador (Parte 6). No existe todavía una capacidad de usuario nueva ni una malla de salida estimada.
- **Porcentaje de éxito medido:** **8 / 8 = 100 %** de los casos definidos antes de generar; fallos críticos: 0. C7: 72/72 vistas ≥0,995 IoU (mínimo 0,99647040).
- **Decisión de pulido o avance:** suficiente para cerrar la Parte 1 y **detenerse**. No se inicia la Parte 2 sin visto bueno del usuario. No se añade pulido no solicitado ni otra herramienta.
- **¿Avanza la fase?** sí: banco sintético listo y verificado; no es todavía un modelo validado ni un producto.
- **Siguiente paso del PLAN_PRODUCTO:** Parte 2 — cotejador cuantitativo sobre el banco, solo con nuevo visto bueno.
- **¿Necesita revisión/aprobación del usuario?** sí.
- **`docs/ESTADO_ACTUAL.md` actualizado:** sí.

## Registro de alcance

- **Capa usada y por qué no es una desviación:** `PRODUCTO`, T1, Fase 0 del plan aprobado: fixture sintético de verdad exacta para el motor de proporciones.
- **Activo reutilizable o capacidad de usuario que queda disponible:** banco sintético reproducible 3D↔2D con parámetros conocidos, truth geométrica, máscaras, overlays y splits fit/holdout; es fixture de ingeniería, no capacidad final de usuario. Los scripts generador/validador se conservan en `tools/`.
- **¿Se abandonó alguna parte necesaria del flujo?** No; se prepara la verdad controlada que permite medir si el motor realmente estima proporciones.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
