#!/usr/bin/env python3
"""Genera mockups consistentes (720x900 JPEG optimizado) para los 13 diseños del catálogo,
y una silueta PNG transparente del frente/espalda de camiseta para el simulador de color en vivo."""

from pathlib import Path
from PIL import Image, ImageChops, ImageEnhance, ImageOps

ROOT = Path("/home/antigravity/onrad4r-tienda-mvp")
ARTES_DIR = ROOT / "assets" / "artes"
BASES_DIR = ROOT / "assets" / "bases"
MOCKUPS_DIR = ROOT / "assets" / "mockups"
MOCKUPS_DIR.mkdir(parents=True, exist_ok=True)


def prepare_canvas(base_path: Path, crop_box_norm, target_size=(720, 900)):
    im = Image.open(base_path).convert("RGB")
    w, h = im.size
    x0 = int(w * crop_box_norm[0])
    y0 = int(h * crop_box_norm[1])
    x1 = int(w * crop_box_norm[2])
    y1 = int(h * crop_box_norm[3])
    cropped = im.crop((x0, y0, x1, y1))
    return ImageOps.fit(cropped, target_size, method=Image.Resampling.LANCZOS)


def apply_print(base_img: Image.Image, art_path: Path, box_norm, blend_fabric=0.14, is_light_shirt=False):
    """Compone un arte DTF sobre la camiseta respetando pliegues sutiles de tela."""
    canvas = base_img.copy().convert("RGBA")
    cw, ch = canvas.size
    bx, by, bw, bh = box_norm
    max_w = int(cw * bw)
    max_h = int(ch * bh)

    art = Image.open(art_path).convert("RGBA")
    art.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)

    px = int(cw * bx) - art.width // 2
    py = int(ch * by) - art.height // 2

    if blend_fabric > 0:
        # Subtle fabric fold modulation from underlying shirt luminance
        patch = base_img.crop((px, py, px + art.width, py + art.height)).convert("L")
        if not is_light_shirt:
            # Normalize dark fabric folds around ~235 so print stays vibrant
            hi = max(patch.getextrema()[1], 40)
            scale = 235.0 / hi
            patch = patch.point(lambda v: min(255, int(v * scale * 0.38 + 160)))
        else:
            patch = patch.point(lambda v: min(255, int(v * 0.96 + 10)))
        patch_rgb = Image.merge("RGB", (patch, patch, patch))
        art_rgb = art.convert("RGB")
        multiplied = ImageChops.multiply(art_rgb, patch_rgb)
        blended_rgb = Image.blend(art_rgb, multiplied, blend_fabric)
        art_final = blended_rgb.convert("RGBA")
        art_final.putalpha(art.getchannel("A"))
    else:
        art_final = art

    canvas.alpha_composite(art_final, (px, py))
    return canvas.convert("RGB")


def main():
    # Crop boxes tuned to frame the hanging shirt tightly in 4:5 (720x900)
    dark_back = prepare_canvas(BASES_DIR / "base_negra_espalda.jpg", (0.04, 0.21, 0.96, 0.85))
    dark_front = prepare_canvas(BASES_DIR / "base_negra_perchero.jpg", (0.04, 0.21, 0.96, 0.85))
    light_front = prepare_canvas(BASES_DIR / "base_blanco_hueso.jpg", (0.06, 0.14, 0.94, 0.88))

    # Box norm: (center_x, center_y, max_width_ratio, max_height_ratio)
    SPECS = [
        # Anime (5 Full)
        ("01_naruto_sage", dark_back, "arte_05_naruto.png", (0.50, 0.50, 0.36, 0.42), False),
        ("02_obito_uchiha", dark_back, "arte_06_obito.png", (0.50, 0.50, 0.36, 0.42), False),
        ("03_valle_del_fin", dark_back, "arte_08_valle_del_fin.png", (0.50, 0.50, 0.35, 0.42), False),
        ("04_rei_ayanami", dark_back, "arte_24_rei_ayanami.png", (0.50, 0.50, 0.36, 0.42), False),
        ("05_gengar_sumie", light_front, "arte_20_gengar_sumie.png", (0.49, 0.53, 0.35, 0.44), True),
        # Musica / Rap (2 Full + 2 Sencillo)
        ("06_barras_boombox", dark_back, "musica_barras_boombox.png", (0.50, 0.50, 0.38, 0.42), False),
        ("07_frecuencia_skull", dark_back, "musica_frecuencia_skull.png", (0.50, 0.50, 0.38, 0.40), False),
        ("08_rad_wave", dark_front, "sencillo_rad_wave.png", (0.58, 0.37, 0.14, 0.14), False),
        ("09_solo_barras", dark_front, "sencillo_barras_cali.png", (0.50, 0.38, 0.26, 0.18), False),
        # Urbano / Culto (2 Full + 2 Sencillo)
        ("10_oni_neon", dark_back, "arte_25_oni_neon.png", (0.50, 0.50, 0.34, 0.44), False),
        ("11_koi_dual", light_front, "arte_27_koi_espalda.png", (0.49, 0.53, 0.35, 0.44), True),
        ("12_aldous_huxley", dark_front, "arte_28_aldous_huxley.png", (0.50, 0.39, 0.26, 0.20), False),
        ("13_kitsune_neon", dark_front, "sencillo_kitsune_neon.png", (0.58, 0.37, 0.14, 0.14), False),
    ]

    for slug, base, art_file, box, is_light in SPECS:
        out = apply_print(base, ARTES_DIR / art_file, box, blend_fabric=0.16, is_light_shirt=is_light)
        dst = MOCKUPS_DIR / f"mockup_{slug}.jpg"
        out.save(dst, "JPEG", quality=86, optimize=True)
        print(f"Mockup saved: {dst.name} ({dst.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
