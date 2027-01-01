# Pasada — 2026-12-21 — Loft v2: componentes por fila

## Estado

`NO PROMOVIDO / BLOQUEADO_GEOMETRIA` — v2 quita brazos y conserva banda en escote; no válido todavía.

## Pedido literal

> «continua»

## Cobertura de referencias

Video frame25 triptych (frontal/perfil/espalda), video_measurements.json, tres
vistas vestidas como proporciones; poses desnudas solo como detalle anatómico
futuro. No se usan como maqueta ni textura aquí.

## Fallo a corregir (v1)

`video_loft_front.png` mostraba bandas horizontales porque por fila se tomaba
`min(x)..max(x)` incluyendo brazos separados del torso y huecos entre piernas,
rellenando con elipse falsa huecos que no existen.

## Cambio único v2

Para cada fila y panel, extraer intervalos conectados y elegir el intervalo
principal que contiene/rodea la columna central del panel; no incluir brazos
separados en el ancho del torso. Si la fila está dividida por el centro (piernas),
se usará la unión ponderada solo de los intervalos del tercio central, sin brazos.
El radio X/Y se calcula con ese ancho; UV original sin retoques. Renderizar frontal
y perfil; si las bandas persisten o la silueta empeora, no se promueve.

## Rollback

V2 se guarda en `video_loft_v2_*`; v1 permanece no promovido. No se transfieren
marcas hasta que la geometría pase.


## Resultado v2

- Script `tools/build_video_loft_v2.py`; escena `assets/blender/video_loft_v2_candidate.blend`; renders `docs/media/3d/video_loft_v2_front.png`, `_side.png`, `_back.png`.
- Mejora: desaparecieron las bandas grandes causadas por incluir brazos separados en el ancho de cada fila.
- Regresión/fallo: al seleccionar solo el intervalo central se pierden por completo los brazos, y aún queda una banda horizontal en la transición del escote/busto (la fila seleccionada cambia de componente). El torso no es una superficie continua correcta.
- No se transfirieron marcas a esta v2. No hay métricas para declarar aprobado.
- **Rollback:** v2 no se promueve. El loft requiere topología de componentes separados (cuerpo/brazos/piernas) o carving 3D real, no más recorte por fila. 
