# Reporte de pasada — 2026-12-23 — Prueba local de Anny (prior corporal abierto)

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; prueba de prior corporal abierto Anny para el motor de proporciones, sin tocar T3 ni cerrar capacidad.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Siguiendo la recomendación aceptada, lleva a cabo la prueba local de Anny: instala el modelo abierto aislado, comprueba que funciona en CPU y que su parámetro `proportions` modifica realmente la forma manteniendo la pose, antes de intentar transferirlo a T3.»
- **Entrega verificable:** instalación aislada de `anny==0.6.2` bajo `trazo/build/vendor/anny_probe/`; `tools/trazo_anny_probe.py`; salida `t3_rgb_v2/anny_probe/ANNY_PROBE.json`, mallas/atributos de prueba y validación. Sin modificar el entorno Python global ni T3/app.
- **Prueba de aceptación (ANNY-1–ANNY-5):**
  - ANNY-1: instalar Anny0.6.2 desde PyPI en carpeta vendor aislada con `--no-deps` si las dependencias ya existen; registrar versión,SHA del paquete/distribución,licencia declarada y que el entorno global no cambió.
  - ANNY-2: importar desde vendor y crear el modelo en CPU sin red (después de instalación), con semilla fija; si hardware/API impiden instanciarlo, documentar fallo real y no declarar éxito.
  - ANNY-3: inspeccionar `phenotype_labels` y el módulo de antropometría; confirmar disponibilidad de `proportions` y contabilizar mallas/parámetros.
  - ANNY-4: con pose neutra fija, generar dos mallas cambiando sólo `proportions` (p.ej.0,25 vs0,75) manteniendo resto de fenotipos iguales. Verificar vértices finitos,topología igual y diferencia geométrica cuantificable (max/med desplazamiento,bbox,volumen si es posible). No usar promedios como estimación; son diagnósticos de que el control funciona.
  - ANNY-5: documentar límites: no es T3,no estima aún desde vídeo,no valida anatomía ni desbloquea R3; Multi-HMR con checkpoint Anny queda pendiente por falta de GPU/descarga si no se prueba. T3/app/banco intactos.
  Se exige5/5 ejecutables; si ANNY-2 falla por CPU/memoria,el resultado de capacidad será `NO_PROBADO_LOCALMENTE`,no PASA de utilidad.
- **Prueba en la app nativa:** no aplica; prueba de núcleo local.
- **Método de medición de precisión:** diferencia geométrica entre variantes del mismo modelo sintético; no anatomía real.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**5/5 de intento; utilidad sólo si el modelo funciona y el control de proporciones responde. **Reutiliza:** Python/torch local;Anny público. **Referencias de la elfa:** no.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] ANNY-1: instalado `anny==0.6.2` y dependencias en `build/vendor/anny_probe` aislado (sin modificar el entorno global); metadatos/licencia registrados. PASS.
- [x] ANNY-2: import local y `anny.Anny(rig="makehuman", phenotypes="default")` en CPU; **163 huesos**,6 etiquetas; la primera carga con caché fría≈141 s, la ejecución formal con caché caliente≈8 s. PASS.
- [x] ANNY-3: `phenotype_labels=['gender','age','muscle','weight','height','proportions']`; `anny.Anthropometry` expone height, volume, waist circumference, mass,bmi. PASS.
- [x] ANNY-4: pose identidad idéntica para variantes; sólo cambia `proportions`0,25→0,75. **13 718 vértices**,27 420 caras, misma topología, todos finitos; desplazamiento medio17,75 mm,máximo26,85 mm,98,88 % de vértices desplazados>1 mm. PASS.
- [x] ANNY-5: modelo abierto de otro linaje no es T3; no se probó Multi-HMR ni transferencia a vídeo; T3/app intactos. PASS.

| Medida sintética Anny | proportions=0,25 | proportions=0,75 | Cambio |
|---|---:|---:|---:|
| Altura |1,628159 m |1,624184 m |−3,975 mm |
| Circunferencia cintura |0,701243 m |0,734911 m |+33,668 mm |
| Volumen |0,050738 m³ |0,051330 m³ |+0,592 L |
| Masa estimada por modelo |49,723 kg |50,303 kg |+0,580 kg |
| IMC del modelo |18,757 |19,069 |+0,312 |

El control **sí responde**: fijando pose, género, edad, músculo, peso y estatura en0,5, mover sólo `proportions` cambia la forma de manera sustancial (desplazamiento máximo26,85 mm,cintura+33,67 mm). `proportions` también altera ligeramente la altura,por lo que no es un control puro de longitud relativa; hay que tratarlo como parámetro acoplado. Son medidas del modelo sintético Anny,no del cuerpo real ni de T3.

## Resultado
- **ANNY prueba local PASA5/5; dictamen `MODELO_LOCAL_FUNCIONA_CONTROL_PROPORTIONS_RESPONDE`.** Evidencia `t3_rgb_v2/anny_probe/{ANNY_PROBE.json,VALIDACION_ANNY.json,anny_probe_variants.npz}`. Anny funciona en CPU local,con rig `makehuman` de **163 huesos**,y su parámetro `proportions` modifica la geometría de forma medible manteniendo la pose.
- **Lectura para el motor:** existe un prior corporal abierto,ligero tras caché y con control semántico de proporciones; es una alternativa más rica que nuestro MLP/Transformer pequeño. **Aún no está adaptado a T3 ni ajustado a vídeo**: no se entrenó,no se transfirió,nada se presenta como estimación real. Multi-HMR+checkpoint Anny no se probó (GPU local no compatible/anfitrión CPU); queda como siguiente prueba si se decide.
- **Próximo paso lógico:** intentar ajustar los parámetros fenotípicos de Anny a la silueta/landmarks reales en poses controladas y medir estabilidad/identificabilidad; o, si se requiere T3, estudiar correspondencia semántica de morphs Anny↔T3 antes de estimar. R3 sigue bloqueado.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
