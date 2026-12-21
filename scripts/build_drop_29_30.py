#!/usr/bin/env python3
"""Construye los activos completos 0-cuota de #29 (Looney — Trío Caos) y #30 (Madness — Skate Bunny):
  - Recorte DTF limpio sobre blanco puro (conservando blancos internos de ojos/dientes/skate)
  - Capas complementarias: front_29_looney_strip.png (tira horizontal de 3 paneles) y back_30_madness_nape.png
  - Flat-lays 9:16 (assemble_drop.py)
  - Feed 4:5 (1080x1350) + Historia 9:16 (1080x1920) estilo Poster-Backdrop con logo ON RAD4R arriba-derecha
Puro Python + Pillow + Chrome headless (cero numpy, cero cuota IA).
"""

from collections import deque
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
ART_BRAIN = Path(r"C:\Users\beyma\.gemini\antigravity-cli\brain\732fc3b0-c005-4673-a52c-a726d3780dca")
RAW_29 = ART_BRAIN / "raw_29_looney_trio_1797831995375.jpg"
RAW_30 = ART_BRAIN / "raw_30_madness_bunny_1797832005560.jpg"
ARTES_WEB = ROOT / "assets" / "artes_web"
ARTES_FRENTE = ROOT / "assets" / "artes_frente"
LOGOS_DIR = ROOT / "assets" / "logos"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"


def cutout_white_bg(src_path: Path, threshold: int = 238, soft_band: int = 22) -> Image.Image:
    """Remueve el fondo blanco exterior mediante flood-fill desde los 4 bordes con borde anti-aliased limpio,
    preservando todos los blancos interiores cerrados (ojos, dientes, patineta, guantes)."""
    im = Image.open(src_path).convert("RGBA")
    w, h = im.size
    px = im.load()

    def is_white(x, y):
        r, g, b, _ = px[x, y]
        return r >= threshold and g >= threshold and b >= threshold and (max(r, g, b) - min(r, g, b)) <= 16

    bg = [[False] * w for _ in range(h)]
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if not bg[y][x] and is_white(x, y):
                bg[y][x] = True
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if not bg[y][x] and is_white(x, y):
                bg[y][x] = True
                q.append((x, y))
    while q:
        cx, cy = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = cx + dx, cy + dy
            if 0 <= nx < w and 0 <= ny < h and not bg[ny][nx] and is_white(nx, ny):
                bg[ny][nx] = True
                q.append((nx, ny))

    # También limpiar huecos blancos puros en el bloque de texto inferior/superior que quedaron encerrados (ej. interior de O, A, D, N)
    # Solo píxeles vecinos a bg reciben suavizado anti-halo
    for y in range(h):
        for x in range(w):
            if bg[y][x]:
                px[x, y] = (0, 0, 0, 0)
            else:
                # Si está tocando fondo transparente y es muy claro, suavizar alfa para cero halo blanco
                near_bg = False
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and bg[ny][nx]:
                        near_bg = True
                        break
                if near_bg:
                    r, g, b, _ = px[x, y]
                    lum = int(0.299 * r + 0.587 * g + 0.114 * b)
                    if lum > threshold - soft_band:
                        a = max(0, min(255, int(255 * (threshold - lum) / max(1, soft_band))))
                        px[x, y] = (r, g, b, a)

    bbox = im.getbbox()
    if bbox:
        pad = 12
        x0, y0, x1, y1 = bbox
        im = im.crop((max(0, x0 - pad), max(0, y0 - pad), min(w, x1 + pad), min(h, y1 + pad)))
    return im


def make_tinted_isotipo(color_rgb: tuple[int, int, int], size_px: int) -> Image.Image:
    iso = Image.open(LOGOS_DIR / "isotipo_radar.png").convert("RGBA")
    a = iso.getchannel("A")
    bbox = a.getbbox()
    if bbox:
        a = a.crop(bbox)
    a = a.resize((size_px, size_px), Image.Resampling.LANCZOS)
    out = Image.new("RGBA", (size_px, size_px), (*color_rgb, 255))
    out.putalpha(a)
    return out


def render_html_png(html: str, width: int, height: int, out_path: Path) -> Image.Image:
    with tempfile.NamedTemporaryFile("w", suffix=".html", encoding="utf-8", delete=False) as tf:
        tf.write(html)
        hp = Path(tf.name)
    try:
        subprocess.run([
            CHROME, "--headless=new", "--disable-gpu", "--no-sandbox",
            "--hide-scrollbars", "--force-device-scale-factor=1",
            "--default-background-color=00000000",
            f"--window-size={width},{height}",
            f"--screenshot={out_path}",
            hp.as_uri(),
        ], check=True, timeout=30)
    finally:
        hp.unlink(missing_ok=True)
    im = Image.open(out_path).convert("RGBA")
    bbox = im.getbbox()
    if bbox:
        pad = 10
        x0, y0, x1, y1 = bbox
        im = im.crop((max(0, x0 - pad), max(0, y0 - pad), min(im.width, x1 + pad), min(im.height, y1 + pad)))
    im.save(out_path, "PNG", optimize=True)
    return im


