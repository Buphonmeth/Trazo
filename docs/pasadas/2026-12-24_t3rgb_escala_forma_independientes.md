# Reporte de pasada — 2026-12-24 — Escala independiente de busto y glúteos

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `PRODUCTO` (capacidad de edición del cuerpo T3 en desarrollo), con un activo derivado reutilizable como candidato experimental no aprobado.
- **Herramienta objetivo:** `T2` — edición anatómica T3/RGB y render de resultado.
- **Fase del PLAN_PRODUCTO:** `3` — cuerpo editable en la app.
- **Historia de usuario / objetivo anatómico:** «revisa que los senos usen modificacion de escala y de forma independiente» / «tambien los gluteos requieren lo mismo» / «modifica el modelo y los sliders». El usuario pide escala y forma separadas en busto y glúteos, con sliders que las controlen de verdad en la malla.
- **Entrega verificable:** dos shape keys nuevas creadas en la copia candidata (no en la fuente T3): `trazo_breast_scale_v1` y `trazo_glute_scale_v1`, que escalan localmente el tejido mamario/glúteo alrededor de sus centros; sliders nuevos independientes de la forma, agrupados en una página «Busto y glúteos»; forma existente conservada como controles propios y rotulada con claridad.
- **Límites de seguridad:** T3 fuente permanece intacta (SHA `d2d1d05d…f3e6`); los morphs nuevos son derivados experimentales en `assets/models/candidates/t3_editor_state/`. No son validación anatómica, ni R1–R6, ni medición; `measurement_fit=false`, R7 0/368233.
- **Prueba de aceptación:** EI-1–EI-8 definidos antes de editar y ejecutar.
  - EI-1: crear dos claves nuevas independientes en la copia aplicada, una para busto y una para glúteos; no reescribir la T3 fuente ni los shape keys nativos.
  - EI-2: rango bidireccional: escala negativa reduce y positiva aumenta; valor 0 = sin cambio; la deformación de cada clave es un campo radial local, no una traslación ni un estiramiento unidireccional.
  - EI-3: localización: la clave de busto influye en el tejido mamario y no en glúteos/cadera; la de glúteos influye en glúteos y no en busto/cintura alta. Medir vértices afectados y comprobar que la forma nativa permanece.
  - EI-4: independencia aditiva: tamaño de escala y forma (p. ej. `breast-point-decr`, `buttocks-volume-incr`) se pueden aplicar por separado y juntos; diferencia combinada vs suma ≤1e-4 m (ruido numérico).
  - EI-5: UI: sliders nuevos en página «Busto y glúteos» del editor Tamaño; guardar escribe ambos valores; cargar/restaurar los admite (rango −1…1 para nuevos, 0…1 para nativos); la propuesta de imagen preserva claves manuales extra.
  - EI-6: puente real: aplicar estado con escala de busto y glúteo positivas/negativas y una forma; Blender termina sin error, reabre candidato con 84 shape keys (82 originales +2 nuevas), valores persistidos y coincidentes; GLB reimporta con84 claves; la fuente sigue intacta.
  - EI-7: verificación visible: render antes/después con ambas escalas no neutral y forma; revisar que el cambio se localiza en busto/glúteos y que no deforma brazos/piernas/cara. No afirmar calidad estética final; si hay artefactos, registrarlos y limitar dosis.
  - EI-8: build nativo + selftest, previews de página y documentación; si CUA sigue inoperativo declarar clic real pendiente. Estado del usuario no se sobrescribe: pruebas en carpeta aislada; al final app compilada con nueva página y state principal conservado.
- **Prueba en la app nativa:** la app debe abrir, mostrar la página nueva, cambiar sliders y guardar ambos valores; se verificará por previews, selftest y persistencia del estado. El puente Blender sólo es parte del núcleo: si la prueba nativa de usuario no ocurre por CUA inoperativo, el estado será PROTOTIPO_EXTERNO_NO_INTEGRADO / NO_SUFICIENTE_PRODUCTO, con la geometría y sliders entregados como evidencia técnica, no como producto validado.
- **Método de medición de precisión:** auditoría geometría en Blender sobre coordenadas reales; sin nuevas medidas antropométricas ni validación R6.
- **Medidas de la base:** T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233. La UI sigue siendo demo de desarrollo bloqueada, no personaje final.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 8/8 técnicos (100%) sin fallo crítico; fallo crítico: fuente modificada, claves nuevas ausentes/no persistentes o slider sin efecto en la malla.
- **Herramientas existentes que reutilizo:** `blender_t3_editor_apply.py`, `screens_modules.c`, `trazo_aplicar_propuesta_resultado.py`, `build_win.py`, previews.
- **¿Usa relieve/hull/marcas/referencias de la elfa?** No.
- **Integración en el generador:** morphs derivados y sliders del editor nativo; no cambia la fuente T3 ni las referencias.
- **Marcas 2D — prioridad y estado:** no se tocan; R7 0/368233.
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`CANDIDATO_EDITABLE_CON_ESCALAS_INDEPENDIENTES_NO_APROBADO`

