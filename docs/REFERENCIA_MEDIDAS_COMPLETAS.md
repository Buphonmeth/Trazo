# Medidas completas de la referencia (mujer adulta, vestido plateado)
Fecha: 2026-12-21. Fuentes: still de tres vistas 1024×1024 y video de giro 1280×720, 24 fps, 192 fotogramas. El video confirma que las tres vistas corresponden al mismo personaje y muestra el leve bamboleo de la tela.
## Cómo leer y usar este archivo

> **Nivel base actualizado (2026-12-21):** la referencia es el nivel **casi más delgado y con menos curvas**, es decir **6x mínimo**. 8x,10x y 12x crecen por encima. Queda anulada la asignación anterior de 9x como referencia intermedia.
- **Coordenadas:** píxeles (px) de la imagen still 1024×1024. `x` es local a cada panel (0..340); `y` crece hacia abajo. En perfil la x crece hacia la espalda. El archivo máquina es [`reference_measurements.json`](references/reference_measurements.json).
- **Escala:** la estatura no es un dato de la fuente. Se normaliza a 1700 mm con tacón (corona y=45 → suela y=1000, 955 px). `mm = px × 1,7801`. Para el VRM de 1512 mm usar `mm × 0,8894`; un píxel equivale a 1,583 mm en ese avatar.
- **No se puede prometer 1 mm real:** el still tiene ~1,78 mm por píxel y el vestido tapa parte del cuerpo. Tolerancias de trabajo: ±2 px (3,6 mm) en piel visible, ±3 px en borde de vestido nítido, ±8 px (14 mm) en pliegues/contornos tapados y ±15 px (27 mm) en anatomía oculta. Cada landmark lleva su `conf`.
- **Nivel de la referencia (actualizado 2026-12-21):** estas medidas son el **nivel base, casi el más delgado y con menos curvas**, asignado a **Curvas 6x (mínimo)**. 8x, 10x y 12x crecen progresivamente por encima de estas medidas. La asignación anterior 9x queda anulada. La cintura sigue siendo independiente de las curvas.
## Medidas clave (px, fracción de estatura y mm equivalentes)
| ID | Medida | px | fracción | mm @1700 | confianza |
|---|---|---:|---:|---:|---|
| M01 | estatura_normalizada_con_tacon | 955 | 1.0000 | 1700.0 | calibracion |
| M02 | altura_cabeza_corona_barbilla | 134 | 0.1403 | 238.5 | visible |
| M03 | proporcion_estatura_cabezas | — | 7.13 | — | derivada |
| M04 | anchura_bideltoidea_frontal | 190 | 0.1989 | 338.2 | visible |
| M05 | anchura_cintura_visible_frontal | 149 | 0.1560 | 265.2 | contorno_vestido |
| M06 | anchura_maxima_cadera_frontal_sobre_vestido | 204 | 0.2136 | 363.1 | contorno_vestido |
| M07 | ratio_cadera_cintura | — | 1.369 | — | derivada_contorno_vestido |
| M08 | altura_volumen_mamario_perfil | 95 | 0.0995 | 169.1 | perfil_parcialmente_vestido |
| M09 | segmento_inferior_mama_perfil | 40 | 0.0419 | 71.2 | estimado_perfil_vestido |
| M10 | fraccion_inferior_mama | — | 0.421 | — | derivada |
| M11 | proyeccion_mamaria_anterior_desde_pared | 42 | 0.0440 | 74.8 | estimado_vestido |
| M12 | fondo_torax_a_gluteo_maximo | 129 | 0.1351 | 229.6 | contorno_vestido |
| M13 | fondo_cintura_perfil | 106 | 0.1110 | 188.7 | contorno_vestido |
| M14 | fondo_muslo_superior_perfil | 92 | 0.0963 | 163.8 | contorno_parcial |
| M15 | grosor_rodilla_perfil | 55 | 0.0576 | 97.9 | contorno_vestido_parcial |
| M16 | grosor_pantorrilla_maxima_perfil | 78 | 0.0817 | 138.8 | parcial |
| M17 | grosor_tobillo_perfil | 30 | 0.0314 | 53.4 | parcial |
| M18 | anchura_muslo_medio_derecho_frontal | 62 | 0.0649 | 110.4 | visible_pierna_derecha |
| M19 | anchura_rodilla_derecha_frontal | 44 | 0.0461 | 78.3 | visible |
| M20 | anchura_pantorrilla_maxima_derecha_frontal | 53 | 0.0555 | 94.3 | visible |
| M21 | anchura_tobillo_derecho_frontal | 27 | 0.0283 | 48.1 | visible |
| M22 | largo_brazo_hombro_punta_dedo | 352 | 0.3686 | 626.6 | visible_brazo_relajado |
| M23 | largo_pierna_ingle_suelo_estimado | 485 | 0.5079 | 863.4 | ingl_oculta_vestido |
| M24 | distancia_cadera_maxima_rodilla | 218 | 0.2283 | 388.1 | estimada |
| M25 | distancia_rodilla_tobillo | 185 | 0.1937 | 329.3 | visible |

