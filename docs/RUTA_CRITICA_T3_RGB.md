# Ruta crítica de T3-RGB

**Fecha:** 2026-12-23. **Objetivo inmediato:** obtener el primer candidato de T3 con morphs de pierna estimados desde una referencia real sin ropa, editable y validado en una observación retenida.

**Avance de ejecución (misma fecha):** CP0 v02 está congelado en [CONTRATO_CANDIDATO_T3_V02.md](CONTRATO_CANDIDATO_T3_V02.md) y **S0b está cerrado** con un candidato sintético de pantorrilla que conserva rig/UV/82 claves. S0a (muslo+pantorrilla) fue rechazado porque el muslo movió la cadera +13,52 mm;por eso el primer parámetro limpio es **pantorrilla**. Siguiente paso real: **CP1/CP2**. S0 no acredita T3 real.

**Bloqueo CP1 (misma fecha):** la referencia primaria `01_sentada_pierna_arriba` falla el gate de observación: RTMW deja la rodilla izquierda fuera de imagen. Se auditó RTMW fresco en las8 referencias y ninguna cumple las6 articulaciones inferiores con score≥0,60/en imagen;`07_arrodillada_lago` es la más cercana,con un tobillo0,5799. **CP2 no se ejecutó para no construir pose sobre un gate incumplido.** Se requiere decisión explícita:contrato v03 con07 y umbral≥0,50,o una referencia mejor. Ver `t3_rgb_v2/cp1_observacion01_R1/cp2_posefit01_R1/CP2_BLOQUEADO.json`.

**Simetría bilateral (política 2026-12-24):** usar el lado contralateral observado como prior si un lado falta o es poco fiable,con transformación y estado `inferido_por_simetria_contralateral`;conservar ambos lados y no borrar asimetría robusta si ambos existen. El relleno por espejo aún no está implementado en el solver;el T3 base sí es bilateralmente simétrico en longitudes de huesos.

## 1. Qué significa llegar al primer T3 útil

No significa aprobar R1–R6/R7 clínicos. Significa:

1. una referencia adulta sin ropa;
2. una pose y escala de T3 alineadas de forma verificable;
3. muslo y pantorrilla estimados con la señal 2D que ya mostró sensibilidad;
4. los pesos aplicados a una **copia** de T3;
5. un `.blend`/`.glb` candidato con rig/UV/morphs conservados;
6. una vista o pose retenida que confirme la mejora y no un simple sobreajuste;
7. modelo visible y seleccionable en la app antes de llamarlo producto.

Todo lo demás —detalles, ropa, biblioteca de recetas, más morphs— viene después de esta columna vertebral.

## 2. Estado de partida

Ya está hecho y no debe repetirse sin motivo:

- observaciones RTMW y siluetas reales;
- estado unificado y fusión multimodal (A=53, B=701, C=133);
- solver de alineación global2D en12 paneles (IoU0,679→0,722; landmarks25→17 px);
- Sapiens2 en8 poses sin ropa;pointmap en2;
- BODY2 con55 anchuras candidatas;
- **SILLEG**: la silueta total con23 landmarks RTMW responde de forma monótona a muslo y pantorrilla en cuatro estados T3 conocidos (Spearman1,0;8/8 signos).

La brecha central ya no es “tener observaciones”. Es convertir la señal en **morphs de T3 para una pose real**.

## 3. Cadena crítica

```text
F0 evidencia existente (SILLEG,SNU,pointmap)
  │
  ├─► S0 bucle sintético completo (rápido,paralelo,no acredita T3 real)
  │
  └─► CP0 elegir referencia + targets + gates
        └► CP1 preparar la observación real elegida
              └► CP2 alinear T3 (pose+cámara)  ◄── CUELLO DE BOTELLA
                    └► CP3 respuesta forward en la pose alineada
                          └► CP4 inversión muslo/pantorrilla + abstención
                                └► CP5 aplicar a copia T3 y exportar candidato
                                      └► CP6 validar en vista/pose retenida
                                            └► CP7 aceptación nativa y usuario
                                                  └► CP8 ampliar morphs
                                                        └► CP9 detalles→ropa→recetas
```

La ruta crítica real es **CP0 → CP1 → CP2 → CP3 → CP4 → CP5 → CP6 → CP7**. S0 ayuda a construir el bucle de aplicación/exportación, pero **no desbloquea CP2** y no cuenta como T3 real.

## 4. Tareas críticas, salida y puerta

