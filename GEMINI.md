# ON RAD4R — Cerebro Persistente del Proyecto

> Lee este archivo y [`DIRECCION_ARTE_ON_RAD4R.md`](./DIRECCION_ARTE_ON_RAD4R.md) antes de proponer cambios, diseños o despliegues.

## 1. Arquitectura y URLs en Vivo
- **Repo local:** `C:\Users\beyma\Projects\onrad4r-tienda-mvp` (rama `main`, deploy automático en GitHub Pages)
- **Tienda pública:** `https://beymarjhosrtcarrasquilla-hash.github.io/onrad4r-tienda-mvp/`
- **Portal Admin:** `https://beymarjhosrtcarrasquilla-hash.github.io/onrad4r-tienda-mvp/admin.html`
- **Firebase:** proyecto `onrad4r-tienda-cali` (Cloud Firestore + Google Auth restringido a `beymarjhosrtcarrasquilla@gmail.com`)
- **Archivos clave:**
  - Configuración y catálogo público: `config.js`, `app.js`, `index.html` (sin costos ni proveedores; `privatePreviewMode: false`)
  - Datos internos de proveedores/costos (solo Admin): `admin-config.js`
  - Sincronización en vivo: `firebase-sync.js`, `admin.html`, `propuestas.json`, `firestore.rules` (incluye `siteConfig` y `customers`)
  - Motores 3D WebGL: `vitrina3d_embed.html` (Ropero 3D), `editor3d_embed.html` (Editor 3D), `studio3d.html`
  - Maniquíes 3D: `assets/mannequins/` (`m03`, `f03`, `shirt_f03_native`, máscaras `*_ao.png`)
  - Prototipos archivados: `_archive_dev/` (no publicar en raíz)

## 2. Carta de Precios y Proveedores (Uso Interno)
> **REGLA ESTRICTA DE UI:** El cliente NUNCA ve nombres de proveedores (`Positex`, `Bocatto`, `Catálogo WA`) en la web, historias ni mockups.

| id | Nombre UI | Sencilla | Full | Proveedor Interno | Estado |
| --- | --- | ---: | ---: | --- | --- |
| `oversize_esencial` | Oversize Esencial | `$43.000` | `$49.000` | Positex 801191 (`$22.220`, MOQ 6) | Activa |
| `clasica_250` | Clásica Regular | `$49.000` | `$58.000` | Aritex 804462 / Bocatto Dama (`$27.900`, MOQ 6) | Activa |
| `oversize_250` | Oversize 230g | `$51.000` | `$59.000` | Aritex 804310 (`$27.600`, MOQ 6, 100% Algodón) | Activa |
| `boxy_250` | Boxy Fit 250g | `$62.000` | `$75.000` | Urbantex Boxy 250g (`$38.000`, MOQ 4) | Activa |
| `heavy_310` | Heavyweight 310g | `$80.000` | `$90.000` | Urbantex 310g (`$48.000`, MOQ 4) | Activa |
| `acid_wash_250` | Acid Wash 250g | `$95.000` | `$105.000` | Urbantex Acid Wash 250g (`$56.000`, MOQ 4) | `active: false` |

**Referencias futuras investigadas (pendientes de integrar):**
- Hoodies: Positex Saco París `801293` (`$55k` detal / `$44k` mayor 6+) y Buso Gabriela `801217` (`$41.25k` / `$33k`).
- Crop Top Dama: Positex Crop Top Peruano `801367` (`$30.25k` detal / `$24.2k` mayor 6+).

## 3. Reglas de Dirección de Arte y Marca en Prenda
Ver detalle completo en [`DIRECCION_ARTE_ON_RAD4R.md`](./DIRECCION_ARTE_ON_RAD4R.md).
- Estética de la tienda: **Obsidian & Bone 60/30/10** + flujo `#config-modal` de exactamente 4 pasos.
- **Prohibido en la prenda:** fechas/años inventados (`1998`), `CALI // LAB`, `SPECIMEN // ARCHIVE 04`, `EDITION` o rellenos de marca.
- **PROHIBIDO el logo `ON RAD4R` en el pecho delantero:** jamás poner `logo_negativo.png` / `logo_negro.png` / `isotipo_radar.png` en el pecho. A lo mucho, la marca va **pequeñita abajo en la espalda** (dobladillo trasero) según convenga al diseño.
- **Frente / Pecho obligatorio en diseños de espalda protagonista (`frontMain: false`):** SIEMPRE lleva un **ícono o detalle pequeño complementario temático** referente al arte de la espalda (que conecte atrás ↔ adelante; nunca logo de marca ni pecho genérico).
- **Todo lo demás en la prenda** debe salir 100% del universo/concepto del diseño (referencias, íconos, kanji/tipografía temática, micro-frases del lore).
- **Coherencia Frente ↔ Espalda:** `frontMain: false` pone **FRENTE atrás / ESPALDA adelante** en flat-lay y abre espalda en Ropero 3D; `frontMain: true` pone **ESPALDA atrás / FRENTE adelante** y abre frente en Ropero 3D.

## 4. Banco de Bases Limpias y Pipeline 0-Cuota
Para no agotar la cuota de `image-generator` (máximo **1 llamada IA por diseño nuevo**, solo la ilustración héroe):
- **Bases limpias (`assets/bases/`):**
  - `flatlay_bg_concrete_9x16.jpg` (`1080×1920`, concreto gris neutro sin logos)
  - `flatlay_shirt_front_blank.png` (RGBA maestra gris, cuello escotado real)
  - `flatlay_shirt_back_blank.png` (RGBA maestra gris, cuello alto real)
