#!/usr/bin/env python3
"""Procesa la Tanda 1 (#31 a #37) desde 03_Insumos_Originales/Drop_03_Tanda1_20261221:
1. Limpia/recorta cada arte a PNG RGBA en assets/artes_web/ y assets/artes_frente/
2. Genera copias DTF con guías (--add-guides) en 02_Artes_DTF_Produccion/Drop_03_Tanda1_20261221/
3. Renderiza Portadas 4:5 (previewUrl) e Historias 9:16 (promoUrl) vía render_feed_poster.py
"""

from collections import deque
import json
import math
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = Path(r"C:\Users\beyma\Mi unidad\00_Trabajo_Activo\ON_RAD4R_Tienda\03_Insumos_Originales\Drop_03_Tanda1_20261221")
DTF_OUT = Path(r"C:\Users\beyma\Mi unidad\00_Trabajo_Activo\ON_RAD4R_Tienda\02_Artes_DTF_Produccion\Drop_03_Tanda1_20261221")
DTF_OUT.mkdir(parents=True, exist_ok=True)

ARTES_WEB = ROOT / "assets" / "artes_web"
ARTES_FRENTE = ROOT / "assets" / "artes_frente"
ARTES_WEB.mkdir(parents=True, exist_ok=True)
ARTES_FRENTE.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(ROOT / "scripts"))
import process_artes as pa  # noqa: E402


def crop_bbox(im: Image.Image, pad: int = 16) -> Image.Image:
    bbox = im.getbbox()
    if not bbox:
        return im
    x0, y0, x1, y1 = bbox
    return im.crop((max(0, x0 - pad), max(0, y0 - pad), min(im.width, x1 + pad), min(im.height, y1 + pad)))


def flood_remove_dark_bg(src_path: Path, dst_path: Path, max_val: int = 20, soft_max: int = 44) -> Image.Image:
    """Remueve el fondo negro exterior por flood-fill desde los 4 bordes,
    preservando 100% opacos los negros internos (shorts, alas, gorra, líneas)."""
    im = Image.open(src_path).convert("RGBA")
    w, h = im.size
    px = im.load()

    def is_bg(x: int, y: int) -> bool:
        r, g, b, _ = px[x, y]
        return max(r, g, b) <= max_val

    bg = [[False] * w for _ in range(h)]
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if not bg[y][x] and is_bg(x, y):
                bg[y][x] = True
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if not bg[y][x] and is_bg(x, y):
                bg[y][x] = True
                q.append((x, y))

    while q:
        cx, cy = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = cx + dx, cy + dy
            if 0 <= nx < w and 0 <= ny < h and not bg[ny][nx] and is_bg(nx, ny):
                bg[ny][nx] = True
                q.append((nx, ny))

    for y in range(h):
        for x in range(w):
            if bg[y][x]:
                px[x, y] = (0, 0, 0, 0)
            else:
                near_bg = False
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and bg[ny][nx]:
                        near_bg = True
                        break
                if near_bg:
                    r, g, b, _ = px[x, y]
                    m = max(r, g, b)
                    if m < soft_max:
                        t = max(0.0, min(1.0, (m - max_val) / max(1, soft_max - max_val)))
                        a = int(round((t ** 0.8) * 255))
                        px[x, y] = (r, g, b, a)

    out = crop_bbox(im, pad=16)
    out.save(dst_path, "PNG", optimize=True)
    print(f"OK flood_dark: {dst_path.name} -> {out.size}")
    return out


def remove_white_ink_bg(src_path: Path, dst_path: Path, white_thr: int = 236, dark_thr: int = 165) -> Image.Image:
    """Convierte fondo blanco puro a transparente conservando tinta negra pura y grises de sombreado."""
    im = Image.open(src_path).convert("RGB")
    w, h = im.size
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    src_px = im.load()
    dst_px = out.load()

    span = float(white_thr - dark_thr)
    for y in range(h):
        for x in range(w):
            r, g, b = src_px[x, y]
            lum = 0.299 * r + 0.587 * g + 0.114 * b
            if lum >= white_thr:
                dst_px[x, y] = (0, 0, 0, 0)
            elif lum <= dark_thr:
                dst_px[x, y] = (r, g, b, 255)
            else:
                t = (white_thr - lum) / span
                a = int(round((t ** 0.9) * 255))
                # Oscurecer ligeramente el tono hacia tinta pura para cero halo blanco sobre hueso/blanco
                dst_px[x, y] = (max(0, int(r * 0.6)), max(0, int(g * 0.6)), max(0, int(b * 0.6)), a)

    out = crop_bbox(out, pad=16)
    out.save(dst_path, "PNG", optimize=True)
    print(f"OK white_ink: {dst_path.name} -> {out.size}")
    return out


