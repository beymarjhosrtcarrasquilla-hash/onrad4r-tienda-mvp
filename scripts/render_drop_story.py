#!/usr/bin/env python3
"""Generador oficial ON RAD4R de:
1) Portadas de catálogo flat-lay con logo oficial (estilo flat_04_koi_dual.jpg)
2) Historias verticales 1080x1920 Dual-Look (estilo 02_plantilla_dual_look_oni.png)
   actualizadas a la carta 100% Algodón Peruano (sin Bocatto / sin 280g).

REGLA PERMANENTE DE MARCA Y PECHO:
- El logo ON RAD4R (logo_negativo.png / logo_negro.png) aquí se usa ÚNICAMENTE en el
  encabezado editorial de la pieza/historia, JAMÁS como estampado en el pecho de la camiseta.
- En diseños de espalda protagonista, el pecho de la prenda lleva siempre un ícono/detalle
  pequeño temático derivado del arte de la espalda (nunca logo de marca).

Usa únicamente Pillow + Chrome/Edge Headless locales (cero dependencias externas).
"""

import base64
import json
import subprocess
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
LOGOS_DIR = ROOT / "assets" / "logos"
FLATLAYS_DIR = ROOT / "assets" / "flatlays"
MOCKUPS_DIR = ROOT / "assets" / "mockups"
MODELS_DIR = ROOT / "assets" / "models"
ARTES_DIR = ROOT / "assets" / "artes_web"
REDES_DIR = ROOT / "assets" / "redes"
HIST_DIR = ROOT / "media" / "historias"

for d in (FLATLAYS_DIR, REDES_DIR, HIST_DIR):
    d.mkdir(parents=True, exist_ok=True)

CHROME_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]

COLORS_HEX = {
    "Negro": "#18181F",
    "Blanco": "#F4F4F1",
    "Beige": "#E2D5BE",
    "Hueso": "#E8E2D5",
    "Gris Oscuro": "#383B42",
    "Azul Oscuro": "#172554",
    "Verde Botella": "#1B4332",
    "Gris Jaspe": "#A8ADB5",
}


def find_browser() -> str:
    for c in CHROME_CANDIDATES:
        if Path(c).exists():
            return c
    raise FileNotFoundError("No se encontró Chrome ni Edge para renderizar HTML.")


def b64_uri(path: Path) -> str:
    ext = path.suffix.lower().lstrip(".")
    mime = "image/jpeg" if ext in ("jpg", "jpeg") else f"image/{ext}"
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def load_font(size: int, bold: bool = True):
    candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def build_official_flatlay(mockup_path: Path, edition_text: str, out_path: Path, size=(900, 1125)):
    """Compone portada flat-lay vertical estilo flat_04_koi_dual.jpg con logo ON RAD4R."""
    src = Image.open(mockup_path).convert("RGB")
    # Sample corner background color to match the studio gray seamlessly
    bg = src.getpixel((10, 10))
    canvas = Image.new("RGB", size, bg)

    # Paste centered flat-lay shirt occupying main stage beneath logo
    target_w = int(size[0] * 0.96)
    shirt = ImageOps.contain(src, (target_w, int(size[1] * 0.80)), method=Image.Resampling.LANCZOS)
    px = (size[0] - shirt.width) // 2
    py = int(size[1] * 0.16) + (int(size[1] * 0.80) - shirt.height) // 2
    canvas.paste(shirt, (px, py))

    # Official dark ON RAD4R logo top-left
    logo = Image.open(LOGOS_DIR / "logo_negro.png").convert("RGBA")
    logo_h = int(size[1] * 0.056)
    logo_w = max(1, int(logo.width * (logo_h / logo.height)))
    logo = logo.resize((logo_w, logo_h), Image.Resampling.LANCZOS)
    canvas.paste(logo, (48, 42), logo)

    # Subtle edition subtitle below logo
    draw = ImageDraw.Draw(canvas)
    font = load_font(22, bold=True)
    # Dark muted gray matching flat_04_koi_dual.jpg
    draw.text((54, 42 + logo_h + 14), edition_text.upper(), fill=(82, 82, 92), font=font)

    canvas.save(out_path, "JPEG", quality=90, optimize=True, progressive=True)
    print(f"Flatlay OK: {out_path.name} ({size[0]}x{size[1]}) -> {out_path.stat().st_size // 1024} KB")


