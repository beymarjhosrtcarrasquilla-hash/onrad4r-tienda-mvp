#!/usr/bin/env python3
"""Ensamblador oficial 0-cuota de ON RAD4R.
Toma el Banco de Bases Limpias (assets/bases/flatlay_*), tiñe la prenda a cualquier color real,
apila SIEMPRE correctamente según frontMain:
  - frontMain = False: FRENTE atrás (arriba-izq) + ESPALDA adelante (abajo-der)
  - frontMain = True : ESPALDA atrás (arriba-izq) + FRENTE adelante (abajo-der)
Estampa los PNG DTF con modulación natural sobre pliegues + logo_negro.png oficial en 1080x1920.
Opcionalmente invoca scripts/render_drop_story.py para generar la historia 1080x1920 Dual-Look.
Puro Python + Pillow (cero numpy).
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
BASES_DIR = ROOT / "assets" / "bases"
LOGOS_DIR = ROOT / "assets" / "logos"
OUT_SIZE = (1080, 1920)

# Curvas realistas de algodón mate por color (sombra -> medio -> luz)
COLOR_RAMPS = {
    "Negro":          ((14, 15, 19),   (30, 31, 36),   (54, 56, 63)),
    "Gris Oscuro":    ((34, 36, 42),   (64, 67, 75),   (98, 102, 112)),
    "Verde Botella":  ((10, 29, 21),   (24, 64, 46),   (48, 104, 78)),
    "Azul Oscuro":    ((12, 19, 38),   (26, 42, 78),   (50, 74, 122)),
    "Vinotinto":      ((40, 11, 18),   (86, 24, 38),   (132, 48, 64)),
    "Hueso":          ((190, 184, 173),(228, 222, 211),(245, 241, 234)),
    "Beige":          ((176, 160, 134),(216, 200, 174),(238, 226, 204)),
    "Blanco":         ((202, 204, 209),(236, 237, 240),(252, 252, 253)),
    "Azul Celeste":   ((92, 146, 186), (138, 194, 228),(184, 226, 248)),
    "Gris Jaspe":     ((126, 130, 138),(168, 172, 180),(206, 210, 216)),
}


def load_font(size: int, bold: bool = True):
    candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def hex_to_ramp(hex_str: str):
    h = hex_str.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    dark = (max(0, int(r * 0.45)), max(0, int(g * 0.45)), max(0, int(b * 0.45)))
    mid = (r, g, b)
    light = (min(255, int(r + (255 - r) * 0.24)), min(255, int(g + (255 - g) * 0.24)), min(255, int(b + (255 - b) * 0.24)))
    return dark, mid, light


def tint_shirt(master_rgba: Image.Image, color_spec: str) -> Image.Image:
    """Tiñe una camiseta maestra gris RGBA conservando pliegues, sombras y transparencia."""
    if color_spec in COLOR_RAMPS:
        c0, c1, c2 = COLOR_RAMPS[color_spec]
    elif color_spec.startswith("#") and len(color_spec.lstrip("#")) == 6:
        c0, c1, c2 = hex_to_ramp(color_spec)
    else:
        raise ValueError(f"Color desconocido '{color_spec}'. Usa uno de {list(COLOR_RAMPS)} o #RRGGBB.")

    gray = master_rgba.getchannel("L") if master_rgba.mode == "LA" else master_rgba.split()[0]
    alpha = master_rgba.getchannel("A")

    # Construir LUT de 256 entradas (luminancia 90..195 cubre 99% del algodón)
    lut_r, lut_g, lut_b = [], [], []
    for v in range(256):
        t = (v - 88.0) / 108.0
        if t < 0.0:
            t = 0.0
        elif t > 1.0:
            t = 1.0
        if t <= 0.55:
            u = t / 0.55
            rr = c0[0] + (c1[0] - c0[0]) * u
            gg = c0[1] + (c1[1] - c0[1]) * u
            bb = c0[2] + (c1[2] - c0[2]) * u
        else:
            u = (t - 0.55) / 0.45
            rr = c1[0] + (c2[0] - c1[0]) * u
            gg = c1[1] + (c2[1] - c1[1]) * u
            bb = c1[2] + (c2[2] - c1[2]) * u
        lut_r.append(max(0, min(255, int(round(rr)))))
        lut_g.append(max(0, min(255, int(round(gg)))))
        lut_b.append(max(0, min(255, int(round(bb)))))

    r_ch = gray.point(lut_r)
    g_ch = gray.point(lut_g)
    b_ch = gray.point(lut_b)
    return Image.merge("RGBA", (r_ch, g_ch, b_ch, alpha))


def apply_layer_on_shirt(shirt_rgba: Image.Image, layer: dict, blend: float = 0.38) -> Image.Image:
    """Estampa una capa PNG RGBA con realismo DTF mate sobre algodón (pliegues, textura de trama y enfoque).
    Puro Python + Pillow (cero NumPy).
    """
    from PIL import ImageEnhance, ImageFilter
    art_path = Path(layer["img"])
    if not art_path.is_absolute():
        art_path = ROOT / art_path
    art = Image.open(art_path).convert("RGBA")
    sw, sh = shirt_rgba.size
    max_w = int(sw * float(layer.get("w", 0.44)))
    max_h = int(sh * float(layer.get("h", 0.56)))
    art.thumbnail((max(1, max_w), max(1, max_h)), Image.Resampling.LANCZOS)

    # Micro-enfoque sutil tras el reescalado para conservar trazos limpios estilo DTF 300 DPI
    art_rgb = art.convert("RGB").filter(ImageFilter.UnsharpMask(radius=0.75, percent=42, threshold=2))
    art_a = art.getchannel("A")

    px = int(sw * float(layer.get("cx", 0.5))) - art.width // 2
    py = int(sh * float(layer.get("cy", 0.48))) - art.height // 2

    x0, y0 = max(0, px), max(0, py)
    x1, y1 = min(sw, px + art.width), min(sh, py + art.height)
    if x1 <= x0 or y1 <= y0:
        return shirt_rgba

    # Extraer luminosidad real de la tela bajo el estampado
    sub_l = shirt_rgba.crop((x0, y0, x1, y1)).convert("L").resize(art.size, Image.Resampling.LANCZOS)
    lo, hi = sub_l.getextrema()
    span = max(hi - lo, 24)

    # 1) Mapa de pliegues macro (iluminación/sombra real del algodón)
    fold_macro = sub_l.filter(ImageFilter.GaussianBlur(radius=3.5))
    mid = lo + span * 0.52
    fold = fold_macro.point(lambda v: max(135, min(255, int(218 + ((v - mid) / span) * 115))))
    fold_rgb = Image.merge("RGB", (fold, fold, fold))

    # 2) Micro-textura del tejido (high-pass para que la tinta mate tome grano de algodón real)
    soft_l = sub_l.filter(ImageFilter.GaussianBlur(radius=1.8))
    weave = ImageChops.subtract(sub_l, soft_l, scale=1, offset=128)
    weave_norm = weave.point(lambda v: max(205, min(255, int(236 + (v - 128) * 0.55))))
    weave_rgb = Image.merge("RGB", (weave_norm, weave_norm, weave_norm))

    # 3) Acabado DTF mate (evita negros digitales planos #000000 y brillos irreales)
    eff_blend = max(blend, 0.34)
    mod = Image.blend(art_rgb, ImageChops.multiply(art_rgb, fold_rgb), eff_blend)
    mod = Image.blend(mod, ImageChops.multiply(mod, weave_rgb), 0.30)
    mod = ImageEnhance.Contrast(mod).enhance(1.04)
    mod = ImageEnhance.Color(mod).enhance(0.98)

    # Recortar alpha con el alpha de la propia camiseta + suavizado de 0.3px para borde integrado
    mod_rgba = mod.convert("RGBA")
    shirt_alpha_crop = shirt_rgba.getchannel("A").crop((x0, y0, x1, y1)).resize(art.size, Image.Resampling.LANCZOS)
    final_a = ImageChops.multiply(art_a, shirt_alpha_crop)
    mod_rgba.putalpha(final_a)

    out = shirt_rgba.copy()
    out.alpha_composite(mod_rgba, (px, py))
    return out


def make_drop_shadow(shirt_rgba: Image.Image, offset=(10, 18), blur=20, opacity=0.42):
    a = shirt_rgba.getchannel("A").point(lambda v: int(v * opacity))
    pad = blur * 2 + max(abs(offset[0]), abs(offset[1]))
    sh = Image.new("RGBA", (shirt_rgba.width + pad * 2, shirt_rgba.height + pad * 2), (0, 0, 0, 0))
    black = Image.new("RGBA", shirt_rgba.size, (12, 12, 16, 255))
    black.putalpha(a)
    sh.paste(black, (pad + offset[0], pad + offset[1]))
    return sh.filter(ImageFilter.GaussianBlur(blur)), pad


def stamp_brand_header(canvas: Image.Image, subtitle: str):
    logo = Image.open(LOGOS_DIR / "logo_negro.png").convert("RGBA")
    logo_h = 84
    logo_w = max(1, int(logo.width * (logo_h / logo.height)))
    logo = logo.resize((logo_w, logo_h), Image.Resampling.LANCZOS)
    canvas.paste(logo, (64, 62), logo)
    if subtitle:
        draw = ImageDraw.Draw(canvas)
        draw.text((70, 62 + logo_h + 18), subtitle.upper(), fill=(78, 78, 88), font=load_font(27, True))


def main():
    ap = argparse.ArgumentParser(description="Ensamblador oficial ON RAD4R (0 cuota IA)")
    ap.add_argument("--color", required=True, help="Nombre de color ON RAD4R o #RRGGBB")
    ap.add_argument("--front-main", action="store_true", help="Si está activo, el diseño protagonista va al FRENTE (camiseta delantera adelante)")
    ap.add_argument("--main-art", required=True, help="Ruta al PNG transparente principal")
    ap.add_argument("--main-box", default='{"cx":0.50,"cy":0.49,"w":0.45,"h":0.58}', help="JSON cx,cy,w,h del arte principal")
    ap.add_argument("--front-layers", default="[]", help="JSON lista de capas extra para el FRENTE")
    ap.add_argument("--back-layers", default="[]", help="JSON lista de capas extra para la ESPALDA")
    ap.add_argument("--title", default="", help="Subtítulo breve debajo del logo ON RAD4R (ej. KUMA 04)")
    ap.add_argument("--blend", type=float, default=0.17, help="Intensidad de modulación de pliegues (0..0.35)")
    ap.add_argument("--out-flat", required=True, help="Ruta de salida JPG 1080x1920")
    ap.add_argument("--run-story", action="store_true", help="Ejecuta scripts/render_drop_story.py al finalizar")
    args = ap.parse_args()

    bg = Image.open(BASES_DIR / "flatlay_bg_concrete_9x16.jpg").convert("RGBA")
    if bg.size != OUT_SIZE:
        bg = ImageOps.fit(bg, OUT_SIZE, method=Image.Resampling.LANCZOS)

    master_front = Image.open(BASES_DIR / "flatlay_shirt_front_blank.png").convert("RGBA")
    master_back = Image.open(BASES_DIR / "flatlay_shirt_back_blank.png").convert("RGBA")

    shirt_front = tint_shirt(master_front, args.color)
    shirt_back = tint_shirt(master_back, args.color)

    main_box = json.loads(args.main_box)
    main_layer = {"img": args.main_art, **main_box}
    extra_front = json.loads(args.front_layers)
    extra_back = json.loads(args.back_layers)

    if args.front_main:
        for lyr in extra_back:
            shirt_back = apply_layer_on_shirt(shirt_back, lyr, args.blend)
        shirt_front = apply_layer_on_shirt(shirt_front, main_layer, args.blend)
        for lyr in extra_front:
            shirt_front = apply_layer_on_shirt(shirt_front, lyr, args.blend)
        # Regla infalible: ESPALDA atrás (arriba-izq), FRENTE adelante (abajo-der)
        rear_shirt, hero_shirt = shirt_back, shirt_front
    else:
        for lyr in extra_front:
            shirt_front = apply_layer_on_shirt(shirt_front, lyr, args.blend)
        shirt_back = apply_layer_on_shirt(shirt_back, main_layer, args.blend)
        for lyr in extra_back:
            shirt_back = apply_layer_on_shirt(shirt_back, lyr, args.blend)
        # Regla infalible: FRENTE atrás (arriba-izq), ESPALDA adelante (abajo-der)
        rear_shirt, hero_shirt = shirt_front, shirt_back

    # Escalar ambas prendas exactamente en proporción al layout oficial flat_01_valle_del_fin.jpg
    rear_w = 804
    rear_h = int(rear_shirt.height * (rear_w / rear_shirt.width))
    rear_rs = rear_shirt.resize((rear_w, rear_h), Image.Resampling.LANCZOS)

    hero_w = 776
    hero_h = int(hero_shirt.height * (hero_w / hero_shirt.width))
    hero_rs = hero_shirt.resize((hero_w, hero_h), Image.Resampling.LANCZOS)

    # 2 layouts según enfoque:
    # - frontMain=False: Frente atrás (arriba-izq), Espalda protagonista adelante (abajo-der)
    # - frontMain=True : Espalda atrás (arriba-der), Frente protagonista adelante (abajo-izq, 100% destapado)
    if args.front_main:
        rx, ry = 264, 300
        hx, hy = 34, 860
    else:
        rx, ry = 26, 286
        hx, hy = 282, 868

    sh_rear, pr = make_drop_shadow(rear_rs, offset=(8, 16), blur=22, opacity=0.34)
    bg.alpha_composite(sh_rear, (rx - pr, ry - pr))
    bg.alpha_composite(rear_rs, (rx, ry))

    sh_hero, ph = make_drop_shadow(hero_rs, offset=(12, 22), blur=26, opacity=0.44)
    bg.alpha_composite(sh_hero, (hx - ph, hy - ph))
    bg.alpha_composite(hero_rs, (hx, hy))

    out_rgb = bg.convert("RGB")
    stamp_brand_header(out_rgb, args.title)

    out_path = Path(args.out_flat)
    if not out_path.is_absolute():
        out_path = ROOT / out_path
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_rgb.save(out_path, "JPEG", quality=90, optimize=True, progressive=True)
    print(f"OK flat-lay ({args.color}, front_main={args.front_main}): {out_path.name} -> {out_path.stat().st_size // 1024} KB")

    if args.run_story:
        subprocess.run([sys.executable, str(ROOT / "scripts" / "render_drop_story.py")], check=True)


if __name__ == "__main__":
    main()