### Lectura rápida de proporciones
- Estatura / cabeza = **7,13**. Cabeza (corona-barbilla) = 238,5 mm en escala 1700.
- Hombros (bideltoidea) = **338 mm**; cintura mínima visible auditada (vestido, y412) = **265 mm**; cadera máxima visible auditada (y538) = **363 mm**. Ratio cadera/cintura ≈ **1,37**.
- Perfil: profundidad de cintura 189 mm; cadera/glúteo máximo 230 mm; muslo superior 164 mm; rodilla 98 mm; pantorrilla 139 mm; tobillo 53 mm.
- Mama en perfil: altura visible ~169 mm; polo inferior (proyección máxima→borde inferior) ~71 mm = **42 %** de la altura; polo superior ~98 mm = 58 %. Proyección anterior desde pared del tórax ~75 mm.
- Pierna: de cadera máxima (y≈510) a rodilla (728) ≈218 px; rodilla a tobillo (914) ≈186 px; tobillo a suelo ≈86 px. Largo de brazo relajado (hombro→punta) ≈352 px.
## Curvas continuas de contorno
Los archivos de puntos están en el JSON, sección `curves`. Son puntos de guía estimados por lectura sobre rejilla, no un contorno automático (la segmentación por color falla con los brillos plateados y el pelo). Cada tramo debe interpolarse con spline suave; no introducir picos entre puntos.
### side_front_back_guide

perfil exterior incluye vestido; x_front(min), x_back(max) por fila; puntos guia estimados ±6px.

| y | borde inicio | borde fin |
|---:|---:|---:|
| 210 | 150 | 225 |
| 225 | 138 | 232 |
| 240 | 126 | 237 |
| 250 | 116 | 239 |
| 260 | 101 | 241 |
| 275 | 88 | 243 |
| 290 | 80 | 245 |
| 305 | 78 | 245 |
| 320 | 82 | 243 |
| 335 | 92 | 240 |
| 345 | 108 | 237 |
| 355 | 120 | 233 |
| 370 | 117 | 228 |
| 385 | 114 | 222 |
| 395 | 113 | 219 |
| 410 | 114 | 223 |
| 425 | 117 | 232 |
| 440 | 120 | 241 |
| 455 | 123 | 248 |
| 470 | 126 | 252 |
| 485 | 128 | 255 |
| 500 | 129 | 255 |
| 515 | 128 | 252 |
| 530 | 130 | 247 |
| 545 | 131 | 240 |
| 560 | 132 | 233 |
| 580 | 134 | 229 |
| 600 | 135 | 226 |
| 620 | 136 | 222 |
| 640 | 137 | 217 |
| 660 | 139 | 212 |
| 680 | 141 | 210 |
| 700 | 144 | 207 |
| 715 | 148 | 203 |
| 730 | 151 | 201 |
| 745 | 151 | 207 |
| 760 | 150 | 216 |
| 775 | 149 | 222 |
| 790 | 148 | 226 |
| 810 | 148 | 226 |
| 830 | 150 | 223 |
| 850 | 152 | 219 |
| 870 | 156 | 214 |
| 890 | 160 | 206 |
| 910 | 166 | 199 |
| 925 | 172 | 200 |
| 940 | 182 | 212 |
| 960 | 175 | 224 |
| 980 | 150 | 222 |
| 992 | 125 | 188 |

