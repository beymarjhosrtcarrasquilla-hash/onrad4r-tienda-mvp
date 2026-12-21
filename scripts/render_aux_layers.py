#!/usr/bin/env python3
"""Renderiza capas complementarias vectoriales (HTML/SVG -> PNG RGBA transparente) via Chrome headless.
Regla creativa ON RAD4R:
  - CERO fechas/años inventados, CERO 'CALI // LAB', CERO 'ARCHIVE/EDITION' de relleno.
  - Todo el texto e iconografía pertenece 100% al universo del diseño.
  - Única presencia de marca en la prenda: pequeño isotipo_radar.png en ubicación estratégica.
"""

import subprocess
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "assets" / "artes_frente"
LOGOS_DIR = ROOT / "assets" / "logos"
OUT_DIR.mkdir(parents=True, exist_ok=True)
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"


def render_transparent_png(html: str, width: int, height: int, out_path: Path):
    with tempfile.NamedTemporaryFile("w", suffix=".html", encoding="utf-8", delete=False) as tf:
        tf.write(html)
        hp = Path(tf.name)
    try:
        cmd = [
            CHROME,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--hide-scrollbars",
            "--force-device-scale-factor=1",
            "--default-background-color=00000000",
            f"--window-size={width},{height}",
            f"--screenshot={out_path}",
            hp.as_uri(),
        ]
        subprocess.run(cmd, check=True, timeout=30)
    finally:
        hp.unlink(missing_ok=True)

    im = Image.open(out_path).convert("RGBA")
    bbox = im.getbbox()
    if bbox:
        pad = 14
        x0, y0, x1, y1 = bbox
        im = im.crop((max(0, x0 - pad), max(0, y0 - pad), min(im.width, x1 + pad), min(im.height, y1 + pad)))
    im.save(out_path, "PNG", optimize=True)
    return im


def make_tinted_isotipo(color_rgb: tuple[int, int, int], size_px: int) -> Image.Image:
    iso = Image.open(LOGOS_DIR / "isotipo_radar.png").convert("RGBA")
    alpha = iso.getchannel("A")
    # Recortar transparente exterior antes de redimensionar
    bbox = alpha.getbbox()
    if bbox:
        iso = iso.crop(bbox)
        alpha = alpha.crop(bbox)
    iso = iso.resize((size_px, size_px), Image.Resampling.LANCZOS)
    alpha = alpha.resize((size_px, size_px), Image.Resampling.LANCZOS)
    colored = Image.new("RGBA", (size_px, size_px), (*color_rgb, 255))
    colored.putalpha(alpha)
    return colored


