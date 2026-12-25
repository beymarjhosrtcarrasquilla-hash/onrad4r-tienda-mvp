#!/usr/bin/env python3
"""Extrae mini íconos complementarios temáticos para el pecho delantero (#31, #33-#37)
directamente desde los artes originales de Drop_03_Tanda1_ORIGINALES y assets/artes_web/.
Puro Python + Pillow (cero IA, cero numpy).
"""

from collections import deque
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = Path(r"C:\Users\beyma\Mi unidad\00_Trabajo_Activo\ON_RAD4R_Tienda\03_Insumos_Originales\Drop_03_Tanda1_ORIGINALES")
ARTES_WEB = ROOT / "assets" / "artes_web"


def crop_bbox(im: Image.Image, pad: int = 12) -> Image.Image:
    bbox = im.getbbox()
    if not bbox:
        return im
    x0, y0, x1, y1 = bbox
    return im.crop((max(0, x0 - pad), max(0, y0 - pad), min(im.width, x1 + pad), min(im.height, y1 + pad)))


def fit_icon(im: Image.Image, max_side: int = 720) -> Image.Image:
    im = crop_bbox(im, pad=12)
    w, h = im.size
    if max(w, h) != max_side:
        scale = max_side / float(max(w, h))
        im = im.resize((max(1, int(round(w * scale))), max(1, int(round(h * scale)))), Image.Resampling.LANCZOS)
    return im


def extract_31_front():
    """#31 Señal Nocturna: retícula radar central rojo/blanco/negro."""
    im = Image.open(ARTES_WEB / "arte_31_senal_nocturna_espalda.png").convert("RGBA")
    w, h = im.size
    # El radar circular está en el centro (aprox y: 0.21..0.75, x: 0.14..0.86)
    crop = im.crop((int(w * 0.14), int(h * 0.21), int(w * 0.86), int(h * 0.75)))
    out = fit_icon(crop, 680)
    out.save(ARTES_WEB / "front_31_senal_nocturna.png", "PNG", optimize=True)
    print(f"OK front_31_senal_nocturna.png -> {out.size}")


def keep_largest_components(im: Image.Image, min_area: int = 180) -> Image.Image:
    """Elimina motitas/ruido suelto pequeño conservando los componentes principales."""
    w, h = im.size
    px = im.load()
    visited = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if not visited[y][x] and px[x, y][3] > 20:
                comp = []
                q = deque([(x, y)])
                visited[y][x] = True
                while q:
                    cx, cy = q.popleft()
                    comp.append((cx, cy))
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nx, ny = cx + dx, cy + dy
                        if 0 <= nx < w and 0 <= ny < h and not visited[ny][nx] and px[nx, ny][3] > 20:
                            visited[ny][nx] = True
                            q.append((nx, ny))
                if len(comp) < min_area:
                    for cx, cy in comp:
                        px[cx, cy] = (0, 0, 0, 0)
    return im


def extract_33_front():
    """#33 Alma Tinta: cuerno derecho en tinta negra pura (sin pelo ni líneas sueltas)."""
    im = Image.open(ARTES_WEB / "arte_33_alma_tinta.png").convert("RGBA")
    w, h = im.size
    # Cuerno superior derecho aislado (x: 0.65..0.83, y: 0.045..0.195)
    crop = im.crop((int(w * 0.65), int(h * 0.045), int(w * 0.83), int(h * 0.195)))
    cw, ch = crop.size
    px = crop.load()
    # Desvanecer suavemente la base inferior del cuerno (último 14%)
    for y in range(int(ch * 0.86), ch):
        t = 1.0 - (y - ch * 0.86) / (ch * 0.14)
        for x in range(cw):
            r, g, b, a = px[x, y]
            if a > 0:
                px[x, y] = (r, g, b, max(0, int(round(a * t))))
    crop = keep_largest_components(crop, min_area=400)
    out = fit_icon(crop, 640)
    out.save(ARTES_WEB / "front_33_alma_tinta.png", "PNG", optimize=True)
    print(f"OK front_33_alma_tinta.png -> {out.size}")


def extract_34_front():
    """#34 Espíritu del Río: cabeza del dragón Haku con cuernos dorados y crin turquesa."""
    im = Image.open(ARTES_WEB / "arte_34_espiritu_rio.png").convert("RGBA")
    w, h = im.size
    # Cabeza del dragón + crin turquesa y cuernos (x: 0.34..0.64, y: 0.58..0.83)
    crop = im.crop((int(w * 0.34), int(h * 0.58), int(w * 0.64), int(h * 0.83)))
    cw, ch = crop.size
    px = crop.load()
    # Desvanecimiento suave en el borde superior del cuello para que no corte seco
    for y in range(int(ch * 0.16)):
        t = y / float(max(1, int(ch * 0.16)))
        for x in range(cw):
            r, g, b, a = px[x, y]
            if a > 0:
                px[x, y] = (r, g, b, int(round(a * t)))
    out = fit_icon(crop, 680)
    out.save(ARTES_WEB / "front_34_espiritu_rio.png", "PNG", optimize=True)
    print(f"OK front_34_espiritu_rio.png -> {out.size}")


