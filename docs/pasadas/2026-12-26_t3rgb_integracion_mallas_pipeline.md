# Reporte — 2026-12-26 — Integración de mallas 2D y 3D en medición mamaria

## COMPROBACIÓN DE ALCANCE
- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2` — medición integrada por mallas.
- **Fase del PLAN_PRODUCTO:** `3`.
- **Historia de usuario / objetivo anatómico:** usuario pidió tomar todo lo que tenemos de mallas e integrarlo al pipeline,tras corregir omisión de v2. Se generan TrazoWireMesh actuales,se deriva contorno de aristas y se inventarían/vinculan anotaciones3D existentes;se distingue lo realmente cotejado de lo sólo registrado.
- **Entrega verificable:** dos wireframes privados actuales con checks topológicos;`tools/trazo_medir_mallas_integradas.py`;JSON `MEDICION_INTEGRADA_MALLAS_2D_3D.json` con observadores malla2D,topología,registro histórico3D y límites de homologación. 
- **Prueba de aceptación:** MI-1 malla2D actual lateral/frontal;MI-2 contorno derivado aristas;MI-3 integración con v2 y dispersión;MI-4 registro3D sin falsa homologación;MI-5 reproducibilidad/límites. T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Prueba en la app nativa:** no cambia interfaz;flujo CLI de medición. No se declara PRODUCTO nativo completo.
- **Método de medición de precisión:** malla2D Triangulada de máscara Sapiens;intersección aristas con filas horizontales→x máxima anterior;método boundary_metrics v2 idéntico;normalización RTMW/RTMPose. Anotaciones3D existentes son checkpoint008 front,NO T3base actual ni lateral;no se usan como correspondencia homologa. 
- **Medidas de la base:** T3 NO APROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.
- **Porcentaje esperado y fallos críticos:**4/5 técnico;fallo si malla no pasa controles o se afirma homologación inexistente. 
- **¿Usa relieve/hull/marcas de la elfa?** No. **Marcas2D:** no se tocan;R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea
`MALLAS_2D_ACTUALES_INTEGRADAS_EN_MEDICION / MALLAS_3D_REGISTRADAS_SIN_HOMOLOGAR_FOTO`

## Verificación
- [x] MI-1:se generaron máscaras fg Sapiens2 privadas y mallas actuales con herramientas existentes `trazo_wireframe_dense.py`, `trazo_wireframe.py`, `trazo_wireframe_mesh.py` RC0. Frontal actual512×768:V**7122**,T**11954**,E**19272**,boundaryE2682,plan3.1;lateral actual426×720:V**4097**,T**6540**,E**10967**,boundaryE2314. Ambos checks todosTrue:all_vertices_inside_mask,no_triangle_outside,edges_at_most_two_faces,no_duplicate_triangles,no_nonmanifold_edges,minimum_valence_nonzero,annotations_complete_and_consistent. Componentes2/16(islotes de máscara) se conservan,no se ocultan. JSON/NPZ/overlay/CSV por vértice privados en`build/pruebas_multivista/privadas/wire_mesh` (no se copian fotos explícitas a docs);hashes lateral JSON`b25683ff…7b7b`,NPZ`cd19d305…6dc2`;frontal JSON`1fc9ebd052d36436684202e31e65d86e5b7e5fbd262f69b4aea42b3e7603a299`.
- [x] MI-2:nuevo `tools/trazo_medir_mallas_integradas.py` SHA`4183941eccd29528cc3b5311999c91446155ef0402027e1ed78604f188d77abc`. Deriva frontera de la malla2D(topología Triangle,no máscara directa):todas las aristas de10967 se intersectan vectorialmente con rectas filas y+.5;se toma x máxima anterior;286filas RTMW y306 RTMPose,sin filas faltantes;mismo boundary_metrics v2. Observadores nuevos O5 wiremesh2D+RTMW,O6 wiremesh2D+RTMPose. Evidencia `observer_meta`. 
- [x] MI-3:JSON `forward_senos/MEDICION_INTEGRADA_MALLAS_2D_3D.json` SHA`da4621cb3f35ec71a32d3c5d616957519a5341a68c69899be8de12c751826470`,integrado v2 SHA32e…+mallas2D actuales+registro antiguo+3D. Seis estimaciones proyección/torso:O1.13436,O2.11193,O3.13067,O4.11038,**O5malla2D.12771**,**O6malla2D.12470**→mediana**.12621**,rango19.00%. Proyección/sqrtárea Sapiens:O5.18956,O6.19763,seis mediana**.19360**,rango21.15%. Relieve/torso O5.28760,O6.27922→seis mediana.27640,rango7.79%. Área polo inferior O5.54978,O6.53267→seis mediana**.53788**,rango7.18%. Ápice O5.4878,O6.5059→mediana.50935,rango8.46%. Malla2D cae dentro de dispersión de contornos,no reduce rango global19%;aporta observación triangulada real y trazable. Valores de todas las variables en JSON. 
- [x] MI-4:inventario todas las mallas disponibles:17 wireframe_mesh antiguas con**114944vértices,177642triángulos** (65archivos inclNPZ/PNG/CSV);se registran nombres/tamaños pero NO se mezclan valores de sujetos/encuadres antiguos con fotos actuales. Anotaciones3D existentes`t3_triangle_annotations/checkpoint_008_front`:schema`trazo.t3_triangle_projection_annotations/1`,source blend SHA`59d51fe2…8a8a`,13380vértices evaluados,26756triángulos,finites13380/26756,coords3Dproyectadas IMAGE_2D,JSON/NPZ hashes en integrado. Son checkpoint008 frontal antiguo,NO T3base/candidato actual,NO lateral;TV/TT≠V/E/T;`homologated_pairs_with_photo=0`. Se integran como registro histórico al pipeline,no como observador numérico homologo. Cero falsa correspondencia. 
- [x] MI-5:quedó integrado en pipeline de medición:1)Sapiens2 mask→2)TrazoWireMesh3.1 actual→3)intersección de aristas→4)features normalizadas con dos pose models→5)JSON con fuentes/topología/dispersión. Calibración3Dforward previa sigue usando envolvente de vértices evaluados;NO se reemplazó aún por triangulación T3 lateral proyectada. Para cotejo pleno por triángulos falta generar anotaciones3D de T3base/cada dosis con cámara lateral registrada y correspondencias auditables por región. Por eso estado es integración2D observada completa + registro3D,no homologación3D↔foto total. Ninguna dosis/estado/modelo/app modificados. T3NOAPROBADO;measurement_fit=false;R1–R6 no validados;R7 0/368233.

## Resultado y decisión
- **Técnico:**5/5 integración de lo disponible. **Estado:**`MALLA_2D_ACTUAL_INTEGRADA_EN_MEDICION / MALLA_3D_EXISTENTE_REGISTRADA_NO_HOMOLOGA / CALIBRACION_TRIANGULADA_PENDIENTE`.
- **Logrado:**las dos fotos actuales ya tienen malla2D topológica generada y usada para medir su perfil;seis observadores agregados y todas las mallas históricas inventariadas. No se puede afirmar cotejo tridimensional contra foto todavía:existe registro3D antiguo y calibración forward por vértices,pero no pares homologos T3actual↔malla2D.

## Registro de alcance
- `PRODUCTO`: integración medición con mallas;no deforma ni aplica dosis.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
