#!/usr/bin/env python3
"""Procesa los 4 nuevos artes generados (remueve fondo negro a RGBA limpio),
crea el arte tipográfico Sencillo de Música/Rap (SIN RUIDO / SOLO BARRAS),
y genera versiones web optimizadas de los 13 artes."""

import argparse
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ARTES_DIR = ROOT / "assets" / "artes"
OUT_WEB_ARTES = ROOT / "assets" / "artes_web"
OUT_WEB_ARTES.mkdir(parents=True, exist_ok=True)


def black_bg_to_alpha(src_path: Path, dst_path: Path, low=18, high=58, trim_edge=12):
    """Convierte fondo negro puro a transparente manteniendo brillo y neón limpio (pure Pillow)."""
    im = Image.open(src_path).convert("RGB")
    if trim_edge > 0 and im.width > trim_edge * 4 and im.height > trim_edge * 4:
        im = im.crop((trim_edge, trim_edge, im.width - trim_edge, im.height - trim_edge))
    r, g, b = im.split()
    mx = ImageChops.lighter(ImageChops.lighter(r, g), b)
    lum = im.convert("L")
    signal = ImageChops.lighter(mx, lum)

    span = float(high - low)
    alpha_lut = []
    for v in range(256):
        t = max(0.0, min(1.0, (v - low) / span))
        alpha_lut.append(int(round((t ** 0.85) * 255)))
    alpha = signal.point(alpha_lut)

    # Boost semi-transparent RGB gently to avoid dark JPEG compression halo
    boost_lut = [min(255, int(round(c * 1.45))) if c > 0 else 0 for c in range(256)]
    r_b = r.point(boost_lut)
    g_b = g.point(boost_lut)
    b_b = b.point(boost_lut)

    out = Image.merge("RGBA", (r_b, g_b, b_b, alpha))
    solid_mask = alpha.point(lambda a: 255 if a >= 235 else 0)
    orig_rgba = im.convert("RGBA")
    orig_rgba.putalpha(alpha)
    out = Image.composite(orig_rgba, out, solid_mask)

    bbox = out.getbbox()
    if bbox:
        pad = 16
        x0 = max(0, bbox[0] - pad)
        y0 = max(0, bbox[1] - pad)
        x1 = min(out.width, bbox[2] + pad)
        y1 = min(out.height, bbox[3] + pad)
        out = out.crop((x0, y0, x1, y1))
    out.save(dst_path, "PNG", optimize=True)
    print(f"Alpha cleaned: {dst_path.name} -> {out.size}")