### front_outer_envelope_with_arms_guide

contorno exterior de toda la figura incluyendo brazos/hands; no usar como ancho de torso; ±5px.

| y | borde inicio | borde fin |
|---:|---:|---:|
| 225 | 84 | 279 |
| 250 | 80 | 283 |
| 275 | 70 | 286 |
| 300 | 64 | 290 |
| 325 | 60 | 293 |
| 350 | 58 | 296 |
| 375 | 60 | 299 |
| 400 | 64 | 301 |
| 425 | 72 | 304 |
| 450 | 82 | 307 |
| 475 | 91 | 309 |
| 500 | 94 | 312 |
| 525 | 96 | 312 |
| 550 | 101 | 310 |
| 575 | 108 | 305 |

### front_torso_dress_and_leg_guide

contorno del torso/vestido y pierna visible debajo de axilas; hombro incluye deltoides; ±6px, vestido oculta cuerpo.

| y | borde inicio | borde fin |
|---:|---:|---:|
| 230 | 97 | 246 |
| 250 | 99 | 247 |
| 275 | 102 | 244 |
| 300 | 104 | 253 |
| 325 | 107 | 254 |
| 350 | 113 | 248 |
| 375 | 119 | 242 |
| 400 | 114 | 238 |
| 425 | 103 | 245 |
| 450 | 94 | 252 |
| 475 | 87 | 262 |
| 500 | 82 | 273 |
| 525 | 86 | 284 |
| 550 | 89 | 280 |
| 575 | 93 | 267 |
| 600 | 96 | 260 |
| 625 | 98 | 255 |
| 650 | 97 | 250 |
| 675 | 94 | 247 |
| 700 | 91 | 244 |
| 725 | 89 | 243 |
| 750 | 88 | 241 |
| 775 | 89 | 239 |
| 800 | 90 | 237 |
| 825 | 91 | 234 |
| 850 | 92 | 231 |
| 875 | 93 | 228 |
| 900 | 95 | 226 |
| 925 | 98 | 227 |

### front_visible_right_leg_guide

borde exterior e interior de pierna derecha visible (lado imagen derecho); ±3px; rodilla y pantorrilla se ven.

| y | borde inicio | borde fin |
|---:|---:|---:|
| 515 | 207 | 282 |
| 540 | 202 | 279 |
| 575 | 198 | 269 |
| 600 | 196 | 260 |
| 625 | 197 | 255 |
| 650 | 198 | 250 |
| 675 | 199 | 247 |
| 700 | 200 | 244 |
| 725 | 201 | 243 |
| 750 | 202 | 241 |
| 775 | 203 | 238 |
| 800 | 202 | 237 |
| 825 | 202 | 234 |
| 850 | 203 | 230 |
| 875 | 205 | 227 |
| 900 | 206 | 224 |
| 925 | 207 | 223 |
| 950 | 207 | 222 |

### back_visible_outer_guide

contorno posterior visible; vestido tapa glúteos desde y≈420; usar sobre todo parte superior.

| y | borde inicio | borde fin |
|---:|---:|---:|
| 225 | 60 | 286 |
| 250 | 49 | 291 |
| 275 | 43 | 296 |
| 300 | 40 | 300 |
| 325 | 43 | 300 |
| 350 | 49 | 300 |
| 375 | 58 | 298 |
| 400 | 68 | 292 |
| 425 | 78 | 284 |
| 450 | 84 | 276 |
| 475 | 82 | 276 |
| 500 | 78 | 279 |
| 525 | 75 | 281 |
| 550 | 77 | 278 |
| 575 | 83 | 276 |
| 600 | 90 | 275 |
| 625 | 97 | 274 |
| 650 | 100 | 270 |
| 675 | 102 | 266 |
| 700 | 104 | 260 |
| 725 | 105 | 256 |
| 750 | 106 | 254 |