| ID | Tarea | Depende de | Salida verificable | Puerta de salida | Esfuerzo relativo |
|---|---|---|---|---|---:|
| **S0** | Bucle sintético completo de bajo riesgo: usar un estado conocido (p. ej. F09) y un candidato de muslo/pantorrilla; aplicar a una copia de T3, renderizar y comprobar que reproduce la señal | SILLEG | `.blend`+render antes/después+candidato sintético marcado no aprobado | rig/UV/82 claves conservados;T3 fuente intacto;cambio de medida en la dirección esperada | S — paralelizable |
| **CP0** | Elegir la referencia primaria y fijar targets/gates antes de mirar resultados | F0 | `CRITERIOS_CANDIDATO_T3.md`: referencia,2 parámetros dosis/rango,umbral de pose,silueta,holdout | aprobado el contrato;sin cambiar umbrales tras ver test | XS |
| **CP1** | Preparar una observación real utilizable: landmark23,Sapiens2/partes,profundidad y visibilidad;comprobar que muslo y pantorrilla son observables | CP0 | observación empaquetada con scores,visibilidad y overlay | caderas,rodillas,tobillos y zona de muslo/pantorrilla suficientemente visibles;sin ropa tapando la señal | S (datos ya existen para05/04;falta empaquetar y validar) |
| **CP2** | **Alinear pose+cámara de T3 a la referencia real** (rig articulado,escala,orientación). Puede partir de RTMW23 + punto/pointmap + búsqueda inicial | CP1 | malla T3 posada en el encuadre,overlay de joints y silueta,parámetros de cámara | gates de CP0: error articular y solapamiento de silueta aceptables,sin partes clave fuera de marco;si no,candidato no se usa | **XL — mayor riesgo** |
| **CP3** | Forward model en la **pose real alineada**: renderizar T3 con rejilla de dosis de muslo/pantorrilla y medir la misma señal SILLEG/partes/pointmap | CP2 | tabla dosis→señal;curvas por parte y vista | respuesta monótona y separable en muslo/pantorrilla;si no,reducir a un parámetro o parar | M |
| **CP4** | Inversión regularizada de dosis de muslo/pantorrilla con abstención e intervalo | CP3 | pesos estimados por observación,sensibilidad/SE,residuo;probado antes en estados sintéticos retenidos | en sintético retenido:error de dosis aceptable y sin cambios de signo;si no,no es solver | M |
| **CP5** | Aplicar el peso estimado a una copia de T3;guardar `.blend`/`.glb`;renderizar en la pose alineada | CP4 | `candidates/.../T3_legs_inferred_v01.blend/.glb`+overlay | fuente T3 intacta;riesgos/rig/UV/morphs conservados;dosis dentro de rango;render obtenido | S |
| **CP6** | Validación retenida: aplicar los mismos pesos sin reajustar a otra vista o pose del mismo cuerpo,y/o a otro estado sintético | CP5 | tabla antes/después en retenido:silueta,anchos,partes,error posicional | mejora en retenido frente a T3 base y no empeora zonas no objetivo;si no,hay sobreajuste/no se promueve | M |
| **CP7** | Integrar el candidato en la app: cargarlo,mostrarlo,comparar y guardar estado;probarlo con clic real | CP6 | captura y estado dentro de `AvatarTrainingSuite.exe`+guardar/reabrir | prueba nativa real;sin ella no se declara T3 de producto | M |
| **CP8** | Sólo tras CP7: añadir cintura,cadera,global… de uno en uno con la misma sensibilidad/inversión/holdout | CP7 | candidato mult parámetros | cada parámetro pasa su gate;no se lanzan los82 a ciegas | L |
| **CP9** | Después de forma estable: detalles/apariencia,peinado,ropa/materiales/patrones,recetas reutilizables | CP8 | personajes nuevos combinando recetas | similitud+utilidad editable;cuerpo→detalles→ropa respetado | XL |

S = pequeño;M = medio;L = grande;XL = alto riesgo/esfuerzo. **Tiempo total orientativo:** 8–15 sesiones técnicas si CP2 converge; no es promesa de fecha. CP2 es la incertidumbre dominante.

## 5. Referencia propuesta para el primer corte