def flood_remove_color_bg(src_path: Path, dst_path: Path, dist_lo: float = 20.0, dist_hi: float = 46.0) -> Image.Image:
    """Remueve fondo hueso/crema (#F4F0E6) por flood-fill desde los bordes con transición suave."""
    im = Image.open(src_path).convert("RGBA")
    w, h = im.size
    px = im.load()

    # Muestrear color promedio de las 4 esquinas
    corners = [px[4, 4], px[w - 5, 4], px[4, h - 5], px[w - 5, h - 5]]
    br = sum(c[0] for c in corners) / 4.0
    bg_g = sum(c[1] for c in corners) / 4.0
    bb = sum(c[2] for c in corners) / 4.0

    def color_dist(x: int, y: int) -> float:
        r, g, b, _ = px[x, y]
        return math.sqrt((r - br) ** 2 + (g - bg_g) ** 2 + (b - bb) ** 2)

    bg = [[False] * w for _ in range(h)]
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if not bg[y][x] and color_dist(x, y) <= dist_lo:
                bg[y][x] = True
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if not bg[y][x] and color_dist(x, y) <= dist_lo:
                bg[y][x] = True
                q.append((x, y))

    while q:
        cx, cy = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = cx + dx, cy + dy
            if 0 <= nx < w and 0 <= ny < h and not bg[ny][nx] and color_dist(nx, ny) <= dist_lo:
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
                    d = color_dist(x, y)
                    if d < dist_hi:
                        r, g, b, _ = px[x, y]
                        t = max(0.0, min(1.0, (d - dist_lo) / max(1.0, dist_hi - dist_lo)))
                        px[x, y] = (r, g, b, int(round(t * 255)))

    out = crop_bbox(im, pad=16)
    out.save(dst_path, "PNG", optimize=True)
    print(f"OK flood_color: {dst_path.name} -> {out.size}")
    return out


def crop_poster_rect(src_path: Path, dst_path: Path, thr: int = 24) -> Image.Image:
    """Recorta el margen negro exterior de un póster rectangular dejando el póster limpio."""
    im = Image.open(src_path).convert("RGBA")
    w, h = im.size
    px = im.load()

    # Encontrar bounding box de píxeles no negros
    x0, y0, x1, y1 = w, h, 0, 0
    for y in range(h):
        for x in range(w):
            r, g, b, _ = px[x, y]
            if max(r, g, b) > thr:
                if x < x0:
                    x0 = x
                if y < y0:
                    y0 = y
                if x > x1:
                    x1 = x
                if y > y1:
                    y1 = y
    if x1 > x0 and y1 > y0:
        im = im.crop((x0, y0, x1 + 1, y1 + 1))
    im.save(dst_path, "PNG", optimize=True)
    print(f"OK crop_poster: {dst_path.name} -> {im.size}")
    return im