- **Logos oficiales (`assets/logos/`):** `isotipo_radar.png`, `logo_negro.png`, `logo_negativo.png`, `logo_lineal.png`, `logo_maestro.png`.
- **Scripts reutilizables (`scripts/`):**
  - `scripts/build_clean_bases.py` — regenera las 3 bases limpias desde `flat_01_valle_del_fin.jpg`.
  - `scripts/render_aux_layers.py` — genera PNG RGBA vectoriales (HTML/SVG → Chrome headless) en `assets/artes_frente/`.
  - `scripts/assemble_drop.py` — tiñe las camisetas maestras a cualquier color real, apila frente/espalda según `frontMain`, modula pliegues y estampa `logo_negro.png` (`1080×1920`, 0 cuota IA).
  - `scripts/render_feed_3d_master.py` — **ESTÁNDAR OFICIAL FEED 4:5 (`1080×1350`, 2× supersampling `2160×2700`):** usa bases 3D `assets/bases/studio3d_shirt_front_white.png` y `studio3d_shirt_back_white.png` (Opción 2 Heavyweight 300g), integración DTF mate real (`blend 0.45`, pliegues macro + micro-textura tejido + `UnsharpMask`), **SIN marca visible en el borde exterior de la prenda** (marca tonal/interna), fondo vívido del arte difuminado suave (`Color 1.26`, `Contrast 1.16`, `Brightness 0.68`, `GaussianBlur 5.0`), **logo horizontal original `ON RAD4R` centrado abajo SIN línea**, `front_only` para solo-frente y **cambio automático de lado** cuando el diseño frontal va a la derecha del espectador (ej. `Lain`).
  - `scripts/render_feed_poster.py` — generador legacy/alterno estilo Poster-Backdrop (`--logo-pos bottom-center`, `--bokeh`).
  - `scripts/render_drop_story.py` — genera historias oficiales `1080×1920` Dual-Look (`assets/redes/promo_*.jpg` y `media/historias/historia_*.png`).
  - **Estándar Historias Destacadas v4 (`story_info_01..04.jpg`):** Obsidian glassmorphism (`1080×1920`), retícula `[ 01 / 04 ]`..`[ 04 / 04 ]`, paleta monocroma + acento cian `#38BDF8` y glitch sutil cian/magenta matching portadas `PRECIOS`, `Bahnschrift`/`Segoe UI Black`/`Consolas`, `4 a 5 días hábiles`, `$59k/$69k` (`Oversize 230g` 100% algodón).
  - `scripts/clean_f03_mask.py` — regenera `assets/mannequins/f03_ao.png` libre de manchas desde `f03.bin`.

## 5. Reglas Técnicas del Entorno (Windows)
- Shell PowerShell 5.1: NO usar `&&` ni `||`; usar `; if ($LASTEXITCODE -eq 0) { ... }`.
- Python: `C:\Python315\python.exe` (Pillow 13.0.0). **NO importar `numpy`** (CPU sin soporte `X86_V2`).
- Chrome headless (`C:\Program Files\Google\Chrome\Application\chrome.exe`): usar solo para HTML estático (`--screenshot` / fondo transparente), **NUNCA** sobre páginas WebGL (`requestAnimationFrame` se cuelga).
- Cualquier modificación futura a `firestore.rules` debe delegarse al subagente `firestore-rules-author`.
- No ejecutar `-Recurse` sobre `C:\Users\beyma\Mi unidad\`.

## 6. Estado Vivo de Avance
| Área | Estado | Notas |
| --- | --- | --- |
| Carta de precios 5 bases + stock dinámico | ✅ En producción | `config.js`, `app.js`, `index.html` |
| Portal Admin + Firestore (`#4R-XXXX`, `siteConfig`, `customers`) | ✅ En producción | `admin.html` + `firebase-sync.js` + `firestore.rules` (CRM Clientes, Control Tienda, Pedidos compactos) |
| Blindaje público (`admin-config.js`, políticas, sin datos internos) | ✅ En producción | `config.js`, `index.html`, `_archive_dev/` |
| Ropero 3D (`Mis Diseños`, drawer expandible, flip, 360°) | ✅ En producción | `vitrina3d_embed.html` + `editor3d_embed.html` |
| Fix manchas maniquí mujer `f03` (máscara + shader + carga atómica) | ✅ Corregido | `f03_ao.png` + `realManFS`/`manFS` |
| Propuestas `#27`–`#30` (`Kuma 04`, `Apex 98`, `Looney Trío`, `Madness Skate`) | 🟡 Listas para aprobación | Multi-zona en `propuestas.json` + Feed 4:5 + Historias 9:16 |
| Skill automática `onrad4r-drop-factory` + puente Gemini | ✅ Activa | `.agents/skills/onrad4r-drop-factory/SKILL.md` + `PLANTILLA_GEMINI_CREATIVO.md` (`ON_RAD4R_BRIEF` directo) |
| Hoodies y Crop Top (Positex `801293`/`801217`/`801367`) | ⏳ Pendiente | Definir precios finales y siluetas al aprobar proveedor |
