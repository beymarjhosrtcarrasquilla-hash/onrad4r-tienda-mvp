#!/usr/bin/env python3
"""Renderiza con Playwright + Chromium headless (v3):
- Carta de Precios oficial ON RAD4R (Story 1080x1920 y Feed 1080x1350) sobria morada/blanca
- 5 Historias verticales 1080x1920 protagonizadas por estampados reales DTF
  con ritmo alternado Claro -> Oscuro -> Claro -> Oscuro -> Split Editorial
"""

import base64
import io
from pathlib import Path
from PIL import Image, ImageChops, ImageOps
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
LOGOS_DIR = ROOT / "assets" / "logos"
BASES_DIR = ROOT / "assets" / "bases"
ARTES_DIR = ROOT / "assets" / "artes"
MOCKUPS_DIR = ROOT / "assets" / "mockups"
OUT_HIST = ROOT / "media" / "historias"
OUT_CARTA = ROOT / "media" / "carta_precios"
OUT_THUMBS = ROOT / "media" / "thumbs"
OUT_HIST.mkdir(parents=True, exist_ok=True)
OUT_CARTA.mkdir(parents=True, exist_ok=True)
OUT_THUMBS.mkdir(parents=True, exist_ok=True)


def b64_uri(path: Path) -> str:
    ext = path.suffix.lower().lstrip(".")
    mime = "image/jpeg" if ext in ("jpg", "jpeg") else f"image/{ext}"
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{data}"


