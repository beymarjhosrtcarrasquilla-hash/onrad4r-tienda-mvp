# Biblia de Dirección de Arte — ON RAD4R

Estándar creativo permanente para **drops, ediciones especiales y álbumes completos** de ON RAD4R. Todo diseño propuesto o aprobado debe cumplir estas reglas antes de entrar al catálogo público, al Ropero 3D o a redes sociales.

---

## 1. Regla de Oro de Marca (Cero Branding Invasivo)
- **`ON RAD4R` / `RAD4R` NUNCA es el titular gigante del estampado.**
- La marca vive como **micro-firma editorial**:
  - Firma diminuta en dobladillo trasero (`RAD4R`), etiqueta técnica de colección o sello sutil en nuca.
- El protagonista siempre es el **universo narrativo** de la prenda (personaje, atmósfera, grabado, motorsport, tipografía de culto, simbolismo cultural).

## 2. Narrativa Multi-Zona (Obligatoria en Ediciones Full)
Prohibido limitarse a *"logo genérico en pecho + dibujo centrado en espalda"*. Cada prenda Full construye un **diálogo visual** entre zonas que se descubren al girar la camiseta en el Ropero 3D:

| Rol de la Prenda | Zona Protagonista | Zonas Complementarias |
| --- | --- | --- |
| **Back-Print Editorial** *(ej. Rei Ayanami, Luffy Gear 5, Kuma 04)* | Espalda completa con marco arquitectónico, ilustración grabada/manga y tipografía vertical u oversized. | **Centro pecho:** caja técnica de línea fina o palabra clave del concepto. **Dobladillo inferior:** sello Hanko / etiqueta vertical numerada. **Nuca / Dobladillo espalda:** micro-firma `RAD4R`. |
| **Front-Print Editorial** *(ej. Apex 98)* | Frente protagonista asimétrico de impacto (tipografía brutalista, halftone desgastado, gráfica técnica). | **Espalda alta / columna:** tira vertical minimalista con coordenadas, curvas o código de serie + micro-firma `RAD4R`. |
| **Edición Minimal / Sencillo** | Pecho izquierdo o centro pecho con sello curado de alto diseño. | Opcional: micro-sello en nuca o manga si cabe en el mismo pase DTF. |

## 3. Paletas Editoriales (2–3 Tintas, Cero Clipart / Arcoíris)
- Evitar degradados neón arcoíris genéricos y escudos simétricos tipo plantilla stock.
- Regla de paleta: **Color de tela lavada** + **Tinta base** (blanco hueso `#EFECE6`, crema `#EFE8D8` o grafito `#2B2E36`) + **1 acento quirúrgico** (carmesí editorial `#D92338`, oro envejecido `#C9A45A`, rojo pista `#D93829` o micro-destello cian `#22D3EE`).
- Acabado obligatorio: **textura serigráfica / halftone / grabado / tinta mate** que se integre con el gramaje del algodón peruano.

## 4. Construcción de Álbumes y Universos
Cuando se solicite un álbum o drop alrededor de una idea/referencia:
1. Definir el **concepto matriz** (paleta compartida, tipografía, numeración `01..0N`, códigos técnicos).
2. Variar la **composición y ubicación del estampado** entre piezas del mismo álbum (no repetir el mismo recuadro en todas).
3. Asignar **colores curados reales** por contraste óptimo (ej. tintas hueso/carmesí sobre negro/gris carbón; tintas oro/crema sobre verde botella/negro).

## 5. Paquete Oficial de Entregables por Diseño
1. **Artes DTF PNG RGBA transparentes** (sin fondo, listos para estampado y 3D):
   - Arte principal en `assets/artes_web/`
   - Piezas complementarias (`front_*`, `hem_*`, `back_*`) en `assets/artes_frente/`
2. **Flat-lay 9:16 integrado** en `assets/flatlays/` sobre concreto/papel gris texturizado de borde a borde (estilo `flat_02_rei_ayanami.jpg` y `flat_07_sakura_flores.jpg`), **sin recuadros pegados**, mostrando frente + espalda + `logo_negro.png` oficial + etiqueta de edición.
3. **Foto limpia en modelo** en `assets/models/` (cero texto quemado en la foto).
4. **Historia oficial `1080×1920` Dual-Look** en `assets/redes/` y `media/historias/` generada por `scripts/render_drop_story.py` (formato `02_plantilla_dual_look_oni.png`, `ZOOM ARTE DTF` y precios 100% Algodón Peruano).
5. **Integración viva en el Ropero 3D y Admin** (`propuestas.json` con `frontMain`, `frontLayers`, `backLayers`, `curatedColors`) para revisar girando el maniquí 360° antes de aprobar.
