# Detalles de piel por píxel horneados en la malla MPFB 10x

> **ADVERTENCIA — ESTADO NO VÁLIDO / NO APROBADO (añadido 2026-12-21).**
> Este documento conserva el historial de pruebas, pero la escena
> `assets/blender/mpfb_base10_detalles_uv.blend` y la textura
> `assets/textures/mpfb_base10_detalles_baked.png` no cumplen la instrucción del
> usuario: se hicieron sobre una malla en otra pose, con recortes, ajustes de
> color, realces, máscaras y selección propia de marcas. No son copia fiel ni
> estado final. La norma obligatoria está en
> [`PROTOCOLO_COPIA_REFERENCIAS.md`](PROTOCOLO_COPIA_REFERENCIAS.md). No reutilizar
> estas escenas como prueba de que la referencia quedó copiada.

Fecha: 2026-12-21. Archivo final: `assets/blender/mpfb_base10_detalles_uv.blend`.
Textura: `assets/textures/mpfb_base10_detalles_baked.png` (2048×2048 RGB).

## Qué se hizo

1. Se partió de la referencia sin ropa 04 (frontal).
2. Se extrajeron **solo islas interiores de detalle**: areola/pezón izquierdo y derecho y ombligo. No se incluyó el contorno del busto, su sombra perimetral, el pelo ni el fondo; esa era la causa del eco/doble contorno.
3. Para que no apareciera una segunda areola desplazada, las islas se alinearon localmente a los propios pezones y ombligo de la malla MPFB 10x (no solo por hombros/cadera).
4. El color del detalle se igualó a la **textura difusa original** de MPFB (no al render iluminado), con orden BGR correcto. El primer intento produjo manchas azules por intercambio R/B; corregido.
5. Se creó una capa UV temporal `ProjUV` (proyección de la cámara frontal) para muestrear las islas; se horneó con Cycles tipo EMIT sobre el UVMap original de la malla a 2048×2048.
6. El material final usa solo `UVMap` original y la textura horneada; ya no usa `Texture Coordinate: Window` ni coordenadas de pantalla. Por eso el detalle rota con la malla.

## Verificación

- Render frontal: `docs/media/3d/mpfb_detalles_baked_front.png`.
- Render girado 32°: `docs/media/3d/mpfb_detalles_baked_threequarter.png`.
  Ahí las areolas/pezones y el ombligo permanecen en su lugar del cuerpo; no hay
  una segunda imagen fantasma ni halo de contorno.
- El blend guardado está en la cámara frontal con el UVMap activo.

## Alcance real

- Horneado en la malla: color/detalle de areolas, pezones y ombligo desde píxeles
  de la referencia 04.
- No horneado: contorno del busto, sombras de abdomen, color uniforme de toda la
  piel, marcas de luz, orejas élficas, rostro, pelo, peinado ni accesorios. Esos
  detalles no están en la superficie UV de esta malla o necesitan geometría/otro
  asset; forzar su proyección produce precisamente el eco y las manchas que se
  eliminaron.
- Solo está horneado el nivel 10x. No se aplicó aún a 6x, 8x ni 12x.


## Corrección de aspecto global

El primer material final creado para la bake era un Principled BSDF nuevo, lo que
sustituía el shader completo de MPFB (SSS, brillo y respuesta de piel): el cuerpo
entero se veía más pálido y plano aunque los detalles estuvieran horneados.
Se corrigió conservando el material/grupo original de MPFB y reemplazando
únicamente su nodo `DiffuseTexture` por la textura horneada. Así el resto del
personaje conserva su piel original y la bake solo aporta los píxeles de detalle.

Se probó también una transferencia más ancha de interior de torso
(`docs/media/3d/mpfb_piel_wide_test.png`), pero quedó demasiado tenue y con
bandas tenues de UV; no se usó como textura final. La textura final horneada
contiene las islas de areola/pezón y ombligo; no pretende contener todavía toda
la información de la referencia 2D.


## Prueba de detección automática de todas las marcas (descartada)

Se intentó no usar zonas definidas a mano. Sobre la referencia localmente alineada
se calculó desviación local de color + contraste de luminancia y se detectaron
automáticamente **22 componentes** en toda la piel interior erosionada
(`docs/media/3d/mpfb_marcas_auto_detectadas.png` y
`docs/references/elfa_04_marcas_auto.json`). Para excluir líneas de contorno se
filtraron componentes por compacidad (área≥30, aspecto≤2.6, relleno≥0.25), quedaron
14 (`elfa_04_marcas_auto_filtrado.json`) y se hornearon en una prueba.

Resultado: aparecieron falsos detalles en clavícula, centro del pecho, costados de
cintura y cadera. Esos componentes eran **bordes de sombra de la postura sentada y
del pelo**, no marcas de piel; el detector automático no puede distinguirlos por
color porque la referencia y la malla no coinciden en geometría. La prueba se
descartó y se restauró la bake limpia de areola/pezón y ombligo. El render final
actual es el limpio verificado arriba.

Conclusión: pedir «todos los píxeles sin zonas» sobre una malla en otra pose no es
posible sin deformar antes la malla para que coincida con la referencia. Cualquier
detector automático confundirá contornos y sombras con marcas. La siguiente vía
real es rig+pose por referencia+proyección multicámara; mientras la geometría no
coincida, solo son transferibles detalles interiores cuya posición pueda anclarse.


## Intento de transferir toda la zona del abdomen/cadera (descartado)

Tras la corrección señalada, se intentó transferir completa la región interna del
abdomen, cintura, caderas y pubis de la referencia 04, con realce de contraste
local y sin limitarla a islas. El render de prueba (`docs/media/3d/mpfb_piel_torso_test.png`)
mostró doble ombligo/pliegues y bandas blancas: la posición 2D de los pliegues no
coincide con la topología de la malla en A-pose. No se horneó ni se guardó como
material final; la escena final limpia sigue siendo la de islas de areola/pezón y
ombligo. Es una limitación geométrica, no un filtro que falte ajustar.


## Versión final aplicada: torso completo, sin filtros selectivos

Siguiendo la indicación del usuario de no decidir qué marcas conservar, la textura
final ya no usa solo tres islas. Se proyectó la **región interior completa** de
pecho bajo, abdomen, cintura, caderas y pubis desde la referencia 04, con el
alineamiento global de hombros/cadera y los píxeles originales de la referencia
(igualados a la textura difusa de MPFB; sin realces de contraste, sin detector de
marcas y sin quitar pliegues). Únicamente se recentraron localmente las dos
areolas/pezones (pocos píxeles) para que no apareciera un segundo pezón; el resto
siguió la proyección global tal cual.

La textura resultante se horneó a 2048×2048 sobre el UVMap y se sustituyó solo la
difusa del material original de MPFB (SSS/rugosidad conservados).
Los renders finales son:
- `docs/media/3d/mpfb_detalles_baked_front.png`
- `docs/media/3d/mpfb_detalles_baked_threequarter.png`

Se ve el abdomen con el ombligo, las líneas verticales del abdomen, el modelado de
caderas y el sombreado púbico de la referencia; la vista girada conserva los
detalles sobre la malla. Queda un leve límite horizontal en el alto de los muslos
donde termina la región proyectada. Las pruebas anteriores (islas mínimas, bandas
blancas, contraste realzado y detección automática) quedan como antecedentes
descartados; esta es la versión activa del blend y de la textura.