def extract_35_front():
    """#35 Refugio en la Lluvia: sello rojo + caligrafía vertical japonesa del original."""
    im = Image.open(SRC_DIR / "35_refugio_lluvia_orig.png").convert("RGBA")
    w, h = im.size
    # Zona superior izquierda: caligrafía vertical + sello rojo (x: 0.065..0.165, y: 0.135..0.375)
    crop = im.crop((int(w * 0.065), int(h * 0.135), int(w * 0.165), int(h * 0.375)))
    cw, ch = crop.size
    px = crop.load()
    # Muestrear papel crema de esquina del recorte
    samples = [px[2, 2], px[cw - 3, 2], px[2, ch - 3], px[cw - 3, ch - 3]]
    br = sum(c[0] for c in samples) / 4.0
    bg_g = sum(c[1] for c in samples) / 4.0
    bb = sum(c[2] for c in samples) / 4.0
    for y in range(ch):
        for x in range(cw):
            r, g, b, _ = px[x, y]
            d = math.sqrt((r - br) ** 2 + (g - bg_g) ** 2 + (b - bb) ** 2)
            if d <= 24.0:
                px[x, y] = (0, 0, 0, 0)
            elif d < 56.0:
                a = int(round(((d - 24.0) / 32.0) * 255))
                px[x, y] = (r, g, b, a)
    out = fit_icon(crop, 680)
    out.save(ARTES_WEB / "front_35_refugio_lluvia.png", "PNG", optimize=True)
    print(f"OK front_35_refugio_lluvia.png -> {out.size}")


def extract_36_front():
    """#36 Peace Was Never An Option: cabeza del ganso con cuchillo extraída del original (sin borde superior ni motas)."""
    im = Image.open(SRC_DIR / "36_peace_never_option_orig.png").convert("RGBA")
    w, h = im.size
    # Cabeza + pico + cuchillo + cuello (empezando debajo de la línea negra del marco: y=0.172)
    crop = im.crop((int(w * 0.43), int(h * 0.172), int(w * 0.85), int(h * 0.415)))
    cw, ch = crop.size
    px = crop.load()

    def is_teal_bg(r: int, g: int, b: int) -> bool:
        return g >= r + 15 and b >= r + 15 and r < 85

    bg = [[False] * cw for _ in range(ch)]
    q = deque()
    for x in range(cw):
        for y in (0, ch - 1):
            r, g, b, _ = px[x, y]
            if not bg[y][x] and is_teal_bg(r, g, b):
                bg[y][x] = True
                q.append((x, y))
    for y in range(ch):
        for x in (0, cw - 1):
            r, g, b, _ = px[x, y]
            if not bg[y][x] and is_teal_bg(r, g, b):
                bg[y][x] = True
                q.append((x, y))

    while q:
        cx, cy = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = cx + dx, cy + dy
            if 0 <= nx < cw and 0 <= ny < ch and not bg[ny][nx]:
                r, g, b, _ = px[nx, ny]
                if is_teal_bg(r, g, b):
                    bg[ny][nx] = True
                    q.append((nx, ny))

    for y in range(ch):
        for x in range(cw):
            if bg[y][x]:
                px[x, y] = (0, 0, 0, 0)
            else:
                r, g, b, _ = px[x, y]
                if is_teal_bg(r, g, b):
                    px[x, y] = (0, 0, 0, 0)

    # Eliminar motas sueltas de textura del póster fuera del ganso
    crop = keep_largest_components(crop, min_area=350)

    # Desvanecer suavemente la base del cuello (último 12%)
    for y in range(int(ch * 0.88), ch):
        t = 1.0 - (y - ch * 0.88) / (ch * 0.12)
        for x in range(cw):
            r, g, b, a = px[x, y]
            if a > 0:
                px[x, y] = (r, g, b, max(0, int(round(a * t))))

    out = fit_icon(crop, 680)
    out.save(ARTES_WEB / "front_36_peace_never_option.png", "PNG", optimize=True)
    print(f"OK front_36_peace_never_option.png -> {out.size}")


def extract_37_front():
    """#37 Neón Caído: ala derecha negra con filo verde neón (sin manga blanca)."""
    im = Image.open(ARTES_WEB / "arte_37_neon_caido.png").convert("RGBA")
    w, h = im.size
    # Ala derecha con destello verde neón (x: 0.795..1.0, y: 0.24..0.64)
    crop = im.crop((int(w * 0.795), int(h * 0.24), w, int(h * 0.64)))
    cw, ch = crop.size
    px = crop.load()
    # Suavizar borde izquierdo donde nace el ala
    for y in range(ch):
        for x in range(int(cw * 0.14)):
            t = x / float(max(1, int(cw * 0.14)))
            r, g, b, a = px[x, y]
            if a > 0:
                px[x, y] = (r, g, b, int(round(a * t)))
    out = fit_icon(crop, 680)
    out.save(ARTES_WEB / "front_37_neon_caido.png", "PNG", optimize=True)
    print(f"OK front_37_neon_caido.png -> {out.size}")


if __name__ == "__main__":
    extract_31_front()
    extract_33_front()
    extract_34_front()
    extract_35_front()
    extract_36_front()
    extract_37_front()
    print("ALL FRONT ICONS EXTRACTED.")
