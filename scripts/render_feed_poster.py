#!/usr/bin/env python3
"""Generador oficial ON RAD4R de posts para Redes (Feed 4:5 1080x1350) estilo 'Poster-Backdrop' (0 cuota IA).
Usa el arte principal (u otro fondo temático opcional) ampliado y estilizado de fondo editorial,
y coloca encima las 2 vistas limpias de la prenda (Frente + Espalda) con sombra profunda + sello circular ON RAD4R.
Reutiliza tint_shirt / apply_layer_on_shirt / make_drop_shadow de scripts/assemble_drop.py.
Puro Python + Pillow (cero numpy).
"""

import argparse
import json
import sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import assemble_drop as ad  # noqa: E402

BASES_DIR = ROOT / "assets" / "bases"
LOGOS_DIR = ROOT / "assets" / "logos"
FEED_SIZE = (1080, 1350)


def hex_to_rgb(hex_str: str) -> tuple[int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def build_poster_background(
    main_art_path: Path,
    bg_mode: str = "art",
    bg_color_hex: str = "#121218",
    accent_hex: str = "#D92338",
    bg_image_path: Path | None = None,
    size: tuple[int, int] = FEED_SIZE,
) -> Image.Image:
    W, H = size
    base_rgb = hex_to_rgb(bg_color_hex)
    acc_rgb = hex_to_rgb(accent_hex)

    if bg_mode == "concrete":
        bg = Image.open(BASES_DIR / "flatlay_bg_concrete_9x16.jpg").convert("RGB")
        bg = ImageOps.fit(bg, size, method=Image.Resampling.LANCZOS)
        return bg.convert("RGBA")

    # Fondo oscuro editorial con degradado sutil del color del universo
    canvas = Image.new("RGB", size, base_rgb)
    # Brillo radial sutil del acento en la zona superior-central
    glow = Image.new("RGB", size, (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    cx, cy = int(W * 0.52), int(H * 0.36)
    for k in range(14):
        t = k / 13.0
        rx = int(W * (0.78 - t * 0.56))
        ry = int(H * (0.62 - t * 0.44))
        col = tuple(int(c * (0.04 + t * 0.14)) for c in acc_rgb)
        gd.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=col)
    glow = glow.filter(ImageFilter.GaussianBlur(70))
    canvas = ImageChops.add(canvas, glow)

    if bg_mode == "custom" and bg_image_path and bg_image_path.exists():
        art_bg = Image.open(bg_image_path).convert("RGB")
        art_bg = ImageOps.fit(art_bg, size, method=Image.Resampling.LANCZOS)
        art_bg = ImageEnhance.Brightness(art_bg).enhance(0.46)
        art_bg = ImageEnhance.Contrast(art_bg).enhance(1.12)
        canvas = Image.blend(canvas, art_bg, 0.85)
    else:
        # Modo por defecto: 'art' -> el arte principal ampliado en gigante como póster editorial detrás de las prendas
        art = Image.open(main_art_path).convert("RGBA")
        # Escalar arte para llenar generosamente el lienzo (efecto macro-póster estilo ropa._importada.1)
        scale_w = int(W * 1.18)
        scale_h = int(H * 1.16)
        # Mantener proporción en modo cover
        ratio = max(scale_w / max(1, art.width), scale_h / max(1, art.height))
        nw, nh = int(art.width * ratio), int(art.height * ratio)
        art_big = art.resize((nw, nh), Image.Resampling.LANCZOS)
        ox = (W - nw) // 2
        oy = int((H - nh) * 0.35)

        # Estilizar el fondo: ligeramente más oscuro y suave para que las camisetas frontales resalten en 3D
        art_rgb = art_big.convert("RGB")
        art_rgb = ImageEnhance.Brightness(art_rgb).enhance(0.58)
        art_rgb = ImageEnhance.Contrast(art_rgb).enhance(1.12)
        art_rgb = ImageEnhance.Color(art_rgb).enhance(0.92)
        art_rgb = art_rgb.filter(ImageFilter.GaussianBlur(1.2))
        art_a = art_big.getchannel("A").point(lambda v: int(v * 0.72))

        bg_rgba = canvas.convert("RGBA")
        layer = art_rgb.convert("RGBA")
        layer.putalpha(art_a)
        bg_rgba.alpha_composite(layer, (ox, oy))
        canvas = bg_rgba.convert("RGB")

    # Viñeta editorial profunda en bordes para enmarcar y dar profundidad 3D
    vig = Image.new("L", size, 138)
    vd = ImageDraw.Draw(vig)
    for k in range(18):
        t = k / 17.0
        rx = int(W * (0.86 - t * 0.50))
        ry = int(H * (0.82 - t * 0.46))
        val = int(138 + t * 117)
        vd.ellipse((W // 2 - rx, H // 2 - ry, W // 2 + rx, H // 2 + ry), fill=val)
    vig = vig.filter(ImageFilter.GaussianBlur(95))
    canvas = ImageChops.multiply(canvas, Image.merge("RGB", (vig, vig, vig)))

    return canvas.convert("RGBA")


def stamp_corner_seal(canvas_rgba: Image.Image, seal_pos: str = "bottom-left"):
    """Estampa sello circular limpio ON RAD4R (isotipo oficial) en la esquina sin saturar."""
    W, H = canvas_rgba.size
    diam = 108
    seal = Image.new("RGBA", (diam, diam), (0, 0, 0, 0))
    sd = ImageDraw.Draw(seal)
    # Fondo circular oscuro translúcido + doble aro hueso sutil
    sd.ellipse((2, 2, diam - 2, diam - 2), fill=(10, 10, 14, 205), outline=(240, 236, 228, 210), width=3)
    sd.ellipse((9, 9, diam - 9, diam - 9), outline=(240, 236, 228, 95), width=1)

    iso = Image.open(LOGOS_DIR / "isotipo_radar.png").convert("RGBA")
    a = iso.getchannel("A")
    bbox = a.getbbox()
    if bbox:
        iso = iso.crop(bbox)
        a = a.crop(bbox)
    iso_sz = 68
    a = a.resize((iso_sz, iso_sz), Image.Resampling.LANCZOS)
    white_iso = Image.new("RGBA", (iso_sz, iso_sz), (242, 238, 232, 255))
    white_iso.putalpha(a)
    seal.alpha_composite(white_iso, ((diam - iso_sz) // 2, (diam - iso_sz) // 2))

    margin = 46
    if seal_pos == "bottom-left":
        pos = (margin, H - diam - margin)
    elif seal_pos == "top-left":
        pos = (margin, margin)
    else:
        pos = (W - diam - margin, H - diam - margin)
    canvas_rgba.alpha_composite(seal, pos)


def main():
    ap = argparse.ArgumentParser(description="Generador ON RAD4R Feed 4:5 (1080x1350) estilo Poster-Backdrop (0 cuota IA)")
    ap.add_argument("--color", required=True, help="Color de la camiseta (Negro, Verde Botella, Hueso, Blanco, etc.)")
    ap.add_argument("--front-main", action="store_true", help="Si el arte principal va al frente (ej. Apex 98)")
    ap.add_argument("--main-art", required=True, help="PNG transparente principal")
    ap.add_argument("--main-box", default='{"cx":0.50,"cy":0.47,"w":0.47,"h":0.60}', help="JSON cx,cy,w,h")
    ap.add_argument("--front-layers", default="[]", help="JSON lista de capas frente")
    ap.add_argument("--back-layers", default="[]", help="JSON lista de capas espalda")
    ap.add_argument("--bg-mode", default="art", choices=["art", "custom", "concrete"], help="Modo de fondo")
    ap.add_argument("--bg-color", default="#111116", help="Color base oscuro de fondo (#RRGGBB)")
    ap.add_argument("--accent", default="#D92338", help="Color acento del halo de fondo (#RRGGBB)")
    ap.add_argument("--bg-image", default="", help="Imagen personalizada si --bg-mode custom")
    ap.add_argument("--blend", type=float, default=0.16, help="Modulación de pliegues")
    ap.add_argument("--out", required=True, help="Ruta de salida JPG 1080x1350")
    args = ap.parse_args()

    main_art_path = Path(args.main_art)
    if not main_art_path.is_absolute():
        main_art_path = ROOT / main_art_path
    bg_img_path = Path(args.bg_image) if args.bg_image else None

    bg = build_poster_background(
        main_art_path=main_art_path,
        bg_mode=args.bg_mode,
        bg_color_hex=args.bg_color,
        accent_hex=args.accent,
        bg_image_path=bg_img_path,
        size=FEED_SIZE,
    )

    master_front = Image.open(BASES_DIR / "flatlay_shirt_front_blank.png").convert("RGBA")
    master_back = Image.open(BASES_DIR / "flatlay_shirt_back_blank.png").convert("RGBA")

    shirt_front = ad.tint_shirt(master_front, args.color)
    shirt_back = ad.tint_shirt(master_back, args.color)

    main_box = json.loads(args.main_box)
    main_layer = {"img": str(main_art_path), **main_box}
    extra_front = json.loads(args.front_layers)
    extra_back = json.loads(args.back_layers)

    if args.front_main:
        for lyr in extra_back:
            shirt_back = ad.apply_layer_on_shirt(shirt_back, lyr, args.blend)
        shirt_front = ad.apply_layer_on_shirt(shirt_front, main_layer, args.blend)
        for lyr in extra_front:
            shirt_front = ad.apply_layer_on_shirt(shirt_front, lyr, args.blend)
        rear_shirt, hero_shirt = shirt_back, shirt_front
    else:
        for lyr in extra_front:
            shirt_front = ad.apply_layer_on_shirt(shirt_front, lyr, args.blend)
        shirt_back = ad.apply_layer_on_shirt(shirt_back, main_layer, args.blend)
        for lyr in extra_back:
            shirt_back = ad.apply_layer_on_shirt(shirt_back, lyr, args.blend)
        rear_shirt, hero_shirt = shirt_front, shirt_back

    # Composición diagonal estilo ropa._importada.1 adaptada a 1080x1350 (4:5 Feed):
    # Prenda secundaria arriba-izquierda + prenda protagonista más grande abajo-derecha con sombra profunda
    rear_w = 650
    rear_h = int(rear_shirt.height * (rear_w / rear_shirt.width))
    rear_rs = rear_shirt.resize((rear_w, rear_h), Image.Resampling.LANCZOS)

    hero_w = 720
    hero_h = int(hero_shirt.height * (hero_w / hero_shirt.width))
    hero_rs = hero_shirt.resize((hero_w, hero_h), Image.Resampling.LANCZOS)

    rx, ry = 28, 128
    hx, hy = 336, 512

    sh_rear, pr = ad.make_drop_shadow(rear_rs, offset=(12, 22), blur=28, opacity=0.62)
    bg.alpha_composite(sh_rear, (rx - pr, ry - pr))
    bg.alpha_composite(rear_rs, (rx, ry))

    sh_hero, ph = ad.make_drop_shadow(hero_rs, offset=(16, 28), blur=34, opacity=0.74)
    bg.alpha_composite(sh_hero, (hx - ph, hy - ph))
    bg.alpha_composite(hero_rs, (hx, hy))

    stamp_corner_seal(bg, seal_pos="bottom-left")

    out_path = Path(args.out)
    if not out_path.is_absolute():
        out_path = ROOT / out_path
    out_path.parent.mkdir(parents=True, exist_ok=True)
    bg.convert("RGB").save(out_path, "JPEG", quality=92, optimize=True, progressive=True)
    print(f"OK feed poster ({args.bg_mode}, {args.color}): {out_path.name} ({FEED_SIZE}) -> {out_path.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
