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


def trim_outer_black_frame(im: Image.Image, thr: int = 55, max_scan: int = 40) -> Image.Image:
    rgb = im.convert("RGB")
    w, h = rgb.size
    px = rgb.load()

    def row_is_dark(y: int) -> bool:
        dark = 0
        step = max(1, w // 60)
        total = 0
        for x in range(0, w, step):
            r, g, b = px[x, y]
            if max(r, g, b) <= thr:
                dark += 1
            total += 1
        return dark >= total * 0.65

    def col_is_dark(x: int) -> bool:
        dark = 0
        step = max(1, h // 60)
        total = 0
        for y in range(0, h, step):
            r, g, b = px[x, y]
            if max(r, g, b) <= thr:
                dark += 1
            total += 1
        return dark >= total * 0.65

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

    # Add 6px inward margin to ensure zero black frame lines remain
    return im.crop((min(left + 6, w - 1), min(top + 6, h - 1), max(right - 5, left + 7), max(bottom - 5, top + 7)))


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
    """#32 Oni Varsity: quitar marco negro completo (cero líneas verticales),
    flood-fill fondo blanco superior y fondo azul cobalto inferior SIN tocar
    el azul original de la chaqueta y gorra."""
    im = Image.open(SRC_DIR / "32_oni_varsity_orig.png").convert("RGBA")
    im = trim_outer_black_frame(im, thr=60)
    w, h = im.size
    px = im.load()

    def is_white_bg(r: int, g: int, b: int) -> bool:
        return min(r, g, b) >= 224 and (max(r, g, b) - min(r, g, b)) <= 24

    def is_bottom_blue_bg(r: int, g: int, b: int) -> bool:
        # Azul cobalto sólido del triángulo inferior (0, 78, 157) y su borde antialias
        return b >= 115 and r <= 65 and g <= 130 and (b - r) >= 65

    bg = [[False] * w for _ in range(h)]

    # Fase 1: Fondo blanco desde los bordes superior/laterales
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            r, g, b, _ = px[x, y]
            if not bg[y][x] and is_white_bg(r, g, b):
                bg[y][x] = True
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            r, g, b, _ = px[x, y]
            if not bg[y][x] and is_white_bg(r, g, b):
                bg[y][x] = True
                q.append((x, y))

    while q:
        cx, cy = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = cx + dx, cy + dy
            if 0 <= nx < w and 0 <= ny < h and not bg[ny][nx]:
                r, g, b, _ = px[nx, ny]
                if is_white_bg(r, g, b):
                    bg[ny][nx] = True
                    q.append((nx, ny))

    # Fase 2: Fondo azul cobalto únicamente desde la mitad inferior (sin cruzar contorno negro)
    q2 = deque()
    for x in range(w):
        r, g, b, _ = px[x, h - 1]
        if not bg[h - 1][x] and is_bottom_blue_bg(r, g, b):
            bg[h - 1][x] = True
            q2.append((x, h - 1))
    for y in range(int(h * 0.55), h):
        for x in (0, w - 1):
            r, g, b, _ = px[x, y]
            if not bg[y][x] and is_bottom_blue_bg(r, g, b):
                bg[y][x] = True
                q2.append((x, y))

    while q2:
        cx, cy = q2.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = cx + dx, cy + dy
            if 0 <= nx < w and int(h * 0.45) <= ny < h and not bg[ny][nx]:
                r, g, b, _ = px[nx, ny]
                if is_bottom_blue_bg(r, g, b):
                    bg[ny][nx] = True
                    q2.append((nx, ny))

    # Limpiar posibles píxeles de borde residuales en los 4 extremos (primeros 4px tras trim)
    for y in range(h):
        for x in range(w):
            if x < 4 or x >= w - 4 or y < 4 or y >= h - 4:
                bg[y][x] = True

    # Limpiar línea diagonal de transición blanco<->azul cobalto y motitas aisladas
    for _ in range(3):
        to_clear = []
        for y in range(h):
            for x in range(w):
                if not bg[y][x]:
                    r, g, b, _ = px[x, y]
                    # Si es azul claro/medio de transición o gris/negro aislado de borde
                    is_diag_blue = (b > r + 18 and r > 70 and g > 110)
                    is_edge_line = (x < 10 or x >= w - 10) and max(r, g, b) < 120
                    if is_diag_blue or is_edge_line:
                        n_bg = sum(
                            1 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                            if not (0 <= x + dx < w and 0 <= y + dy < h) or bg[y + dy][x + dx]
                        )
                        if n_bg >= 2:
                            to_clear.append((x, y))
        for x, y in to_clear:
            bg[y][x] = True

    # Limpiar ripples sueltos en la base inferior (y > 96.5% h) que quedan como puntos sueltos
    for y in range(int(h * 0.965), h):
        for x in range(w):
            if not bg[y][x]:
                r, g, b, _ = px[x, y]
                if b > r + 10 or max(r, g, b) < 90:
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
                    lum = 0.299 * r + 0.587 * g + 0.114 * b
                    if lum > 175 or is_bottom_blue_bg(r, g, b) or (b > r + 25 and lum > 120):
                        px[x, y] = (0, 0, 0, 0)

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
            if x < int(w * 0.125):
                continue
            if x < int(w * 0.16) and y > int(h * 0.72):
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
    eliminando TODAS las nubes/manchas rosadas y sin corte circular ni rectángulo de agua."""
    im = Image.open(SRC_DIR / "34_espiritu_rio_orig.png").convert("RGBA")
    im = trim_outer_black_frame(im, thr=60)
    w, h = im.size
    px = im.load()

    def in_chihiro_zone(x: int, y: int) -> bool:
        return (w * 0.43 <= x <= w * 0.54) and (h * 0.80 <= y <= h * 0.945)

    def is_sky(x: int, y: int) -> bool:
        r, g, b, _ = px[x, y]
        lum = 0.299 * r + 0.587 * g + 0.114 * b

        # Crin turquesa del dragón (G y B altos, R más bajo)
        if g >= r + 12 and b >= r + 25 and g >= 100:
            return False
        # Cuernos y garras doradas
        if r > 170 and g > 130 and b < 145 and (r - b) > 35:
            return False
        # Cuerpo del dragón (blanco / plata / lavanda claro) en zona superior/media
        if y < h * 0.82 and lum >= 172 and (b - r) <= 52 and not (r > g + 10 and lum < 210):
            return False
        # Figura de Chihiro (solo silueta real: pelo oscuro, short rojo, camiseta, piernas)
        if in_chihiro_zone(x, y):
            if r > g + 22 and r > 120 and b < 130:  # short rojo
                return False
            if lum < 162:  # pelo, sombras, ropa, piernas
                return False
            if abs(x - w * 0.483) <= w * 0.016 and h * 0.815 <= y <= h * 0.935:
                return False
            return True

        # Agua inferior fuera de Chihiro
        if y >= h * 0.825 and not in_chihiro_zone(x, y):
            return True
        # Cielo azul-morado, nubes rosas/lila
        if b > g + 20 and lum < 195:
            return True
        if b > r + 24 and lum < 195:
            return True
        # Nubes rosadas / durazno / rojizas
        if r > g + 8 and lum < 238:
            return True
        if (x < w * 0.20 or x > w * 0.80) and lum < 236:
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

    # Limpiar huecos interiores de cielo profundo y manchas rosadas/marrones en bordes
    for y in range(h):
        for x in range(w):
            if not bg[y][x]:
                r, g, b, _ = px[x, y]
                lum = 0.299 * r + 0.587 * g + 0.114 * b
                if b > g + 22 and b > r + 20 and lum < 190:
                    bg[y][x] = True
                elif (x < w * 0.16 or x > w * 0.84) and y > h * 0.10 and (r > g + 5 or lum < 190):
                    bg[y][x] = True
                elif y < h * 0.18 and (x < w * 0.30 or x > w * 0.72) and r > g + 4:
                    bg[y][x] = True
                elif y > h * 0.825 and not in_chihiro_zone(x, y):
                    bg[y][x] = True

    # Filtrar componentes desconectados pequeños (manchas rosadas/nubes sueltas < 220 px)
    visited = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if not bg[y][x] and not visited[y][x]:
                comp = []
                cq = deque([(x, y)])
                visited[y][x] = True
                while cq:
                    cx, cy = cq.popleft()
                    comp.append((cx, cy))
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nx, ny = cx + dx, cy + dy
                        if 0 <= nx < w and 0 <= ny < h and not bg[ny][nx] and not visited[ny][nx]:
                            visited[ny][nx] = True
                            cq.append((nx, ny))
                # Si es un fragmento pequeño o una mancha rosada/marrón aislada, eliminar
                if len(comp) < 220:
                    for cx, cy in comp:
                        bg[cy][cx] = True
                elif len(comp) < 1500:
                    avg_r = sum(px[cx, cy][0] for cx, cy in comp) / len(comp)
                    avg_g = sum(px[cx, cy][1] for cx, cy in comp) / len(comp)
                    avg_b = sum(px[cx, cy][2] for cx, cy in comp) / len(comp)
                    # Conservar Chihiro (en zona inferior) y bigotes blancos/turquesa; borrar manchas rosadas/cafés
                    if not any(in_chihiro_zone(cx, cy) for cx, cy in comp):
                        if avg_r > avg_g + 12 and avg_b < avg_r + 10:
                            for cx, cy in comp:
                                bg[cy][cx] = True

    # Aplicar transparencia y desvanecer suavemente solo los pies de Chihiro (y > 0.91*h)
    for y in range(h):
        for x in range(w):
            if bg[y][x]:
                px[x, y] = (0, 0, 0, 0)
            else:
                r, g, b, _ = px[x, y]
                alpha = 255
                if y > int(h * 0.91):
                    t = (y - h * 0.91) / (h * 0.035)
                    alpha = max(0, min(255, int(round((1.0 - t) * 255))))
                if alpha > 0:
                    near_bg = False
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < w and 0 <= ny < h and bg[ny][nx]:
                            near_bg = True
                            break
                    if near_bg:
                        alpha = min(alpha, 145)
                px[x, y] = (r, g, b, alpha)

    out = crop_bbox(im, pad=16)
    out = upscale_for_dtf(out, 2000)
    out.save(ARTES_WEB / "arte_34_espiritu_rio.png", "PNG", optimize=True)
    print(f"OK #34: arte_34_espiritu_rio.png -> {out.size}")


def process_35_refugio():
    """#35 Refugio en la Lluvia (Sumi-e): remover papel crema hacia transparente y aplicar
    máscara orgánica/difuminado amplio en los 4 bordes para eliminar por completo el efecto de cuadro."""
    im = Image.open(SRC_DIR / "35_refugio_lluvia_orig.png").convert("RGBA")
    im = trim_outer_black_frame(im, thr=65)
    w, h = im.size
    px = im.load()

    # Tono real del papel crema
    samples = [px[30, 30], px[50, 50], px[30, h - 30], px[50, h - 50]]
    br = sum(c[0] for c in samples) / 4.0
    bg_g = sum(c[1] for c in samples) / 4.0
    bb = sum(c[2] for c in samples) / 4.0

    dist_lo = 22.0
    dist_hi = 54.0

    # Máscara orgánica suave en los 4 bordes (sin rectángulo visible)
    cx_mid = w * 0.50
    cy_mid = h * 0.52

    for y in range(h):
        # Gradiente suave superior (0..13% h) e inferior (87%..100% h)
        fy_top = min(1.0, max(0.0, (y - h * 0.02) / (h * 0.12)))
        fy_bot = min(1.0, max(0.0, (h * 0.98 - y) / (h * 0.11)))
        fy = min(fy_top, fy_bot)
        ny = (y - cy_mid) / (h * 0.48)
        for x in range(w):
            fx_left = min(1.0, max(0.0, (x - w * 0.015) / (w * 0.065)))
            fx_right = min(1.0, max(0.0, (w * 0.98 - x) / (w * 0.12)))
            fx = min(fx_left, fx_right)

            # Viñeta super-elíptica suave para romper por completo las esquinas rectas
            nx = (x - cx_mid) / (w * 0.48)
            r_ell = (abs(nx) ** 3.2 + abs(ny) ** 3.2) ** (1.0 / 3.2)
            # Modulación orgánica sutil tipo tinta sumi-e
            wobble = 0.04 * math.sin(x * 0.035 + y * 0.02) + 0.03 * math.cos(y * 0.045 - x * 0.015)
            r_eff = r_ell + wobble
            if r_eff >= 1.02:
                vignette = 0.0
            elif r_eff <= 0.76:
                vignette = 1.0
            else:
                t_v = (1.02 - r_eff) / (1.02 - 0.76)
                vignette = t_v * t_v * (3.0 - 2.0 * t_v)

            edge_alpha = min(fx, fy, vignette)
            if edge_alpha <= 0.01:
                px[x, y] = (0, 0, 0, 0)
                continue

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
