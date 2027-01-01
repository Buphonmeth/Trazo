# Reporte — 2026-12-28 — T3-RGB: relleno medial suave por normales y difusión

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama T3-RGB; segundo diseño del modo local para el hueco entre piernas, aceptado por el usuario tras confirmar que el engrosamiento circunferencial existente no lo cierra.
- **Fase del PLAN_PRODUCTO:** `4` — ensayo experimental en build; T3 NO APROBADO.
- **Historia de usuario:** el usuario pregunta qué se hará con el problema del espacio interior; se propone campo de volumen medial suave por normales y difusión, con exigencia simultánea de hueco, exterior intacto y render suave; usuario dice «me gusta ese plan, aplicalo».
- **Entrega verificable:** nueva clave experimental en copia de build construida con normales de superficie y difusión sobre aristas, no con recortes x; render privado de pocos valores; medición de hueco interior, borde exterior, R4/R5, autointersección/cruce y revisión visual; manifiesto y, si pasa, copia experimental rotulada. Si no pasa, se documenta el límite y se conserva v02.
- **Prueba de aceptación:** (1) clave relativa a Basis en copia nueva, sin tocar v02/vigente/estado; (2) soporte sólo medial y suavidad continua; (3) sin cruce del plano medio en reposo ni artefacto geométrico; (4) reducción del hueco medio apreciable (≥1px como criterio predeclarado de la prueba anterior) con borde exterior Δ≤1px y sin R4/R5; (5) render sin festoneado visible revisado; (6) registrar y decidir. La aprobación visual final es del usuario.
- **Prueba en la app nativa:** no se toca la UI; todo build.
- **Método de medición:** geometría rest con shape keys actuales, normales por triángulos reales, difusión iterativa sobre la topología original; render RGBA real con pose v03 y cámara registrada; gap por filas470–760 y borde exterior; proxies R4/R5 acumulados vs pose original. Sin IA/nueva segmentación.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; UI bloqueada.
- **Porcentaje/casos:** todos los pocos valores ensayados se publican, incluidos negativos. El éxito técnico no se confunde con aprobación estética.
- **Herramientas existentes:** v02 SHA`39f8c935…a218`, `TrazoRigLimpio_v03`, render y refs privadas, análisis del campo medial fallido y prueba circunferencial sin éxito. No se reutiliza la clave medial v1 que ondulaba; se crea una v2 nueva.
- **¿Usa relieve/hull/marcas de la elfa?** No. **Marcas2D:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA` tras `tools/check_scope.py`.

## Estado en una línea
`EN_CURSO_PRODUCTO / RELLENO_MEDIAL_SUAVE_POR_NORMALES_EN_BUILD / NO_APLICADO`

## Diseño previo al ensayo
- Sobre geometría de reposo con morphs actuales de v02 se calculan normales de vértice a partir de los triángulos reales. En la pierna izquierda (x>0), la cara medial tiene normal con componente x negativa (apunta hacia la línea media); se usa `n_in=max(0,-sign(x)*nx)` como peso continuo, con leg weights reales y suavizado z. El desplazamiento es **a lo largo de la normal de la superficie medial**, no una traslación x por vértices, de modo que crece como volumen.
- Amplitud nominal acotada y peso suave continuo; el campo vectorial se difunde por iteraciones Laplacianas sobre las aristas reales de la malla para eliminar discontinuidades, antes de crear la clave aditiva relativa a Basis. Rango de la clave nuevo0..1 (o acotado por seguridad), valor inicial0. Se probarán como máximo valores0,.25,.5,.75,1.
- Criterios duros: no autointersección/cruce del plano medio en reposo; valle/festón visible=rechazo; borde exterior Δ≤1px; ancho cadera R5≤.50mm y cintura R4≤.25mm acumulados vs pose original (v02 ya pasaba); gap medio reducción≥1px para recomendar. Se puede reportar técnicamente mejor aunque no se promocione.

## Ejecución y resultado
- `tools/blender_t3_relleno_medial_suave_v02.py` SHA-256 `4a2fad40d6dd7b481ead74f194db2db179a393e3c5c51c59ebd7c591b86ded91`; `py_compile` OK, Blender 5.3 RC0. Lee v02 sellado SHA`39f8c935…a218` sin modificarlo. Crea en copia nueva la clave `trazo_muslo_medial_volumen_suave_v2` relativa a `Basis`, rango 0..1, valor inicial 0; 91 claves de forma totales. El campo se construye con normales de vértice desde los triángulos reales, orientación al exterior verificada, peso continuo `leg_w * smoothstep((n_in-0.05)/0.80) * z_env * center_gate`, con `center_gate = smoothstep((abs(x)-0.006)/0.050)` aplicado antes y después de la difusión. Amplitud nominal 18 mm; 14 iteraciones de difusión lambda 0.5 sobre las 55 850 aristas reales; safety scale final 1.0. Sin cruce del plano medio en reposo a valor 1: x positivo mínimo 4.8e-05 m y negativo máximo -0.002914 m, iguales que en la base.
- Campo: 3259 vértices afectados (>0.001 mm), 1631 con x>0 y 1628 con x<0 (ligera asimetría de recuento). Delta unitario máximo 15.4473 mm, medio 3.2437 mm, suma dx +61.67599 mm. No se modifican otras claves, topología, UV, rig, pose ni cámara.
- Plantilla experimental a valor 0 (no es candidato final): `build/relleno_medial_suave_v02/t3_pose_v02_relleno_medial_suave_v02.blend` SHA-256 `3e09312b0ad9b517fa56c54c622160e2b1c8ddb3e67b511f8f6653f17f64b714`. Manifiesto de generación `RELLENO_MEDIAL_SUAVE_V02.json` SHA-256 `32f2de0656d879335fc7a3f8a6eb977af46307f3b7e8c408918dc8ac9ffcd384`.
- Renders privados front/lateral por valor en `build/relleno_medial_suave_v02/privadas/medial_v{0.0,0.25,0.5,0.75,1.0}_{front,lateral}.png`. `tools/blender_t3_verificar_relleno_medial_suave.py` SHA-256 `b69017ae2fa740fe6e00fd350dcd64ab6a694645fb5d569debbb6f128f312b87`; geometría `GEOMETRIA_VALOR_UNO.json` SHA-256 `c14eabddc28555b0f75d1f2b4d415a4ea11fbd437a3802f3fb4af71c1b7170ab`: delta valor 1 vs valor 0 máximo 15.4473 mm, RMS 2.3229 mm, 3258 vértices movidos >0.001 mm.
- `tools/trazo_analizar_relleno_medial_suave.py` SHA-256 `348479a57fb46b9cca3c75496aaa34bf92d3c46b8c1a293b19990b633e7100a7`; análisis formal `ANALISIS_RELLENO_MEDIAL_SUAVE.json` SHA-256 `3e68ccf9369dde24f2062e9f79c0f9cce4e4fce64b82911c1f48bcd6991a5a82`. Gap por línea central x=256, filas 470–760; referencia privada media 10.443 px, mediana 11, suma 3039, máximo 17.

| Valor | Gap medio px | Reducción vs 0 | Gap máx | Borde exterior Δmáx | IoU frontal | IoU lateral | R4/R5 acumuladas |
|---:|---:|---:|---:|---:|---:|---:|---|
|0,00 (v02)|25,76|—|36|0|0,74544|0,78483|pasan|
|0,25|22,84|2,92 px|34|1 px|0,75172|0,78660|pasan|
|0,50|20,01|5,76 px|32|1 px|0,75753|0,78845|pasan|
|0,75|16,85|8,91 px|29|1 px|0,76268|0,78993|pasan|
|**1,00**|**14,09**|**11,67 px**|**27**|**1 px**|**0,76625**|**0,79186**|**pasan**|

- Dosis 1,0: píxeles de alfa cambiados vs valor 0 = 3480. Delta IoU vs v02 +0,02082 frontal y +0,00703 lateral.
- Guardas acumuladas vs pose original a valor 1: ancho cintura 0,0 mm, profundidad cintura +0,06102 mm (≤0.25 mm); ancho cadera -0,000834 mm (≤0.50 mm y sin crecimiento); glúteo medio +2,13827 mm; muslo crecimiento máximo +25,84085 mm; pantorrilla +2,43050 mm. R4 y R5 pasan. Son proxies geométricos, no auditoría antropométrica.
- Revisión visual del agente sobre los renders privados v1,0 frontal y lateral: contorno interno continuo, sin el festoneado rítmico del campo medial v1; las pantorrillas conservan una separación interior pequeña. No se observan pliegues gruesos ni colapso. **Pendiente de revisión estética del usuario.**
- **Decisión:** el análisis formal marca `PROMOTE True`. Se materializa copia experimental en build a valor 1,0; no es aprobación de producto ni se aplica al editor.

## Copia experimental materializada
- `tools/blender_t3_materializar_relleno_medial_suave.py` SHA-256 `4313edb2696ba5e710ca6c46a05bb88002b98ca8dbfa7328156ee8c6b2273297`. Abre la plantilla valor 0 sellada, fija la clave a 1,0, guarda copia nueva y reabre el archivo para verificar.
- Copia experimental: `build/relleno_medial_suave_v02/t3_pose_v02_relleno_medial_suave_v1.blend` SHA-256 `d6521a1039fd22269bb83631009795bd63420e15afa95897f41cc1ce1e1c2198`. Manifiesto `RELLENO_MEDIAL_SUAVE_V1_EXPERIMENTAL.json` SHA-256 `51c084184230a311e93a202ef58a63f6990b2b6e67bf6c3edffa24f58eda12a3`.
- Reapertura real verificada: clave `trazo_muslo_medial_volumen_suave_v2` = 1,0; 91 claves; relativa a Basis; rango 0..1; rig `TrazoRigLimpio_v03` con 163 huesos y 4 huesos con pose no identidad (`upperarm01.L/R`, `upperleg01.L/R`, rotación XYZ; p. ej. hombros ±0,71583 rad en Z y caderas ±0,20527 rad). Las demás claves conservan su valor.
- **No aplicado:** estado `EDITOR_TAMANO_STATE.json` SHA`8c2a3dba…14bec`, candidato aplicado SHA`6246ee2c…d82c` y v02 sellada SHA`39f8c935…a218` permanecen intactos. Todo el ensayo vive en `trazo/build/`.

## Limitaciones y siguiente decisión
- T3 sigue **NO APROBADO**; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. Esta pasada no valida anatomía ni R1–R7.
- El campo es un relleno artificial local; no sustituye revisión estética global. La métrica de hueco por línea central x=256 no cubre todo el hueco en pantorrillas.
- No se ejecutó una auditoría exhaustiva de autointersecciones; se comprobó el no-cruce del plano medio en reposo y la revisión visual de los renders. Una malla experimental futura de mayor dosis debería auditar intersecciones.
- **Siguiente acción:** revisión del usuario en Blender de la copia experimental a valor 1,0; si la aprueba visualmente, decidir si se usa como base de trabajo para el frente mamario y si se materializa copia candidata de la app con backup y rollback.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
