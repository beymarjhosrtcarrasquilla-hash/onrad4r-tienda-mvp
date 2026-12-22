---
name: onrad4r-drop-factory
description: Fábrica oficial de drops y diseños para ON RAD4R. Úsala cuando Beymar envíe una idea, tema o imágenes de referencia para crear 1 o varios diseños listos para catálogo, Ropero 3D, Portal Admin y Redes (Feed 4:5 + Historias 9:16) consumiendo máximo 1 llamada de IA por diseño.
---

# ON RAD4R — Drop Factory (Flujo Oficial 1-Llamada IA + Ensamblaje 0-Cuota)

Cuando Beymar pida crear uno o varios diseños (o un álbum completo) a partir de una idea o imágenes de referencia, ejecuta este pipeline completo en `C:\Users\beyma\Projects\onrad4r-tienda-mvp` sin pedir pasos intermedios innecesarios.

## Reglas Innegociables
1. **Leer siempre** `GEMINI.md` y `DIRECCION_ARTE_ON_RAD4R.md` del repositorio.
2. **Cero texto inventado de marca en la prenda:** NUNCA agregar fechas/años inventados (`1998`, `2026`), `CALI // LAB`, `ARCHIVE`, `EDITION` ni nombres de proveedores (`Positex`, `Bocatto`, `Catálogo WA`).
3. **Presencia de marca en la prenda (PROHIBIDO EN PECHO):** **NUNCA** poner el logo `ON RAD4R` en el pecho delantero de la camiseta. En diseños de espalda protagonista (`frontMain: false`), el pecho lleva SIEMPRE un **ícono o detalle pequeño complementario temático** referente al arte de la espalda. La marca `ON RAD4R` va a lo mucho **pequeñita abajo en la espalda** (dobladillo trasero) o nuca exterior según convenga al diseño. Todo el resto pertenece **100% al universo/concepto** solicitado (corrigiendo cualquier error ortográfico de las referencias).
4. **Cuidado de cuota IA:** **máximo 1 llamada a `image-generator` por diseño** (solo el arte héroe principal). Todo lo demás (capas complementarias, flat-lay `9:16`, Feed `4:5` y Historia `9:16` Poster-Backdrop) se ensambla en local con **0 cuota IA**.
5. **Doble Layout Frente ↔ Espalda (automático en `render_feed_poster.py` y `assemble_drop.py`, con logo `ON RAD4R` a `88px` en `top-right`):**
   - `frontMain: false` (enfoque Espalda) → Frente atrás (arriba-izquierda) + **Espalda protagonista adelante** (abajo-derecha).
   - `frontMain: true` (enfoque Frente) → Espalda atrás (arriba-derecha) + **Frente protagonista adelante** (abajo-izquierda/centro, 100% destapado).
6. **Entorno Windows:** PowerShell 5.1 sin `&&`; Python `C:\Python315\python.exe` con Pillow puro (**NO usar `numpy`**); nunca usar Chrome headless sobre WebGL.

---

## Modo Ejecución Directa (`ON_RAD4R_BRIEF`)
Si Beymar pega uno o varios bloques `---ON_RAD4R_BRIEF---` estructurados previamente con Gemini:
- **NO deliberes ni repitas lluvia de ideas:** valida rápidamente que no haya fechas/textos de marca prohibidos ni typos, asigna los siguientes `code` disponibles en `propuestas.json`, y ejecuta directamente los Pasos 2 → 6 (1 sola llamada a `image-generator` sin reintentos por diseño + ensamblaje local 0-cuota + verificación visual + `git push origin main`).

---

## Paso a Paso de Ejecución

### Paso 1 — Investigación Web y Briefing Creativo
- **Investiga referencias reales en la web (`search_web`)** sobre el personaje, serie, manga o temática antes de diseñar (símbolos canónicos, kanjis correctos, frases reales, paletas y tendencias de streetwear), para enriquecer el diseño y evitar inventar datos o errores de lore/ortografía.
- Por cada pieza nueva (asignando el siguiente `code` libre en `propuestas.json`, ej. `29`, `30`, ...):
  - Define: `id` (slug), `titulo`, `edition` (`anime | urbano | pop`), `tipo_estampado` (`full | sencillo`), `frontMain` (`true | false`), `defaultBase` (`oversize_250 | clasica_200 | boxy_250 | oversize_esencial | heavy_310`), `curatedColors` (3–4 colores reales de alto contraste) y la paleta editorial de 2–3 tintas.
  - Decide si el diseño lleva narrativa multi-zona (`frontLayers` o `backLayers`) o enfoque minimalista/Sencillo limpio.

