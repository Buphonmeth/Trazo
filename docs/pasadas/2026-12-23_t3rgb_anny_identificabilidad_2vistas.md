# Reporte de pasada — 2026-12-23 — T3-RGB: identificabilidad Anny con vista frontal+lateral

## COMPROBACIÓN DE ALCANCE (antes de editar)
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama B; línea Anny; continuación directa de ANNYF (`NO_IDENTIFICABLES_EN_UNA_VISTA`).
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «Añade una segunda vista lateral al objetivo sintético de Anny y comprueba si `weight` y `proportions` se vuelven identificables conjuntamente; no des por hecho que dos vistas bastan.»
- **Entrega verificable:** `tools/trazo_anny_identifiability_2views.py`; `t3_rgb_v2/anny_fit_R2/ANNY_IDENTIFICABILIDAD_2VISTAS.json`, validación, perfiles. No se modifica el script/evidencia ANNYF-1; se añade nueva prueba.
- **Prueba de aceptación (ANNY2V-1–ANNY2V-5):**
  - ANNY2V-1: reutilizar Anny vendor0.6.2 CPU, rig makehuman,pose identidad y mismo objetivo verdadero `weight0,65,proportions0,75,resto fijo` que ANNYF-1.
  - ANNY2V-2: renderizar **dos vistas ortográficas del mismo modelo y pose**: frontal(x,z) y lateral(y,z); ancho=coordenada horizontal no-z,alto=z; guardar máscaras/perfiles. Confirmar que la vista lateral es realmente distinta y no un duplicado de la frontal.
  - ANNY2V-3: repetir barrido `proportions`1D con weight conocido usando coste combinado de ambas firmas; comprobar recuperación≤0,05.
  - ANNY2V-4: repetir grid2D predefinido190 candidatos con coste combinado RMS sqrt(mean de perfiles y ambas vistas), listar mejores y contar candidatos a≤0,005 del mínimo. Criterio de identificabilidad: ningún candidato erróneo (|Δw|>0,05 o |Δp|>0,05) con coste≤min+0,005.
  - ANNY2V-5: comparar con resultado1 vista; reportar si se resuelve o no. Límites: sigue siendo sintético,sin ropa/perspectiva/ruido;2 vistas no prueban identificación en vídeo real ni transferencia a T3; no promedio de tamaños,nada de R3/T3/app.
  Se exige5/5 de ejecución; dictamen condicional honesto: `IDENTIFICABLES_2VISTAS_SINTETICAS` si cumple ANNY2V-4,si no `AUN_NO_IDENTIFICABLES_2VISTAS`.
- **Prueba en la app nativa:** no aplica; experimento local.
- **Método de medición de precisión:** error combinado de perfiles de anchura sintéticos; no anatomía real.
- **Medidas de la base:** T3 NO APROBADO, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.
- **Porcentaje esperado:**5/5 ejecución; resultado científico condicional. **Reutiliza:** Anny vendor,objetivo ANNYF-1. **Referencias de la elfa:** no.
- **Resultado de la puerta:** `PASA`.

## Verificación
- [x] ANNY2V-1: Anny vendor0.6.2 CPU, rig makehuman163,pose identidad,objetivo weight0,65/proportions0,75/resto fijo. PASS.
- [x] ANNY2V-2: dos vistas reales del mismo modelo/puesta; discrepancia de perfiles frontal vs lateral RMS0,20877>0,005,no es un duplicado. PASS.
- [x] ANNY2V-3: 1D con weight fijo recupera proportions0,75 con coste0,0. PASS.
- [x] ANNY2V-4: grid2D190 con coste combinado; **103 candidatos erróneos** a≤0,005 del mínimo,distancia L1 máxima0,80 del verdadero. PASS como reporte.
- [x] ANNY2V-5: sintético sin ropa/perspectiva/ruido;no T3/vídeo/morphs. PASS.

**Resultado:** `AUN_NO_IDENTIFICABLES_2VISTAS`. Ejemplos con coste combinado casi nulo: (weight,proportions) verdadero(0,65;0,75)=0,0; (0,65;0,70)=0,00157; (0,55;0,75)=0,00169; (0,65;0,80)=0,00183; (0,75;0,75)=0,00215. La vista lateral sí aporta información distinta, pero **weight y proportions siguen siendo casi colineales** para las firmas de anchura: dos vistas ortográficas limpias no rompen la ambigüedad. En esta prueba el número de candidatos próximos subió de97 a104 (mismo orden; no se interpreta como “más información empeora”,sino que el grid incluye la región ambigua).

## Resultado
- **ANNY2V PASA5/5 de ejecución; dictamen `AUN_NO_IDENTIFICABLES_2VISTAS`.** Evidencia `anny_fit_R2/{ANNY_IDENTIFICABILIDAD_2VISTAS.json,VALIDACION_ANNY2V.json,anny_profiles_2vistas.npz}`; SHA fuente `9cb49d18…`;≈65 s.
- **Lectura:** añadir una segunda vista era necesario pero no suficiente. Para separar `weight` de `proportions` hace falta una observación no redundante: circunferencia/volumen/antropometría independiente,prior demográfico/regularización fuerte,o fijar uno de los dos. No se elige un ganador entre los casi empatados. Aún no se probó vídeo real ni T3; R3 sigue bloqueado.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
