# Reporte de pasada — 2026-12-21 — Re-medición de referencias y actualización de datos

## Estado

`MEDICION_ACTUALIZADA` — sin cambios de malla ni textura en esta pasada.

## Pedido literal

> «esta un poco mejor, vuelve a medir las referncias para actualizar los datos segun el protocolo»

## Cobertura de referencias

Todas: índice leído; 12 originales de `docs/references/imagenes/` verificados contra
tamaño y SHA-256 (0 discrepancias). Grupos: tres vistas, azul, rosa, video y ocho
poses sin ropa. Video medido en frames clave 1/25/49/97/145/191 con 12 paneles y
contacto denso de 25 fotogramas; marcas manuales aproximadas señaladas con baja
confianza; zonas tapadas no visibles.

## Datos actualizados

- Nuevo `breast_separation_reference_metrics.json` (R6): centros de areola/pezón
  por picos rosados en ROI de torso, 8 poses. Separación/hombros: mediana 0,759;
  rango 0,707–0,843 (excluida 07 por perfil/oclusion); incertidumbre ±10 px aprox.
  Candidato v4: 0,774 (6x)→0,758 (12x) dentro de rango; v3: 0,745→0,879.
- `video_measurements.json` ampliado con derivados de perfil frame25: busto máx
  236 px vs cintura mín 208 px (ratio 1,135); glúteo/vestido máx 249 px (ratio
  1,197). Incluyen vestido/brazos; no son girth anatómico.
- Conteos confirmados: tres vistas 155 landmarks/51 medidas/7 curvas; azul 64/19;
  rosa 75/26; poses 8 con keypoints y contornos; video 6 frames clave/12 paneles.
- `RASGOS_DUROS.md` e índice actualizados con evidencia medida y rutas.
- No se modificó ningún blend ni se hornearon texturas. Candidato vigente:
  R5 v4 (no aprobado). Permanecen pendientes: alineación geométrica con maestra 04
  y textura fiel.
