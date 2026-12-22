#!/usr/bin/env python3
"""Aplica correcciones de Beymar (0 cuota IA):
  1. #32 Oni Varsity: coloca la chica un poco llegando al borde inferior y medio al lado (asimétrico) en Feed 4:5 e Historia 9:16.
  2. #34 Espíritu del Río (Haku): rescata el póster original COMPLETO desde Drive (sin mutilar el cuerpo blanco ni la cara del dragón!),
     recorta únicamente el marco negro fino y aplica esquinas sutilmente redondeadas + pequeño isotipo cian debajo.
  3. #35 Refugio en la Lluvia (Hollow Knight): eliminado desde la ejecución principal.
  4. Regenera #32 y #34 (y #37 si ya existe versión con alas completas) con logo ON RAD4R 88px arriba-derecha.
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
SRC_34 = Path(r"C:\Users\beyma\Mi unidad\00_Trabajo_Activo\ON_RAD4R_Tienda\03_Insumos_Originales\Drop_03_Tanda1_ORIGINALES\34_espiritu_rio_orig.png")
ARTES_WEB = ROOT / "assets" / "artes_web"
LOGOS_DIR = ROOT / "assets" / "logos"
ART_BRAIN = Path(r"C:\Users\beyma\.gemini\antigravity-cli\brain\732fc3b0-c005-4673-a52c-a726d3780dca")


def make_tinted_isotipo(color_rgb: tuple[int, int, int], size_px: int) -> Image.Image:
    iso = Image.open(LOGOS_DIR / "isotipo_radar.png").convert("RGBA")
    a = iso.getchannel("A")
    bbox = a.getbbox()
    if bbox:
        a = a.crop(bbox)
    a = a.resize((size_px, size_px), Image.Resampling.LANCZOS)
    out = Image.new("RGBA", (size_px, size_px), (*color_rgb, 255))
    out.putalpha(a)
    return out


def trim_outer_black_frame(im: Image.Image, thr: int = 58, max_scan: int = 36) -> Image.Image:
    rgb = im.convert("RGB")
    w, h = rgb.size
    px = rgb.load()

    def is_dark_row(y):
        vals = [max(px[x, y]) for x in range(0, w, max(1, w // 60))]
        return sum(1 for v in vals if v <= thr) >= len(vals) * 0.72

    def is_dark_col(x):
        vals = [max(px[x, y]) for y in range(0, h, max(1, h // 60))]
        return sum(1 for v in vals if v <= thr) >= len(vals) * 0.72

    top = 0
    while top < max_scan and is_dark_row(top):
        top += 1
    bot = h - 1
    while bot > h - max_scan and is_dark_row(bot):
        bot -= 1
    left = 0
    while left < max_scan and is_dark_col(left):
        left += 1
    right = w - 1
    while right > w - max_scan and is_dark_col(right):
        right -= 1
    return im.crop((left + 4, top + 4, right - 3, bot - 3))


def rebuild_34_dragon():
    im = Image.open(SRC_34).convert("RGBA")
    im = trim_outer_black_frame(im)
    # Escalado limpio para Ropero 3D HD (< 1.2 MB)
    w, h = im.size
    max_side = 1220
    if max(w, h) > max_side:
        sc = max_side / float(max(w, h))
        im = im.resize((int(round(w * sc)), int(round(h * sc))), Image.Resampling.LANCZOS)
    w, h = im.size

    # Máscara con esquinas editoriales sutilmente redondeadas + filete turquesa fino (estilo póster de colección)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius=24, fill=255)
    im.putalpha(mask)

    draw = ImageDraw.Draw(im)
    draw.rounded_rectangle((1, 1, w - 2, h - 2), radius=24, outline=(103, 232, 249, 175), width=3)

    iso_sz = 46
    iso = make_tinted_isotipo((103, 232, 249), iso_sz)
    canvas = Image.new("RGBA", (w, h + 18 + iso_sz + 8), (0, 0, 0, 0))
    canvas.alpha_composite(im, (0, 0))
    canvas.alpha_composite(iso, ((w - iso_sz) // 2, h + 16))

    out = ARTES_WEB / "arte_34_espiritu_rio.png"
    canvas.save(out, "PNG", optimize=True)
    print(f"OK #34 póster Haku completo -> {canvas.size} ({out.stat().st_size // 1024} KB)")


def render_32_and_34():
    py = sys.executable
    script = str(ROOT / "scripts" / "render_feed_poster.py")

    jobs = [
        # #32 Oni Varsity: un poco llegando al borde de abajo y medio al lado (asimétrico)
        (
            "32_oni_varsity", "Negro", True,
            "assets/artes_web/arte_32_oni_varsity.png",
            {"cx": 0.56, "cy": 0.62, "w": 0.46, "h": 0.58},
            [],
            [{"img": "assets/artes_frente/back_32_oni_nape.png", "cx": 0.50, "cy": 0.28, "w": 0.16, "h": 0.24}],
            "#140910", "#E11D48",
        ),
        # #34 Espíritu del Río (Haku): póster completo intacto
        (
            "34_espiritu_rio", "Negro", False,
            "assets/artes_web/arte_34_espiritu_rio.png",
            {"cx": 0.50, "cy": 0.49, "w": 0.48, "h": 0.62},
            [{"img": "assets/artes_frente/front_34_rio_pecho.png", "cx": 0.60, "cy": 0.35, "w": 0.10, "h": 0.20}],
            [],
            "#0F0A1E", "#22D3EE",
        ),
    ]

    for slug, color, is_front, main_art, main_box, f_layers, b_layers, bg_col, accent in jobs:
        base_args = [
            "--color", color,
            "--main-art", main_art,
            "--main-box", json.dumps(main_box),
            "--front-layers", json.dumps(f_layers),
            "--back-layers", json.dumps(b_layers),
            "--bg-mode", "art",
            "--bg-color", bg_col,
            "--accent", accent,
            "--logo-pos", "top-right",
        ]
        if is_front:
            base_args.append("--front-main")

        for aspect, prefix in (("feed", "feed"), ("story", "story_poster")):
            out_rel = f"assets/redes/{prefix}_{slug}.jpg"
            subprocess.run([py, script, *base_args, "--aspect", aspect, "--out", out_rel], check=True)
            shutil.copy2(ROOT / out_rel, ART_BRAIN / Path(out_rel).name)


def main():
    rebuild_34_dragon()
    render_32_and_34()


if __name__ == "__main__":
    main()
