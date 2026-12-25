#!/usr/bin/env python3
"""Genera los íconos/detalles frontales temáticos (0 cuota IA, puro Pillow) para Tanda 1 (#31, #33, #34, #35, #36, #37).
Regla permanente ON RAD4R:
  - PROHIBIDO poner el logo ON RAD4R en el pecho delantero.
  - Cada prenda de espalda protagonista lleva un detalle complementario temático coherente con su espalda.
"""

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "assets" / "artes_frente"
SRC_ORIG = Path(r"C:\Users\beyma\Mi unidad\00_Trabajo_Activo\ON_RAD4R_Tienda\03_Insumos_Originales\Drop_03_Tanda1_ORIGINALES")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def finish_icon(im: Image.Image, out_path: Path, target_size: int = 420) -> Image.Image:
    bbox = im.getbbox()
    if bbox:
        pad = 18
        x0, y0, x1, y1 = bbox
        im = im.crop((max(0, x0 - pad), max(0, y0 - pad), min(im.width, x1 + pad), min(im.height, y1 + pad)))
    w, h = im.size
    scale = target_size / float(max(w, h))
    im = im.resize((max(1, int(round(w * scale))), max(1, int(round(h * scale)))), Image.Resampling.LANCZOS)
    im.save(out_path, "PNG", optimize=True)
    print(f"OK front icon: {out_path.name} -> {im.size}")
    return im


def make_31_radar(out_path: Path):
    S = 800
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = S // 2
    white = (244, 244, 245, 255)
    red = (220, 38, 38, 255)

    # Anillo exterior discontinuo
    for deg in range(0, 360, 24):
        d.arc((c - 280, c - 280, c + 280, c + 280), start=deg, end=deg + 14, fill=white, width=14)
    # Anillo medio rojo
    d.ellipse((c - 180, c - 180, c + 180, c + 180), outline=red, width=13)
    # Anillo interior blanco
    d.ellipse((c - 72, c - 72, c + 72, c + 72), outline=white, width=10)
    # Mira
    d.line((c, 48, c, c - 110), fill=white, width=12)
    d.line((c, c + 110, c, S - 48), fill=white, width=12)
    d.line((48, c, c - 110, c), fill=white, width=12)
    d.line((c + 110, c, S - 48, c), fill=white, width=12)
    # Barrido rojo
    d.line((c, c, c + 195, c - 195), fill=red, width=14)
    d.ellipse((c - 18, c - 18, c + 18, c + 18), fill=red)
    d.ellipse((c + 135 - 22, c - 135 - 22, c + 135 + 22, c - 135 + 22), fill=red)
    finish_icon(im, out_path, 420)


def make_33_alma_tinta(out_path: Path):
    S = 800
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ink = (17, 17, 20, 255)
    c = S // 2

    # Cuernos blackwork
    left_horn = [(210, 360), (145, 220), (165, 110), (255, 65), (218, 165), (240, 255), (305, 320)]
    right_horn = [(S - x, y) for (x, y) in left_horn]
    d.polygon(left_horn, fill=ink)
    d.polygon(right_horn, fill=ink)

    # Aro gótico central
    d.ellipse((c - 175, c - 140, c + 175, c + 210), outline=ink, width=22)
    for deg in range(0, 360, 20):
        d.arc((c - 135, c - 100, c + 135, c + 170), start=deg, end=deg + 10, fill=ink, width=8)

    # Gota central de tinta
    drop_pts = []
    for i in range(40):
        t = i / 39.0 * math.pi * 2
        if t <= math.pi:
            x = c + math.sin(t) * 98
            y = c + 55 - math.cos(t) * 105
        else:
            x = c + math.sin(t) * 98
            y = c + 55 - math.cos(t) * 105
        drop_pts.append((x, y))
    d.polygon([(c, c - 110), (c + 82, c + 30), (c + 96, c + 95), (c + 64, c + 150), (c, c + 168), (c - 64, c + 150), (c - 96, c + 95), (c - 82, c + 30)], fill=ink)
    # Brillo interno
    d.arc((c - 58, c + 18, c + 10, c + 128), start=125, end=225, fill=(245, 245, 244, 255), width=12)

    # Salpicaduras de tinta
    for sx, sy, sr in [(165, 490, 16), (635, 490, 16), (c, 675, 18), (c, 730, 11)]:
        d.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=ink)

    finish_icon(im, out_path, 420)