## Landmarks Frontal (panel local)
| ID | Punto | x | y | Confianza |
|---|---|---:|---:|---|
| F01 | corona_pelo | 171 | 45 | visible |
| F02 | vertex_craneo | 172 | 58 | estimado_bajo_pelo |
| F03 | linea_pelo_frente | 172 | 100 | visible |
| F04 | ojo_izq_centro | 153 | 126 | visible |
| F05 | ojo_der_centro | 191 | 126 | visible |
| F06 | punta_nariz | 171 | 152 | visible |
| F07 | boca_centro | 171 | 162 | visible |
| F08 | barbilla | 171 | 179 | visible |
| F09 | cuello_izq | 153 | 198 | visible |
| F10 | cuello_der | 194 | 198 | visible |
| F11 | escotadura_esternal | 171 | 213 | visible |
| F12 | acromion_izq | 88 | 224 | visible |
| F13 | acromion_der | 278 | 224 | visible |
| F14 | axila_izq | 101 | 270 | visible |
| F15 | axila_der | 243 | 270 | visible |
| F16 | inicio_superior_mama | 171 | 250 | visible_estimado_escote |
| F17 | mama_izq_max_proyeccion | 130 | 292 | estimado_oculto_vestido |
| F18 | mama_der_max_proyeccion | 222 | 290 | estimado_oculto_vestido |
| F19 | polo_inferior_mama_izq | 135 | 354 | estimado_borde_vestido |
| F20 | polo_inferior_mama_der | 211 | 354 | visible_parcial |
| F21 | inicio_escote_central | 171 | 254 | visible |
| F22 | fondo_escote_V_central | 171 | 326 | visible_vestido |
| F23 | cintura_izq | 98 | 435 | contorno_vestido |
| F24 | cintura_der | 251 | 435 | contorno_vestido |
| F25 | cadera_izq_max | 84 | 510 | contorno_vestido |
| F26 | cadera_der_max | 281 | 510 | contorno_vestido |
| F27 | ingle_estimada | 171 | 556 | oculta_vestido |
| F28 | rodilla_der_centro | 218 | 728 | visible |
| F29 | pantorrilla_der_max | 218 | 800 | visible |
| F30 | tobillo_der_centro | 217 | 914 | visible |
| F31 | talon_der_suelo | 211 | 999 | visible |
| F32 | hombro_izq_codo | 72 | 399 | visible_contorno_brazo |
| F33 | muneca_izq | 57 | 505 | visible |
| F34 | punta_dedo_izq | 63 | 576 | visible |
| F35 | codo_der | 289 | 399 | visible |
| F36 | muneca_der | 304 | 505 | visible |
| F37 | punta_dedo_der | 310 | 575 | visible |

## Landmarks Perfil (panel local)
| ID | Punto | x | y | Confianza |
|---|---|---:|---:|---|
| S01 | corona_pelo | 184 | 45 | visible |
| S02 | frente | 128 | 100 | visible |
| S03 | punta_nariz | 128 | 146 | visible |
| S04 | barbilla | 138 | 160 | visible |
| S05 | garganta | 150 | 195 | visible |
| S06 | hombro_superior | 216 | 205 | visible |
| S07 | inicio_superior_mama | 152 | 245 | estimado_limite_vestido |
| S08 | proyeccion_maxima_mama | 82 | 300 | perfil_visible_parcial |
| S09 | polo_inferior_mama | 98 | 340 | estimado |
| S10 | pliegue_inframamario | 120 | 345 | estimado_vestido |
| S11 | pared_torax_bajo_mama | 126 | 356 | estimado |
| S12 | cintura_frente | 112 | 395 | contorno_vestido |
| S13 | cintura_espalda | 218 | 395 | contorno_vestido |
| S14 | hip_frente | 126 | 460 | contorno_vestido |
| S15 | gluteo_max_espalda | 253 | 488 | contorno_vestido |
| S16 | pliegue_gluteo | 220 | 535 | estimado_vestido |
| S17 | muslo_frente_max | 130 | 555 | contorno_parcial |
| S18 | muslo_espalda_max | 222 | 555 | contorno_parcial |
| S19 | rodilla_frente | 150 | 722 | visible |
| S20 | rodilla_espalda | 201 | 722 | parcial |
| S21 | pantorrilla_frente | 150 | 795 | parcial |
| S22 | pantorrilla_espalda | 224 | 795 | parcial |
| S23 | tobillo_frente | 160 | 914 | parcial |
| S24 | tobillo_espalda | 194 | 914 | parcial |
| S25 | talon_espalda | 225 | 970 | visible_zapato |
| S26 | punta_visible | 122 | 999 | visible_zapato |