def process_all_artes():
    # #31 Señal Nocturna (ya PNG transparente)
    for src_name, dst_dir, dst_name in (
        ("31_senal_nocturna_espalda.png", ARTES_WEB, "arte_31_senal_nocturna_espalda.png"),
        ("31_senal_nocturna_manga_izq.png", ARTES_FRENTE, "sleeve_31_senal_nocturna_izq.png"),
        ("31_senal_nocturna_manga_der.png", ARTES_FRENTE, "sleeve_31_senal_nocturna_der.png"),
    ):
        im = Image.open(SRC_DIR / src_name).convert("RGBA")
        im = crop_bbox(im, pad=16)
        im.save(dst_dir / dst_name, "PNG", optimize=True)
        print(f"OK #31 PNG: {dst_name} -> {im.size}")

    # #32 Oni Varsity (fondo negro, flood-fill para conservar shorts/gorra negros)
    flood_remove_dark_bg(
        SRC_DIR / "32_oni_varsity_frente_costado.jpg",
        ARTES_WEB / "arte_32_oni_varsity.png",
        max_val=20,
        soft_max=44,
    )

    # #33 Alma Tinta (fondo blanco, tinta negra pura para prenda blanca/hueso)
    remove_white_ink_bg(
        SRC_DIR / "33_alma_tinta_espalda_blanca.jpg",
        ARTES_WEB / "arte_33_alma_tinta.png",
        white_thr=236,
        dark_thr=165,
    )

    # #34 Espíritu del Río (fondo negro con brillo turquesa/lila -> black_bg_to_alpha)
    pa.black_bg_to_alpha(
        SRC_DIR / "34_espiritu_rio_dragon_espalda.jpg",
        ARTES_WEB / "arte_34_espiritu_rio.png",
        low=10,
        high=48,
        trim_edge=8,
    )

    # #35 Refugio en la Lluvia (fondo hueso #F4F0E6 -> flood_remove_color_bg)
    flood_remove_color_bg(
        SRC_DIR / "35_refugio_lluvia_sumie_hueso.jpg",
        ARTES_WEB / "arte_35_refugio_lluvia.png",
        dist_lo=20.0,
        dist_hi=46.0,
    )

    # #36 Peace Was Never An Option (póster vintage, recortar margen negro exterior)
    crop_poster_rect(
        SRC_DIR / "36_peace_never_option_espalda.jpg",
        ARTES_WEB / "arte_36_peace_never_option.png",
        thr=24,
    )

    # #37 Neón Caído (Alas) (fondo negro, flood-fill para conservar alas/shorts negros y bordes neón)
    flood_remove_dark_bg(
        SRC_DIR / "37_neon_caido_alas_espalda.jpg",
        ARTES_WEB / "arte_37_neon_caido.png",
        max_val=22,
        soft_max=48,
    )


def generate_dtf_guides():
    py = sys.executable
    proc = str(ROOT / "scripts" / "process_artes.py")
    jobs = [
        (ARTES_WEB / "arte_31_senal_nocturna_espalda.png", "DTF_31_senal_nocturna_espalda_guides.png", "#09090B", True),
        (ARTES_FRENTE / "sleeve_31_senal_nocturna_izq.png", "DTF_31_senal_nocturna_manga_izq_guides.png", "#09090B", True),
        (ARTES_FRENTE / "sleeve_31_senal_nocturna_der.png", "DTF_31_senal_nocturna_manga_der_guides.png", "#09090B", True),
        (ARTES_WEB / "arte_32_oni_varsity.png", "DTF_32_oni_varsity_frente_costado_guides.png", "#09090B", True),
        (ARTES_WEB / "arte_33_alma_tinta.png", "DTF_33_alma_tinta_espalda_blanca_guides.png", "#F5F5F4", True),
        (ARTES_WEB / "arte_34_espiritu_rio.png", "DTF_34_espiritu_rio_espalda_guides.png", "#09090B", True),
        (ARTES_WEB / "arte_35_refugio_lluvia.png", "DTF_35_refugio_lluvia_sumie_hueso_guides.png", "#EFECE6", True),
        (ARTES_WEB / "arte_36_peace_never_option.png", "DTF_36_peace_never_option_espalda_guides.png", "#09090B", True),
        (ARTES_WEB / "arte_37_neon_caido.png", "DTF_37_neon_caido_alas_espalda_guides.png", "#09090B", True),
    ]
    for src, out_name, ghex, contrast in jobs:
        cmd = [
            py, proc, "--add-guides",
            "--input", str(src),
            "--output", str(DTF_OUT / out_name),
            "--garment-hex", ghex,
        ]
        if contrast:
            cmd.append("--guide-contrast")
        subprocess.run(cmd, check=True)