def build_stamped_hero_uri(base_path: Path, crop_box, art_path: Path, box_norm, is_light: bool) -> str:
    """Compone a alta resolucion (920x960) una camiseta colgada con estampado real."""
    im = Image.open(base_path).convert("RGB")
    w, h = im.size
    cropped = im.crop((
        int(w * crop_box[0]),
        int(h * crop_box[1]),
        int(w * crop_box[2]),
        int(h * crop_box[3]),
    ))
    canvas = ImageOps.fit(cropped, (920, 960), method=Image.Resampling.LANCZOS).convert("RGBA")
    cw, ch = canvas.size
    bx, by, bw, bh = box_norm

    art = Image.open(art_path).convert("RGBA")
    art.thumbnail((int(cw * bw), int(ch * bh)), Image.Resampling.LANCZOS)
    px = int(cw * bx) - art.width // 2
    py = int(ch * by) - art.height // 2

    patch = canvas.convert("RGB").crop((px, py, px + art.width, py + art.height)).convert("L")
    if not is_light:
        hi = max(patch.getextrema()[1], 40)
        scale = 235.0 / hi
        patch = patch.point(lambda v: min(255, int(v * scale * 0.38 + 160)))
    else:
        patch = patch.point(lambda v: min(255, int(v * 0.96 + 10)))
    patch_rgb = Image.merge("RGB", (patch, patch, patch))
    art_rgb = art.convert("RGB")
    blended = Image.blend(art_rgb, ImageChops.multiply(art_rgb, patch_rgb), 0.16).convert("RGBA")
    blended.putalpha(art.getchannel("A"))
    canvas.alpha_composite(blended, (px, py))

    buf = io.BytesIO()
    canvas.convert("RGB").save(buf, format="JPEG", quality=92, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


COMMON_CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; }
body {
  background: #090612;
  color: #F8FAFC;
  font-family: 'Liberation Sans', 'DejaVu Sans', sans-serif;
  -webkit-font-smoothing: antialiased;
  overflow: hidden;
}
.mono { font-family: 'Liberation Mono', 'DejaVu Sans Mono', monospace; }
.num { font-variant-numeric: tabular-nums; }
.brand-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}
.brand-logo {
  height: 48px;
  width: auto;
  display: block;
}
.brand-code {
  font-family: 'Liberation Mono', monospace;
  font-size: 19px;
  font-weight: 700;
  letter-spacing: 0.14em;
  padding: 9px 17px;
  border-radius: 999px;
}
.variants-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-family: 'Liberation Mono', monospace;
  font-size: 17px;
  letter-spacing: 0.16em;
  padding-top: 16px;
}
"""


def build_price_card_html(logo_uri: str, width: int, height: int) -> str:
    is_story = height >= 1700
    pad_y = 66 if is_story else 42
    pad_x = 58 if is_story else 52
    h1_size = 64 if is_story else 50
    sub_size = 24 if is_story else 20
    row_pad = "18px 24px" if is_story else "12px 20px"
    row_gap = 14 if is_story else 10
    price_size = 38 if is_story else 30
    title_size = 30 if is_story else 24
    desc_size = 19 if is_story else 16

    rows = [
        {
            "num": "01",
            "name": "OVERSIZE ESENCIAL",
            "tag": "MEJOR PRECIO · UNISEX",
            "spec": "Algodón · Corte Oversize Unisex · 14 tonos · Tallas S–XL",
            "sencilla": "$55.000",
            "full": "$65.000",
            "featured": False,
        },
        {
            "num": "02",
            "name": "CLÁSICA 250g / DAMA",
            "tag": "100% ALGODÓN PERUANO",
            "spec": "Hombre Clásica y Dama Especial · 12 tonos · Tallas S–XL",
            "sencilla": "$60.000",
            "full": "$70.000",
            "featured": False,
        },
        {
            "num": "03",
            "name": "OVERSIZE 250g",
            "tag": "★ MÁS PEDIDA · CORE FIT",
            "spec": "Alto gramaje 250 g/m² · Cuello RIB 2.5 cm · 4 hilos · S–XL",
            "sencilla": "$70.000",
            "full": "$80.000",
            "featured": True,
        },
        {
            "num": "04",
            "name": "BOXY FIT 250g",
            "tag": "STREETWEAR · CORTE CUADRADO",
            "spec": "100% Algodón Peruano 250 g/m² · 5 tonos · Tallas S–XL",
            "sencilla": "$85.000",
            "full": "$95.000",
            "featured": False,
        },
        {
            "num": "05",
            "name": "HEAVYWEIGHT 310g",
            "tag": "EDICIÓN PRO · EXTRA PESADA",
            "spec": "100% Algodón Peruano 310 g/m² · 4 tonos · Tallas S–XL",
            "sencilla": "$95.000",
            "full": "$105.000",
            "featured": False,
        },
    ]

    cards_html = ""
    for r in rows:
        cls = "tier-card featured" if r["featured"] else "tier-card"
        cards_html += f"""
        <div class="{cls}">
          <div class="tier-top">
            <div class="tier-id">
              <span class="mono tier-num">{r["num"]}</span>
              <span class="tier-name">{r["name"]}</span>
            </div>
            <span class="mono tier-badge">{r["tag"]}</span>
          </div>
          <div class="tier-spec">{r["spec"]}</div>
          <div class="tier-prices">
            <div class="price-box">
              <span class="mono p-label">SENCILLA · PECHO / FRASE</span>
              <span class="num p-val">{r["sencilla"]}</span>
            </div>
            <div class="price-box full-box">
              <span class="mono p-label">FULL · ESPALDA GRANDE</span>
              <span class="num p-val accent">{r["full"]}</span>
            </div>
          </div>
        </div>
        """

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8" />
<style>
{COMMON_CSS}
.brand-code {{
  color: #C084FC;
  background: rgba(21, 14, 38, 0.85);
  border: 1.5px solid rgba(168, 85, 247, 0.55);
}}
.variants-bar {{
  color: rgba(226, 232, 240, 0.72);
  border-top: 1px solid rgba(168, 85, 247, 0.28);
}}
.variants-bar strong {{ color: #C084FC; }}
.canvas {{
  width: {width}px;
  height: {height}px;
  padding: {pad_y}px {pad_x}px;
  background:
    radial-gradient(circle at 86% 10%, rgba(168, 85, 247, 0.22), transparent 46%),
    radial-gradient(circle at 12% 86%, rgba(192, 132, 252, 0.10), transparent 44%),
    #090612;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}}
.hero-head {{ margin-top: {14 if is_story else 6}px; }}
.eyebrow {{
  font-family: 'Liberation Mono', monospace;
  font-size: 20px;
  font-weight: 700;
  letter-spacing: 0.16em;
  color: #C084FC;
  margin-bottom: 10px;
}}
h1 {{
  font-size: {h1_size}px;
  line-height: 1.03;
  letter-spacing: -0.02em;
  font-weight: 900;
  color: #F8FAFC;
}}
.sub-rule {{
  margin-top: 14px;
  font-size: {sub_size}px;
  color: #CBD5E1;
  font-weight: 600;
  background: rgba(21, 14, 38, 0.92);
  border-left: 5px solid #A855F7;
  padding: {14 if is_story else 10}px 18px;
  border-radius: 10px;
}}
.sub-rule strong {{ color: #E879F9; }}
.tiers-list {{
  display: flex;
  flex-direction: column;
  gap: {row_gap}px;
}}
.tier-card {{
  background: #150E26;
  border: 1.5px solid rgba(192, 132, 252, 0.22);
  border-radius: 22px;
  padding: {row_pad};
}}
.tier-card.featured {{
  background: linear-gradient(135deg, #1E1338 0%, #150E26 100%);
  border: 2px solid #A855F7;
  box-shadow: 0 14px 36px rgba(168, 85, 247, 0.22);
}}
.tier-top {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}}
.tier-id {{
  display: flex;
  align-items: baseline;
  gap: 14px;
}}
.tier-num {{
  font-size: {22 if is_story else 18}px;
  color: #C084FC;
  font-weight: 700;
}}
.tier-name {{
  font-size: {title_size}px;
  font-weight: 900;
  letter-spacing: -0.01em;
  color: #F8FAFC;
}}
.tier-badge {{
  font-size: {16 if is_story else 14}px;
  font-weight: 700;
  letter-spacing: 0.08em;
  color: #C084FC;
  background: rgba(168, 85, 247, 0.14);
  border: 1px solid rgba(192, 132, 252, 0.36);
  padding: 6px 12px;
  border-radius: 999px;
  white-space: nowrap;
}}
.tier-card.featured .tier-badge {{
  color: #F8FAFC;
  background: #7E22CE;
  border-color: #A855F7;
}}
.tier-spec {{
  margin-top: 8px;
  font-size: {desc_size}px;
  color: #A1A1AA;
}}
.tier-prices {{
  margin-top: {16 if is_story else 12}px;
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 14px;
}}
.price-box {{
  background: rgba(9, 6, 18, 0.72);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 14px;
  padding: {12 if is_story else 9}px 16px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}}
.full-box {{
  border-color: rgba(168, 85, 247, 0.45);
  background: rgba(168, 85, 247, 0.14);
}}
.p-label {{
  font-size: {15 if is_story else 13}px;
  letter-spacing: 0.08em;
  color: #CBD5E1;
}}
.p-val {{
  font-size: {price_size}px;
  font-weight: 900;
  color: #F8FAFC;
  line-height: 1.05;
}}
.p-val.accent {{
  color: #E879F9;
}}
.shipping-banner {{
  background: #F8FAFC;
  border-radius: 20px;
  padding: {22 if is_story else 16}px 28px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}}
.ship-main {{
  font-size: {29 if is_story else 24}px;
  font-weight: 900;
  color: #090612;
  letter-spacing: -0.01em;
}}
.ship-sub {{
  font-size: {19 if is_story else 16}px;
  font-weight: 700;
  color: #3F3F46;
  margin-top: 3px;
}}
.ship-pill {{
  background: #7E22CE;
  color: #F8FAFC;
  font-family: 'Liberation Mono', monospace;
  font-size: {21 if is_story else 18}px;
  font-weight: 800;
  padding: 13px 20px;
  border-radius: 14px;
  white-space: nowrap;
}}
.foot-notes {{
  font-size: {19 if is_story else 16}px;
  color: #A1A1AA;
  display: flex;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
}}
.foot-notes strong {{ color: #E2E8F0; }}
</style>
</head>
<body>
<div class="canvas">
  <div>
    <div class="brand-row">
      <img class="brand-logo" src="{logo_uri}" alt="ON RAD4R" />
      <span class="brand-code">4R // CALI 2026</span>
    </div>
    <div class="hero-head">
      <div class="eyebrow">CARTA OFICIAL DE PRECIOS · ESTAMPADO DTF MATE</div>
      <h1>ELIGE DISEÑO + PRENDA BASE</h1>
      <div class="sub-rule">
        <strong>1.</strong> Elige tu edición (Anime, Urbano, Pop, Música o Minimalista) &nbsp;·&nbsp;
        <strong>2.</strong> Elige tu base 100% Algodón Peruano
      </div>
    </div>
  </div>

  <div class="tiers-list">
    {cards_html}
  </div>

  <div>
    <div class="shipping-banner">
      <div>
        <div class="ship-main">ENVÍO GRATIS EN CALI DESDE 2 PRENDAS</div>
        <div class="ship-sub">1 prenda: domicilio en Cali $10.000 – $15.000 · Transferencia sin recargos</div>
      </div>
      <div class="ship-pill">2+ PRENDAS = $0 ENVÍO</div>
    </div>
  </div>

  <div>
    <div class="foot-notes">
      <span><strong>DTF 100% acabado mate</strong> (no se despega ni cuartea)</span>
      <span>Entrega en Cali: <strong>1–3 días hábiles</strong></span>
    </div>
    <div class="variants-bar" style="margin-top: 12px;">
      <span><strong>ON RAD4R</strong> · RAD4R · RAD · 4R</span>
      <span>CATÁLOGO BBB 2026</span>
    </div>
  </div>
</div>
</body>
</html>"""


