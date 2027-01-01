# Revisión de trabajos de senos/escote: qué se puede rescatar

**Rescate materializado (2026-12-24):** las7 formas están en `assets/recipes/salvado_senos_v01/BREAST_FORM_RECIPES_V01.json`,las14 variantes de areola en `AREOLA_APPEARANCE_RECIPES_V01.json`;la pestaña nativa Tamaño añadió4 sliders nativos de busto/escote. Sigue sin haber control validado de pliegue ni candidato geométrico aprobado. Ver `docs/pasadas/2026-12-24_t3rgb_rescatar_activos_senos.md`.

**Fecha:** 2026-12-24. **Objetivo:** inventariar lo realizado sobre busto/areola/pliegue mamario y separar activos útiles de intentos rechazados. No se modificaron mallas,texturas,T3 ni la app.

## 1. Resumen ejecutivo

Sí hay material aprovechable,pero **no un candidato morfológico aprobado**.

Lo más valioso para recuperar:

1. **La elección del usuario ya registrada:** pose04/areola04_1,targets `sep/shoulder=0.777`,`sep/torso=0.637`,`cleft=0.7211`.
2. **Siete formas de referencia medidas** con separación y pliegue,para presets/objetivos de diseño.
3. **Paleta de areolas v01:**14 variantes usables en un atlas RGBA,listas como material de apariencia (no aplicadas a UV).
4. **Instrumentos de medición:** `trazo_r6_cleft.py`, `blender_cleft_profile_metrics.py`, `trazo_r6_choices.py`, `trazo_areola_palette.py`.
5. **Conocimiento de efectos reales de morphs T3** y de los límites de los enfoques fallidos,para no repetirlos.

Lo que **no** debe promoverse: ninguno de los intentos de volumen/pliegue alcanzó la forma objetivo ni validó R6;varios rompieron topología/UV o acoplaron cintura/cadera.

## 2. Inventario rastreado

Búsqueda por nombres `breast|bust|areola|cleft|mammary|nipple|pecho|…` en el proyecto:

- **644 archivos** relacionados por nombre (incluye logs,renders,respaldos e intermedios).
- Por ubicación: **361 en `build/`**,**202 en `docs/`**,**42 en `tools/`**,**39 en `assets/`.
- Tipos principales:236 `.gz` de intermedios/logs,177 PNG,88 JSON,41 logs,28 scripts Python,10 `.blend` experimentales con nombre mamario.
- Además hay **15 checkpoints de sesión de escultura** en `build/sculpt_sessions/s01/checkpoint_*.blend` y su registro `S01_SCULPT_TRIALS.json`.
- La paleta de areolas aporta imagen atlas y tiles; no hay ninguna textura mamaria aplicada a la UV de T3.

## 3. Reutilizable directamente

### 3.1 Objetivo de forma elegido por el usuario

Registro:`docs/references/r6_choices/R6_CHOICE_REGISTRY.json` y `refs_privadas/r6_user_choice.json`.

| Campo | Valor |
|---|---|
| Pose elegida | `04_sentada_frontal_brazos_abajo` |
| Areola elegida | `04_1` |
| sep / hombros | **0,777** |
| sep / torso | **0,637** |
| cleft_depth_ratio | **0,7211** |
| Estado | Elección de diseño registrada;geometría T3 no controla aún ese origen |

Esto sirve como **preset/objetivo editable** para el futuro grupo “Busto/escote” de las recetas. No es verdad anatómica universal ni aprobación R6.

### 3.2 Formas de referencia

`r6_choices` contiene7 formas con separación y pliegue (p.ej. anclas más juntas/medianas/más separadas). `breast_separation_reference_metrics.json` guarda por pose centros aproximados,separación px y ratios normalizados. `r6_cleft/R6_CLEFT_PROFILE.json` da la definición del proxy:

```text
cleft_depth_ratio = 1 − (mínimo central / mediana de flancos)
```

Referencias válidas: n=7,mediana **0,7211**,rango **0,5922–0,7801**. T3 baseline y v03: **0,1502**. La diferencia es grande;R6 sigue **no validado**.

**Uso rescatable:** etiquetas de presets de forma (`más juntas`,`medianas`,`más separadas`,etc.),objetivos de evaluación y textos de UI. No usar como centímetros ni como verdad3D.

### 3.3 Paleta de apariencia de areolas

`assets/textures/anatomy/areola_palette_v01/`:

- 16 candidatos → **14 variantes usables**,1 flagged (`07_1`),1 rechazada (`07_2`,sin areola visible);
- atlas RGBA1024×1024;
- tiles RGBA256 por variante,recortes crudos y hoja de revisión;
- estado `PALETA_AREOLAS_MULTIREFERENCIA_V01 / 14_USABLES + 1_FLAGGED + 1_REJECTED`.

**Uso rescatable:** futura biblioteca de materiales/tonos de areola y selector visual de apariencia. Los recortes tienen iluminación/inclinación variables y no son tiles fotogramétricos perfectos;no están aplicados a UV de la malla.

### 3.4 Instrumentos de medición y selección