## Landmarks Espalda (panel local)
| ID | Punto | x | y | Confianza |
|---|---|---:|---:|---|
| B01 | corona_pelo | 171 | 45 | visible |
| B02 | base_cuello | 171 | 212 | visible |
| B03 | nuca | 171 | 180 | visible_parcial_pelo |
| B04 | acromion_izq | 67 | 224 | visible_estimado |
| B05 | acromion_der | 280 | 224 | visible_estimado |
| B06 | axila_izq | 94 | 285 | parcial |
| B07 | axila_der | 250 | 285 | parcial |
| B08 | escápula_izq | 126 | 285 | visible |
| B09 | escápula_der | 216 | 285 | visible |
| B10 | cintura_izq | 108 | 395 | contorno_visible |
| B11 | cintura_der | 233 | 395 | contorno_visible |
| B12 | cadera_izq_max | 76 | 500 | contorno_vestido |
| B13 | cadera_der_max | 278 | 500 | contorno_vestido |
| B14 | gluteo_centro_estimado | 171 | 505 | oculto_vestido |
| B15 | pliegue_gluteo_estimado | 171 | 550 | oculto_vestido |
| B16 | rodilla_izq_estimada | 128 | 715 | oculta_vestido |
| B17 | pantorrilla_izq_visible | 122 | 850 | visible |
| B18 | pantorrilla_der_visible | 220 | 850 | visible_parcial |
| B19 | tobillo_izq | 142 | 945 | visible_zapato |
| B20 | tobillo_der | 202 | 945 | visible_zapato |

## Restricciones estéticas y de implementación
- curvas continuas: sin escalones ni picos; maxima curvatura permitida estimada de 1px de desviacion respecto a spline suave por tramo de 25px
- la deformacion mamaria no mueve el torso: solo tejido mamario
- cintura independiente de curvas (requisito de producto vigente)
- pezon sobre superficie, cuadrante infero-externo; no visible en referencia por vestido
- caderas simetricas, gluteos redondeados, muslos llenos con rodilla y pantorrilla reconocibles
- 9x = nivel de referencia intermedio; 6x y8x menores;10x y12x mayores

## Advertencias honestas sobre la fuente
- La fuente es una ilustracion 3D/IA de 1024 px con giro y vestido; no hay escaneo ni medidas metricas reales.
- Las zonas cubiertas por el vestido estan marcadas oculto_vestido/estimado; no se puede saber el cuerpo desnudo exacto debajo.
- La tolerancia practica es ±2px (3.6mm a1700mm) en contorno cutaneo visible, ±8px (14mm) en pliegues/vestido y ±15px (27mm) en anatomia oculta. Prometer 1mm real seria falso.
- Para usar: convertir mm a unidades Blender con escala 0.8894 si el avatar mide1512mm; la escala se aplica uniformemente a X,Y,Z.

## Archivos de apoyo
- Still: `references/referencia_giro_3vistas.png`
- Video original: ruta indicada en el JSON meta.sources.video
- Contacto de video: `references/referencia_video_contacto.png`
- Rejilla frontal: `media/3d/reference_front_grid.png`; perfil: `reference_side_grid.png`; espalda: `reference_back_grid.png`
- Overlays de landmarks: `media/3d/reference_front_landmarks.png`, `reference_side_landmarks.png`, `reference_back_landmarks.png`
- Zoom de perfil del video: `media/3d/reference_video_side_zoom.png`


## ANEXO v2 — auditoría y ampliación de la referencia de tres vistas (2026-12-21)

Se revisaron de nuevo los zooms de abdomen, cadera, glúteo y pierna. La fuente ampliada es `reference_measurements.json` (v2): **155 landmarks** (65 frontal + 47 perfil + 43 espalda), **51 medidas clave** y **7 curvas** (antes 83/25/5).

### Correcciones de lo que estaba mal medido

