"""
ON RAD4R — Upgrade legacy proposals #17-#26 to the current 3D studio format:
- Feed 4:5 (1080x1350, 2x supersampling) -> assets/redes/feed_XX_<slug>.jpg
- Story 9:16 (1080x1920, 2x supersampling) -> assets/redes/story_poster_XX_<slug>.jpg
Tuned for "más ropa, menos marco": larger garments, cleaner diffused backdrop,
zero decorative frames/clutter, and updates propuestas.json previewUrl/promoUrl.
Pure Python + Pillow (zero NumPy).
"""
import json
import sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import assemble_drop as ad  # noqa: E402

BASE_FRONT = ROOT / "assets" / "bases" / "studio3d_shirt_front_white.png"
BASE_BACK = ROOT / "assets" / "bases" / "studio3d_shirt_back_white.png"
LOGO_PATH = ROOT / "assets" / "logos" / "logo_negativo.png"
OUT_DIR = ROOT / "assets" / "redes"
PROP_PATH = ROOT / "propuestas.json"

TINT_PRESETS = {
    "Blanco": None,
    "Hueso": (240, 234, 222),
    "Gris Jaspe": (208, 212, 218),
    "Negro": (36, 37, 42),
}

SLUGS = {
    "17": "gengar_sumie",
    "18": "oni_neon",
    "19": "naruto_sage",
    "20": "obito_uchiha",
    "21": "rad_wave",
    "22": "kitsune_neon",
    "23": "solo_barras",
    "24": "barras_boombox",
    "25": "frecuencia_skull",
    "26": "aldous_huxley",
}


def tint_3d_shirt(shirt_rgba: Image.Image, color_name: str) -> Image.Image:
    target = TINT_PRESETS.get(color_name)
    if target is None:
        return shirt_rgba.copy()
    rgb = shirt_rgba.convert("RGB")
    alpha = shirt_rgba.getchannel("A")
    if color_name == "Negro":
        gray = rgb.convert("L")
        bl = gray.point(lambda v: max(8, min(62, int(6 + (v / 255.0) ** 2.15 * 46))))
        out_rgb = Image.merge("RGB", (bl, bl, bl.point(lambda x: min(68, x + 2))))
    else:
        tint_layer = Image.new("RGB", rgb.size, target)
        out_rgb = ImageChops.multiply(rgb, tint_layer)
        out_rgb = ImageEnhance.Brightness(out_rgb).enhance(1.06 if color_name == "Hueso" else 1.03)
    out = out_rgb.convert("RGBA")
    out.putalpha(alpha)
    return out


def make_clean_backdrop(w: int, h: int, art_path: Path, is_story: bool = False) -> Image.Image:
    """Light, airy diffused backdrop with soft vignette — less clutter, more garment."""
    base = Image.new("RGB", (w, h), (15, 16, 20))
    art = Image.open(art_path).convert("RGBA")
    ratio = max((w * 1.15) / max(1, art.width), (h * 1.12) / max(1, art.height))
    nw, nh = int(art.width * ratio), int(art.height * ratio)
    art_big = art.resize((nw, nh), Image.Resampling.LANCZOS)
    ox = (w - nw) // 2
    oy = int((h - nh) * (0.38 if is_story else 0.34))

    art_rgb = art_big.convert("RGB")
    art_rgb = ImageEnhance.Color(art_rgb).enhance(1.18)
    art_rgb = ImageEnhance.Contrast(art_rgb).enhance(1.08)
    art_rgb = ImageEnhance.Brightness(art_rgb).enhance(0.56)
    art_rgb = art_rgb.filter(ImageFilter.GaussianBlur(14.0 if is_story else 12.0))

    art_a = art_big.getchannel("A").filter(ImageFilter.GaussianBlur(8.0)).point(lambda v: int(v * 0.58))
    layer = art_rgb.convert("RGBA")
    layer.putalpha(art_a)

    bg_rgba = base.convert("RGBA")
    bg_rgba.alpha_composite(layer, (ox, oy))
    bg = bg_rgba.convert("RGB")

    # Gentle bottom gradient so logo pops without heavy frames
    grad = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dd = ImageDraw.Draw(grad)
    start_y = int(h * 0.78)
    for y in range(start_y, h):
        a = int(((y - start_y) / max(1, h - start_y)) * 120)
        dd.line([(0, y), (w, y)], fill=(9, 10, 14, a))
    return Image.alpha_composite(bg.convert("RGBA"), grad)


def load_logo_trimmed(target_h: int) -> Image.Image:
    logo = Image.open(LOGO_PATH).convert("RGBA")
    lb = logo.getchannel("A").getbbox()
    if lb:
        logo = logo.crop(lb)
    logo_w = int(logo.width * (target_h / max(1, logo.height)))
    return logo.resize((logo_w, target_h), Image.Resampling.LANCZOS)