- **Primaria tentativa:** `05_sentada_noche`,porque ya tiene Sapiens2 con las4 clases de brazo y pierna y pointmap denso. Confirmar en CP1 que muslo/pantorrilla no están ocluidos de forma fatal.
- **Alternativa:** `04_sentada_frontal_brazos_abajo`,que también tiene Sapiens2 y pointmap;tiene3 de4 clases de pierna.
- **No asumir** que04 y05 son el mismo cuerpo. Antes de usar una como holdout real,hay que comprobarlo;si no se puede,CP6 se hace primero sobre estados/vistas sintéticas y se marca que falta holdout real.
- Las referencias vestidas (Raphael/Gemini) **no entran** en la estimación corporal de esta ruta;quedan para pose/vestuario/detalle cuando el cuerpo esté estable.

## 6. Riesgos y paradas

### Riesgo principal: CP2 no converger

Si T3 no puede posarse/encuadrarse al cuerpo real con el error acordado:

- **no** pasar a estimar morphs sobre una pose incorrecta;
- probar como máximo una estrategia alternativa de inicialización (p. ej. pose paramétrica local → refinamiento por articulaciones);
- si sigue fallando, usar S0 para demostrar el bucle software y declarar T3 real bloqueado por pose;no disfrazarlo con un candidato sintético.

### Otros riesgos

| Riesgo | Mitigación / stop |
|---|---|
| Señal muslo/pantorrilla acoplada en pose real | Medir correlación/identificabilidad en CP3;si no separable,estimar un solo parámetro primero |
| Contorno real con ruido/occlusiones | Usar componentes de calidad y bandas fiables. Medidas/segmentos no capturados se estiman con estándar proporcional anclado al cuerpo medido y se etiquetan `inferido_estandar_proporcional`;no se presentan como observación directa |
| Pointmap monocular confunde rango con espesor | Usarlo sólo como sección transversal local perpendicular o contraste de profundidad,no rango Z bruto |
| CLOTHING/body leakage | CP1 exige referencia sin ropa y cobertura de pierna;no usar ropa como músculo |
| Sobreajuste con pocos estados | CP4 entrena/valida en estados sintéticos retenidos y CP6 valida en pose/vista retenida |
| Falsos positivos visuales | No declarar parecido por un solo overlay;medir contra base y revisar zonas no objetivo |
| Derivar a mil módulos antes de T3 | Congelar detalles/ropa/recetas hasta CP7;CP8/CP9 no compiten con la cadena |

## 7. Qué sí puede ir en paralelo

- **S0** bucle sintético (aplicar/render/export de un morph conocido).
- Empaquetar CP1 (landmarks,Sapiens2,pointmap) para04/05.
- Mejoras de instrumentación y notificaciones cuando una tarea tarde.
- Definir el esquema de recetas y la UI de estado (no la ejecución completa).

No bloquear la ruta crítica por mejorar la app,texturas o documentación.

## 8. Qué dejar de hacer por ahora

- Más proporciones sobre siluetas vestidas como si fueran cuerpo.
- Más modelos o checkpoints sin una tarea concreta de CP2/CP3.
- Entrenar ciegamente sobre82 morphs.
- Gastar pasadas en estética/ropa antes de la primera candidata de cuerpo.
- Reportar `PASA` de ejecución como si implicara capacidad de T3.

## 9. Próxima acción concreta

**Hacer S0 o CP0 en la misma pasada siguiente,no ambos expandidos.** La recomendación operativa es:

1. **CP0:** congelar referencia05,objetivo muslo+pantorrilla y criterios de aceptación.
2. **S0 en paralelo/corto:** demostrar aplicar→render→export de un morph conocido.
3. Atacar **CP2** en la pasada principal: es lo que decide si el T3 real es alcanzable con los datos actuales.

Si CP2 se bloquea,ningún número creciente de pasadas de observación resolverá el T3 real sin una pose/cámara controlada o una fuente de pose mejor.

## 10. Enlaces de evidencia

- [Estado actual](ESTADO_ACTUAL.md)
- [Plan T3-RGB](PLAN_ACCION_T3_RGB.md)
- [Último informe local](INFORME_LOCAL_T3_RGB.md)
- [SILLEG: sensibilidad de silueta+RTMW](pasadas/2026-12-23_t3rgb_sensibilidad_pierna_silueta.md)
- [MORPHLEG: intento semántico negativo](pasadas/2026-12-23_t3rgb_solver_morphs_una_pierna.md)
- [Revisión de la app existente](REVISION_APROVECHAMIENTO_AVATARTRAININGSUITE.md)
- [Integración nativa parcial](pasadas/2026-12-23_t3rgb_app_panel_t3rgb_y_limpieza.md)

**Guardas:** T3 NO APROBADO;`measurement_fit=false`;R1–R6 no validados;R7 0/368233. Esta ruta no abre ninguno de esos gates por sí sola.