### Paso 2 — Arte Héroe (1 sola llamada IA por diseño)
- Invoca `image-generator` pidiendo **únicamente la ilustración DTF aislada** sobre fondo sólido uniforme de alto contraste (negro `#000000` si el diseño es para tela oscura; blanco `#FFFFFF` si es para tela clara) sin camiseta, sin maniquí y sin texto de marca. **Indica explícitamente al subagente que haga exactamente 1 generación y NO haga reintentos** para ahorrar cuota.
- Recorta el fondo a PNG RGBA transparente nítido en `assets/artes_web/arte_<code_slug>.png` mediante script local Pillow (flood-fill exterior + limpieza de bordes + recorte `getbbox()`).
- Si la marca va en el dobladillo del arte héroe (ej. `frontMain: false`), estampa en local un `assets/logos/isotipo_radar.png` pequeño (~52–56px) en el color acento.

### Paso 3 — Capas Complementarias Vectoriales (0 Cuota IA)
- Genera los PNG transparentes complementarios (`front_<code_slug>.png`, `hem_<code_slug>.png` o `back_<code_slug>.png`) en `assets/artes_frente/` con HTML/SVG + Chrome headless (`--default-background-color=00000000`, ver `scripts/render_aux_layers.py`).
- Todo el texto/símbolos deben pertenecer 100% al universo del diseño; si `frontMain: true`, incluye el pequeño `isotipo_radar.png` en la capa trasera de nuca.

### Paso 4 — Ensamblaje Local 0-Cuota (Catálogo + Redes)
1. **Flat-lay 9:16 oficial (`1080×1920`):**
   ```powershell
   C:\Python315\python.exe scripts\assemble_drop.py --color "<ColorPrincipal>" [--front-main] --main-art "assets/artes_web/<arte>.png" --front-layers '<JSON>' --back-layers '<JSON>' --title "<TITULO CORTO>" --out-flat "assets/flatlays/flat_<code_slug>.jpg"
   ```
2. **Post Feed 4:5 (`1080×1350`) + Historia 9:16 (`1080×1920` zonas seguras IG) estilo Poster-Backdrop** (logo completo ON RAD4R arriba-derecha por defecto):
   ```powershell
   C:\Python315\python.exe scripts\render_feed_poster.py --color "<ColorPrincipal>" [--front-main] --main-art "assets/artes_web/<arte>.png" --bg-mode art --bg-color "#111116" --accent "#7C3AED" --logo-pos top-right --aspect feed --out "assets/redes/feed_<code_slug>.jpg"
   C:\Python315\python.exe scripts\render_feed_poster.py --color "<ColorPrincipal>" [--front-main] --main-art "assets/artes_web/<arte>.png" --bg-mode art --bg-color "#111116" --accent "#7C3AED" --logo-pos top-right --aspect story --out "assets/redes/story_poster_<code_slug>.jpg"
   ```
   *(Usa `subprocess.run` desde Python si pasas JSON complejos en PowerShell 5.1 para evitar pérdida de comillas).*

### Paso 5 — Integración en Bandeja Admin y Ropero 3D
- Agrega las nuevas entradas al inicio del arreglo `propuestas` en `propuestas.json` usando **el estilo Poster-Backdrop (diseño como fondo) tanto para portada como para historia**:
  - `previewUrl`: `./assets/redes/feed_<code_slug>.jpg` (`4:5` Poster-Backdrop con logo `ON RAD4R` arriba-derecha — portada oficial de catálogo en la app y admin)
  - `promoUrl`: `./assets/redes/story_poster_<code_slug>.jpg` (`9:16` Poster-Backdrop con zonas seguras IG)
  - `artUrl`: `./assets/artes_web/arte_<code_slug>.png`, más `frontMain`, `frontLayers` / `backLayers` y `curatedColors`.
- **Inspección visual obligatoria** con `read_file` de cada `arte_*.png`, `flat_*.jpg`, `feed_*.jpg` y `story_poster_*.jpg` antes de commitear.
- Verifica con PowerShell que el JSON sea válido y existan 100% de los archivos referenciados.

### Paso 6 — Entrega a Beymar
- Copia las vistas generadas al directorio de artefactos y preséntalas en un artefacto Markdown con carrusel + enlaces directos al Portal Admin (`admin.html`) y al Ropero 3D (`vitrina3d_embed.html?embed=1&proposal=<id>&cam=mannequin`).
- Haz `git add`, `git commit` y `git push origin main`.
