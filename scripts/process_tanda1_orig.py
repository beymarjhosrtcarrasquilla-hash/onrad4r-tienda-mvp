#!/usr/bin/env python3
"""Procesa los artes originales exactos de Drop_03_Tanda1_ORIGINALES (#31 a #37)
usando puro Python + Pillow (sin IA, sin redibujo, sin numpy).
"""

from collections import deque
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = Path(r"C:\Users\beyma\Mi unidad\00_Trabajo_Activo\ON_RAD4R_Tienda\03_Insumos_Originales\Drop_03_Tanda1_ORIGINALES")
ARTES_WEB = ROOT / "assets" / "artes_web"
ARTES_FRENTE = ROOT / "assets" / "artes_frente"
ARTES_WEB.mkdir(parents=True, exist_ok=True)
ARTES_FRENTE.mkdir(parents=True, exist_ok=True)


def crop_bbox(im: Image.Image, pad: int = 16) -> Image.Image:
    bbox = im.getbbox()
    if not bbox:
        return im
    x0, y0, x1, y1 = bbox
    return im.crop((max(0, x0 - pad), max(0, y0 - pad), min(im.width, x1 + pad), min(im.height, y1 + pad)))


def upscale_for_dtf(im: Image.Image, target_long_side: int = 2000) -> Image.Image:
    w, h = im.size
    long_side = max(w, h)
    if long_side < target_long_side:
        scale = target_long_side / float(long_side)
        im = im.resize((int(round(w * scale)), int(round(h * scale))), Image.Resampling.LANCZOS)
    return im