- **Cintura (F23,F24):** estaba en x=98..251,y435 → corregida a **x=106..255,y412**, ancho 149 px. El borde anterior quedaba dentro del vestido.
- **Cadera máxima (F25,F26):** estaba en y510 → el máximo real visible es **y538, x=83..287** = 204 px. Antes se había subestimado en 7 px y en 28 px de altura.
- **M07 cadera/cintura:** 1,287 → **1,369**.
- **M12 profundidad perfil:** 127 → **129 px**.
- Se añadieron niveles intermedios de cadera para que una sola medida no represente toda la transición: y460=176, y485=188, y510=198, y538=204, y560=200 px.
- Se marcaron como ocultos el ombligo, la cresta iliaca y los glúteos donde el vestido los tapa; no se inventaron mediciones de piel.

### Puntos nuevos

- **Abdomen:** xifoides, epigastrio, ombligo estimado, hipogastrio, crestas iliacas, monte de pubis, línea alba y bordes del torso a y360/375/390/405/412/420/435/450.
- **Busto:** borde inferior esternal, bordes superior/inferior interno y externo de cada mama, pliegue inframamario, altura inicio→pliegue, altura estimada de pezón (oculto por vestido).
- **Cadera/glúteo:** cinco niveles de anchura, proyección glútea sobre la línea lumbar, altura del máximo glúteo sobre el pliegue, pliegue subglúteo, sacro, fosas lumbares y pliegue glúteo.
- **Piernas:** bordes interno/externo de muslo a y600 y660, rodilla a y728, pantorrilla y tobillo, bordes del pie.
- **Perfil:** puntos anterior/posterior del abdomen (xifoides, epigastrio, ombligo, hipogastrio, mons), dorsal lumbar, sacro, glúteo en cinco alturas, borde rotuliano, hueco poplíteo, tendón de Aquiles y maléolos.

### Medidas nuevas seleccionadas (px, fracción y mm a escala 1700)

| ID | Medida | px | fracción | mm |
|---|---|---:|---:|---:|
| M27 | ancho cintura mínima auditada | 149 | 0.1560 | 265.2 |
| M28 | ancho cadera y460 | 176 | 0.1843 | 313.3 |
| M29 | ancho cadera y485 | 188 | 0.1969 | 334.7 |
| M30 | ancho cadera y510 | 198 | 0.2073 | 352.5 |
| M31 | ancho cadera máximo y538 | 204 | 0.2136 | 363.1 |
| M32 | ancho cadera y560 | 200 | 0.2094 | 356.0 |
| M33 | ratio cadera/cintura | — | 1.369 | — |
| M34 | grosor epigastrio sagital | 101 | 0.1058 | 179.8 |
| M35 | grosor hipogastrio sagital | 118 | 0.1236 | 210.1 |
| M36 | proyección glútea sobre lumbar | 33 | 0.0346 | 58.7 |
| M37 | altura máximo glúteo sobre pliegue | 47 | 0.0492 | 83.7 |
| M38 | largo esternón→cintura | 182 | 0.1906 | 324.0 |
| M39 | largo clavícula→borde inferior mama | 127 | 0.1330 | 226.1 |
| M40 | largo cintura→cadera máxima | 143 | 0.1497 | 254.6 |
| M42 | largo cadera máxima→suelo | 462 | 0.4838 | 822.4 |
| M44 | muslo derecho superior y600 | 64 | 0.0670 | 113.9 |
| M45 | muslo derecho medio y660 | 49 | 0.0513 | 87.2 |
| M46 | rodilla derecha y728 | 40 | 0.0419 | 71.2 |
| M47 | pantorrilla derecha y800 | 48 | 0.0503 | 85.4 |
| M48 | tobillo derecho y914 | 22 | 0.0230 | 39.2 |

### Curvas nuevas

- `front_abdomen_hip_legs_audited_v2`: 38 filas desde y360 hasta y970 (torso bajo → cadera máxima → muslo → rodilla → pantorrilla → tobillo).
- `side_abdomen_glute_audited_v2`: 34 filas desde y352 hasta y925 (pared anterior, lumbar, glúteo, muslo, rodilla y tobillo).
Las tablas completas contienen bordes izquierdo/derecho por fila.