def build_stamped_story_html(logo_uri: str, hero_uri: str, cfg: dict) -> str:
    t = cfg["theme"]
    is_light = t["is_light"]
    swatches_html = ""
    if cfg.get("swatches"):
        dots = "".join(
            f'<span class="sw" style="background:{hex_c};"></span>'
            for hex_c in cfg["swatches"]
        )
        extra = f'<span class="mono sw-more">{cfg["swatch_label"]}</span>'
        swatches_html = f'<div class="swatches-row">{dots}{extra}</div>'

    bullets_html = "".join(f'<li>{b}</li>' for b in cfg["bullets"])

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8" />
<style>
{COMMON_CSS}
.story {{
  width: 1080px;
  height: 1920px;
  padding: 64px 58px 54px;
  background: {t["page_bg"]};
  color: {t["text_fg"]};
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}}
.brand-code {{
  color: {t["code_fg"]};
  background: {t["code_bg"]};
  border: 1.5px solid {t["code_border"]};
}}
.top-meta {{ margin-top: 22px; }}
.tag-line {{
  display: inline-block;
  font-family: 'Liberation Mono', monospace;
  font-size: 19px;
  font-weight: 800;
  letter-spacing: 0.14em;
  color: {t["tag_fg"]};
  background: {t["tag_bg"]};
  border: 1.5px solid {t["tag_border"]};
  padding: 8px 18px;
  border-radius: 999px;
}}
.title {{
  margin-top: 14px;
  font-size: 74px;
  line-height: 0.98;
  font-weight: 900;
  letter-spacing: -0.025em;
  color: {t["text_fg"]};
}}
.subtitle {{
  margin-top: 10px;
  font-size: 26px;
  font-weight: 600;
  color: {t["sub_fg"]};
}}
.hero-frame {{
  position: relative;
  width: 100%;
  height: 820px;
  border-radius: 28px;
  overflow: hidden;
  border: 1.5px solid {t["frame_border"]};
  background: {t["frame_bg"]};
  box-shadow: {t["frame_shadow"]};
}}
.hero-frame img {{
  width: 100%;
  height: 100%;
  object-fit: cover;
  object-position: center 42%;
  display: block;
}}
.art-pill {{
  position: absolute;
  bottom: 18px;
  left: 18px;
  background: rgba(9, 6, 18, 0.88);
  color: #F8FAFC;
  border: 1px solid rgba(255, 255, 255, 0.22);
  padding: 9px 16px;
  border-radius: 999px;
  font-family: 'Liberation Mono', monospace;
  font-size: 17px;
  font-weight: 700;
  letter-spacing: 0.08em;
}}
.art-pill strong {{ color: {t["accent"]}; }}
.bottom-panel {{
  background: {t["panel_bg"]};
  border: 1.5px solid {t["panel_border"]};
  border-radius: 26px;
  padding: 28px 32px;
  color: #F8FAFC;
}}
.bullets {{
  list-style: none;
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-bottom: 18px;
}}
.bullets li {{
  font-size: 23px;
  color: #E2E8F0;
  font-weight: 600;
  padding-left: 26px;
  position: relative;
}}
.bullets li::before {{
  content: "▸";
  position: absolute;
  left: 0;
  color: {t["accent"]};
}}
.swatches-row {{
  display: flex;
  align-items: center;
  gap: 11px;
  margin-bottom: 18px;
  flex-wrap: wrap;
}}
.sw {{
  width: 30px;
  height: 30px;
  border-radius: 50%;
  border: 2px solid rgba(255,255,255,0.45);
  display: inline-block;
}}
.sw-more {{
  font-size: 18px;
  color: {t["accent"]};
  font-weight: 700;
  margin-left: 4px;
}}
.price-grid {{
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}}
.p-card {{
  background: rgba(9, 6, 18, 0.86);
  border: 1.5px solid rgba(255, 255, 255, 0.14);
  border-radius: 16px;
  padding: 16px 20px;
}}
.p-card.full {{
  border-color: {t["accent"]};
  background: {t["full_card_bg"]};
}}
.p-kind {{
  font-family: 'Liberation Mono', monospace;
  font-size: 16px;
  letter-spacing: 0.1em;
  color: #CBD5E1;
}}
.p-amt {{
  margin-top: 4px;
  font-size: 48px;
  font-weight: 900;
  color: #FFFFFF;
  line-height: 1;
}}
.p-card.full .p-amt {{
  color: {t["accent_text"]};
}}
.p-note {{
  margin-top: 6px;
  font-size: 17px;
  color: #A1A1AA;
}}
.cta-strip {{
  margin-top: 16px;
  background: {t["cta_bg"]};
  color: {t["cta_fg"]};
  border-radius: 14px;
  padding: 15px 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 21px;
  font-weight: 900;
}}
.cta-strip span.mono {{
  font-size: 17px;
  background: {t["cta_pill_bg"]};
  color: {t["cta_pill_fg"]};
  padding: 7px 14px;
  border-radius: 9px;
}}
.variants-bar {{
  color: {"rgba(17, 17, 22, 0.72)" if is_light else "rgba(226, 232, 240, 0.72)"};
  border-top: 1px solid {"rgba(17, 17, 22, 0.16)" if is_light else "rgba(255, 255, 255, 0.14)"};
}}
.variants-bar strong {{ color: {t["footer_brand"]}; }}
</style>
</head>
<body>
<div class="story">
  <div>
    <div class="brand-row">
      <img class="brand-logo" src="{logo_uri}" alt="ON RAD4R" />
      <span class="brand-code">{cfg["code"]}</span>
    </div>
    <div class="top-meta">
      <span class="tag-line">{cfg["kicker"]}</span>
      <div class="title">{cfg["title"]}</div>
      <div class="subtitle">{cfg["subtitle"]}</div>
    </div>
  </div>

  <div class="hero-frame">
    <img src="{hero_uri}" alt="{cfg["art_label"]}" />
    <div class="art-pill">ESTAMPADO REAL · <strong>{cfg["art_label"]}</strong></div>
  </div>

  <div>
    <div class="bottom-panel">
      <ul class="bullets">{bullets_html}</ul>
      {swatches_html}
      <div class="price-grid">
        <div class="p-card">
          <div class="p-kind">ESTAMPA SENCILLA</div>
          <div class="num p-amt">{cfg["p_sencilla"]}</div>
          <div class="p-note">Pecho o frase minimal</div>
        </div>
        <div class="p-card full">
          <div class="p-kind">ESTAMPA FULL</div>
          <div class="num p-amt">{cfg["p_full"]}</div>
          <div class="p-note">Espaldar completo HD</div>
        </div>
      </div>
      <div class="cta-strip">
        <span>DESDE 2 PRENDAS = ENVÍO GRATIS EN CALI</span>
        <span class="mono">4R // CALI</span>
      </div>
    </div>
    <div class="variants-bar" style="margin-top: 16px;">
      <span><strong>ON RAD4R</strong> · RAD4R · RAD · 4R</span>
      <span>{cfg["footer_right"]}</span>
    </div>
  </div>
