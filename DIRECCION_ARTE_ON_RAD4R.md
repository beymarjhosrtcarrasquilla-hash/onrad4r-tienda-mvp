# Biblia de Dirección de Arte — ON RAD4R

Estándar creativo permanente para **drops, ediciones especiales y álbumes completos** de ON RAD4R. Todo diseño propuesto o aprobado debe cumplir estas reglas antes de entrar al catálogo público, al Ropero 3D o a redes sociales.

---

## 1. Regla de Oro de Marca en la Prenda (Estricta)
- **Prohibido inventar datos de relleno de marca en la prenda:** NUNCA agregar fechas/años inventados (ej. `1998`), sellos de laboratorio (`CALI // LAB`), ni encabezados artificiales de colección/archivo (`SPECIMEN // ARCHIVE 04`, `EDITION`).
- **Única presencia de la marca en la prenda:** solo un **logo pequeño de ON RAD4R** (`assets/logos/isotipo_radar.png`, `logo_negativo.png` o `logo_negro.png` en escala discreta) adaptado a cada diseño en una ubicación estratégica:
  - **Dobladillo trasero centrado** (ej. debajo del marco principal, en el color acento del arte).
  - **Nuca exterior** (espina alta debajo del cuello, ideal cuando el arte protagonista va al frente).
  - **Borde de manga** (sello sutil en corte oversize/boxy).
  - **Esquina inferior del dobladillo delantero** (micro-etiqueta discreta cuando el universo no usa sello propio).
- **Todo lo demás en la prenda** pertenece **100% al universo/concepto del diseño**: referencias fieles al personaje o tema, íconos, símbolos, numeración propia del lore, kanji/tipografía temática y micro-frases del mismo universo.

## 2. Narrativa Multi-Zona (Obligatoria en Ediciones Full)
Prohibido limitarse a *"logo genérico en pecho + dibujo centrado en espalda"*. Cada prenda Full construye un **diálogo visual** entre zonas que se descubren al girar la camiseta en el Ropero 3D:

| Rol de la Prenda | Zona Protagonista | Zonas Complementarias |
| --- | --- | --- |
| **Back-Print Editorial** *(ej. Rei Ayanami, Luffy Gear 5, Kuma 04)* | Espalda completa con marco arquitectónico, ilustración grabada/manga y tipografía vertical u oversized. | **Centro pecho:** caja técnica o frase fiel al universo. **Dobladillo inferior:** sello temático/kanji del mismo concepto. **Dobladillo trasero:** pequeño `isotipo_radar.png` en color acento. |
| **Front-Print Editorial** *(ej. Apex 98)* | Frente protagonista asimétrico de impacto (tipografía brutalista, halftone desgastado, gráfica técnica). | **Espalda alta / columna:** tira vertical minimalista con trazos/símbolos del mismo universo + pequeño `isotipo_radar.png` en nuca exterior. |
| **Edición Minimal / Sencillo** *(referencia estilo manga limpio)* | Pecho izquierdo o centro pecho con detalle quirúrgico de alto impacto (2–3 kanjis verticales, micro-símbolo bajo el cuello o mini recuadro manga). | Opcional: composición asimétrica limpia en esquina inferior de espalda o micro-isotipo ON RAD4R en nuca/manga. Pensado para escalar tanto a camiseta como a hoodie. |

## 3. Coherencia Frente / Espalda (Flat-lay ↔ Ropero 3D)
- Si `frontMain: false`: en el flat-lay 9:16 va **FRENTE atrás** (arriba-izquierda, cuello escotado) y **ESPALDA adelante** (abajo-derecha, cuello alto).
- Si `frontMain: true`: en el flat-lay 9:16 va **ESPALDA atrás** (arriba-izquierda, cuello alto) y **FRENTE adelante** (abajo-derecha, cuello escotado).
- `scripts/assemble_drop.py` aplica esta regla automáticamente para que catálogo simple y Ropero 3D coincidan 100%.

## 4. Paletas Editoriales (2–3 Tintas, Cero Clipart / Arcoíris)
- Evitar degradados neón arcoíris genéricos y escudos simétricos tipo plantilla stock.
- Regla de paleta: **Color de tela lavada** + **Tinta base** (blanco hueso `#EFECE6`, crema `#EFE8D8` o grafito `#2B2E36`) + **1 acento quirúrgico** (carmesí editorial `#D92338`, oro envejecido `#C9A45A`, rojo pista `#D93829` o micro-destello cian `#22D3EE`).
- Acabado obligatorio: **textura serigráfica / halftone / grabado / tinta mate** que se integre con el gramaje del algodón peruano.

## 5. Banco de Bases Limpias y Pipeline 0-Cuota
Para cuidar la cuota de IA (máximo **1 llamada IA por diseño nuevo**, únicamente la ilustración héroe), todo lo demás se ensambla en local con **0 cuota**:
1. **Bases limpias reutilizables (`assets/bases/`):**
   - `flatlay_bg_concrete_9x16.jpg` (`1080×1920`, concreto gris neutro sin logos).
   - `flatlay_shirt_front_blank.png` (RGBA maestra gris, cuello escotado real).
   - `flatlay_shirt_back_blank.png` (RGBA maestra gris, cuello alto real).
2. **Piezas complementarias vectoriales (`scripts/render_aux_layers.py`):** HTML/SVG → PNG RGBA transparente via Chrome headless en `assets/artes_frente/`.
3. **Flat-lay 9:16 integrado (`scripts/assemble_drop.py`):** tiñe las bases a cualquier color real, apila frente/espalda según `frontMain`, modula tintas sobre pliegues y estampa `assets/logos/logo_negro.png` oficial.
4. **Posts Redes estilo Poster-Backdrop (`scripts/render_feed_poster.py`):** usa por defecto el arte principal ampliado de fondo (o `--bg-mode custom`), 2 vistas de la camiseta con sombra profunda y el **logo completo horizontal ON RAD4R** arriba-derecha (`--logo-pos top-right`). Genera tanto **Feed 4:5 (`--aspect feed`, `1080×1350`)** como **Historia 9:16 (`--aspect story`, `1080×1920` con zonas seguras IG)** en `assets/redes/`.
5. **Historia oficial `1080×1920` Dual-Look (`scripts/render_drop_story.py`):** genera `assets/redes/promo_*.jpg` y `media/historias/historia_*.png` con precios vigentes 100% Algodón Peruano (sin mencionar proveedores).
6. **Integración viva en Ropero 3D y Admin (`propuestas.json`):** `frontMain`, `frontLayers`, `backLayers`, `curatedColors` para revisar girando el maniquí 360° antes de aprobar.
