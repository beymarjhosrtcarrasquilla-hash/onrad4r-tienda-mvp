# ON RAD4R — Catálogo Web MVP & Kit de Lanzamiento (Cali)

Proyecto privado de trabajo para **ON RAD4R** (`ON RAD4R · RAD4R · RAD · 4R`), basado en el estudio de mercado y brief `Estudio_Mercado_y_Brief_Tienda_Ropa_DTF_Cali_Antigravity` y los costos mayoristas de **Bocatto Básicos S.A.S (2026)** en Cali.

## Estructura del paquete
- `index.html`, `styles.css`, `config.js`, `app.js`: Tienda web mobile-first Cyberpunk/Dark (`#090612`, `#150E26`, `#A855F7`) con catálogo modular de 2 capas (13 diseños en Anime, Música/Rap y Urbano + selector de 4 bases Bocatto, corte Hombre/Dama, guía de tallas en cm, simulador de color, carrito con envío gratis desde 2 prendas y checkout WhatsApp).
- `on_rad4r_catalogo_mvp.html`: Versión autocontenida en un solo archivo para pruebas rápidas sin servidor.
- `media/carta_precios/`: Carta oficial de precios en formato Story (`1080×1920`) y Feed (`1080×1350`).
- `media/historias/`: Secuencia de 5 historias (`1080×1920`) con paletas e iluminación diferenciadas para retención (Piel Durazno, Básica 190 g, Oversize 280 g, 100% Algodón 310 g y Cómo Pedir + Envío Gratis).
- `assets/artes/`: Incluye los 8 artes limpios curados de Drive + 4 nuevos artes generados (`Música/Rap` y `Sencillo` pecho) + arte tipográfico `sencillo_barras_cali.png`.

## Configurar WhatsApp comercial cuando actives tu SIM/eSIM
1. En `config.js`, edita `whatsappNumber: "573XXXXXXXXX"` (código país `57` + los 10 dígitos sin `+` ni espacios), **o**
2. En el panel privado **Kit Historias & Config** dentro de la web, guarda el número temporalmente en el navegador (`localStorage`).