def make_34_espiritu_rio(out_path: Path):
    S = 800
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    teal = (45, 212, 191, 255)
    pearl = (224, 242, 254, 255)
    gold = (234, 179, 8, 255)
    lilac = (167, 139, 250, 255)

    # Espiral del dragón del río (turquesa + filo perlado)
    pts = []
    for i in range(120):
        t = i / 119.0
        ang = t * 2.8 * math.pi + 0.6
        rad = 260 * (1.0 - t * 0.68)
        x = 415 + math.cos(ang) * rad
        y = 385 + math.sin(ang) * rad * 0.85
        pts.append((x, y))
    d.line(pts, fill=teal, width=32, joint="curve")
    d.line(pts[:75], fill=pearl, width=12, joint="curve")

    # Cuernos dorados del espíritu
    d.line([(350, 200), (320, 120), (365, 65)], fill=gold, width=18, joint="curve")
    d.line([(450, 190), (470, 105), (525, 75)], fill=gold, width=18, joint="curve")

    # Ondas de agua abajo
    wave1 = [(140 + i * 26, 625 + math.sin(i * 0.65) * 24) for i in range(21)]
    wave2 = [(200 + i * 20, 685 + math.cos(i * 0.65) * 16) for i in range(21)]
    d.line(wave1, fill=teal, width=16, joint="curve")
    d.line(wave2, fill=lilac, width=11, joint="curve")

    finish_icon(im, out_path, 420)


def extract_35_chest_from_orig(out_path: Path):
    """Extrae el sello rojo + caligrafía vertical japonesa directamente de 35_refugio_lluvia_orig.png."""
    im = Image.open(SRC_ORIG / "35_refugio_lluvia_orig.png").convert("RGBA")
    w, h = im.size
    crop = im.crop((int(w * 0.06), int(h * 0.13), int(w * 0.16), int(h * 0.39)))
    cw, ch = crop.size
    px = crop.load()

    samples = [px[4, 4], px[cw - 5, 4], px[4, ch - 5], px[cw - 5, ch - 5]]
    br = sum(c[0] for c in samples) / 4.0
    bg_g = sum(c[1] for c in samples) / 4.0
    bb = sum(c[2] for c in samples) / 4.0

    dist_lo = 30.0
    dist_hi = 68.0
    for y in range(ch):
        for x in range(cw):
            r, g, b, _ = px[x, y]
            d = math.sqrt((r - br) ** 2 + (g - bg_g) ** 2 + (b - bb) ** 2)
            if d <= dist_lo:
                px[x, y] = (0, 0, 0, 0)
            elif d < dist_hi:
                t = ((d - dist_lo) / (dist_hi - dist_lo)) ** 1.1
                px[x, y] = (r, g, b, int(round(t * 255)))

    finish_icon(crop, out_path, 420)


