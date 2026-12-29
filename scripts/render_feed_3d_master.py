"""
ON RAD4R — Master 3D Studio Feed Generator (All 6 Launch Posts)
Uses the approved 3D ghost-mannequin cotton bases (studio3d_shirt_front/back_white.png)
- 2x supersampling (2160x2700 -> 1080x1350 LANCZOS) for razor-clean edges
- Real matte DTF ink integration (macro cotton folds + weave high-pass + UnsharpMask)
- ZERO external brand logo on shirt hem (tonal/internal branding only)
- Vivid softly-diffused poster backdrop + vignette
- Original horizontal ON RAD4R logo centered at bottom (NO underline bar)
- Smart side swap: if front design sits on viewer's right, front tee goes upper-right so nothing is hidden!
Pure Python + Pillow (zero NumPy).
"""
import sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter

ROOT = Path(r"C:\Users\beyma\Projects\onrad4r-tienda-mvp")
ART = Path(r"C:\Users\beyma\.gemini\antigravity-cli\brain\d2ce5c7b-baf9-4ff0-bf13-33f250c92fae")
sys.path.insert(0, str(ROOT / "scripts"))
import assemble_drop as ad  # noqa: E402

BASE_FRONT = ROOT / "assets" / "bases" / "studio3d_shirt_front_white.png"
BASE_BACK = ROOT / "assets" / "bases" / "studio3d_shirt_back_white.png"
LOGO_PATH = ROOT / "assets" / "logos" / "logo_negativo.png"

W2, H2 = 2160, 2700

# Tint helper tuned for our bright white 3D studio bases
TINT_PRESETS = {
    "Blanco": None,
    "Hueso": (240, 234, 222),
    "Gris Jaspe": (208, 212, 218),
    "Negro": (36, 37, 42),
}


def tint_3d_shirt(shirt_rgba: Image.Image, color_name: str) -> Image.Image:
    """Preserves full 3D cotton highlights & shadows while tinting cleanly (no banding)."""
    target = TINT_PRESETS.get(color_name)
    if target is None:
        return shirt_rgba.copy()

    rgb = shirt_rgba.convert("RGB")
    alpha = shirt_rgba.getchannel("A")

    if color_name == "Negro":
        # True jet-black heavyweight cotton preserving ribbed collar & sculptural fold highlights
        gray = rgb.convert("L")
        def to_blk(v):
            return max(8, min(62, int(6 + (v / 255.0) ** 2.15 * 46)))
        bl = gray.point(to_blk)
        out_rgb = Image.merge("RGB", (bl, bl, bl.point(lambda x: min(68, x + 2))))
    else:
        tr, tg, tb = target
        tint_layer = Image.new("RGB", rgb.size, (tr, tg, tb))
        out_rgb = ImageChops.multiply(rgb, tint_layer)
        # Keep whites bright/natural for Hueso & Gris Jaspe
        out_rgb = ImageEnhance.Brightness(out_rgb).enhance(1.06 if color_name == "Hueso" else 1.03)

    out = out_rgb.convert("RGBA")
    out.putalpha(alpha)
    return out