</div>
</body>
</html>"""


def build_how_to_order_story_html(logo_lineal_uri: str, thumbs: list[tuple[str, str]]) -> str:
    thumb_cards = ""
    for label, uri in thumbs:
        thumb_cards += f"""
        <div class="ed-card">
          <img src="{uri}" alt="{label}" />
          <div class="mono ed-lbl">{label}</div>
        </div>
        """
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8" />
<style>
{COMMON_CSS}
.story {{
  width: 1080px;
  height: 1920px;
  background: #090612;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}}
.top-light {{
  background: #F5F4F0;
  color: #090612;
  padding: 64px 58px 42px;
  border-bottom-left-radius: 36px;
  border-bottom-right-radius: 36px;
}}
.top-light .brand-code {{
  color: #F8FAFC;
  background: #090612;
  border: 1.5px solid #090612;
}}
.kicker {{
  margin-top: 22px;
  font-family: 'Liberation Mono', monospace;
  font-size: 19px;
  font-weight: 800;
  letter-spacing: 0.14em;
  color: #7E22CE;
}}
h1 {{
  margin-top: 8px;
  font-size: 64px;
  line-height: 1.02;
  font-weight: 900;
  letter-spacing: -0.025em;
  color: #090612;
}}
.lower-dark {{
  flex: 1;
  padding: 34px 58px 54px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  background:
    radial-gradient(circle at 82% 20%, rgba(168, 85, 247, 0.18), transparent 46%),
    #090612;
}}
.editions-strip {{
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 18px;
}}
.ed-card {{
  background: #150E26;
  border: 1.5px solid rgba(192, 132, 252, 0.35);
  border-radius: 20px;
  overflow: hidden;
}}
.ed-card img {{
  width: 100%;
  height: 350px;
  object-fit: cover;
  display: block;
}}
.ed-lbl {{
  padding: 13px 10px;
  text-align: center;
  font-size: 17px;
  font-weight: 900;
  letter-spacing: 0.08em;
  color: #C084FC;
}}
.steps {{
  display: flex;
  flex-direction: column;
  gap: 16px;
}}
.step {{
  background: #150E26;
  border: 1.5px solid rgba(192, 132, 252, 0.24);
  border-radius: 22px;
  padding: 23px 26px;
  display: flex;
  align-items: center;
  gap: 22px;
}}
.step-num {{
  width: 62px;
  height: 62px;
  border-radius: 16px;
  background: rgba(168, 85, 247, 0.18);
  border: 2px solid #A855F7;
  display: flex;
  align-items: center;
  justify-content: center;
  font-family: 'Liberation Mono', monospace;
  font-size: 29px;
  font-weight: 900;
  color: #E879F9;
  flex-shrink: 0;
}}
.step-t {{
  font-size: 29px;
  font-weight: 900;
  color: #F8FAFC;
}}
.step-d {{
  margin-top: 5px;
  font-size: 21px;
  color: #CBD5E1;
}}
.promo-box {{
  background: #F8FAFC;
  border-radius: 26px;
  padding: 28px 32px;
  color: #090612;
}}
.promo-head {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}}
.promo-kicker {{
  font-family: 'Liberation Mono', monospace;
  font-size: 18px;
  font-weight: 900;
  letter-spacing: 0.14em;
  color: #7E22CE;
}}
.promo-pill {{
  background: #A855F7;
  color: #FFFFFF;
  font-family: 'Liberation Mono', monospace;
  font-size: 17px;
  font-weight: 800;
  padding: 8px 14px;
  border-radius: 999px;
}}
.promo-big {{
  margin-top: 8px;
  font-size: 44px;
  font-weight: 900;
  line-height: 1.06;
  letter-spacing: -0.02em;
}}
.promo-sub {{
  margin-top: 8px;
  font-size: 21px;
  font-weight: 700;
  color: #3F3F46;
}}
.mini-prices {{
  margin-top: 16px;
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 8px;
}}
.mp {{
  background: #090612;
  color: #F8FAFC;
  border-radius: 14px;
  padding: 12px 6px;
  text-align: center;
}}
.mp-n {{
  font-size: 12px;
  color: #C084FC;
  font-weight: 800;
}}
.mp-p {{
  margin-top: 4px;
  font-size: 21px;
  font-weight: 900;
}}
.variants-bar {{
  color: rgba(226, 232, 240, 0.72);
  border-top: 1px solid rgba(168, 85, 247, 0.28);
}}
.variants-bar strong {{ color: #C084FC; }}
</style>
</head>
<body>
<div class="story">
  <div class="top-light">
    <div class="brand-row">
      <img class="brand-logo" src="{logo_lineal_uri}" alt="ON RAD4R" />
      <span class="brand-code">RAD4R // GUÍA</span>
    </div>
    <div class="kicker">SISTEMA MODULAR EN 3 PASOS · CALI</div>
    <h1>ELIGE TU ESTAMPADO Y ARMA TU PRENDA</h1>
  </div>

  <div class="lower-dark">
    <div class="editions-strip">
      {thumb_cards}
    </div>

    <div class="steps">
      <div class="step">
        <div class="step-num">01</div>
        <div>
          <div class="step-t">ELIGE TU ESTAMPADO DTF</div>
          <div class="step-d">Anime, Urbano, Cultura Pop, Música o Minimalista (Sencillo o Full).</div>
        </div>
      </div>
      <div class="step">
        <div class="step-num">02</div>
        <div>
          <div class="step-t">ELIGE BASE, TALLA Y COLOR</div>
          <div class="step-d">Oversize Esencial, Clásica 250g, Oversize 250g, Boxy 250g o Heavyweight 310g.</div>
        </div>
      </div>
      <div class="step">
        <div class="step-num">03</div>
        <div>
          <div class="step-t">RECIBE EN CALI EN 1–3 DÍAS</div>
          <div class="step-d">Transferencia sin recargos · Estampado mate sellado de larga duración.</div>
        </div>
      </div>
    </div>

    <div class="promo-box">
      <div class="promo-head">
        <span class="promo-kicker">BENEFICIO DÚO · CALI</span>
        <span class="promo-pill">2+ PRENDAS = $0 ENVÍO</span>
      </div>
      <div class="promo-big">LLEVA 2 O MÁS PRENDAS Y EL ENVÍO VA GRATIS</div>
      <div class="promo-sub">Combina estampados o telas como quieras (1 prenda: domicilio $10k–$15k).</div>
      <div class="mini-prices">
        <div class="mp"><div class="mp-n">ESENCIAL</div><div class="num mp-p">$55k+</div></div>
        <div class="mp"><div class="mp-n">CLÁSICA</div><div class="num mp-p">$60k+</div></div>
        <div class="mp"><div class="mp-n">OVERSIZE</div><div class="num mp-p">$70k+</div></div>
        <div class="mp"><div class="mp-n">BOXY 250</div><div class="num mp-p">$85k+</div></div>
        <div class="mp"><div class="mp-n">HEAVY 310</div><div class="num mp-p">$95k+</div></div>
      </div>
    </div>

    <div class="variants-bar">
      <span><strong>ON RAD4R</strong> · RAD4R · RAD · 4R</span>
      <span>ENVÍOS CALI</span>
    </div>
  </div>
</div>
</body>
</html>"""