def render_canvas(w: int, h: int, art_path: Path, color: str, front_only: bool,
                  front_base: Image.Image, back_base: Image.Image, is_story: bool) -> Image.Image:
    front_tee = tint_3d_shirt(front_base, color)
    back_tee = tint_3d_shirt(back_base, color)

    art_rel = str(art_path.relative_to(ROOT))
    if front_only:
        front_tee = ad.apply_layer_on_shirt(
            front_tee, {"img": art_rel, "cx": 0.50, "cy": 0.42, "w": 0.34, "h": 0.38}, blend=0.45
        )
    else:
        back_tee = ad.apply_layer_on_shirt(
            back_tee, {"img": art_rel, "cx": 0.50, "cy": 0.48, "w": 0.52, "h": 0.62}, blend=0.45
        )

    canvas = make_clean_backdrop(w, h, art_path, is_story=is_story)

    if front_only:
        hero_w = int(w * (0.94 if is_story else 0.90))
        hero_h = int(front_tee.height * (hero_w / front_tee.width))
        hero_rs = front_tee.resize((hero_w, hero_h), Image.Resampling.LANCZOS)
        hx = (w - hero_w) // 2
        hy = int((h - hero_h) * (0.44 if is_story else 0.32))
        sh, ph = ad.make_drop_shadow(hero_rs, offset=(16, 40), blur=72, opacity=0.72)
        canvas.alpha_composite(sh, (hx - ph, hy - ph))
        canvas.alpha_composite(hero_rs, (hx, hy))
    else:
        if is_story:
            # Story 9:16 — bigger shirts, minimal wasted margin ("más ropa, menos marco")
            rear_w = int(w * 0.72)
            hero_w = int(w * 0.80)
            rx, ry = 18, int(h * 0.13)
            hx, hy = w - hero_w - 18, int(h * 0.41)
        else:
            # Feed 4:5 — large balanced dual view with tight breathing margins
            rear_w = int(w * 0.66)
            hero_w = int(w * 0.72)
            rx, ry = 16, int(h * 0.03)
            hx, hy = w - hero_w - 16, int(h * 0.25)

        rear_h = int(front_tee.height * (rear_w / front_tee.width))
        hero_h = int(back_tee.height * (hero_w / back_tee.width))
        rear_rs = front_tee.resize((rear_w, rear_h), Image.Resampling.LANCZOS)
        hero_rs = back_tee.resize((hero_w, hero_h), Image.Resampling.LANCZOS)

        # Slight depth separation without heavy darkening
        r_rgb = ImageEnhance.Brightness(rear_rs.convert("RGB")).enhance(0.95)
        r_a = rear_rs.getchannel("A")
        rear_rs = r_rgb.convert("RGBA")
        rear_rs.putalpha(r_a)

        sh_r, pr = ad.make_drop_shadow(rear_rs, offset=(14, 34), blur=64, opacity=0.58)
        canvas.alpha_composite(sh_r, (rx - pr, ry - pr))
        canvas.alpha_composite(rear_rs, (rx, ry))

        sh_h, ph = ad.make_drop_shadow(hero_rs, offset=(18, 44), blur=78, opacity=0.72)
        canvas.alpha_composite(sh_h, (hx - ph, hy - ph))
        canvas.alpha_composite(hero_rs, (hx, hy))

    # Crisp logo only — no boxes, bars, or frames
    if is_story:
        logo_rs = load_logo_trimmed(132)
        lx = w - logo_rs.width - 96
        ly = 132
    else:
        logo_rs = load_logo_trimmed(132)
        lx = (w - logo_rs.width) // 2
        ly = h - logo_rs.height - 96

    sh_l, pl = ad.make_drop_shadow(logo_rs, offset=(0, 8), blur=24, opacity=0.68)
    canvas.alpha_composite(sh_l, (lx - pl, ly - pl))
    canvas.alpha_composite(logo_rs, (lx, ly))
    return canvas


def main():
    front_base = Image.open(BASE_FRONT).convert("RGBA")
    back_base = Image.open(BASE_BACK).convert("RGBA")
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    data = json.loads(PROP_PATH.read_text(encoding="utf-8"))
    updated = 0
    for p in data.get("propuestas", []):
        code = str(p.get("code") or "")
        if code not in SLUGS:
            continue
        art_rel = p.get("artUrl") or ""
        art_path = ROOT / art_rel.lstrip("./")
        if not art_path.exists():
            print(f"SKIP #{code}: missing {art_rel}")
            continue

        slug = SLUGS[code]
        color = (p.get("curatedColors") or ["Negro"])[0]
        if color not in TINT_PRESETS:
            color = "Negro"
        front_only = (p.get("tipo_estampado") == "sencillo")

        # 4:5 Feed (2160x2700 -> 1080x1350)
        feed_c = render_canvas(2160, 2700, art_path, color, front_only, front_base, back_base, is_story=False)
        feed_name = f"feed_{code}_{slug}.jpg"
        feed_out = OUT_DIR / feed_name
        feed_c.convert("RGB").resize((1080, 1350), Image.Resampling.LANCZOS).save(
            feed_out, "JPEG", quality=92, optimize=True, progressive=True
        )

        # 9:16 Story (2160x3840 -> 1080x1920)
        story_c = render_canvas(2160, 3840, art_path, color, front_only, front_base, back_base, is_story=True)
        story_name = f"story_poster_{code}_{slug}.jpg"
        story_out = OUT_DIR / story_name
        story_c.convert("RGB").resize((1080, 1920), Image.Resampling.LANCZOS).save(
            story_out, "JPEG", quality=92, optimize=True, progressive=True
        )

        p["previewUrl"] = f"./assets/redes/{feed_name}"
        p["promoUrl"] = f"./assets/redes/{story_name}"
        updated += 1
        print(f"OK #{code} {slug} ({color}, {'sencillo' if front_only else 'full'}) -> {feed_out.stat().st_size//1024}KB / {story_out.stat().st_size//1024}KB")

    PROP_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"DONE: upgraded {updated} legacy proposals (#17-#26)")


if __name__ == "__main__":
    main()
