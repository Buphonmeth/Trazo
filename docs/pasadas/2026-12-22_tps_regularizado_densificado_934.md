# Reporte de pasada — 2026-12-22 — TPS regularizado con 934 landmarks de medición

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo:** T1–T2 correspondencias y deformación 2D de la base anatómica.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «ahora con esas métricas vuelve a probar». Repetir el piloto TPS regularizado usando el conjunto filtrado de934 correspondencias(264 previas +670 interiores con errores≤5px) y comparar con264.
- **Entrega verificable:** `tools/trazo_regularized_dense_v02.py`; grid fijo de14 λ para ambos conjuntos; IoU de máscara,flips,área en espacio de referencia,residuos; registros y npz diagnóstico; no toca el .blend.
- **Prueba de aceptación (6 casos):** C1 gate; C2 cargar934 y verificar IDs únicos; C3 evaluar14λ de ambos conjuntos; C4 usar área en un mismo espacio(afín de referencia) y registrar flips/IoU; C5 dar decisión binaria y declarar circularidad de correspondencias automáticas; C6 registros/auditoría,sin modificar T3.
- **Método de medición de precisión:** TPS smoothing ridge λ fijo; IoU entre máscara rasterizada de T3 deformada y máscara de referencia; flips por signo de área warped vs afín; área ratio contra triángulos T3 mapeados por la misma afín en espacio referencia; error de control TPS y holdout de estrés con319 puntos excluidos. Es 2D,no verdad anatómica; R6/R7 no validados; `measurement_fit=false`.
- **Medidas de la base:** R6/R7 no validados; R7 0/368233; `measurement_fit=false`; T8 bloqueado.
- **Integración en el generador:** resultado diagnóstico para decidir si el conjunto930 permite un campo2D aplicable; no se aplica a malla en esta pasada.
- **Usa relieve/hull/marcas de las referencias o no:** usa rejilla2D y T3 anotados; no texturas ni marcas. R7 0/368233.
- **Marcas 2D:** sin cambios; R7 0/368233.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6 casos,≥90%; se publican realmente los resultados; el fallo geométrico no se oculta.
- **Resultado de la puerta:** `PASA`.

## Resultado

## Resultado ejecutado

El grid de14 λ se ejecutó sobre el conjunto filtrado. El primer filtro de934 incluyó colisiones de IDs entre las semillas RTMW y los interiores automáticos(7 T3/13 ref); el generador de interiores había usado un índice distinto para las semillas. Se corrigió la política: los interiores que colisionan con los264 previos se excluyen de medir(prioridad a los previos). Quedan**919 filas**,T3 IDs únicos; persiste un solo ref ID repetido `V05960` entre RTMW_SEED L00022 y CONTOUR CL00145, ambos previos,por mapeo aproximado a vértice; no se borró ninguno. Interiores:655 válidos(logrando además evitar15 colisiones),334 excluidos(319 error+19 colisiones con solape).

**Mejor IoU por conjunto(no es aprobación):**264 previas λ.001→IoU.675788,376 flips,área mediana1.901,p997.857;919 filtradas λ.0001→IoU.658143,646 flips,área mediana1.734,p9910.661. **Ningún λ cumple**0 flips+IoU≥.6171+área mediana≥.75+p99≤2. Los residuos de control bajaron(.498→.158px)y el estrés sobre334 excluidos mediana7.535→5.552px,pero el ajuste de silueta empeoró y los flips subieron. **No se aplica a malla.**

**Corrección de medición:** el criterio de área del piloto anterior comparaba áreas en espacio fuente con warped en referencia. Aquí ambos lados están en espacio referencia(warped vs T3 con la misma afín). Con esa métrica correcta ambos conjuntos tienen área mediana~1.7–1.9,p99>7.8,lejos del criterio. Esto invalida interpretar el antiguo .595/.418 como ratio comparable. Resultado2D,correspondencias interiores automáticas parcialmente circulares;R6/R7 no validados,measurement_fit=false,T3 intacto.
