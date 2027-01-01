# Reporte — 2026-12-27 — Campaña Pareto corregida sobre la geometría activa visible

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — cotejo 3D↔2D del motor de proporciones; se corrige el evaluador experimental, no se abre T4 ni se declara válida una base.
- **Fase del PLAN_PRODUCTO:** `3` — motor de proporciones y variante editable en desarrollo.
- **Historia de usuario / objetivo anatómico:** usuario pidió una campaña Pareto amplia sin medir repetidamente; la auditoría inmediatamente anterior demostró que el evaluador analítico omitía36 morphs activos y el modificador `MASK`. Se continúa corrigiendo el motor para que la búsqueda parta de la malla visible realmente aplicada, reutilizando las observaciones existentes.
- **Entrega verificable:** nuevo exportador Blender de la base visible actual y de la respuesta de cada uno de los10 controles; nuevo evaluador/campaña que reemplaza el modelo de10 claves por una base real horneada con otros morphs activos y pendientes laterales por control; nueva ejecución por launcher con frente no dominado y validación contra los vértices reales ya exportados. Sin tocar el modelo ni la app nativa.
- **Prueba de aceptación técnica:** (1) base y pendientes provienen de Blender5.3 sobre los13 380 vértices visibles reales; (2) los extremos dosis0 y1 de cada control se reproducen desde su pendiente con error de redondeo; (3) el modelo corregido se compara con las10 mallas reales ya exportadas y publica el error residual en vértices y/o objetivos; (4) una campaña única se ejecuta mediante `trazo_laboratorio_acciones.py campana_multivista` con RC0; (5) salida nueva con10 controles, frente vectorial y caché, sin aplicar; (6) SHA del estado y blend aplicado sin cambios. La aceptación es de función técnica, no de calidad anatómica.
- **Prueba en la app nativa (obligatoria si `PRODUCTO`):** sólo acción del despachador de Laboratorio ya existente. No se modifica ni prueba clic CUA ni se anuncia producto terminado.
- **Método de medición de precisión:** malla visible de Blender5.3 (`MASK` activo,13 380vértices/26 756 triángulos); base actual con36 morphs activos ajenos incorporados. Para cada control mamario se evalúa la copia en memoria en dosis0 y1 manteniendo las demás claves en el estado actual, obteniendo pendientes reales; interacción no aditiva se cuantifica contra las9 propuestas ya exportadas. Raster lateral/frontal independiente con observaciones existentes de41/61filas; no nueva segmentación ni IA. Los objetivos de train/holdout alternos siguen siendo diagnóstico débil.
- **Medidas de la base:** T3 sigue NO APROBADO; `measurement_fit=false`, R1–R6 no validados, R7 0/368233. No se aplica ni se promueve dosis por ajustar este modelo de dos vistas.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6/6 controles técnicos indicados. No se evalúa aprobación estética o anatómica ni se reasigna el denominador tras ver resultados.
- **Herramientas existentes que reutilizo:** `blender_t3_validar_pareto.py` y vértices reales de la auditoría, `trazo_campana_multivista_auto.py` (operadores NSGA-II, raster, constantes), `MallaT3` y observaciones; estado y copia aplicada sólo lectura.
- **¿Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No. Usa malla T3 existente y observaciones ya registradas.
- **Marcas 2D — estado:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA` tras verificar con `tools/check_scope.py`.

## Estado en una línea
`EN_CURSO_PRODUCTO / CORRECCIÓN_DEL_MODELO_DE_BÚSQUEDA / PROPUESTAS_NO_APLICADAS`

## Punto de partida y contrato declarado antes de medir
- La auditoría anterior estableció que el JSON de campaña anterior describe diez claves analíticas sobre T3, no la malla aplicada. En la malla visible real el inicio es~19.98px lateral/14.83px frontal train, y el frente analítico no se confirma.
- Se corregirá **el evaluador**, no se retocará el JSON anterior ni se ocultarán sus cifras. La nueva campaña usará una base real y respuestas reales de shape keys en los13 380vértices visibles. Las10 dosis candidatas siguen acotadas [0,1].
- El modelo basado en pendientes por control es una aproximación controlada a interacciones no aditivas ya observadas; no se afirmará igualdad exacta para dosis nuevas. Se medirá el error frente a mallas reales y se dejará etiquetado. Validar una propuesta concreta con Blender/render seguirá pendiente antes de aplicar.
- No se medirá otra vez la referencia. La ejecución automática será una sola; los operadores Pareto reutilizan la misma evaluación para ambos objetivos y no aplican dosis.

## Registro de alcance
- `PRODUCTO` en desarrollo: corrige el núcleo de búsqueda para que represente el activo real y deja evidencia reproducible. No es entrega final nativa ni validación de medidas de la base. No se abandona ninguna regla o parte del flujo.

## Base activa exportada y modelo de pendientes
- Nuevo `tools/blender_t3_exportar_base_activa_pareto.py` SHA-256 `4c3f973f6160a65458254bb732d85563acb64f064558b2fa7459a3aed58ee39b`. Blender5.3, RC0, lectura sin guardar de la copia aplicada SHA`6246ee2c…d82c`. Base visible real **13 380 vértices/26 756 triángulos** con `MASK` activo y los **36 morphs activos ajenos** incorporados. Para cada uno de10 controles se evaluó en memoria dosis0 y dosis1, manteniendo las otras9 en el valor actual; se midieron cuerdas inferior/superior y se devolvieron los sliders a la base. SHA del blend sin cambios.
- Activo NPZ nuevo `forward_senos/T3_BASE_ACTIVA_VISIBLE_CONTROLES.npz` SHA`873a2f1007474d0330e79d7b7199bd28f929f68371a1d88f7397b6553ae73706`; manifiesto `T3_BASE_ACTIVA_VISIBLE_CONTROLES.json` SHA`d1e28b721cd55f09e4c25cb136ba8d4f08376032fc6c127b644b180d35028e7f`. Contiene base real, topología visible, pendientes alta/baja por control y dosis reales de anclaje; `base_doses` coincide con el estado del editor redondeado a6decimales. La topología visible se conserva entre extremos; su orden de triángulos no se usó como verdad de correspondencia con la malla completa: el atlas se asignó con el mapa exacto visible→original de la auditoría.
- **Verificación del modelo de pendientes:** contra las9 propuestas reales ya exportadas en la auditoría, el error vectorial máximo fue **0.000380mm** y el error máximo de objetivos **0.0px** tras el redondeo de la métrica. Contra una exportación real nueva del inicio+13propuestas de esta campaña, error vectorial máximo **0.000370mm** y error de objetivos **0.0px**. No es una nueva verdad anatómica; prueba que la representación reproduce la geometría y las métricas 2D del sistema de shape keys.

## Campaña corregida ejecutada una vez
- Nuevo motor `tools/trazo_campana_pareto_malla_activa.py` SHA-256 `40b35d63eeb3ec98027dc795bf0034e2e9da149e691229888cdd07837de91990`. Reutiliza NSGA-II y el raster independiente; evalúa la base visible real, no la T3 de diez claves. El despachador `tools/trazo_laboratorio_acciones.py` SHA`5d07f293f0caded9ecea2f76bf4b6f841c2ff4d03e1e3aa17bbe7f3ad7788e5b` ahora apunta su acción `campana_multivista` a este motor. `py_compile` y `--self-test` OK.
- Ejecución única por launcher con `TRAZO_NO_DESKTOP_NOTIFY=1`: **RC0**, `LAB_ESTADO.status=TERMINADO_OK`, `elapsed_s=51.89`; campaña50.12s internos. Salida nueva `forward_senos/CAMPANA_PARETO_MALLA_REAL_ULTIMA.json` SHA-256 `64d7ef134c6cd2779ef50f6e0159275f6c7dc32247ac5b23c36388aa56b21b5d`. No se sobrescribió el JSON analítico anterior. Las ids de este JSON son índices del archivo nuevo y no deben cruzarse con ids de la campaña anterior (por ejemplo el nuevo674 no es el viejo674).
- Presupuesto: **734 geometrías únicas**, 738 peticiones, 4 reutilizadas de caché (una es la relectura de control). Una rasterización lateral y una frontal por geometría; ambos objetivos leen la misma evaluación. Cero nueva segmentación o medida de foto; cero IA en búsqueda/raster. `state_sha256` antes y después `8c2a3dba…14bec`; `aplicado=false`; `state_sin_cambios=true`, `cache_reutilizada=true`, `frente_sin_dominadas=true`.
- **Inicio real visible:** train lateral/frontal **19.9760/14.8321px**, holdout19.6876/15.0702, todas19.8358/14.9497. El frente corregido contiene13geometrías, no13mejoras de todo: hay compromiso frontal/lateral.

| id nuevo | lateral train px↓ | frontal train px↓ | lateral holdout px | frontal holdout px | lateral todas px | frontal todas px |
|---:|---:|---:|---:|---:|---:|---:|
| 624 | 3.7244 | 15.3800 | 3.8381 | 15.6860 | 3.7803 | 15.5312 |
| 514 | 3.7350 | 15.3686 | 3.9027 | 15.6684 | 3.8177 | 15.5168 |
| 659 | 3.7467 | 15.1104 | 3.8852 | 15.4156 | 3.8149 | 15.2613 |
| 707 | 3.7500 | 14.8523 | 3.8091 | 15.1388 | 3.7789 | 14.9939 |
| 640 | 3.7784 | 14.8451 | 3.8907 | 15.0992 | 3.8336 | 14.9706 |
| 709 | 3.8933 | 14.6596 | 3.9543 | 14.9290 | 3.9232 | 14.7927 |
| 693 | 4.0147 | 14.4228 | 3.9267 | 14.6544 | 3.9721 | 14.5372 |
| 705 | 4.0588 | 14.3677 | 3.9588 | 14.5845 | 4.0103 | 14.4747 |
| 674 | 4.1279 | 14.0538 | 3.9202 | 14.2951 | 4.0279 | 14.1730 |
| 701 | 4.2745 | 13.9445 | 4.0950 | 14.1431 | 4.1879 | 14.0425 |
| 681 | 4.2752 | 13.4994 | 4.0673 | 13.7633 | 4.1751 | 13.6298 |
| 505 | 4.5511 | 13.3781 | 4.0288 | 13.6269 | 4.3042 | 13.5010 |
| 718 | 4.8234 | 13.2925 | 4.5301 | 13.5383 | 4.6826 | 13.4140 |

- **Lectura:** el frente corregido reduce el error lateral de train de19.976 a3.72–4.82px, pero el relieve frontal queda en13.29–15.38px: los extremos más bajos de lateral (`624`,`514`,…) empeoran el frontal frente al inicio14.8321; `718` mejora frontal13.2925 con lateral4.8234. Hay **8/13** propuestas que mejoran ambos errores en train y ambos en holdout visible: `709,693,705,674,701,681,505,718`. No hay ganador único. Todas13 siguen siendo el frente no dominado de las734geometrías evaluadas y conservan holdout bueno en lateral; esto es diagnóstico de dos vistas, no validación anatómica.
- **Contraste directo con Blender real de esta campaña:** usando el mismo `blender_t3_validar_pareto.py` ya auditado sobre un manifiesto de compatibilidad de las13propuestas, RC0; vértices nuevos `build/validacion_campana_pareto_activa/VERTICES_REALES_BLENDER.npz` SHA`66f54143d9670d20198d90f12318bfbb6a0947f4a3134d28f9b75291e0ceecc9`, manifiesto SHA`30954e0e919a628a724ec06fd3833bd0668df16a660a2de99705d89b8b81bdc1`, verificación `VERIFICACION_FRENTE_REAL.json` SHA`5fab4a4c33744be269211678a0b564b5b37b80a08a7c421a242fbed10ce24da2`. Las métricas y vértices reales coinciden con el modelo de pendientes (máx0.000370mm y0.0px a la precisión registrada). Esto confirma la **geometría evaluada**, no que el resultado sea anatomicamente correcto.
- **Límites que permanecen:** el frente es finito; el modelo de pendientes se apoya en aditividad observada en shape keys y validada en estos22casos, no garantiza interacciones nuevas. Los dos perfiles observados no identifican volumen interno; el holdout por filas alternas es débil; falta render RGB/alfa real contra referencia y holdout independiente de cámara/pose. No se aplican dosis ni se cambia el editor. El activo sigue **T3 NO APROBADO**, `measurement_fit=false`, R1–R6 no validados, R7 0/368233.

## Resultado y decisión
- **Aplicado:** exportador de la base real, motor corregido, cambio de destino del launcher, JSON de campaña y auditoría real. **No aplicado:** ninguna de las13dosis, candidato/GLB, app o UI.
- **Técnico:** 6/6 controles previstos completados; el error geométrico del modelo de pendientes es submicrométrico en los casos reales comparados. No es porcentaje de aprobación del modelo ni criterio anatómico.
- **Siguiente:** si se elige continuar sin aplicar todas a ciegas, contrastar un subconjunto representativo del frente corregido mediante render RGB/alfa real y referencia con pose/cámara independiente; después decidir una propuesta de compromiso y aplicar en copia reversible sólo si esa comprobación se considera suficiente. Mantener todas las puertas y etiquetas.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