def build_rap_phrase_art(dst_path: Path):
    """Crea arte tipográfico DTF limpio para Música / Rap (Sencillo pecho)."""
    w, h = 1000, 720
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    font_bold = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
    font_mono = "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf"

    f_tag = ImageFont.truetype(font_mono, 28)
    f_big = ImageFont.truetype(font_bold, 118)
    f_sub = ImageFont.truetype(font_bold, 118)
    f_foot = ImageFont.truetype(font_mono, 30)

    cy = 96
    cx = w // 2
    draw.line([(90, cy), (cx - 48, cy)], fill=(192, 132, 252, 255), width=4)
    draw.line([(cx + 48, cy), (w - 90, cy)], fill=(192, 132, 252, 255), width=4)
    draw.ellipse([(cx - 26, cy - 26), (cx + 26, cy + 26)], outline=(248, 250, 252, 255), width=4)
    draw.ellipse([(cx - 9, cy - 9), (cx + 9, cy + 9)], fill=(168, 85, 247, 255))
    draw.line([(cx, cy - 36), (cx, cy + 36)], fill=(248, 250, 252, 255), width=3)

    tag = "RAD4R // FRECUENCIA CALI"
    tb = draw.textbbox((0, 0), tag, font=f_tag)
    draw.text(((w - (tb[2] - tb[0])) // 2, 152), tag, font=f_tag, fill=(192, 132, 252, 255))

    l1 = "SIN RUIDO"
    b1 = draw.textbbox((0, 0), l1, font=f_big)
    draw.text(((w - (b1[2] - b1[0])) // 2, 224), l1, font=f_big, fill=(248, 250, 252, 255))

    l2 = "SOLO BARRAS"
    b2 = draw.textbbox((0, 0), l2, font=f_sub)
    draw.text(((w - (b2[2] - b2[0])) // 2, 356), l2, font=f_sub, fill=(232, 121, 249, 255))

    bars = [18, 34, 58, 26, 70, 42, 82, 30, 62, 40, 22]
    total_bw = len(bars) * 28 - 12
    bx0 = (w - total_bw) // 2
    base_y = 590
    for i, bh in enumerate(bars):
        x = bx0 + i * 28
        color = (168, 85, 247, 255) if i % 2 == 0 else (248, 250, 252, 255)
        draw.rounded_rectangle([(x, base_y - bh // 2), (x + 14, base_y + bh // 2)], radius=5, fill=color)

    foot = "4R // RAP EDITION"
    fb = draw.textbbox((0, 0), foot, font=f_foot)
    draw.text(((w - (fb[2] - fb[0])) // 2, 650), foot, font=f_foot, fill=(226, 232, 240, 230))

    bbox = img.getbbox()
    if bbox:
        img = img.crop((max(0, bbox[0] - 20), max(0, bbox[1] - 20), min(w, bbox[2] + 20), min(h, bbox[3] + 20)))
    img.save(dst_path, "PNG", optimize=True)
    print(f"Generated rap phrase art: {dst_path.name} -> {img.size}")


def export_web_optimized(src_path: Path, dst_path: Path, max_dim=440):
    im = Image.open(src_path).convert("RGBA")
    im.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
    im.save(dst_path, "PNG", optimize=True)


def parse_hex_rgba(hex_color: str) -> tuple[int, int, int, int]:
    """Convierte un color hexadecimal (#RRGGBB o RRGGBB) a tupla RGBA opaca."""
    cleaned = hex_color.strip().lstrip("#")
    if len(cleaned) == 3:
        cleaned = "".join(c * 2 for c in cleaned)
    if len(cleaned) != 6:
        raise ValueError(f"Color hexadecimal inválido: {hex_color}")
    r = int(cleaned[0:2], 16)
    g = int(cleaned[2:4], 16)
    b = int(cleaned[4:6], 16)
    return (r, g, b, 255)


def add_alignment_guides(
    src_path: Path,
    dst_path: Path,
    garment_hex: str = "#09090B",
    guide_contrast: bool = False,
    offset_px: int = 200,
    stroke_px: int = 6,
    arm_len: int = 95,
) -> Path:
    """Dibuja 4 escuadras de esquina (95 px) y 4 marcas en T centradas a 180-230 px
    por fuera del bounding box del PNG (grosor 6 px a 300 DPI) sin alterar el arte ni su alfa."""
    if not (180 <= offset_px <= 230):
        raise ValueError(f"offset_px debe estar entre 180 y 230 px (recibido: {offset_px})")

    im = Image.open(src_path).convert("RGBA")
    bbox = im.getbbox() or (0, 0, im.width, im.height)
    bx0, by0, bx1, by1 = bbox

    gx0 = bx0 - offset_px
    gy0 = by0 - offset_px
    gx1 = bx1 + offset_px
    gy1 = by1 + offset_px

    stem_len = 45
    margin = stem_len + 20
    pad_left = max(0, margin - gx0)
    pad_top = max(0, margin - gy0)
    pad_right = max(0, (gx1 + margin) - im.width)
    pad_bottom = max(0, (gy1 + margin) - im.height)

    canvas = Image.new(
        "RGBA",
        (im.width + pad_left + pad_right, im.height + pad_top + pad_bottom),
        (0, 0, 0, 0),
    )
    canvas.paste(im, (pad_left, pad_top))

    x0 = gx0 + pad_left
    y0 = gy0 + pad_top
    x1 = gx1 + pad_left
    y1 = gy1 + pad_top
    cx = (x0 + x1) // 2
    cy = (y0 + y1) // 2
    half_arm = arm_len // 2

    rgba = parse_hex_rgba(garment_hex)
    if guide_contrast:
        lum = 0.299 * rgba[0] + 0.587 * rgba[1] + 0.114 * rgba[2]
        rgba = (255, 255, 255, 255) if lum < 128 else (9, 9, 11, 255)

    draw = ImageDraw.Draw(canvas)

    # 4 escuadras de esquina (95 px de largo)
    corners = [
        [(x0, y0 + arm_len), (x0, y0), (x0 + arm_len, y0)],
        [(x1 - arm_len, y0), (x1, y0), (x1, y0 + arm_len)],
        [(x0, y1 - arm_len), (x0, y1), (x0 + arm_len, y1)],
        [(x1 - arm_len, y1), (x1, y1), (x1, y1 - arm_len)],
    ]
    for pts in corners:
        draw.line(pts, fill=rgba, width=stroke_px, joint="curve")

    # 4 marcas en T centradas (superior, inferior, izquierda, derecha)
    draw.line([(cx - half_arm, y0), (cx + half_arm, y0)], fill=rgba, width=stroke_px)
    draw.line([(cx, y0), (cx, y0 - stem_len)], fill=rgba, width=stroke_px)

    draw.line([(cx - half_arm, y1), (cx + half_arm, y1)], fill=rgba, width=stroke_px)
    draw.line([(cx, y1), (cx, y1 + stem_len)], fill=rgba, width=stroke_px)

    draw.line([(x0, cy - half_arm), (x0, cy + half_arm)], fill=rgba, width=stroke_px)
    draw.line([(x0, cy), (x0 - stem_len, cy)], fill=rgba, width=stroke_px)

    draw.line([(x1, cy - half_arm), (x1, cy + half_arm)], fill=rgba, width=stroke_px)
    draw.line([(x1, cy), (x1 + stem_len, cy)], fill=rgba, width=stroke_px)

    dst_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(dst_path, "PNG", dpi=(300, 300), optimize=True)
    print(f"Guides added ({garment_hex}, contrast={guide_contrast}): {dst_path.name} -> {canvas.size}")
    return dst_path


def run_batch_artes():
    pairs = [
        ("musica_barras_boombox_raw.jpg", "musica_barras_boombox.png", 18, 48),
        ("musica_frecuencia_skull_raw.jpg", "musica_frecuencia_skull.png", 18, 48),
        ("sencillo_rad_wave_raw.jpg", "sencillo_rad_wave.png", 36, 118),
        ("sencillo_kitsune_neon_raw.jpg", "sencillo_kitsune_neon.png", 36, 118),
    ]
    for raw_name, clean_name, lo, hi in pairs:
        black_bg_to_alpha(ARTES_DIR / raw_name, ARTES_DIR / clean_name, low=lo, high=hi)

    build_rap_phrase_art(ARTES_DIR / "sencillo_barras_cali.png")

    all_artes = [
        "arte_05_naruto.png",
        "arte_06_obito.png",
        "arte_08_valle_del_fin.png",
        "arte_24_rei_ayanami.png",
        "arte_20_gengar_sumie.png",
        "arte_25_oni_neon.png",
        "arte_27_koi_espalda.png",
        "arte_28_aldous_huxley.png",
        "musica_barras_boombox.png",
        "musica_frecuencia_skull.png",
        "sencillo_rad_wave.png",
        "sencillo_kitsune_neon.png",
        "sencillo_barras_cali.png",
    ]
    for name in all_artes:
        export_web_optimized(ARTES_DIR / name, OUT_WEB_ARTES / name, max_dim=440)
        print(f"Web art ready: {name}")


def main():
    parser = argparse.ArgumentParser(description="Procesamiento de artes DTF ON RAD4R")
    parser.add_argument("--add-guides", action="store_true", help="Agrega marcas finas de registro fuera del bounding box del PNG")
    parser.add_argument("--input", type=Path, help="Ruta del PNG de entrada para --add-guides")
    parser.add_argument("--output", type=Path, help="Ruta del PNG de salida para --add-guides")
    parser.add_argument("--garment-hex", default="#09090B", help="Color hex de la prenda (ej. #09090B o #FFFFFF)")
    parser.add_argument("--guide-contrast", action="store_true", help="Invierte el color de las guías a alto contraste para recorte manual")
    parser.add_argument("--guide-offset", type=int, default=200, help="Distancia en px (180-230) por fuera del bounding box (default: 200)")
    args = parser.parse_args()

    if args.add_guides:
        if not args.input:
            parser.error("--add-guides requiere --input <ruta.png>")
        out_path = args.output or args.input.with_name(f"{args.input.stem}_guides.png")
        add_alignment_guides(
            src_path=args.input,
            dst_path=out_path,
            garment_hex=args.garment_hex,
            guide_contrast=args.guide_contrast,
            offset_px=args.guide_offset,
        )
        return

    run_batch_artes()


if __name__ == "__main__":
    main()