def render_html(page, html: str, width: int, height: int, out_path: Path):
    page.set_viewport_size({"width": width, "height": height})
    page.set_content(html, wait_until="load")
    page.screenshot(path=str(out_path), type="png")
    print(f"Rendered {out_path.name} ({width}x{height}) -> {out_path.stat().st_size // 1024} KB")


def rebuild_thumbs():
    for src in list(OUT_CARTA.glob("*.png")) + list(OUT_HIST.glob("*.png")):
        im = Image.open(src).convert("RGB")
        im.thumbnail((420, 760), Image.Resampling.LANCZOS)
        dst = OUT_THUMBS / (src.stem + ".jpg")
        im.save(dst, "JPEG", quality=82, optimize=True)
        print(f"Thumb rebuilt: {dst.name} -> {dst.stat().st_size // 1024} KB")


def main():
    logo_neg_uri = b64_uri(LOGOS_DIR / "logo_negativo.png")
    logo_lin_uri = b64_uri(LOGOS_DIR / "logo_lineal.png")

    # 4 protagonistas con estampados DTF reales sobre prenda colgada (920x960)
    hero_gengar_blanca = build_stamped_hero_uri(
        BASES_DIR / "base_blanco_hueso.jpg", (0.06, 0.14, 0.94, 0.88),
        ARTES_DIR / "arte_20_gengar_sumie.png", (0.49, 0.53, 0.36, 0.45), True
    )
    hero_naruto_negra = build_stamped_hero_uri(
        BASES_DIR / "base_negra_espalda.jpg", (0.04, 0.21, 0.96, 0.85),
        ARTES_DIR / "arte_05_naruto.png", (0.50, 0.50, 0.36, 0.42), False
    )
    hero_koi_hueso = build_stamped_hero_uri(
        BASES_DIR / "base_blanco_hueso.jpg", (0.06, 0.14, 0.94, 0.88),
        ARTES_DIR / "arte_27_koi_espalda.png", (0.49, 0.53, 0.36, 0.45), True
    )
    hero_boombox_negra = build_stamped_hero_uri(
        BASES_DIR / "base_negra_espalda.jpg", (0.04, 0.21, 0.96, 0.85),
        ARTES_DIR / "musica_barras_boombox.png", (0.50, 0.50, 0.38, 0.42), False
    )

    garment_stories = [
        (
            "01_historia_piel_durazno.png",
            logo_lin_uri,
            hero_gengar_blanca,
            {
                "code": "4R // BASE 01",
                "kicker": "MEJOR PRECIO · OVERSIZE UNISEX",
                "title": "OVERSIZE ESENCIAL",
                "subtitle": "Silueta oversize unisex de caída relajada y tacto suave",
                "art_label": "GENGAR SUMI-E (FULL)",
                "bullets": [
                    "Estampado DTF acabado mate con colores nítidos en cualquier tono",
                    "14 tonos disponibles según stock diario",
                    "Tallas reales S, M, L y XL",
                ],
                "swatches": ["#F8FAFC", "#111116", "#E2D5C1", "#787D84", "#1D4ED8"],
                "swatch_label": "14 tonos disponibles",
                "p_sencilla": "$55.000",
                "p_full": "$65.000",
                "footer_right": "BASE 01 · CALI",
                "theme": {
                    "is_light": True,
                    "page_bg": "#ECEEF2",
                    "text_fg": "#111116",
                    "sub_fg": "#3F3F46",
                    "code_fg": "#111116",
                    "code_bg": "#FFFFFF",
                    "code_border": "rgba(17, 17, 22, 0.22)",
                    "tag_fg": "#6D28D9",
                    "tag_bg": "rgba(168, 85, 247, 0.12)",
                    "tag_border": "rgba(168, 85, 247, 0.38)",
                    "frame_border": "rgba(17, 17, 22, 0.12)",
                    "frame_bg": "#E2E4E9",
                    "frame_shadow": "0 18px 40px rgba(17, 17, 22, 0.10)",
                    "panel_bg": "#111015",
                    "panel_border": "rgba(192, 132, 252, 0.35)",
                    "accent": "#C084FC",
                    "accent_text": "#C084FC",
                    "full_card_bg": "rgba(168, 85, 247, 0.16)",
                    "cta_bg": "#F8FAFC",
                    "cta_fg": "#111015",
                    "cta_pill_bg": "#7E22CE",
                    "cta_pill_fg": "#F8FAFC",
                    "footer_brand": "#6D28D9",
                },
            },
        ),
        (
            "02_historia_basica_190g.png",
            logo_neg_uri,
            hero_naruto_negra,
            {
                "code": "4R // BASE 02",
                "kicker": "100% PERUANO · HOMBRE & DAMA",
                "title": "CLÁSICA 250g / DAMA",
                "subtitle": "100% Algodón Peruano 250 g/m² · Corte Hombre y Dama Especial",
                "art_label": "NARUTO SAGE (FULL)",
                "bullets": [
                    "Corte Hombre Clásica (S–XL) y Dama Especial (S–XL)",
                    "12 tonos disponibles en algodón peruano peinado",
                    "La favorita para armar dúos con envío gratis",
                ],
                "swatches": [
                    "#111114", "#F4F4F0", "#E2D5BE", "#C81E2B",
                    "#1B4332", "#5E1B28", "#6B4F3B", "#C4B5FD", "#1D4ED8"
                ],
                "swatch_label": "12 tonos 100% Peruano",
                "p_sencilla": "$60.000",
                "p_full": "$70.000",
                "footer_right": "BASE 02 · 250g",
                "theme": {
                    "is_light": False,
                    "page_bg": "radial-gradient(circle at 50% 24%, rgba(255, 255, 255, 0.08), transparent 55%), #111115",
                    "text_fg": "#F8FAFC",
                    "sub_fg": "#CBD5E1",
                    "code_fg": "#F8FAFC",
                    "code_bg": "#1B1B22",
                    "code_border": "rgba(255, 255, 255, 0.20)",
                    "tag_fg": "#E2E8F0",
                    "tag_bg": "rgba(255, 255, 255, 0.08)",
                    "tag_border": "rgba(255, 255, 255, 0.24)",
                    "frame_border": "rgba(255, 255, 255, 0.12)",
                    "frame_bg": "#18181D",
                    "frame_shadow": "0 20px 48px rgba(0, 0, 0, 0.45)",
                    "panel_bg": "#191920",
                    "panel_border": "rgba(192, 132, 252, 0.30)",
                    "accent": "#C084FC",
                    "accent_text": "#E879F9",
                    "full_card_bg": "rgba(168, 85, 247, 0.15)",
                    "cta_bg": "#F8FAFC",
                    "cta_fg": "#111115",
                    "cta_pill_bg": "#111115",
                    "cta_pill_fg": "#C084FC",
                    "footer_brand": "#C084FC",
                },
            },
        ),
        (
            "03_historia_oversize_280g.png",
            logo_lin_uri,
            hero_koi_hueso,
            {
                "code": "RAD // CORE FIT",
                "kicker": "★ MÁS PEDIDA · STREETWEAR 250g",
                "title": "OVERSIZE 250 g",
                "subtitle": "Alto gramaje 250 g/m² · Cuello RIB 2.5 cm · Costura 4 hilos",
                "art_label": "KOI DUAL SUMI-E (FULL)",
                "bullets": [
                    "Cuello grueso en RIB 2.5 cm que no cede y caída estructurada",
                    "7 tonos streetwear curados · Tallas reales S, M, L y XL",
                    "DTF mate sellado con calor para máxima nitidez",
                ],
                "swatches": [
                    "#0E0E12", "#F5F5F3", "#DDD0BC", "#C81E2B",
                    "#73767D", "#5E4534", "#9C7A54", "#1F4232"
                ],
                "swatch_label": "7 colores Oversize 250g",
                "p_sencilla": "$70.000",
                "p_full": "$80.000",
                "footer_right": "BASE 03 · 250g",
                "theme": {
                    "is_light": True,
                    "page_bg": "#EFECE6",
                    "text_fg": "#0E0D11",
                    "sub_fg": "#44403C",
                    "code_fg": "#0E0D11",
                    "code_bg": "#FFFFFF",
                    "code_border": "rgba(14, 13, 17, 0.22)",
                    "tag_fg": "#FFFFFF",
                    "tag_bg": "#DC2626",
                    "tag_border": "#DC2626",
                    "frame_border": "rgba(14, 13, 17, 0.12)",
                    "frame_bg": "#E7E3DA",
                    "frame_shadow": "0 18px 40px rgba(14, 13, 17, 0.10)",
                    "panel_bg": "#111014",
                    "panel_border": "rgba(220, 38, 38, 0.45)",
                    "accent": "#EF4444",
                    "accent_text": "#F87171",
                    "full_card_bg": "rgba(220, 38, 38, 0.16)",
                    "cta_bg": "#DC2626",
                    "cta_fg": "#FFFFFF",
                    "cta_pill_bg": "#111014",
                    "cta_pill_fg": "#F8FAFC",
                    "footer_brand": "#DC2626",
                },
            },
        ),
        (
            "04_historia_algodon_310g.png",
            logo_neg_uri,
            hero_boombox_negra,
            {
                "code": "4R // HEAVYWEIGHT",
                "kicker": "BOXY 250g ($85k/$95k) · HEAVY 310g",
                "title": "HEAVYWEIGHT 310 g",
                "subtitle": "100% Algodón Peruano 310 g/m² · También en Boxy Fit 250g ($85k / $95k)",
                "art_label": "BOOMBOX VOLTAGE (FULL)",
                "bullets": [
                    "100% Algodón Peruano 310 g/m² de trama densa y estructura firme",
                    "Boxy Fit 250g disponible en $85.000 Sencilla / $95.000 Full",
                    "Acabado DTF mate profesional sobre algodón pesado",
                ],
                "swatches": ["#0B0B0E", "#F8FAFC", "#E2D5BE", "#5C4033"],
                "swatch_label": "Negro · Blanco · Hueso · Tabaco",
                "p_sencilla": "$95.000",
                "p_full": "$105.000",
                "footer_right": "BASES 04 & 05 · PRO",
                "theme": {
                    "is_light": False,
                    "page_bg": "radial-gradient(circle at 50% 25%, rgba(168, 85, 247, 0.18), transparent 55%), #090612",
                    "text_fg": "#F8FAFC",
                    "sub_fg": "#CBD5E1",
                    "code_fg": "#C084FC",
                    "code_bg": "#150E26",
                    "code_border": "rgba(168, 85, 247, 0.50)",
                    "tag_fg": "#F8FAFC",
                    "tag_bg": "rgba(168, 85, 247, 0.20)",
                    "tag_border": "rgba(192, 132, 252, 0.50)",
                    "frame_border": "rgba(168, 85, 247, 0.35)",
                    "frame_bg": "#150E26",
                    "frame_shadow": "0 20px 52px rgba(168, 85, 247, 0.16)",
                    "panel_bg": "#150E26",
                    "panel_border": "rgba(168, 85, 247, 0.55)",
                    "accent": "#C084FC",
                    "accent_text": "#E879F9",
                    "full_card_bg": "rgba(168, 85, 247, 0.18)",
                    "cta_bg": "#7E22CE",
                    "cta_fg": "#F8FAFC",
                    "cta_pill_bg": "#090612",
                    "cta_pill_fg": "#E879F9",
                    "footer_brand": "#C084FC",
                },
            },
        ),
    ]

    thumbs = [
        ("ANIME · REI", b64_uri(MOCKUPS_DIR / "mockup_04_rei_ayanami.jpg")),
        ("URBANO · KOI", b64_uri(MOCKUPS_DIR / "mockup_11_koi_dual.jpg")),
        ("MÚSICA · PECHO", b64_uri(MOCKUPS_DIR / "mockup_09_solo_barras.jpg")),
    ]

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(device_scale_factor=1)

        render_html(
            page,
            build_price_card_html(logo_neg_uri, 1080, 1920),
            1080,
            1920,
            OUT_CARTA / "carta_precios_on_rad4r_story.png",
        )
        render_html(
            page,
            build_price_card_html(logo_neg_uri, 1080, 1350),
            1080,
            1350,
            OUT_CARTA / "carta_precios_on_rad4r_feed.png",
        )

        for out_name, l_uri, hero_uri, cfg in garment_stories:
            render_html(
                page,
                build_stamped_story_html(l_uri, hero_uri, cfg),
                1080,
                1920,
                OUT_HIST / out_name,
            )

        render_html(
            page,
            build_how_to_order_story_html(logo_lin_uri, thumbs),
            1080,
            1920,
            OUT_HIST / "05_historia_como_pedir_envio_gratis.png",
        )

        browser.close()

    rebuild_thumbs()


if __name__ == "__main__":
    main()