## Diseño

- Nuevas claves aditivas generadas tras aplicar las claves nativas del estado: campo radial local `D = w_i * k * s * (p_i - c_lado)`, donde `c_lado` es el centro de cada seno/glúteo, `w_i` una máscara suave de pertenencia y `s` el valor de la clave (negativo reduce, positivo aumenta).
- Rango UI de las claves nuevas: `-1.00 … +1.00`; paso `0.01`; base `0.00`. El resto de sliders conserva `0.00 … 1.00`.
- Página nueva de Tamaño: **«Busto y glúteos»** con secciones de escala y forma. Las cuatro claves de forma del busto + `buttocks-volume-incr` se muestran como forma; la escala nativa mixta queda rotulada como legado y no se presenta como escala independiente.
- La fuente T3 no se modifica; las claves nuevas viven en el candidato generado y en su GLB. La aplicación es la que conserva la fuente intacta.

## Verificación

- [x] EI-1: `tools/blender_t3_editor_apply.py` añade `CUSTOM_SCALE` y `add_independent_scale_keys()`: crea en memoria y guarda **sólo en la copia candidata** `trazo_breast_scale_v1` (ganancia radial 0.12) y `trazo_glute_scale_v1` (ganancia 0.15). La T3 fuente sigue con82 claves y SHA `d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6`; el candidato principal reabre con **84 shape keys** y19158 vértices. Primer intento con peso proporcional a la magnitud de otras claves produjo bandas visibles en el render: **rechazado y sustituido** por un kernel espacial suave; el entregable no conserva ese defecto.
- [x] EI-2: cada clave guarda `slider_min=-1`, `slider_max=1`, valor base0. `D_i = w_i * ganancia * (p_i - c_lado)` sobre la posición nativa actual. Auditoría en el candidato positivo: alineación radial coseno mínimo **0,999703 busto** y **0,999635 glúteos** respecto a los centros reales usados; máximo por unidad **14,618 mm busto / 8,268 mm glúteos**; media sobre vértices activos5,409 / 2,906 mm. A+0,80 se ven aumentados; a−0,60 (junto a forma +0,15 en `breast-point-decr` y `buttocks-volume-incr`) se ven reducidos. Render y GLB de ambos casos cerraron sin error.
- [x] EI-3: soporte geométrico directo en el candidato positivo: busto1011 vértices (502 x− /509 x+), límites x−0,171…0,171, y−0,210…−0,015, z0,993…1,404 m; glúteos386 vértices (equilibrio bilateral), y+0,003…+0,132, z0,648…0,944 m. **Solape busto/glúteos=0 vértices.** El kernel de glúteos se desvanece en z0,900…0,945 antes de la banda de cintura (cota inferior0,9455 m), y sólo actúa en cara posterior. Las claves nativas no se reescriben: siguen a sus valores del estado.
- [x] EI-4: independencia aditiva comprobada en malla evaluada: busto forma `breast-point-decr` +0,15 y escala nueva +0,80; glúteos forma `buttocks-volume-incr` +0,15 y escala nueva +0,80. Diferencia máxima entre combinado y suma de efectos separados: **2,98e−8 m** en ambos (ruido numérico). Registro `build/prueba_escala_independiente/AUDITORIA_GEOMETRIA_ESCALAS.json` SHA `72f9b01a…e91b`.
- [x] EI-5: `screens_modules.c` amplía `SIZE_MORPH_COUNT`39→41; rango firmado sólo para las dos nuevas (−1…+1, paso0.01), resto0…1. Quinta página **«Busto y glúteos»** agrupa escala nueva y forma separada; el menú `Cuerpo→Proporciones` incluye «Busto y glúteos · escala + forma». La clave nativa mixta `measure-bust-circ-incr` queda rotulada «mezcla (legado)»; `buttocks-volume-incr` queda como «forma / volumen nativo». Previews: `docs/media/ui/20261225_modules_tamano_busto_gluteos_escalas.png` SHA `f01645c9…0b55` (neutral, cabecera y sliders legibles) y `20261225_modules_tamano_escalas_guardadas.png` SHA `5cf28c08…9b758` con busto−0,60/glúteos+0,75 y ambos marcadores en su lado correcto. Prueba de guardado C real con `preview.exe modules_tamano_escalas_save`: exit0, JSON con **41 claves**, `trazo_breast_scale_v1=-0.6`, `trazo_glute_scale_v1=0.75`; backup restaurado byte a byte al estado principal previo (SHA `6786049a…6c9a`). Después se instaló el estado principal de41 claves añadiendo las dos nuevas a0; los39 valores nativos del usuario se conservan. El aplicador de propuesta ya preserva genéricamente toda clave que no sea uno de sus14 controles, por lo que conserva estas extras.
- [x] EI-6: aplicación real principal `2026-12-25T03:52:45+00:00`, estado41 coincide con manifiesto, `status=CANDIDATO_EDITABLE_PERSONALIZADO_NO_VALIDADO`, `changed_count=14` nativos del usuario, T3 intacta, `reopen_error=null`, **84 shape keys** al reabrir, `morphs_unchanged_from_requested=true`, GLB reimportado con **84** claves. En el estado principal actual ambas nuevas están a0.0 (no cambian el cuerpo del usuario). Candidato `.blend` SHA `9725ecb5…f63e` y `.glb` SHA `25f5f679…6637`; render actual `c910e7ae…113f`; export `EXPORT_RESULTADO_T3.json` SHA `71b46ae6…eb51`, exportado03:52:47, estado/hashes coinciden. Estado principal `EDITOR_TAMANO_STATE.json` SHA `851f2b58…a01`; manifiesto principal `EDITOR_APPLY_STATE.json` SHA `9aecfe13…b719`.
- [x] EI-7: prueba aislada real con `--samples 2` en `build/prueba_escala_independiente/`: **positivo** baseline nativo +0,80 en ambas escalas nuevas (`MANIFIESTO_ESCALA_POSITIVA.json` SHA `f677ee3b…ccdc`, changed_count2, renders before/after distintos, GLB84, source unchanged); **negativo+forma** −0,60 en ambas escalas y forma +0,15 (`MANIFIESTO_ESCALA_NEGATIVA_FORMA.json` SHA `eedbc70f…12f8`, changed_count4). Vistas frontal y trasera revisadas: aumento y reducción suaves, sin las bandas del primer intento. La forma también se mueve por separado. No hay validación estética/anatómica ni promesa de rango seguro: son dosis de prueba experimentales. Hoja comparativa frente/espalda del positivo: `docs/media/ui/20261225_escala_independiente_busto_gluteos.png` SHA `606976ed…7632`.
- [x] EI-8: app recompilada tras corregir el glifo menos no soportado por la fuente (se usa guion ASCII en las etiquetas nuevas); `dist/AvatarTrainingSuite.exe` SHA `c95a522e90bfc5cb75aa8075a6829b6fab564228926a78f99c127f96dc4af6f3`,772279 bytes; backup `build/AvatarTrainingSuite_pre_escalas_independientes_20261224.exe` SHA `90f71e30…e44c`. Selftest **OK,54 fotogramas**. `UI_MODULES_STATUS.txt` regenerado448 campos. CUA nativo de arrastre/click sigue inoperativo; persistencia con hook de preview y render/aplicación con Blender CLI; no se atribuye prueba de punta a punta por CUA. T3 NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233.

## Resultado y decisión

- **Porcentaje técnico verificado:**8/8 (100%) en el núcleo de modelo/persistencia/render. **Puerta de producto nativo:** `PROTOTIPO_EXTERNO_NO_INTEGRADO / NO_SUFICIENTE_PRODUCTO` para declarar validación de uso, porque el arrastre/clic real CUA no pudo ejercitarse; la app y la persistencia sí están compiladas y probadas con preview.
- **Entregado:** dos claves nuevas independientes de escala radial local (busto y glúteos) en la copia candidata y en su GLB; rango bidireccional; forma existente separada y aditiva; sliders firmados guardados; quinta página y submenú; estado principal actualizado a41 claves sin cambiar los valores nativos del usuario.
- **Límites:** los nuevos morphs son derivados experimentales del candidato, no de la T3 fuente ni validados por R1–R6. La forma heredada (`measure-bust-circ-incr`, `buttocks-volume-incr`) sigue siendo la definición nativa; no se recalibraron las dosis estéticas ni el optimizador de imagen, que continúa gobernando sólo sus14 claves.

## Registro de alcance

- `PRODUCTO`: edición del cuerpo del candidato T3 y sliders; no modifica la fuente canónica ni abre gates de aprobación.

---
**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.