def build_29_assets():
    im29 = cutout_white_bg(RAW_29, threshold=240, soft_band=24)
    # Limpiar huecos blancos cerrados SOLO dentro de las letras "LOONEY TUNES" en la franja inferior (y > 86%)
    w, h = im29.size
    px = im29.load()
    for y in range(int(h * 0.87), h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a > 0 and r > 225 and g > 225 and b > 225:
                px[x, y] = (0, 0, 0, 0)

    # Anexar pequeño isotipo_radar.png negro tinta (#141418) centrado debajo de LOONEY TUNES
    iso_sz = 46
    iso = make_tinted_isotipo((20, 20, 24), iso_sz)
    canvas = Image.new("RGBA", (w, h + 20 + iso_sz + 8), (0, 0, 0, 0))
    canvas.alpha_composite(im29, (0, 0))
    canvas.alpha_composite(iso, ((w - iso_sz) // 2, h + 16))
    out29 = ARTES_WEB / "arte_29_looney_trio.png"
    canvas.save(out29, "PNG", optimize=True)
    print(f"OK {out29.name} -> {canvas.size} ({out29.stat().st_size // 1024} KB)")

    # Capa frente #29: tira horizontal con los 3 paneles reales en miniatura + "LOONEY TUNES" debajo (idéntico al concepto de referencia)
    p1 = im29.crop((int(w * 0.06), int(h * 0.04), int(w * 0.94), int(h * 0.34)))
    p2 = im29.crop((int(w * 0.06), int(h * 0.34), int(w * 0.94), int(h * 0.61)))
    p3 = im29.crop((int(w * 0.06), int(h * 0.61), int(w * 0.94), int(h * 0.86)))
    title_strip = im29.crop((int(w * 0.04), int(h * 0.88), int(w * 0.96), h))

    tw = 240
    panels = []
    for p in (p1, p2, p3):
        nh = int(p.height * (tw / p.width))
        panels.append(p.resize((tw, nh), Image.Resampling.LANCZOS))
    max_ph = max(p.height for p in panels)
    gap = 12
    strip_w = tw * 3 + gap * 2 + 20
    title_w = 340
    title_h = int(title_strip.height * (title_w / title_strip.width))
    title_rs = title_strip.resize((title_w, title_h), Image.Resampling.LANCZOS)

    front29 = Image.new("RGBA", (strip_w, max_ph + title_h + 26), (0, 0, 0, 0))
    cur_x = 10
    for p in panels:
        front29.alpha_composite(p, (cur_x, (max_ph - p.height) // 2))
        cur_x += tw + gap
    front29.alpha_composite(title_rs, ((strip_w - title_w) // 2, max_ph + 14))
    out_f29 = ARTES_FRENTE / "front_29_looney_strip.png"
    front29.save(out_f29, "PNG", optimize=True)
    print(f"OK {out_f29.name} -> {front29.size} ({out_f29.stat().st_size // 1024} KB)")


def build_30_assets():
    im30 = cutout_white_bg(RAW_30, threshold=240, soft_band=24)
    out30 = ARTES_WEB / "arte_30_madness_bunny.png"
    im30.save(out30, "PNG", optimize=True)
    print(f"OK {out30.name} -> {im30.size} ({out30.stat().st_size // 1024} KB)")

    # Capa trasera #30 (nuca exterior): corona graffiti + MADNESS minimal + pequeño isotipo ON RAD4R negro
    back_30_html = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    * { box-sizing:border-box; margin:0; padding:0; }
    html, body { width:340px; height:240px; background:transparent; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:10px; overflow:hidden; }
    .txt {
      font-family: 'Arial Black', 'Segoe UI', sans-serif;
      font-size: 32px;
      font-weight: 900;
      letter-spacing: 0.22em;
      color: #15151B;
      padding-left: 0.22em;
    }
    .sub {
      font-family: 'Consolas', monospace;
      font-size: 13px;
      font-weight: 800;
      letter-spacing: 0.26em;
      color: #7C3AED;
      padding-left: 0.26em;
    }
    </style></head><body>
      <svg width="78" height="48" viewBox="0 0 88 52" fill="none">
        <path d="M10 42 L18 14 L34 28 L44 8 L54 28 L70 14 L78 42 Z" stroke="#15151B" stroke-width="5" stroke-linejoin="round" fill="none"/>
        <path d="M12 46 L76 46" stroke="#8B5CF6" stroke-width="4" stroke-linecap="round"/>
      </svg>
      <div class="txt">MADNESS</div>
      <div class="sub">STREET SKATE</div>
    </body></html>"""

    out_b30 = ARTES_FRENTE / "back_30_madness_nape.png"
    b30 = render_html_png(back_30_html, 340, 240, out_b30)
    iso_sz = 44
    iso = make_tinted_isotipo((21, 21, 27), iso_sz)
    canvas = Image.new("RGBA", (b30.width, b30.height + 18 + iso_sz + 6), (0, 0, 0, 0))
    canvas.alpha_composite(b30, (0, 0))
    canvas.alpha_composite(iso, ((canvas.width - iso_sz) // 2, b30.height + 14))
    canvas.save(out_b30, "PNG", optimize=True)
    print(f"OK {out_b30.name} (+isotipo) -> {canvas.size} ({out_b30.stat().st_size // 1024} KB)")


def assemble_all():
    py = sys.executable
    asm = str(ROOT / "scripts" / "assemble_drop.py")
    feed = str(ROOT / "scripts" / "render_feed_poster.py")

    # #29 Looney — Trío Caos (Gris Jaspe, Espalda protagonista)
    f29_layers = json.dumps([
        {"img": "assets/artes_frente/front_29_looney_strip.png", "cx": 0.50, "cy": 0.34, "w": 0.34, "h": 0.16}
    ])
    m29_box = json.dumps({"cx": 0.50, "cy": 0.47, "w": 0.47, "h": 0.62})

    subprocess.run([
        py, asm, "--color", "Gris Jaspe",
        "--main-art", "assets/artes_web/arte_29_looney_trio.png",
        "--main-box", m29_box, "--front-layers", f29_layers,
        "--title", "LOONEY TRÍO", "--blend", "0.14",
        "--out-flat", "assets/flatlays/flat_29_looney_trio.jpg",
    ], check=True)
    for aspect, prefix in (("feed", "feed"), ("story", "story_poster")):
        subprocess.run([
            py, feed, "--color", "Gris Jaspe",
            "--main-art", "assets/artes_web/arte_29_looney_trio.png",
            "--main-box", m29_box, "--front-layers", f29_layers,
            "--bg-mode", "art", "--bg-color", "#14110E", "--accent", "#EA580C",
            "--logo-pos", "top-right", "--aspect", aspect,
            "--out", f"assets/redes/{prefix}_29_looney_trio.jpg",
        ], check=True)

    # #30 Madness — Skate Bunny (Blanco, Frente protagonista!)
    b30_layers = json.dumps([
        {"img": "assets/artes_frente/back_30_madness_nape.png", "cx": 0.50, "cy": 0.25, "w": 0.18, "h": 0.18}
    ])
    m30_box = json.dumps({"cx": 0.50, "cy": 0.46, "w": 0.47, "h": 0.60})

    subprocess.run([
        py, asm, "--color", "Blanco", "--front-main",
        "--main-art", "assets/artes_web/arte_30_madness_bunny.png",
        "--main-box", m30_box, "--back-layers", b30_layers,
        "--title", "MADNESS SKATE", "--blend", "0.14",
        "--out-flat", "assets/flatlays/flat_30_madness_bunny.jpg",
    ], check=True)
    for aspect, prefix in (("feed", "feed"), ("story", "story_poster")):
        subprocess.run([
            py, feed, "--color", "Blanco", "--front-main",
            "--main-art", "assets/artes_web/arte_30_madness_bunny.png",
            "--main-box", m30_box, "--back-layers", b30_layers,
            "--bg-mode", "art", "--bg-color", "#120E1D", "--accent", "#8B5CF6",
            "--logo-pos", "top-right", "--aspect", aspect,
            "--out", f"assets/redes/{prefix}_30_madness_bunny.jpg",
        ], check=True)

    # Copiar todas las vistas nuevas al directorio de artefactos para el carrusel
    for rel in (
        "assets/artes_web/arte_29_looney_trio.png",
        "assets/artes_web/arte_30_madness_bunny.png",
        "assets/flatlays/flat_29_looney_trio.jpg",
        "assets/flatlays/flat_30_madness_bunny.jpg",
        "assets/redes/feed_29_looney_trio.jpg",
        "assets/redes/feed_30_madness_bunny.jpg",
        "assets/redes/story_poster_29_looney_trio.jpg",
        "assets/redes/story_poster_30_madness_bunny.jpg",
    ):
        shutil.copy2(ROOT / rel, ART_BRAIN / Path(rel).name)
    print("OK copias en artefactos completadas")


def main():
    build_29_assets()
    build_30_assets()
    assemble_all()


if __name__ == "__main__":
    main()
