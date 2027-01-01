# Catálogo de moda

Pantalla **2D → Catálogo de moda**. Usa mujer adulta MPFB con piel, ojos,
pestañas, cejas, pelo y prendas reales de MakeHuman (`makehuman_system_assets_cc0`).

Looks:

- **Traje sastre elegante**: blusa rayada, falda lápiz oliva, zapatos marrón.
- **Casual urbano**: camiseta azul, jean, zapatillas.
- **Conjunto fino**: top azul, short vaquero, botas negras.
- **Deportivo ligero**: top deportivo, leggings de compresión, zapatillas.

Cada tarjeta tiene nombre y descripción de piezas; el panel inferior muestra el
look seleccionado. Tallas S–XL son de muestra y los precios/stock quedan
explícitamente pendientes de conectar con la tienda: no se inventan precios.

Renderer: `tools/blender_mpfb_fashion.py` → `app/src/main/assets/anatomia/look_*.png`.
Hoja comparativa: `docs/media/catalogo_moda.png`.
Captura de la pantalla: `docs/media/catalogo_app.png`.

## Siguiente fase de producto

- conectar catálogo real (precio, SKU, variantes, stock);
- poses de moda con rig (manos, cadera, cabeza) y cámara editorial;
- cambio de tejido/color sin rehacer la malla;
- exportar fichas de catálogo y carrito/checkout.
