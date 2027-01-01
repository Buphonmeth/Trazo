# Referencias sin ropa: personaje elfa en ocho poses
Conjunto recibido: ocho imágenes de una mujer adulta de fantasía (elfa) en distintas poses, sin ropa. Se guardaron como referencias visuales para proporciones, curvas y formas anatómicas; no se usan como superposiciones 2D sobre el render.
## Catálogo
| ID | Archivo | Tamaño | Pose |
|---|---|---|---|
| 01_sentada_pierna_arriba | `docs/references/elfa_poses/01_sentada_pierna_arriba.jpg` | 1081×1920 | sentada, una pierna levantada |
| 02_arrodillada_frontal | `docs/references/elfa_poses/02_arrodillada_frontal.jpg` | 1081×1920 | arrodillada/sentada frontal |
| 03_sentada_ventana | `docs/references/elfa_poses/03_sentada_ventana.jpg` | 1081×1920 | sentada junto a ventana |
| 04_sentada_frontal_brazos_abajo | `docs/references/elfa_poses/04_sentada_frontal_brazos_abajo.jpg` | 920×1371 | sentada frontal con brazos a los lados |
| 05_sentada_noche | `docs/references/elfa_poses/05_sentada_noche.jpg` | 1081×1920 | sentada de noche |
| 06_sentada_espejo | `docs/references/elfa_poses/06_sentada_espejo.jpg` | 1081×1920 | sentada frente a espejo |
| 07_arrodillada_lago | `docs/references/elfa_poses/07_arrodillada_lago.jpg` | 1081×1920 | arrodillada junto a lago (perfil/3/4) |
| 08_cuclillas_guantes | `docs/references/elfa_poses/08_cuclillas_guantes.jpg` | 920×1371 | en cuclillas con guantes |

## Automático (BiRefNet, RTMW, Depth Anything V2)
| ID | Máscara persona (px) | Keypoints hombro (px) | Cadera (px) | Ratio cadera/hombro | Calidad |
|---|---:|---:|---:|---:|---|
| 01_sentada_pierna_arriba | 1313785 | 488.3 | 286.9 | 0.588 | OK automático |
| 02_arrodillada_frontal | 1115841 | 504.9 | 375.9 | 0.745 | OK automático |
| 03_sentada_ventana | 880160 | 446.5 | 329.1 | 0.737 | OK automático |
| 04_sentada_frontal_brazos_abajo | 709597 | 424.6 | 286.8 | 0.675 | OK automático |
| 05_sentada_noche | 815633 | 421.6 | 299.6 | 0.711 | OK automático |
| 06_sentada_espejo | 1128855 | 521.2 | 358.3 | 0.687 | OK automático |
| 07_arrodillada_lago | 808788 | 229.2 | 25.8 | 0.113 | POSE_IMPLAUSIBLE_HIP_SHOULDER |
| 08_cuclillas_guantes | 641131 | 364.1 | 246.0 | 0.676 | OK automático |

- La distancia de hombros/cadera es **entre articulaciones** detectadas por RTMW, no ancho externo; cambia con escala/perspectiva de la foto.
- La postura 07 (arrodillada de perfil) confunde al estimador: la cadera da 25,8 px, un valor imposible; se marca `POSE_IMPLAUSIBLE_HIP_SHOULDER` y no debe usarse para ratios.
- En poses sentadas/en cuclillas los segmentos se escorzan y se solapan; las anchuras horizontales no son antropométricamente neutras. Se guarda el contorno denso por fila y los keypoints con score/in_frame para poder auditarlos.

## Qué añade este conjunto

- **Sin ropa:** el contorno de piel no está tapado por vestidos; se pueden medir busto, abdomen, cintura, caderas y muslos directamente en cada pose.
- **Ocho poses:** permiten separar lo que es forma del cuerpo de lo que era efecto de la ropa/pose en la referencia de tres vistas.
- **Formas observables:** busto con caída, abdomen con ombligo y pliegues suaves, caderas/glúteos según la pose, muslos y piernas; los detalles íntimos no se usan como puntos de medición anatómica.
- **Límites:** el pelo cubre parte de hombros/pecho en varias; brazos y piernas se superponen; poses distintas no comparten escala ni orientación. No se puede promediar una anchura en píxeles sin normalizar por pose/escala.

## Archivos

- Imágenes: `docs/references/elfa_poses/` (8 JPG).
- Métricas automáticas: `docs/references/elfa_poses_auto.json` (contornos por fila, keypoints, huesos, profundidad y flags).
- Overlays: `docs/media/3d/elfa_auto_<id>.jpg` (silueta cian y keypoints).
- Script: `tools/auto_measure_pose_set.py`.

## Uso previsto para calcar la forma

Para modelar la base no se copia una foto como textura: se usan las ocho poses como referencias de volumen y proporciones. Las zonas visibles en cada pose se usan para ajustar busto, abdomen, cintura, cadera, glúteos y piernas; las zonas ocultas por pelo/brazos/pliegues se marcan como no observadas. La base MPFB debe ajustarse con esos rangos multi-pose, no con una sola anchura de una sola foto.