| Herramienta | Uso rescatable |
|---|---|
| `tools/trazo_r6_cleft.py` + `blender_cleft_profile_metrics.py` | Medir pliegue/plenitud interna antes/después de un candidato;proxy de revisión |
| `tools/trazo_r6_choices.py` + registro | Presentar formas y areolas al usuario,registrar elección;no autoasignar |
| `tools/trazo_areola_palette.py` | Reconstruir/validar la paleta y sus tiles |
| `tools/blender_t3_morph_tests.py` | Efecto real de morphs sobre anchuras/proyecciones T3 |
| `tools/u_curve_correction.py` | Fórmulas de curvatura/propuestas suave U;no ejecutado sobre malla final |

## 4. Conocimiento reutilizable de morphs T3

Claves nativas relacionadas encontradas en T3:

```text
measure-bust-circ-incr
breast-trans-down
breast-point-decr
breast-volume-vert-down
breast-dist-decr
```

Sólo hay cinco claves nativas; **ninguna controla origen/raíz o profundidad del surco central**. Medición mesh-guided de `T3_MORPH_TESTS.json`:

- `bust_circ_decr` (bajar `measure-bust-circ-incr`): busto ancho−3,09mm,proyección−0,645mm;cintura ancho−0,32mm/depth−0,575mm. Tiene acoplamiento;
- `breast-trans-down`: no cambió ancho ni proyección de busto,pero **cintura depth+12,354mm** → no es control aislado;
- las claves sirven como antecedente de respuesta,no como solución al pliegue.

## 5. Intentos que quedan como laboratorio,no como candidato

| Línea | Resultado registrado |
|---|---|
| `breast-dist-decr` / muestras R6 | Se invalidó como solución de origen;la dosis0,4 que entraba en ratios falló guardas de malla |
| Control de origen v01–v03 | Serie sin candidato;mejor cleft con R4-pass **0,3110**,lejos de0,7211;dosis mayores fallan R4 o colapsan |
| Control de volumen v1 | Media/proyección sin dosis válida;mejor R4-pass0,311;no v04 |
| Inflado normal v1 | Mejor R4-pass0,1786;máximo0,3087 con R4 fallando;no más dosis |
| Volumen nuevo con lóbulos | Prototipos crudos;mejor cleft0,1486;deforman areola/escote;sin candidato |
| Fusión voxel+smooth | UV0,shape keys0;cintura+9,4mm,cadera+1,6,pantorrilla+4,23;artefactos;parada |
| Escultura S01 (15 checkpoints) | Mejores proxies R6≈0,3074/0,3978,muy lejos de0,7211;el máximo tiene pinzamiento;ningún candidato |

**Qué rescatar de aquí:** scripts,renders y registros como mapa de fracasos y prototipos de laboratorio. **No** usar sus `.blend` como base ni como morfos listos.

## 6. No conviene rescatar como producto

- Aplicar `breast-dist-decr` o `breast-trans-down` como si fueran un control de forma mamaria fiable;
- presentar algún checkpoint S01 o seed de `build/` como candidato;
- interpretar los ratios de referencia como medidas clínicas;
- usar las imágenes sintéticas Perchance en cuarentena como verdad o textura canónica;
- aplicar automáticamente la paleta al cuerpo: aún es sólo biblioteca de apariencia.

## 7. Cómo aprovecharlo ahora

### Prioridad alta

1. **Integrar en la futura interfaz de edición un grupo “Busto / escote”** con,tal vez:
   - forma/separación como selector de presets de las7 formas;
   - `pliegue` como objetivo visual usando el proxy;
   - presets de apariencia de areola de la paleta14.
   Debe quedar claro que la geometría avanzada de pliegue **aún no tiene un control validado**.
2. **Recetas de forma mamaria**: convertir las7 formas en `recipe` versionadas con valores normalizados (`sep/shoulder`,`sep/torso`,`cleft`) y provenance;de momento son objetivos de diseño,no morphs.
3. **Recetas de apariencia**: indexar las14 variantes con id,tono,fuente,estado,confianza;selector manual.
4. **Evaluador**: reutilizar `trazo_r6_cleft.py` y las métricas de separación al probar cualquier futura forma;reportar valores y límites,no un simple “parece bien”.

### Prioridad media

- Conservar scripts de control de origen/volumen y checkpoints como laboratorio reproducible.
- Revisar si alguna clave nativa (`measure-bust-circ-incr`) merece slider separado con advertencia de acoplamiento;no añadirla todavía como si resolviera forma.

### Lo que falta para una forma mamaria realmente mejor

Los intentos automáticos no alcanzaron el pliegue objetivo. Haría falta:

- un activo/consulta de escultor real con retopología,UV y shape keys,o
- un modelo paramétrico de cuerpo que sí tenga controles de raíz/volumen separados y transferencia a T3 verificada.

No se rescató ningún candidato porque ninguno pasó las guardas. Lo aprovechable hoy es **el objetivo,la apariencia,los instrumentos y el conocimiento de efectos**.

## 8. Estado

Sigue vigente:T3 **NO APROBADO**;R6 **NO VALIDADO**;`measurement_fit=false`;R7 **0/368233**. Esta revisión no modifica activos,gates ni app.