def trim_outer_black_frame(im: Image.Image, thr: int = 45, max_scan: int = 40) -> Image.Image:
    rgb = im.convert("RGB")
    w, h = rgb.size
    px = rgb.load()

    def row_is_dark(y: int) -> bool:
        dark = 0
        step = max(1, w // 40)
        total = 0
        for x in range(0, w, step):
            r, g, b = px[x, y]
            if max(r, g, b) <= thr:
                dark += 1
            total += 1
        return dark >= total * 0.85

    def col_is_dark(x: int) -> bool:
        dark = 0
        step = max(1, h // 40)
        total = 0
        for y in range(0, h, step):
            r, g, b = px[x, y]
            if max(r, g, b) <= thr:
                dark += 1
            total += 1
        return dark >= total * 0.85

    top = 0
    while top < min(max_scan, h // 4) and row_is_dark(top):
        top += 1
    bottom = h - 1
    while bottom > max(h - max_scan, h * 3 // 4) and row_is_dark(bottom):
        bottom -= 1
    left = 0
    while left < min(max_scan, w // 4) and col_is_dark(left):
        left += 1
    right = w - 1
    while right > max(w - max_scan, w * 3 // 4) and col_is_dark(right):
        right -= 1

    return im.crop((min(left + 2, w - 1), min(top + 2, h - 1), max(right - 1, left + 3), max(bottom - 1, top + 3)))


def process_31():
    for src_name, dst_dir, dst_name in (
        ("31_senal_nocturna_espalda.png", ARTES_WEB, "arte_31_senal_nocturna_espalda.png"),
        ("31_senal_nocturna_manga_izq.png", ARTES_FRENTE, "sleeve_31_senal_nocturna_izq.png"),
        ("31_senal_nocturna_manga_der.png", ARTES_FRENTE, "sleeve_31_senal_nocturna_der.png"),
    ):
        im = Image.open(SRC_DIR / src_name).convert("RGBA")
        im = crop_bbox(im, pad=16)
        im.save(dst_dir / dst_name, "PNG", optimize=True)
        print(f"OK #31: {dst_name} -> {im.size}")


def process_32_oni():
    """#32 Oni Varsity: quitar marco negro, flood-fill fondo blanco y azul exterior
    (incluyendo línea de transición azul-blanco) deteniéndose en el contorno negro."""
    im = Image.open(SRC_DIR / "32_oni_varsity_orig.png").convert("RGBA")
    im = trim_outer_black_frame(im, thr=50)
    w, h = im.size
    px = im.load()

    def is_bg_pixel(r: int, g: int, b: int) -> bool:
        # Blanco o gris muy claro del fondo
        if r >= 225 and g >= 225 and b >= 225:
            return True
        # Azul del fondo o transición azul-blanco (cualquier azul frío no negro)
        if b >= 120 and (b - r) >= 22 and r <= 225 and (r < 85 or g >= r):
            return True
        return False

    bg = [[False] * w for _ in range(h)]
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            r, g, b, _ = px[x, y]
            if not bg[y][x] and is_bg_pixel(r, g, b):
                bg[y][x] = True
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            r, g, b, _ = px[x, y]
            if not bg[y][x] and is_bg_pixel(r, g, b):
                bg[y][x] = True
                q.append((x, y))

    while q:
        cx, cy = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = cx + dx, cy + dy
            if 0 <= nx < w and 0 <= ny < h and not bg[ny][nx]:
                r, g, b, _ = px[nx, ny]
                if is_bg_pixel(r, g, b):
                    bg[ny][nx] = True
                    q.append((nx, ny))

    for y in range(h):
        for x in range(w):
            if bg[y][x]:
                px[x, y] = (0, 0, 0, 0)
            else:
                near_bg = False
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and bg[ny][nx]:
                        near_bg = True
                        break
                if near_bg:
                    r, g, b, _ = px[x, y]
                    lum = 0.299 * r + 0.587 * g + 0.114 * b
                    if lum > 155 or (b - r > 35):
                        px[x, y] = (r, g, b, 90)

    out = crop_bbox(im, pad=16)
    out = upscale_for_dtf(out, 2000)
    out.save(ARTES_WEB / "arte_32_oni_varsity.png", "PNG", optimize=True)
    print(f"OK #32: arte_32_oni_varsity.png -> {out.size}")


def process_33_alma_tinta():
    """#33 Alma Tinta: extraer tinta negra pura excluyendo bordes laterales de camiseta/brazo."""
    im = Image.open(SRC_DIR / "33_alma_tinta_orig.png").convert("RGB")
    w, h = im.size
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    src_px = im.load()
    dst_px = out.load()

    white_thr = 162
    dark_thr = 92
    span = float(white_thr - dark_thr)

    for y in range(h):
        if y < int(h * 0.025) or y > int(h * 0.96):
            continue
        for x in range(w):
            # Excluir franja izquierda (costado de camiseta/brazo/reloj) y esquinas
            if x < int(w * 0.105):
                continue
            if x < int(w * 0.15) and y < int(h * 0.20):
                continue
            if x > int(w * 0.91) and y < int(h * 0.12):
                continue
            if x > int(w * 0.95) and y > int(h * 0.90):
                continue

            r, g, b = src_px[x, y]
            if max(r, g, b) - min(r, g, b) > 26:
                continue

            lum = 0.299 * r + 0.587 * g + 0.114 * b
            if lum >= white_thr:
                continue
            elif lum <= dark_thr:
                dst_px[x, y] = (12, 12, 14, 255)
            else:
                t = (white_thr - lum) / span
                a = int(round((t ** 1.15) * 255))
                if a > 12:
                    dst_px[x, y] = (15, 15, 18, a)

    out = crop_bbox(out, pad=16)
    out = upscale_for_dtf(out, 2000)
    out.save(ARTES_WEB / "arte_33_alma_tinta.png", "PNG", optimize=True)
    print(f"OK #33: arte_33_alma_tinta.png -> {out.size}")


def process_34_espiritu_rio():
    """#34 Espíritu del Río: aislar dragón Haku (cuerpo blanco/lavanda + crin turquesa) y Chihiro,
    eliminando el cielo azul-morado oscuro y desvaneciendo el borde del agua."""
    im = Image.open(SRC_DIR / "34_espiritu_rio_orig.png").convert("RGBA")
    im = trim_outer_black_frame(im, thr=50)
    w, h = im.size
    px = im.load()

    def is_sky(x: int, y: int) -> bool:
        r, g, b, _ = px[x, y]
        lum = 0.299 * r + 0.587 * g + 0.114 * b

        # Crin turquesa del dragón (G y B altos, R más bajo)
        if g >= r + 12 and b >= r + 25 and g >= 105:
            return False
        # Cuernos dorados
        if r > 175 and g > 135 and b < 150:
            return False
        # Cuerpo del dragón (blanco / plata / lavanda muy claro: alta luminancia)
        if lum >= 198 and b - r <= 48:
            return False

        # Zona inferior (Chihiro y agua): preservar figura central con desvanecimiento suave luego
        if y > int(h * 0.85):
            if abs(x - w * 0.48) > w * 0.12:
                return True
            return False

        # Cielo azul-morado y nubes oscuras/saturadas
        if b > g + 16 and lum < 210:
            return True
        if b > r + 22 and lum < 205:
            return True
        return False

    bg = [[False] * w for _ in range(h)]
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if not bg[y][x] and is_sky(x, y):
                bg[y][x] = True
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if not bg[y][x] and is_sky(x, y):
                bg[y][x] = True
                q.append((x, y))

    while q:
        cx, cy = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = cx + dx, cy + dy
            if 0 <= nx < w and 0 <= ny < h and not bg[ny][nx] and is_sky(nx, ny):
                bg[ny][nx] = True
                q.append((nx, ny))

    # También limpiar huecos interiores de cielo profundo (ej. centro del bucle del dragón)
    for y in range(int(h * 0.85)):
        for x in range(w):
            if not bg[y][x]:
                r, g, b, _ = px[x, y]
                lum = 0.299 * r + 0.587 * g + 0.114 * b
                if b > g + 28 and b > r + 25 and lum < 175:
                    bg[y][x] = True

    # Aplicar transparencia y desvanecer suavemente la base del agua bajo Chihiro
    cx_chihiro = w * 0.48
    cy_chihiro = h * 0.90
    for y in range(h):
        for x in range(w):
            if bg[y][x]:
                px[x, y] = (0, 0, 0, 0)
            else:
                r, g, b, a = px[x, y]
                if y > int(h * 0.85):
                    dx = (x - cx_chihiro) / (w * 0.11)
                    dy = (y - cy_chihiro) / (h * 0.095)
                    dist = math.sqrt(dx * dx + dy * dy)
                    if dist > 1.0:
                        px[x, y] = (0, 0, 0, 0)
                        continue
                    elif dist > 0.65:
                        fade = max(0.0, 1.0 - (dist - 0.65) / 0.35)
                        px[x, y] = (r, g, b, int(round(fade * 255)))
                        continue
                # Suavizar 1px de borde
                near_bg = False
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and bg[ny][nx]:
                        near_bg = True
                        break
                if near_bg:
                    px[x, y] = (r, g, b, 150)

    out = crop_bbox(im, pad=16)
    out = upscale_for_dtf(out, 2000)
    out.save(ARTES_WEB / "arte_34_espiritu_rio.png", "PNG", optimize=True)
    print(f"OK #34: arte_34_espiritu_rio.png -> {out.size}")


def process_35_refugio():
    """#35 Refugio en la Lluvia (Sumi-e): remover papel crema hacia transparente usando el tono
    real del papel (252, 240, 226) y suavizar bordes exteriores para fundir limpio en prenda hueso/crema."""
    im = Image.open(SRC_DIR / "35_refugio_lluvia_orig.png").convert("RGBA")
    im = trim_outer_black_frame(im, thr=65)
    w, h = im.size
    px = im.load()

    # Tono real del papel crema (esquina superior izquierda e inferior izquierda)
    samples = [px[30, 30], px[50, 50], px[30, h - 30], px[50, h - 50]]
    br = sum(c[0] for c in samples) / 4.0
    bg_g = sum(c[1] for c in samples) / 4.0
    bb = sum(c[2] for c in samples) / 4.0

    dist_lo = 18.0
    dist_hi = 48.0
    edge_fade = 28.0

    for y in range(h):
        fy = min(y, h - 1 - y) / edge_fade
        for x in range(w):
            fx = min(x, w - 1 - x) / edge_fade
            edge_alpha = min(1.0, fx, fy)
            r, g, b, _ = px[x, y]
            d = math.sqrt((r - br) ** 2 + (g - bg_g) ** 2 + (b - bb) ** 2)
            if d <= dist_lo:
                px[x, y] = (0, 0, 0, 0)
            else:
                alpha = 1.0 if d >= dist_hi else ((d - dist_lo) / (dist_hi - dist_lo)) ** 0.85
                alpha *= edge_alpha
                px[x, y] = (r, g, b, int(round(alpha * 255)))

    out = crop_bbox(im, pad=16)
    out = upscale_for_dtf(out, 2000)
    out.save(ARTES_WEB / "arte_35_refugio_lluvia.png", "PNG", optimize=True)
    print(f"OK #35: arte_35_refugio_lluvia.png -> {out.size}")


def process_36_peace():
    im = Image.open(SRC_DIR / "36_peace_never_option_orig.png").convert("RGBA")
    im = trim_outer_black_frame(im, thr=55)
    im = upscale_for_dtf(im, 2000)
    im.save(ARTES_WEB / "arte_36_peace_never_option.png", "PNG", optimize=True)
    print(f"OK #36: arte_36_peace_never_option.png -> {im.size}")


def process_37_neon_caido():
    """#37 Neón Caído: quitar marco negro y remover fondo magenta sólido + islas cerradas de magenta."""
    im = Image.open(SRC_DIR / "37_neon_caido_orig.png").convert("RGBA")
    im = trim_outer_black_frame(im, thr=55)
    w, h = im.size
    px = im.load()

    def is_magenta_bg(r: int, g: int, b: int) -> bool:
        return r >= 185 and g <= 110 and b >= 125 and (r - g) >= 95

    bg = [[False] * w for _ in range(h)]
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            r, g, b, _ = px[x, y]
            if not bg[y][x] and is_magenta_bg(r, g, b):
                bg[y][x] = True
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            r, g, b, _ = px[x, y]
            if not bg[y][x] and is_magenta_bg(r, g, b):
                bg[y][x] = True
                q.append((x, y))

    while q:
        cx, cy = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = cx + dx, cy + dy
            if 0 <= nx < w and 0 <= ny < h and not bg[ny][nx]:
                r, g, b, _ = px[nx, ny]
                if is_magenta_bg(r, g, b):
                    bg[ny][nx] = True
                    q.append((nx, ny))

    # Limpiar también islas cerradas de magenta puro intenso (ej. entre pelo/cuello/ala y brazo/cintura)
    for y in range(h):
        for x in range(w):
            if not bg[y][x]:
                r, g, b, _ = px[x, y]
                if r >= 225 and g <= 65 and b >= 150 and (r - g) >= 165:
                    bg[y][x] = True

    for y in range(h):
        for x in range(w):
            if bg[y][x]:
                px[x, y] = (0, 0, 0, 0)
            else:
                near_bg = False
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and bg[ny][nx]:
                        near_bg = True
                        break
                if near_bg:
                    r, g, b, _ = px[x, y]
                    if r > g + 70 and b > g + 40:
                        px[x, y] = (max(0, r - 60), g, max(0, b - 40), 140)

    out = crop_bbox(im, pad=16)
    out = upscale_for_dtf(out, 2000)
    out.save(ARTES_WEB / "arte_37_neon_caido.png", "PNG", optimize=True)
    print(f"OK #37: arte_37_neon_caido.png -> {out.size}")


if __name__ == "__main__":
    only = set(sys.argv[1:])
    if not only or "31" in only:
        process_31()
    if not only or "32" in only:
        process_32_oni()
    if not only or "33" in only:
        process_33_alma_tinta()
    if not only or "34" in only:
        process_34_espiritu_rio()
    if not only or "35" in only:
        process_35_refugio()
    if not only or "36" in only:
        process_36_peace()
    if not only or "37" in only:
        process_37_neon_caido()
    print("ALL ORIGINALS PROCESSED.")