def make_36_peace_goose(out_path: Path):
    S = 800
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    white = (248, 250, 252, 255)
    dark = (15, 23, 42, 255)
    orange = (249, 115, 22, 255)
    blade = (226, 232, 240, 255)
    crimson = (220, 38, 38, 255)

    # Cuello y cabeza del ganso
    goose = [
        (210, 670), (200, 520), (225, 360), (285, 260),
        (365, 220), (455, 245), (485, 310), (450, 370),
        (390, 415), (365, 510), (380, 670)
    ]
    d.polygon(goose, fill=white, outline=dark, width=12)

    # Ojo enojado
    d.ellipse((395, 285, 425, 315), fill=dark)
    d.line((375, 262, 435, 282), fill=dark, width=12)

    # Pico naranja
    beak = [(472, 295), (605, 272), (620, 305), (470, 345)]
    d.polygon(beak, fill=orange, outline=dark, width=10)

    # Cuchillo en el pico
    knife_blade = [(570, 270), (745, 180), (755, 210), (665, 285), (578, 302)]
    d.polygon(knife_blade, fill=blade, outline=dark, width=10)
    knife_handle = [(505, 310), (572, 276), (582, 308), (515, 342)]
    d.polygon(knife_handle, fill=crimson, outline=dark, width=9)

    finish_icon(im, out_path, 420)


def make_37_neon_caido(out_path: Path):
    S = 840
    glow_layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dg = ImageDraw.Draw(glow_layer)
    base = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    db = ImageDraw.Draw(base)

    c = S // 2
    green = (34, 197, 94, 255)
    dark_green = (20, 83, 45, 255)
    purple = (168, 85, 247, 255)
    deep_purple = (88, 28, 135, 255)
    void = (15, 7, 24, 255)

    # Alas caídas izquierda y derecha
    left_wing = [(340, 440), (205, 365), (65, 385), (155, 445), (90, 515), (195, 520), (145, 595), (290, 625), (335, 535)]
    right_wing = [(S - x, y) for (x, y) in left_wing]
    db.polygon(left_wing, fill=deep_purple, outline=purple, width=11)
    db.polygon(right_wing, fill=deep_purple, outline=purple, width=11)

    # Filo neón verde superior de las alas
    dg.line([(65, 385), (205, 365), (340, 440)], fill=green, width=16, joint="curve")
    dg.line([(S - 65, 385), (S - 205, 365), (S - 340, 440)], fill=green, width=16, joint="curve")
    db.line([(65, 385), (205, 365), (340, 440)], fill=green, width=12, joint="curve")
    db.line([(S - 65, 385), (S - 205, 365), (S - 340, 440)], fill=green, width=12, joint="curve")

    # Cuernos neón verde
    left_horn = [(350, 340), (270, 260), (245, 145), (305, 65), (295, 170), (325, 255), (385, 315)]
    right_horn = [(S - x, y) for (x, y) in left_horn]
    dg.polygon(left_horn, fill=green)
    dg.polygon(right_horn, fill=green)
    db.polygon(left_horn, fill=dark_green, outline=green, width=11)
    db.polygon(right_horn, fill=dark_green, outline=green, width=11)

    # Rombo cyber central
    outer_diamond = [(c, 260), (c + 86, 420), (c, 580), (c - 86, 420)]
    inner_diamond = [(c, 315), (c + 48, 420), (c, 525), (c - 48, 420)]
    dg.polygon(inner_diamond, fill=green)
    db.polygon(outer_diamond, fill=void, outline=purple, width=12)
    db.polygon(inner_diamond, fill=green)
    db.ellipse((c - 20, 400, c + 20, 440), fill=void)

    glow_blurred = glow_layer.filter(ImageFilter.GaussianBlur(14))
    out = Image.alpha_composite(glow_blurred, base)
    finish_icon(out, out_path, 460)


def main():
    make_31_radar(OUT_DIR / "front_31_senal_nocturna.png")
    make_33_alma_tinta(OUT_DIR / "front_33_alma_tinta.png")
    make_34_espiritu_rio(OUT_DIR / "front_34_espiritu_rio.png")
    extract_35_chest_from_orig(OUT_DIR / "front_35_refugio_lluvia.png")
    make_36_peace_goose(OUT_DIR / "front_36_peace_never_option.png")
    make_37_neon_caido(OUT_DIR / "front_37_neon_caido.png")


if __name__ == "__main__":
    main()