def build_dual_look_story_html(spec: dict) -> str:
    logo_uri = b64_uri(LOGOS_DIR / "logo_negativo.png")
    model_uri = b64_uri(spec["model_path"])
    art_uri = b64_uri(spec["art_path"])

    swatches_html = "".join(
        f"""
        <span class="sw-item">
          <span class="sw-dot" style="background:{COLORS_HEX.get(c, '#18181F')};"></span>
          <span>{c}</span>
        </span>
        """
        for c in spec["colors"]
    )
    chips_html = "".join(f'<span class="chip">{ch}</span>' for ch in spec["chips"])

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8" />
<style>
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{
  width: 1080px;
  height: 1920px;
  overflow: hidden;
  background: #090612;
  font-family: 'Segoe UI', Arial, sans-serif;
  color: #F8FAFC;
  -webkit-font-smoothing: antialiased;
}}
.mono {{ font-family: 'Consolas', 'Courier New', monospace; }}
.story {{
  width: 1080px;
  height: 1920px;
  padding: 58px 54px 52px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  background:
    radial-gradient(circle at 82% 8%, rgba(168, 85, 247, 0.24), transparent 44%),
    radial-gradient(circle at 14% 72%, rgba(126, 34, 206, 0.16), transparent 42%),
    #090612;
}}
.topbar {{
  display: flex;
  align-items: center;
  justify-content: space-between;
}}
.brand-logo {{
  height: 52px;
  width: auto;
  display: block;
}}
.top-pill {{
  font-family: 'Consolas', 'Courier New', monospace;
  font-size: 20px;
  font-weight: 700;
  letter-spacing: 0.15em;
  color: #E9D5FF;
  background: rgba(21, 14, 38, 0.90);
  border: 1.5px solid rgba(192, 132, 252, 0.45);
  padding: 12px 22px;
  border-radius: 999px;
}}
.hero-wrap {{
  position: relative;
  width: 100%;
  height: 1120px;
  border-radius: 34px;
  overflow: hidden;
  border: 1.5px solid rgba(192, 132, 252, 0.28);
  background: #12101A;
  box-shadow: 0 28px 70px rgba(0, 0, 0, 0.62);
}}
.hero-photo {{
  width: 100%;
  height: 100%;
  object-fit: cover;
  object-position: {spec.get("model_pos", "center 26%")};
  display: block;
}}
.hero-vignette {{
  position: absolute;
  inset: 0;
  background: linear-gradient(180deg, rgba(9,6,18,0.04) 0%, rgba(9,6,18,0.0) 58%, rgba(9,6,18,0.52) 100%);
  pointer-events: none;
}}
.left-pill {{
  position: absolute;
  left: 28px;
  bottom: 28px;
  font-family: 'Consolas', 'Courier New', monospace;
  font-size: 19px;
  font-weight: 700;
  letter-spacing: 0.10em;
  color: #F4F4F5;
  background: rgba(9, 6, 18, 0.88);
  border: 1.5px solid rgba(255, 255, 255, 0.22);
  padding: 13px 22px;
  border-radius: 999px;
}}
.zoom-card {{
  position: absolute;
  right: 26px;
  bottom: 26px;
  width: 286px;
  background: rgba(12, 9, 20, 0.94);
  border: 1.5px solid rgba(192, 132, 252, 0.52);
  border-radius: 22px;
  padding: 14px;
  box-shadow: 0 18px 42px rgba(0, 0, 0, 0.65);
}}
.zoom-head {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-family: 'Consolas', 'Courier New', monospace;
  font-size: 15px;
  font-weight: 700;
  letter-spacing: 0.08em;
  color: #E2E8F0;
  margin-bottom: 10px;
}}
.zoom-dot {{
  width: 11px;
  height: 11px;
  border-radius: 50%;
  background: #A855F7;
  box-shadow: 0 0 10px #A855F7;
}}
.zoom-stage {{
  width: 100%;
  height: 286px;
  border-radius: 14px;
  background: {spec.get("zoom_bg", "#141418")};
  border: 1px solid rgba(255, 255, 255, 0.08);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 14px;
}}
.zoom-stage img {{
  max-width: 100%;
  max-height: 100%;
  object-fit: contain;
  display: block;
}}
.zoom-foot {{
  margin-top: 10px;
  text-align: center;
  font-family: 'Consolas', 'Courier New', monospace;
  font-size: 13px;
  letter-spacing: 0.08em;
  color: #CBD5E1;
}}
.bottom-card {{
  background: linear-gradient(180deg, rgba(21, 14, 38, 0.96) 0%, rgba(14, 10, 24, 0.98) 100%);
  border: 1.5px solid rgba(192, 132, 252, 0.34);
  border-radius: 30px;
  padding: 32px 34px 30px;
  box-shadow: 0 18px 48px rgba(0, 0, 0, 0.45);
}}
.card-head {{
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 18px;
}}
.eyebrow {{
  font-family: 'Consolas', 'Courier New', monospace;
  font-size: 19px;
  font-weight: 700;
  letter-spacing: 0.14em;
  color: #C084FC;
  margin-bottom: 6px;
}}
.title {{
  font-size: 62px;
  line-height: 1.0;
  font-weight: 900;
  letter-spacing: -0.02em;
  color: #FFFFFF;
}}
.stamp-pill {{
  font-family: 'Consolas', 'Courier New', monospace;
  font-size: 17px;
  font-weight: 700;
  letter-spacing: 0.09em;
  color: #F3E8FF;
  background: rgba(168, 85, 247, 0.16);
  border: 1.5px solid rgba(192, 132, 252, 0.48);
  padding: 11px 18px;
  border-radius: 999px;
  white-space: nowrap;
  margin-top: 12px;
}}
.chips-row {{
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 20px;
}}
.chip {{
  font-family: 'Consolas', 'Courier New', monospace;
  font-size: 16px;
  font-weight: 700;
  letter-spacing: 0.06em;
  color: #E2E8F0;
  background: rgba(9, 6, 18, 0.72);
  border: 1px solid rgba(255, 255, 255, 0.16);
  padding: 9px 15px;
  border-radius: 10px;
}}
.swatches-row {{
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 14px;
  margin-top: 18px;
  padding-top: 16px;
  border-top: 1px solid rgba(255, 255, 255, 0.08);
}}
.sw-label {{
  font-family: 'Consolas', 'Courier New', monospace;
  font-size: 15px;
  letter-spacing: 0.08em;
  color: #A78BFA;
  margin-right: 4px;
}}
.sw-item {{
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-size: 17px;
  font-weight: 600;
  color: #E2E8F0;
}}
.sw-dot {{
  width: 24px;
  height: 24px;
  border-radius: 50%;
  border: 2px solid rgba(255, 255, 255, 0.48);
  display: inline-block;
}}
.prices-grid {{
  margin-top: 20px;
  display: grid;
  grid-template-columns: 0.85fr 1.15fr;
  gap: 16px;
}}
.price-box {{
  background: rgba(9, 6, 18, 0.84);
  border: 1.5px solid rgba(255, 255, 255, 0.12);
  border-radius: 18px;
  padding: 18px 22px;
}}
.price-box.rec {{
  background: linear-gradient(135deg, rgba(126, 34, 206, 0.28) 0%, rgba(15, 10, 28, 0.94) 100%);
  border-color: rgba(192, 132, 252, 0.65);
}}
.p-lbl {{
  font-family: 'Consolas', 'Courier New', monospace;
  font-size: 15px;
  letter-spacing: 0.09em;
  color: #CBD5E1;
}}
.price-box.rec .p-lbl {{ color: #E9D5FF; }}
.p-val {{
  margin-top: 6px;
  font-size: 36px;
  font-weight: 900;
  color: #FFFFFF;
  line-height: 1.05;
}}
.price-box.rec .p-val {{ color: #D8B4FE; }}
.cta-btn {{
  margin-top: 20px;
  width: 100%;
  padding: 20px 24px;
  border-radius: 16px;
  background: linear-gradient(90deg, #9333EA 0%, #A855F7 50%, #7E22CE 100%);
  color: #FFFFFF;
  text-align: center;
  font-family: 'Consolas', 'Courier New', monospace;
  font-size: 20px;
  font-weight: 800;
  letter-spacing: 0.08em;
}}
</style>
</head>
<body>
<div class="story">
  <div class="topbar">
    <img class="brand-logo" src="{logo_uri}" alt="ON RAD4R" />
    <span class="top-pill">4R // LOOKBOOK</span>
  </div>

  <div class="hero-wrap">
    <img class="hero-photo" src="{model_uri}" alt="{spec['title']}" />
    <div class="hero-vignette"></div>
    <span class="left-pill">{spec['hero_pill']}</span>
    <div class="zoom-card">
      <div class="zoom-head">
        <span>ZOOM ARTE DTF</span>
        <span class="zoom-dot"></span>
      </div>
      <div class="zoom-stage">
        <img src="{art_uri}" alt="Arte DTF {spec['title']}" />
      </div>
      <div class="zoom-foot">ACABADO MATE ALTA NITIDEZ</div>
    </div>
  </div>

  <div class="bottom-card">
    <div class="card-head">
      <div>
        <div class="eyebrow">{spec['eyebrow']}</div>
        <div class="title">{spec['title']}</div>
      </div>
      <span class="stamp-pill">{spec['stamp_pill']}</span>
    </div>

    <div class="chips-row">{chips_html}</div>

    <div class="swatches-row">
      <span class="sw-label">COLORES:</span>
      {swatches_html}
    </div>

    <div class="prices-grid">
      <div class="price-box">
        <div class="p-lbl">OTRAS BASES</div>
        <div class="p-val">{spec['other_price']}</div>
      </div>
      <div class="price-box rec">
        <div class="p-lbl">BASE RECOMENDADA</div>
        <div class="p-val">{spec['rec_price']}</div>
      </div>
    </div>

    <div class="cta-btn">ENVÍO GRATIS EN CALI DESDE 2 PRENDAS · PIDE POR DM</div>
  </div>
</div>
</body>
</html>"""


def render_story_with_chrome(browser: str, html_str: str, out_png: Path, out_jpg: Path):
    with tempfile.NamedTemporaryFile("w", suffix=".html", encoding="utf-8", delete=False) as tf:
        tf.write(html_str)
        html_path = Path(tf.name)
    try:
        cmd = [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--hide-scrollbars",
            "--force-device-scale-factor=1",
            "--window-size=1080,1920",
            f"--screenshot={out_png}",
            html_path.as_uri(),
        ]
        subprocess.run(cmd, check=True, timeout=30)
    finally:
        html_path.unlink(missing_ok=True)

    # Ensure exact 1080x1920 PNG + optimized JPG for web/IG
    im = Image.open(out_png).convert("RGB")
    if im.size != (1080, 1920):
        im = im.crop((0, 0, min(im.width, 1080), min(im.height, 1920)))
        if im.size != (1080, 1920):
            im = im.resize((1080, 1920), Image.Resampling.LANCZOS)
        im.save(out_png, "PNG", optimize=True)
    im.save(out_jpg, "JPEG", quality=90, optimize=True, progressive=True)
    print(f"Story OK: {out_png.name} ({im.size}) | {out_jpg.name} ({out_jpg.stat().st_size // 1024} KB)")


def stamp_seamless_flatlay(src_path: Path, edition_text: str, out_path: Path, size=(900, 1600)):
    """Ajusta un flat-lay 9:16 integrado (sin recuadro pegado) y estampa el logo oficial ON RAD4R."""
    src = Image.open(src_path).convert("RGB")
    canvas = ImageOps.fit(src, size, method=Image.Resampling.LANCZOS)

    logo = Image.open(LOGOS_DIR / "logo_negro.png").convert("RGBA")
    logo_h = int(size[1] * 0.044)
    logo_w = max(1, int(logo.width * (logo_h / logo.height)))
    logo = logo.resize((logo_w, logo_h), Image.Resampling.LANCZOS)
    canvas.paste(logo, (54, 58), logo)

    draw = ImageDraw.Draw(canvas)
    font = load_font(23, bold=True)
    draw.text((58, 58 + logo_h + 14), edition_text.upper(), fill=(78, 78, 88), font=font)

    canvas.save(out_path, "JPEG", quality=90, optimize=True, progressive=True)
    print(f"Flatlay 9:16 OK: {out_path.name} ({size[0]}x{size[1]}) -> {out_path.stat().st_size // 1024} KB")


def main():
    browser = find_browser()
    print("Browser:", browser)

    raw_flats_file = ROOT / "scripts" / "_raw_flatlays.json"
    raw_flats = json.loads(raw_flats_file.read_text(encoding="utf-8")) if raw_flats_file.exists() else {}

    drops = [
        {
            "id": "27_cyber_bear_neon",
            "edition_text": "KUMA 04",
            "raw_flatlay": Path(raw_flats["27"]) if raw_flats.get("27") else None,
            "mockup_path": MOCKUPS_DIR / "mockup_27_cyber_bear_neon.jpg",
            "model_path": MODELS_DIR / "model_27_cyber_bear_neon.jpg",
            "art_path": ARTES_DIR / "arte_27_cyber_bear_neon.png",
            "flatlay_out": FLATLAYS_DIR / "flat_27_cyber_bear_neon.jpg",
            "story_png": HIST_DIR / "historia_27_cyber_bear_neon.png",
            "story_jpg": REDES_DIR / "promo_27_cyber_bear_neon.jpg",
            "eyebrow": "URBANO · MECHA-KUMA",
            "title": "KUMA 04",
            "stamp_pill": "MULTI-ZONA FULL",
            "hero_pill": "PRENDA REAL · OVERSIZE 250g",
            "model_pos": "center 24%",
            "zoom_bg": "#111116",
            "chips": ["DTF MATE HD", "100% ALGODÓN PERUANO", "FRENTE + DOBLADILLO + ESPALDA", "S · M · L · XL"],
            "colors": ["Negro", "Gris Oscuro", "Hueso", "Azul Oscuro"],
            "other_price": "DESDE $65.000",
            "rec_price": "OVERSIZE 250g · $80.000",
        },
        {
            "id": "28_racing_98_y2k",
            "edition_text": "APEX 98",
            "raw_flatlay": Path(raw_flats["28"]) if raw_flats.get("28") else None,
            "mockup_path": MOCKUPS_DIR / "mockup_28_racing_98_y2k.jpg",
            "model_path": MODELS_DIR / "model_28_racing_98_y2k.jpg",
            "art_path": ARTES_DIR / "arte_28_racing_98_y2k.png",
            "flatlay_out": FLATLAYS_DIR / "flat_28_racing_98_y2k.jpg",
            "story_png": HIST_DIR / "historia_28_racing_98_y2k.png",
            "story_jpg": REDES_DIR / "promo_28_racing_98_y2k.jpg",
            "eyebrow": "URBANO · CIRCUITO NOCTURNO",
            "title": "APEX 98",
            "stamp_pill": "MULTI-ZONA FULL",
            "hero_pill": "PRENDA REAL · ALGODÓN PERUANO",
            "model_pos": "center 20%",
            "zoom_bg": "#143B2D",
            "chips": ["DTF MATE HD", "100% ALGODÓN PERUANO", "FRENTE + COLUMNA ESPALDA", "S · M · L · XL"],
            "colors": ["Verde Botella", "Negro", "Gris Oscuro", "Azul Oscuro"],
            "other_price": "DESDE $65.000",
            "rec_price": "CLÁSICA 200g / DAMA · $70.000",
        },
    ]

    for spec in drops:
        if spec["raw_flatlay"] and spec["raw_flatlay"].exists():
            stamp_seamless_flatlay(spec["raw_flatlay"], spec["edition_text"], spec["flatlay_out"])
        elif not spec["flatlay_out"].exists():
            build_official_flatlay(spec["mockup_path"], spec["edition_text"], spec["flatlay_out"])
        html_str = build_dual_look_story_html(spec)
        render_story_with_chrome(browser, html_str, spec["story_png"], spec["story_jpg"])


if __name__ == "__main__":
    main()
