# Reporte — 2026-12-30 — T3-RGB: foto manual con esqueleto de 15 puntos, sin IA y en cualquier pose

## COMPROBACIÓN DE ALCANCE (obligatoria, se rellena ANTES de editar)

- **Tipo de objetivo:** `PRODUCTO`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T3`, rama T3-RGB — medición de foto en la app.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario:** «en lugar de resolver que pudiera medir personajes en otras posiciones elegiste bloquear las otras posiciones» y «quiero que la aplicación funcione sin tu ayuda». La app debe medir una foto en **cualquier pose**, sin IA y sin depender del agente.
- **Entrega verificable:** botón de foto del T3 que abre la pantalla de foto con el esqueleto manual de 15 puntos ya existente en la app; botón nuevo «Medir esta foto y aplicar a T3 (manual, sin IA)» que escribe `build/foto_manual_t3.json` y lanza `tools/trazo_trabajador_foto_manual.py`; trabajador nuevo sin Sapiens2/RTMW que obtiene la silueta con alfa real o GrabCut clásico sembrado con las cápsulas del esqueleto, mide anchos perpendiculares a los huesos y el busto, normaliza por √área del torso, y traduce/aplica con el pipeline T3 existente; sin bloqueo de «de pie/frontal/completo»; binario reconstruido e instalado.
- **Prueba de aceptación:** (1) el trabajador manual mide sin IA en un render base (alfa) y en una foto sentada; (2) la propuesta manual tiene `apta=true` con motivo de esqueleto manual y se traduce a los 44 controles sin exigir verticalidad; (3) la app compila RC0, selftest OK y queda el exe instalado con el nuevo botón; (4) el botón de foto del T3 ya no llama a Sapiens2/RTMW; (5) las claves mamarias protegidas (`breast-trans-down`, `breast-volume-vert-down`) se conservan en la traducción manual.
- **Prueba en la app nativa:** no se hace clic con CUA; se verifica por compilación/selftest, por ejecución real del trabajador manual y por lectura del plan. La pantalla es la del esqueleto manual que ya existía en la app.
- **Método de medición:** esqueleto manual de 15 puntos; silueta por alfa del render o GrabCut clásico de OpenCV (sin modelos de IA) con cápsulas del esqueleto y el trapecio hombros-caderas expandido; anchos perpendiculares al hueso y al eje del torso; normalización por √área del torso; Forward J_COMPLETO_R2 existente. 2D, sin validación anatómica.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. No se toca la T3 canónica.
- **Herramientas existentes reutilizadas:** `app/src/main/c/photo.c` (esqueleto manual y análisis), `screens_photo.c`, `menu_modules.c`, `screens_modules.c`, `tools/build_win.py`, `tools/trazo_medidas_a_modelo.py`, `J_COMPLETO_R2.json`, estado `b912c57a…`.
- **¿Usa relieve/hull/marcas de la elfa?** No. **Marcas 2D:** no se tocan.
- **Resultado de la puerta:** `PASA` tras `tools/check_scope.py`.

## Estado en una línea
`FOTO_MANUAL_15_PUNTOS_SIN_IA_CONECTADA_A_T3 / CUALQUIER_POSE / BOTON_EN_PANTALLA_FOTO / BINARIO_RECONSTRUIDO`

## Diagnóstico
- El botón de foto del T3 llamaba al worker con Sapiens2/RTMW (IA local) y la pasada anterior añadió un gate que rechazaba poses no verticales/completas, bloqueando sentados/arrodillados/girados.
- La app ya dispone de una pantalla de foto con esqueleto manual de 15 puntos y silueta por heurística de color (sin IA). La solución es usar ese esqueleto (colocado o ajustado por el usuario sobre la foto, en cualquier pose) para medir y aplicar al T3, sin Sapiens2/RTMW ni gate de verticalidad.

## Ejecución y resultados
- **Trabajador nuevo:** `tools/trazo_trabajador_foto_manual.py` (sin Sapiens2/RTMW; `cv2.grabCut` clásico o alfa del render; anchos perpendiculares a hombro-codo, codo-muñeca, cadera-rodilla, rodilla-tobillo; busto a 36% del eje hombros-caderas; √área del torso del trapecio expandido). JSON de entrada del esqueleto; copia `MEDICION_FOTO_ACTUAL.json`; traduce y aplica con `trazo_medidas_a_modelo.py traducir --forzar --aplicar`. Si falta un lado, espeja el contralateral (0,35) o baseline del modelo (0,15), marcado.
- **Pruebas del trabajador:** render base T3 → mide las 8 anchuras y busto con alfa (p. ej. muslo 0,384 vs 0,369 BODY2, pantorrilla 0,211 vs 0,205, busto 0,771 vs 0,776; brazos 0,185/0,144 por incluir región junto al torso); foto sentada `003` → sigue midiendo (muslo 0,983, pantorrilla 0,678; brazos sin ancho utilizable → baseline marcado) sin exigir de pie. **Traducción manual:** RC0, plan con 44 controles, `apta=true` por esqueleto manual, `perdidas` calculadas; protección de claves mamarias respetada (`breast-volume-vert-down` y `breast-trans-down` quedan en su valor actual 1,0). El plan de prueba no se aplicó al estado canónico.
- **App:** `tools/trazo_trabajador_manual` → el botón de foto del T3 (`menu_modules_medir_foto`) ahora carga la imagen en `a->ref` y abre `SC_PHOTO`; en la pantalla de foto se añadió «Medir esta foto y aplicar a T3 (manual, sin IA)» que guarda `build/foto_manual_t3.json` y lanza el trabajador. La etiqueta del botón del T3 pasa a «Elegir foto y ajustar esqueleto (manual, sin IA)». Compilado con `tools/build_win.py --app --app-name AvatarTrainingSuite_nuevo.exe --selftest` → **RC0, selftest OK**; instalado en `dist/AvatarTrainingSuite.exe` SHA **`ee575a4e903124acc673f06fccf4ee6e1db962f88d344253439da46196984938`**; el anterior queda como `dist/AvatarTrainingSuite.exe.viejo3-20261230`.
- **Límites:** la medición manual depende de que el usuario coloque/ajuste los 15 puntos; GrabCut es segmentación clásica y puede requerir ajuste en fondos complejos; la normalización por √área del torso y el forward están calibrados con BODY2/IA, así que la dosis manual es aproximada; brazos junto al torso pueden sobreestimarse; sin lado medido se usa baseline marcado. No es validación anatómica ni estética; T3 **NO APROBADO**; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. La ruta IA antigua (`trazo_medir_foto.py`) permanece en el repositorio pero el botón de la app ya no la llama.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