def main():
    # 1. Centro pecho Kuma 04 — 100% universo cyber-mecha (sin ARCHIVE 04 ni CALI // LAB)
    front_27_html = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    * { box-sizing:border-box; margin:0; padding:0; }
    html, body { width:720px; height:320px; background:transparent; display:flex; align-items:center; justify-content:center; overflow:hidden; }
    .box {
      border: 3px solid #D92338;
      padding: 20px 38px 18px;
      position: relative;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 9px;
      background: transparent;
    }
    .box::before {
      content: "";
      position: absolute;
      inset: 5px;
      border: 1.5px solid rgba(217,35,56,0.55);
      pointer-events: none;
    }
    .jp {
      font-family: 'Yu Gothic UI', 'Meiryo', 'Segoe UI', sans-serif;
      font-size: 40px;
      font-weight: 800;
      letter-spacing: 0.14em;
      color: #F0ECE4;
      line-height: 1;
    }
    .sub {
      font-family: 'Consolas', 'Courier New', monospace;
      font-size: 16px;
      font-weight: 700;
      letter-spacing: 0.22em;
      color: #D92338;
    }
    .row {
      display:flex; align-items:center; gap:12px; margin-top:2px;
      font-family: 'Consolas', monospace; font-size: 13px; font-weight: 700; letter-spacing: 0.22em; color: rgba(240,236,228,0.88);
    }
    .dot { width:7px; height:7px; border-radius:50%; background:#22D3EE; display:inline-block; }
    </style></head><body>
      <div class="box">
        <div class="jp">プロトコル 04 · 熊</div>
        <div class="sub">CYBERNETIC UNIT // 04</div>
        <div class="row">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none">
            <circle cx="12" cy="12" r="8" stroke="#D92338" stroke-width="2.2"/>
            <line x1="12" y1="1" x2="12" y2="23" stroke="#D92338" stroke-width="1.8"/>
            <line x1="1" y1="12" x2="23" y2="12" stroke="#D92338" stroke-width="1.8"/>
          </svg>
          <span>MECHA-KUMA</span>
          <span class="dot"></span>
        </div>
      </div>
    </body></html>"""

    # 2. Sello vertical dobladillo inferior Kuma 04 — 100% universo Kuma (sin CALI // LAB)
    hem_27_html = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    * { box-sizing:border-box; margin:0; padding:0; }
    html, body { width:260px; height:430px; background:transparent; display:flex; align-items:center; justify-content:center; overflow:hidden; }
    .tag {
      border: 4px solid #D92338;
      padding: 20px 18px;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 10px;
      background: transparent;
    }
    .kanji {
      font-family: 'Yu Gothic UI', 'Meiryo', serif;
      font-size: 92px;
      font-weight: 900;
      color: #D92338;
      line-height: 0.95;
    }
    .line { width: 100%; height: 3px; background: #F0ECE4; }
    .num {
      font-family: 'Consolas', monospace;
      font-size: 44px;
      font-weight: 800;
      letter-spacing: 0.12em;
      color: #F0ECE4;
      line-height: 1;
    }
    .micro {
      font-family: 'Yu Gothic UI', 'Meiryo', sans-serif;
      font-size: 20px;
      font-weight: 800;
      letter-spacing: 0.20em;
      color: #D92338;
      text-align: center;
    }
    .bar { width: 100%; height: 8px; display:flex; gap:5px; }
    .b1 { flex: 1; background: #22D3EE; }
    .b2 { flex: 2; background: #D92338; }
    </style></head><body>
      <div class="tag">
        <div class="kanji">熊</div>
        <div class="line"></div>
        <div class="num">04</div>
        <div class="micro">機械熊</div>
        <div class="bar"><span class="b1"></span><span class="b2"></span></div>
      </div>
    </body></html>"""

    # 3. Columna vertical trasera Apex 98 — 100% universo motorsport nocturno (sin 1998 ni texto RAD4R)
    #    Debajo se estampa únicamente el pequeño isotipo_radar.png oficial en tono crema/oro (#EFE8D8)
    back_28_html = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    * { box-sizing:border-box; margin:0; padding:0; }
    html, body { width:300px; height:640px; background:transparent; display:flex; align-items:center; justify-content:center; overflow:hidden; }
    .wrap {
      display:flex; flex-direction:column; align-items:center; gap:20px;
      background: transparent;
    }
    .stamp {
      border: 3px solid #D93829;
      padding: 8px 16px;
      font-family: 'Consolas', monospace;
      font-size: 19px;
      font-weight: 800;
      letter-spacing: 0.16em;
      color: #EFE8D8;
      background: rgba(217,56,41,0.16);
      white-space: nowrap;
    }
    .spine {
      writing-mode: vertical-rl;
      font-family: 'Yu Gothic UI', 'Meiryo', sans-serif;
      font-size: 28px;
      font-weight: 800;
      letter-spacing: 0.22em;
      color: #EFE8D8;
    }
    .checks {
      display:grid; grid-template-columns:repeat(4, 14px); grid-template-rows:repeat(2, 14px); gap:0;
      border: 1.5px solid #C9A45A;
    }
    .c { background: #EFE8D8; }
    .t { background: transparent; }
    </style></head><body>
      <div class="wrap">
        <div class="stamp">SECTOR 01—04</div>
        <svg width="96" height="118" viewBox="0 0 96 120" fill="none">
          <path d="M18 106 L18 52 C18 28 38 14 60 14 L82 14" stroke="#EFE8D8" stroke-width="5" stroke-linecap="square"/>
          <path d="M36 106 L36 60 C36 44 48 34 64 34 L82 34" stroke="#C9A45A" stroke-width="3" stroke-dasharray="6 5"/>
          <circle cx="18" cy="106" r="5" fill="#D93829"/>
          <circle cx="82" cy="14" r="5" fill="#EFE8D8"/>
        </svg>
        <div class="spine">ナイト・サーキット</div>
        <div class="checks">
          <span class="c"></span><span class="t"></span><span class="c"></span><span class="t"></span>
          <span class="t"></span><span class="c"></span><span class="t"></span><span class="c"></span>
        </div>
      </div>
    </body></html>"""

    im_f27 = render_transparent_png(front_27_html, 720, 320, OUT_DIR / "front_27_kuma_chest.png")
    print(f"OK front_27_kuma_chest.png -> {im_f27.size}")
    im_h27 = render_transparent_png(hem_27_html, 260, 430, OUT_DIR / "hem_27_kuma_tag.png")
    print(f"OK hem_27_kuma_tag.png -> {im_h27.size}")

    im_b28 = render_transparent_png(back_28_html, 300, 640, OUT_DIR / "back_28_apex_spine.png")
    # Anexar pequeño isotipo_radar.png oficial en tono crema (#EFE8D8) en la base de la columna de nuca
    iso_size = 52
    iso = make_tinted_isotipo((239, 232, 216), iso_size)
    canvas = Image.new("RGBA", (im_b28.width, im_b28.height + 24 + iso_size + 8), (0, 0, 0, 0))
    canvas.alpha_composite(im_b28, (0, 0))
    canvas.alpha_composite(iso, ((canvas.width - iso_size) // 2, im_b28.height + 20))
    canvas.save(OUT_DIR / "back_28_apex_spine.png", "PNG", optimize=True)
    print(f"OK back_28_apex_spine.png (+isotipo) -> {canvas.size}")


if __name__ == "__main__":
    main()