def render_posters_and_stories():
    py = sys.executable
    feed_script = str(ROOT / "scripts" / "render_feed_poster.py")

    specs = [
        # 31 Señal Nocturna (Negro, Espalda protagonista)
        {
            "slug": "31_senal_nocturna",
            "color": "Negro",
            "front_main": False,
            "main_art": "assets/artes_web/arte_31_senal_nocturna_espalda.png",
            "main_box": {"cx": 0.50, "cy": 0.46, "w": 0.46, "h": 0.60},
            "front_layers": [{"img": "assets/artes_frente/front_31_senal_nocturna.png", "cx": 0.60, "cy": 0.31, "w": 0.11, "h": 0.11}],
            "back_layers": [],
            "bg_color": "#0D0D12",
            "accent": "#DC2626",
        },
        # 32 Oni Varsity 01 (Negro, Frente esquina inferior izquierda, espalda limpia)
        {
            "slug": "32_oni_varsity",
            "color": "Negro",
            "front_main": True,
            "main_art": "assets/artes_web/arte_32_oni_varsity.png",
            "main_box": {"cx": 0.37, "cy": 0.62, "w": 0.32, "h": 0.46},
            "front_layers": [],
            "back_layers": [],
            "bg_color": "#0C111E",
            "accent": "#2563EB",
        },
        # 33 Alma Tinta (Blanco, Espalda protagonista)
        {
            "slug": "33_alma_tinta",
            "color": "Blanco",
            "front_main": False,
            "main_art": "assets/artes_web/arte_33_alma_tinta.png",
            "main_box": {"cx": 0.50, "cy": 0.47, "w": 0.46, "h": 0.60},
            "front_layers": [{"img": "assets/artes_frente/front_33_alma_tinta.png", "cx": 0.60, "cy": 0.31, "w": 0.11, "h": 0.11}],
            "back_layers": [],
            "bg_color": "#141418",
            "accent": "#71717A",
        },
        # 34 Espíritu del Río (Negro, Espalda protagonista)
        {
            "slug": "34_espiritu_rio",
            "color": "Negro",
            "front_main": False,
            "main_art": "assets/artes_web/arte_34_espiritu_rio.png",
            "main_box": {"cx": 0.50, "cy": 0.47, "w": 0.45, "h": 0.62},
            "front_layers": [{"img": "assets/artes_frente/front_34_espiritu_rio.png", "cx": 0.60, "cy": 0.31, "w": 0.11, "h": 0.11}],
            "back_layers": [],
            "bg_color": "#091318",
            "accent": "#2DD4BF",
        },
        # 35 Refugio en la Lluvia (Hueso, Espalda protagonista)
        {
            "slug": "35_refugio_lluvia",
            "color": "Hueso",
            "front_main": False,
            "main_art": "assets/artes_web/arte_35_refugio_lluvia.png",
            "main_box": {"cx": 0.50, "cy": 0.47, "w": 0.44, "h": 0.58},
            "front_layers": [{"img": "assets/artes_frente/front_35_refugio_lluvia.png", "cx": 0.60, "cy": 0.31, "w": 0.08, "h": 0.14}],
            "back_layers": [],
            "bg_color": "#151210",
            "accent": "#B91C1C",
        },
        # 36 Peace Was Never An Option (Negro, Espalda protagonista)
        {
            "slug": "36_peace_never_option",
            "color": "Negro",
            "front_main": False,
            "main_art": "assets/artes_web/arte_36_peace_never_option.png",
            "main_box": {"cx": 0.50, "cy": 0.46, "w": 0.43, "h": 0.56},
            "front_layers": [{"img": "assets/artes_frente/front_36_peace_never_option.png", "cx": 0.60, "cy": 0.31, "w": 0.12, "h": 0.11}],
            "back_layers": [],
            "bg_color": "#0D1517",
            "accent": "#0F766E",
        },
        # 37 Neón Caído (Alas) (Negro, Espalda protagonista)
        {
            "slug": "37_neon_caido",
            "color": "Negro",
            "front_main": False,
            "main_art": "assets/artes_web/arte_37_neon_caido.png",
            "main_box": {"cx": 0.50, "cy": 0.47, "w": 0.48, "h": 0.60},
            "front_layers": [{"img": "assets/artes_frente/front_37_neon_caido.png", "cx": 0.60, "cy": 0.31, "w": 0.14, "h": 0.13}],
            "back_layers": [],
            "bg_color": "#100B16",
            "accent": "#22C55E",
        },
    ]

    for s in specs:
        for aspect, prefix in (("feed", "feed"), ("story", "story_poster")):
            cmd = [
                py, feed_script,
                "--color", s["color"],
                "--main-art", s["main_art"],
                "--main-box", json.dumps(s["main_box"]),
                "--front-layers", json.dumps(s["front_layers"]),
                "--back-layers", json.dumps(s["back_layers"]),
                "--bg-mode", "art",
                "--bg-color", s["bg_color"],
                "--accent", s["accent"],
                "--logo-pos", "top-right",
                "--aspect", aspect,
                "--out", f"assets/redes/{prefix}_{s['slug']}.jpg",
            ]
            if s["front_main"]:
                cmd.append("--front-main")
            subprocess.run(cmd, check=True)


def main():
    process_all_artes()
    generate_dtf_guides()
    render_posters_and_stories()
    print("ALL TANDA 1 ASSETS GENERATED SUCCESSFULLY.")


if __name__ == "__main__":
    main()