def make_vivid_backdrop(w: int, h: int, art_path: Path, invert_bg: bool = False) -> Image.Image:
    base = Image.new("RGB", (w, h), (13, 14, 18))
    art = Image.open(art_path).convert("RGBA")
    ratio = max((w * 1.18) / max(1, art.width), (h * 1.16) / max(1, art.height))
    nw, nh = int(art.width * ratio), int(art.height * ratio)
    art_big = art.resize((nw, nh), Image.Resampling.LANCZOS)
    ox = (w - nw) // 2
    oy = int((h - nh) * 0.34)

    art_rgb = art_big.convert("RGB")
    if invert_bg:
        from PIL import ImageOps
        art_rgb = ImageOps.invert(art_rgb)
    art_rgb = ImageEnhance.Color(art_rgb).enhance(1.26)
    art_rgb = ImageEnhance.Contrast(art_rgb).enhance(1.16)
    art_rgb = ImageEnhance.Brightness(art_rgb).enhance(0.68)
    art_rgb = art_rgb.filter(ImageFilter.GaussianBlur(5.0))

    art_a = art_big.getchannel("A").filter(ImageFilter.GaussianBlur(4.0)).point(lambda v: int(v * 0.80))
    layer = art_rgb.convert("RGBA")
    layer.putalpha(art_a)

    bg_rgba = base.convert("RGBA")
    bg_rgba.alpha_composite(layer, (ox, oy))
    bg = bg_rgba.convert("RGB")

    # Soft vignette & bottom gradient for crisp bottom-center ON RAD4R logo
    vig = Image.new("L", (w, h), 130)
    vd = ImageDraw.Draw(vig)
    for k in range(18):
        t = k / 17.0
        rx = int(w * (0.90 - t * 0.50))
        ry = int(h * (0.86 - t * 0.46))
        val = int(130 + t * 125)
        vd.ellipse((w // 2 - rx, h // 2 - ry, w // 2 + rx, h // 2 + ry), fill=val)
    vig = vig.filter(ImageFilter.GaussianBlur(180))
    bg = ImageChops.multiply(bg, Image.merge("RGB", (vig, vig, vig)))

    grad = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dd = ImageDraw.Draw(grad)
    start_y = int(h * 0.72)
    for y in range(start_y, h):
        a = int(((y - start_y) / (h - start_y)) * 135)
        dd.line([(0, y), (w, y)], fill=(8, 8, 12, a))
    return Image.alpha_composite(bg.convert("RGBA"), grad)


def stamp_logo_bottom_center(canvas: Image.Image):
    logo = Image.open(LOGO_PATH).convert("RGBA")
    lb = logo.getchannel("A").getbbox()
    if lb:
        logo = logo.crop(lb)
    logo_h = 152
    logo_w = int(logo.width * (logo_h / logo.height))
    logo_rs = logo.resize((logo_w, logo_h), Image.Resampling.LANCZOS)
    lx = (W2 - logo_w) // 2
    ly = H2 - logo_h - 120
    sh_logo, pl = ad.make_drop_shadow(logo_rs, offset=(0, 10), blur=28, opacity=0.72)
    canvas.alpha_composite(sh_logo, (lx - pl, ly - pl))
    canvas.alpha_composite(logo_rs, (lx, ly))


def render_post(cfg: dict, front_base: Image.Image, back_base: Image.Image):
    color = cfg["color"]
    front_tee = tint_3d_shirt(front_base, color)
    back_tee = tint_3d_shirt(back_base, color)

    for lyr in cfg.get("front_layers", []):
        front_tee = ad.apply_layer_on_shirt(front_tee, lyr, blend=0.45)
    for lyr in cfg.get("back_layers", []):
        back_tee = ad.apply_layer_on_shirt(back_tee, lyr, blend=0.45)

    canvas = make_vivid_backdrop(W2, H2, ROOT / cfg["main_art"], invert_bg=cfg.get("invert_bg", False))

    if cfg.get("front_only"):
        # Single front-view 3D tee centered & prominent above ON RAD4R logo
        hero_w = 1780
        hero_h = int(front_tee.height * (hero_w / front_tee.width))
        hero_rs = front_tee.resize((hero_w, hero_h), Image.Resampling.LANCZOS)
        hx = (W2 - hero_w) // 2
        hy = 180
        sh_hero, ph = ad.make_drop_shadow(hero_rs, offset=(22, 50), blur=86, opacity=0.76)
        canvas.alpha_composite(sh_hero, (hx - ph, hy - ph))
        canvas.alpha_composite(hero_rs, (hx, hy))
    else:
        layout = cfg.get("layout", "front-left-back-right")
        rear_w, hero_w = 1360, 1460

        if layout == "front-left-back-right":
            rear_src, hero_src = front_tee, back_tee
            rx, ry = 32, 92
            hx, hy = 656, 822
        elif layout == "front-right-back-left":
            # Swapped! Keeps front graphic on viewer's right 100% uncovered!
            rear_src, hero_src = front_tee, back_tee
            rx, ry = W2 - rear_w - 32, 92
            hx, hy = 44, 822
        elif layout == "back-right-front-left":
            # Front hero design (e.g. Oni Varsity) on lower-left, plain back upper-right
            rear_src, hero_src = back_tee, front_tee
            rx, ry = W2 - rear_w - 32, 92
            hx, hy = 44, 822
        else:
            raise ValueError(f"Unknown layout: {layout}")

        rear_h = int(rear_src.height * (rear_w / rear_src.width))
        hero_h = int(hero_src.height * (hero_w / hero_src.width))
        rear_rs = rear_src.resize((rear_w, rear_h), Image.Resampling.LANCZOS)
        hero_rs = hero_src.resize((hero_w, hero_h), Image.Resampling.LANCZOS)

        # Very slight brightness shift (-3%) so both tees stay close & crisp
        rear_rgb = ImageEnhance.Brightness(rear_rs.convert("RGB")).enhance(0.97)
        rear_a = rear_rs.getchannel("A")
        rear_rs = rear_rgb.convert("RGBA")
        rear_rs.putalpha(rear_a)

        sh_rear, pr = ad.make_drop_shadow(rear_rs, offset=(18, 42), blur=72, opacity=0.64)
        canvas.alpha_composite(sh_rear, (rx - pr, ry - pr))
        canvas.alpha_composite(rear_rs, (rx, ry))

        sh_hero, ph = ad.make_drop_shadow(hero_rs, offset=(24, 54), blur=86, opacity=0.74)
        canvas.alpha_composite(sh_hero, (hx - ph, hy - ph))
        canvas.alpha_composite(hero_rs, (hx, hy))

    stamp_logo_bottom_center(canvas)

    out_path = ART / cfg["out"]
    final = canvas.convert("RGB").resize((1080, 1350), Image.Resampling.LANCZOS)
    final.save(out_path, "JPEG", quality=95, optimize=True, progressive=True)
    print(f"OK {cfg['out']} ({out_path.stat().st_size // 1024} KB)")


POSTS = [
    {
        "out": "final3d_feed_40_luffy_gear5_nika.jpg",
        "color": "Negro",
        "main_art": "assets/artes_web/arte_21_luffy_gear5.png",
        "front_only": False,
        "layout": "front-left-back-right",
        "front_layers": [
            {"img": "assets/artes_frente/front_40_luffy_sombrero.png", "cx": 0.60, "cy": 0.28, "w": 0.145, "h": 0.145},
            {"img": str(ART / "scratch" / "nube_white_tmp.png"), "cx": 0.34, "cy": 0.79, "w": 0.23, "h": 0.23},
        ],
        "back_layers": [
            {"img": "assets/artes_web/arte_21_luffy_gear5.png", "cx": 0.50, "cy": 0.49, "w": 0.50, "h": 0.62},
        ],
    },
    {
        "out": "final3d_feed_39_just_do_it_street_drip.jpg",
        "color": "Blanco",
        "main_art": "assets/artes_web/arte_39_just_do_it_street_drip.png",
        "front_only": True,
        "front_layers": [
            {"img": "assets/artes_web/arte_39_just_do_it_street_drip.png", "cx": 0.50, "cy": 0.47, "w": 0.48, "h": 0.62},
        ],
    },
    {
        "out": "final3d_feed_30_madness_bunny.jpg",
        "color": "Blanco",
        "main_art": "assets/artes_web/arte_30_madness_bunny.png",
        "front_only": True,
        "front_layers": [
            {"img": "assets/artes_web/arte_30_madness_bunny.png", "cx": 0.50, "cy": 0.47, "w": 0.49, "h": 0.62},
        ],
    },
    {
        "out": "final3d_feed_41_garfield_cruzado.jpg",
        "color": "Hueso",
        "main_art": "assets/artes_web/arte_41_garfield_cruzado.png",
        "front_only": True,
        "front_layers": [
            {"img": "assets/artes_web/arte_41_garfield_cruzado.png", "cx": 0.35, "cy": 0.66, "w": 0.32, "h": 0.44},
            {"img": "assets/artes_frente/front_41_garfield_logo.png", "cx": 0.62, "cy": 0.29, "w": 0.22, "h": 0.14},
        ],
    },
    {
        "out": "final3d_feed_32_oni_varsity.jpg",
        "color": "Negro",
        "main_art": "assets/artes_web/arte_32_oni_varsity.png",
        "front_only": True,
        "front_layers": [
            {"img": "assets/artes_web/arte_32_oni_varsity.png", "cx": 0.41, "cy": 0.71, "w": 0.34, "h": 0.45},
            {"img": "assets/artes_frente/front_32_oni_icon.png", "cx": 0.62, "cy": 0.28, "w": 0.16, "h": 0.16},
        ],
    },
    {
        "out": "final3d_feed_38_lain_oso_cables.jpg",
        "color": "Hueso",
        "main_art": "assets/artes_web/arte_38_lain_oso.png",
        "front_only": False,
        # Front sketch sits on viewer's right -> SWAP sides so it's 100% uncovered!
        "layout": "front-right-back-left",
        "front_layers": [
            {"img": "assets/artes_frente/front_38_lain_pecho.png", "cx": 0.48, "cy": 0.29, "w": 0.26, "h": 0.14},
            {"img": "assets/artes_frente/front_38_lain_cables.png", "cx": 0.64, "cy": 0.72, "w": 0.30, "h": 0.30},
        ],
        "back_layers": [
            {"img": "assets/artes_web/arte_38_lain_oso.png", "cx": 0.50, "cy": 0.50, "w": 0.48, "h": 0.60},
        ],
    },
    {
        "out": "final3d_feed_43_rei_ayanami.jpg",
        "color": "Negro",
        "main_art": "assets/artes_web/arte_43_rei_ayanami_dtf.png",
        "front_only": False,
        # EVA-01 Berserk sits on viewer's left -> Front upper-left, Back lower-right!
        "layout": "front-left-back-right",
        "front_layers": [
            {"img": "assets/artes_frente/front_43_nerv_pecho.png", "cx": 0.61, "cy": 0.29, "w": 0.16, "h": 0.16},
            {"img": "assets/artes_frente/front_43_eva01_berserk.png", "cx": 0.36, "cy": 0.72, "w": 0.25, "h": 0.25},
        ],
        "back_layers": [
            {"img": "assets/artes_web/arte_43_rei_ayanami_dtf.png", "cx": 0.50, "cy": 0.49, "w": 0.50, "h": 0.62},
        ],
    },
]


def main():
    front_base = Image.open(BASE_FRONT).convert("RGBA")
    back_base = Image.open(BASE_BACK).convert("RGBA")
    for cfg in POSTS:
        render_post(cfg, front_base, back_base)
    print("ALL 6 FINAL 3D RENDERS DONE")


if __name__ == "__main__":
    main()
