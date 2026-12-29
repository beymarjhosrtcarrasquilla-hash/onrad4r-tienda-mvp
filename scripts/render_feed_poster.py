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
ASPECT_SIZES = {
    "feed": (1080, 1350),   # 4:5 Instagram Feed
    "story": (1080, 1920),  # 9:16 Instagram / WhatsApp Stories (safe zones)
}


def hex_to_rgb(hex_str: str) -> tuple[int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def build_poster_background(
    main_art_path: Path,
    bg_mode: str = "art",
    bg_color_hex: str = "#121218",
    accent_hex: str = "#D92338",
    bg_image_path: Path | None = None,
    size: tuple[int, int] = (1080, 1350),
    invert_bg_art: bool = False,
    bokeh: bool = False,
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
        if invert_bg_art:
            art_rgb = ImageOps.invert(art_rgb)
            art_rgb = ImageEnhance.Brightness(art_rgb).enhance(0.50 if bokeh else 0.46)
            art_rgb = ImageEnhance.Contrast(art_rgb).enhance(1.18)
        elif bokeh:
            # Efecto bokeh cinematográfico DSLR f/1.8 (las camisetas saltan en 3D en foco total)
            art_rgb = ImageEnhance.Brightness(art_rgb).enhance(0.84)
            art_rgb = ImageEnhance.Contrast(art_rgb).enhance(1.14)
            art_rgb = ImageEnhance.Color(art_rgb).enhance(1.24)
            art_rgb = art_rgb.filter(ImageFilter.GaussianBlur(15))
        else:
            art_rgb = ImageEnhance.Brightness(art_rgb).enhance(0.68)
            art_rgb = ImageEnhance.Contrast(art_rgb).enhance(1.18)
            art_rgb = ImageEnhance.Color(art_rgb).enhance(1.06)
            art_rgb = art_rgb.filter(ImageFilter.GaussianBlur(0.35))
        if bokeh:
            art_a = art_big.getchannel("A").filter(ImageFilter.GaussianBlur(15)).point(lambda v: int(v * 0.92))
        else:
            art_a = art_big.getchannel("A").point(lambda v: int(v * (0.60 if invert_bg_art else 0.86)))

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


def stamp_brand_logo(canvas_rgba: Image.Image, logo_pos: str = "bottom-left-badge", is_light_bg: bool = False, top_margin: int = 46):
    """Estampa el logo oficial ON RAD4R.
    En modo 'bottom-left-badge' dibuja el sello circular minimalista en la esquina inferior izquierda
    (evita 100% el icono de carrusel/catalogo de Instagram en la esquina superior derecha).
    """
    W, H = canvas_rgba.size
    if logo_pos == "bottom-center":
        logo_file = "logo_negro.png" if is_light_bg else "logo_negativo.png"
        logo = Image.open(LOGOS_DIR / logo_file).convert("RGBA")
        bbox = logo.getchannel("A").getbbox()
        if bbox:
            logo = logo.crop(bbox)
        logo_h = 84 if H <= 1400 else 96
        logo_w = max(1, int(logo.width * (logo_h / logo.height)))
        logo = logo.resize((logo_w, logo_h), Image.Resampling.LANCZOS)

        px = (W - logo_w) // 2
        py = (H - logo_h - 68) if H <= 1400 else (H - logo_h - 210)

        # Sombra suave sutil (sin línea debajo para identidad propia limpia ON RAD4R)
        if not is_light_bg:
            sh, pad = ad.make_drop_shadow(logo, offset=(0, 6), blur=18, opacity=0.82)
            canvas_rgba.alpha_composite(sh, (px - pad, py - pad))
        canvas_rgba.alpha_composite(logo, (px, py))
        return

    if logo_pos == "bottom-left-badge":
        from PIL import ImageFont
        diam = 172 if H <= 1400 else 196
        pad = 24
        badge = Image.new("RGBA", (diam + pad * 2, diam + pad * 2), (0, 0, 0, 0))
        bd = ImageDraw.Draw(badge)
        cx = cy = diam // 2 + pad
        r = diam // 2

        # Disco oscuro translúcido + doble anillo blanco fino (estilo sello boutique streetwear)
        bd.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(10, 10, 14, 212), outline=(255, 255, 255, 240), width=3)
        r_in = r - 10
        bd.ellipse((cx - r_in, cy - r_in, cx + r_in, cy + r_in), outline=(255, 255, 255, 118), width=1)

        # Isotipo circular centrado
        iso = Image.open(LOGOS_DIR / "isotipo_radar.png").convert("RGBA")
        ib = iso.getchannel("A").getbbox()
        if ib:
            iso = iso.crop(ib)
        iso_sz = int(diam * 0.56)
        iso = iso.resize((iso_sz, iso_sz), Image.Resampling.LANCZOS)
        badge.alpha_composite(iso, (cx - iso_sz // 2, cy - iso_sz // 2 - int(diam * 0.08)))

        # Micro texto inferior nítido ON RAD4R
        try:
            f_tag = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", int(diam * 0.112))
            f_sub = ImageFont.truetype(r"C:\Windows\Fonts\consola.ttf", int(diam * 0.072))
        except Exception:
            f_tag = ImageFont.load_default()
            f_sub = ImageFont.load_default()
        bd.text((cx, cy + int(diam * 0.255)), "ON RAD4R", font=f_tag, fill=(255, 255, 255, 248), anchor="mm")
        bd.text((cx, cy + int(diam * 0.355)), "CALI", font=f_sub, fill=(210, 214, 224, 220), anchor="mm")

        # Sombra suave detrás del sello
        px = 78 if H <= 1400 else 80
        py = (H - diam - 62) if H <= 1400 else (H - diam - 190)
        sh, sp = ad.make_drop_shadow(badge, offset=(0, 8), blur=16, opacity=0.72)
        canvas_rgba.alpha_composite(sh, (px - pad - sp, py - pad - sp))
        canvas_rgba.alpha_composite(badge, (px - pad, py - pad))
        return

    logo_file = "logo_negro.png" if is_light_bg else "logo_negativo.png"
    logo = Image.open(LOGOS_DIR / logo_file).convert("RGBA")
    bbox = logo.getchannel("A").getbbox()
    if bbox:
        logo = logo.crop(bbox)
    logo_h = 88
    logo_w = max(1, int(logo.width * (logo_h / logo.height)))
    logo = logo.resize((logo_w, logo_h), Image.Resampling.LANCZOS)

    margin_x = 48
    margin_y = top_margin
    if logo_pos == "top-right":
        px, py = W - logo_w - margin_x, margin_y
    elif logo_pos == "top-center":
        px, py = (W - logo_w) // 2, margin_y
    else:
        px, py = margin_x, margin_y

    # Sombra suave detrás del logo para 100% legibilidad sobre cualquier arte de fondo
    if not is_light_bg:
        sh, pad = ad.make_drop_shadow(logo, offset=(0, 4), blur=12, opacity=0.72)
        canvas_rgba.alpha_composite(sh, (px - pad, py - pad))
    canvas_rgba.alpha_composite(logo, (px, py))


def main():
    ap = argparse.ArgumentParser(description="Generador ON RAD4R Feed 4:5 (1080x1350) estilo Poster-Backdrop (0 cuota IA)")
    ap.add_argument("--color", required=True, help="Color de la camiseta (Negro, Verde Botella, Hueso, Blanco, etc.)")
    ap.add_argument("--front-main", action="store_true", help="Si el arte principal va al frente (ej. Apex 98)")
    ap.add_argument("--front-only", action="store_true", help="Muestra SOLO la vista frontal centrada y grande (sin espalda detrás)")
    ap.add_argument("--main-art", required=True, help="PNG transparente principal")
    ap.add_argument("--main-box", default='{"cx":0.50,"cy":0.47,"w":0.47,"h":0.60}', help="JSON cx,cy,w,h")
    ap.add_argument("--front-layers", default="[]", help="JSON lista de capas frente")
    ap.add_argument("--back-layers", default="[]", help="JSON lista de capas espalda")
    ap.add_argument("--bg-mode", default="art", choices=["art", "custom", "concrete"], help="Modo de fondo")
    ap.add_argument("--bg-color", default="#111116", help="Color base oscuro de fondo (#RRGGBB)")
    ap.add_argument("--accent", default="#D92338", help="Color acento del halo de fondo (#RRGGBB)")
    ap.add_argument("--bg-image", default="", help="Imagen personalizada si --bg-mode custom")
    ap.add_argument("--invert-bg-art", action="store_true", help="Invierte el arte de fondo (ideal para artes de tinta negra sobre fondo oscuro)")
    ap.add_argument("--bokeh", action="store_true", help="Aplica desenfoque bokeh DSLR al fondo para que las camisetas resalten en 3D")
    ap.add_argument("--blend", type=float, default=0.38, help="Modulación de pliegues")
    ap.add_argument("--aspect", default="feed", choices=["feed", "story"], help="feed (4:5 1080x1350) o story (9:16 1080x1920 con zonas seguras IG)")
    ap.add_argument("--logo-pos", default="bottom-center", choices=["bottom-center", "top-left", "top-right", "top-center", "bottom-left-badge"], help="Ubicación del logo oficial ON RAD4R")
    ap.add_argument("--out", required=True, help="Ruta de salida JPG")
    args = ap.parse_args()

    out_size = ASPECT_SIZES[args.aspect]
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
        size=out_size,
        invert_bg_art=args.invert_bg_art,
        bokeh=args.bokeh,
    )

    master_front = Image.open(BASES_DIR / "flatlay_shirt_front_blank.png").convert("RGBA")
    master_back = Image.open(BASES_DIR / "flatlay_shirt_back_blank.png").convert("RGBA")

    shirt_front = ad.tint_shirt(master_front, args.color)
    shirt_back = ad.tint_shirt(master_back, args.color)

    main_box = json.loads(args.main_box)
    main_layer = {"img": str(main_art_path), **main_box}
    extra_front = json.loads(args.front_layers)
    extra_back = json.loads(args.back_layers)

    if args.front_only:
        shirt_front = ad.apply_layer_on_shirt(shirt_front, main_layer, args.blend)
        for lyr in extra_front:
            shirt_front = ad.apply_layer_on_shirt(shirt_front, lyr, args.blend)

        if args.aspect == "story":
            hero_w = 960
            top_logo_y = 175
            hx = (out_size[0] - hero_w) // 2
            hy = 440
        else:
            hero_w = 890 if args.logo_pos == "bottom-center" else 930
            top_logo_y = 42
            hx = (out_size[0] - hero_w) // 2
            hy = 122 if args.logo_pos == "bottom-center" else 200

        hero_h = int(shirt_front.height * (hero_w / shirt_front.width))
        hero_rs = shirt_front.resize((hero_w, hero_h), Image.Resampling.LANCZOS)
        sh_hero, ph = ad.make_drop_shadow(hero_rs, offset=(16, 28), blur=36, opacity=0.78)
        bg.alpha_composite(sh_hero, (hx - ph, hy - ph))
        bg.alpha_composite(hero_rs, (hx, hy))
    else:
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

        # 2 layouts dedicados según enfoque del diseño (siempre logo ON RAD4R arriba-derecha):
        # - frontMain = False (enfoque Espalda): Frente atrás (arriba-izq) + Espalda protagonista adelante (abajo-der)
        # - frontMain = True  (enfoque Frente) : Espalda atrás (arriba-der) + Frente protagonista adelante (abajo-izq/centro, 100% destapado)
        if args.aspect == "story":
            rear_w, hero_w = 700, 810
            top_logo_y = 175  # debajo de la barra de progreso/perfil de IG Stories
            if args.front_main:
                rx, ry = 356, 340
                hx, hy = 38, 845
            else:
                rx, ry = 22, 330
                hx, hy = 250, 865
        else:
            if args.logo_pos == "bottom-center":
                # Layout 3D centrado sobre el logo horizontal ON RAD4R abajo-centro (estilo editorial bokeh)
                rear_w, hero_w = 645, 755
                top_logo_y = 44
                if args.front_main:
                    rx, ry = 422, 86
                    hx, hy = 12, 368
                else:
                    rx, ry = 8, 86
                    hx, hy = 312, 368
            else:
                # Layout edge-to-edge con espacio limpio arriba para el logo horizontal ON RAD4R
                rear_w, hero_w = 665, 780
                top_logo_y = 44
                if args.front_main:
                    rx, ry = 415, 168
                    hx, hy = 4, 495
                else:
                    rx, ry = -8, 164
                    hx, hy = 296, 498

        rear_h = int(rear_shirt.height * (rear_w / rear_shirt.width))
        rear_rs = rear_shirt.resize((rear_w, rear_h), Image.Resampling.LANCZOS)

        hero_h = int(hero_shirt.height * (hero_w / hero_shirt.width))
        hero_rs = hero_shirt.resize((hero_w, hero_h), Image.Resampling.LANCZOS)

        sh_rear, pr = ad.make_drop_shadow(rear_rs, offset=(12, 22), blur=28, opacity=0.62)
        bg.alpha_composite(sh_rear, (rx - pr, ry - pr))
        bg.alpha_composite(rear_rs, (rx, ry))

        sh_hero, ph = ad.make_drop_shadow(hero_rs, offset=(16, 28), blur=34, opacity=0.74)
        bg.alpha_composite(sh_hero, (hx - ph, hy - ph))
        bg.alpha_composite(hero_rs, (hx, hy))

    stamp_brand_logo(bg, logo_pos=args.logo_pos, is_light_bg=(args.bg_mode == "concrete"), top_margin=top_logo_y)

    out_path = Path(args.out)
    if not out_path.is_absolute():
        out_path = ROOT / out_path
    out_path.parent.mkdir(parents=True, exist_ok=True)
    bg.convert("RGB").save(out_path, "JPEG", quality=92, optimize=True, progressive=True)
    print(f"OK {args.aspect} poster ({args.bg_mode}, {args.color}, {args.logo_pos}): {out_path.name} ({out_size}) -> {out_path.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
