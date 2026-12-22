#!/usr/bin/env python3
"""Rescate editorial completo 0-cuota de Tanda 1 (#31 a #37):
  - Limpia recortes residuales (#32 líneas laterales, #33 marca izq, #34 bordes nubes, #35 papel crema)
  - Corrige #31 eliminando ON RAD4R gigante / EST. 2027 / HEAVYWEIGHT EDITION
  - Comprime PNGs pesados (<600 KB) manteniendo alta nitidez para Ropero 3D HD
  - Genera 7 complementos vectoriales del universo (cero logo genérico repetido en pecho)
  - Regenera todas las portadas Feed 4:5 (1080x1350) e Historias 9:16 (1080x1920) estilo Poster-Backdrop
Puro Python + Pillow + Chrome headless (cero numpy, cero cuota IA).
"""

from collections import deque
import json
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
ARTES_WEB = ROOT / "assets" / "artes_web"
ARTES_FRENTE = ROOT / "assets" / "artes_frente"
LOGOS_DIR = ROOT / "assets" / "logos"
ART_BRAIN = Path(r"C:\Users\beyma\.gemini\antigravity-cli\brain\732fc3b0-c005-4673-a52c-a726d3780dca")
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"


def resize_max(im: Image.Image, max_side: int = 1200) -> Image.Image:
    w, h = im.size
    m = max(w, h)
    if m > max_side:
        sc = max_side / float(m)
        im = im.resize((int(round(w * sc)), int(round(h * sc))), Image.Resampling.LANCZOS)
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


def append_isotipo_below(im: Image.Image, color_rgb: tuple[int, int, int], iso_sz: int = 44, gap: int = 18) -> Image.Image:
    w, h = im.size
    iso = make_tinted_isotipo(color_rgb, iso_sz)
    canvas = Image.new("RGBA", (w, h + gap + iso_sz + 8), (0, 0, 0, 0))
    canvas.alpha_composite(im, (0, 0))
    canvas.alpha_composite(iso, ((w - iso_sz) // 2, h + gap))
    return canvas


def render_html_png(html: str, width: int, height: int, out_path: Path, pad: int = 12) -> Image.Image:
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
        x0, y0, x1, y1 = bbox
        im = im.crop((max(0, x0 - pad), max(0, y0 - pad), min(im.width, x1 + pad), min(im.height, y1 + pad)))
    im.save(out_path, "PNG", optimize=True)
    return im


def remove_small_disconnected_edge_artifacts(im: Image.Image, edge_frac: float = 0.22, max_comp_frac: float = 0.015) -> Image.Image:
    """Elimina líneas delgadas o manchas desconectadas cerca de los bordes izquierdo/derecho."""
    im = im.copy()
    w, h = im.size
    # Trabajar sobre mapa reducido 1/2 para máxima velocidad en puro Python
    sw, sh = max(1, w // 2), max(1, h // 2)
    small_a = im.getchannel("A").resize((sw, sh), Image.Resampling.NEAREST)
    sp = small_a.load()
    vis = [[False] * sw for _ in range(sh)]
    total_fg = 0
    comps = []
    for y in range(sh):
        for x in range(sw):
            if sp[x, y] > 30:
                total_fg += 1
                if not vis[y][x]:
                    q = deque([(x, y)])
                    vis[y][x] = True
                    pts = []
                    x0 = x1 = x
                    y0 = y1 = y
                    while q:
                        cx, cy = q.popleft()
                        pts.append((cx, cy))
                        if cx < x0: x0 = cx
                        if cx > x1: x1 = cx
                        if cy < y0: y0 = cy
                        if cy > y1: y1 = cy
                        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                            nx, ny = cx + dx, cy + dy
                            if 0 <= nx < sw and 0 <= ny < sh and not vis[ny][nx] and sp[nx, ny] > 30:
                                vis[ny][nx] = True
                                q.append((nx, ny))
                    comps.append((pts, x0, y0, x1, y1))

    if total_fg == 0:
        return im

    px = im.load()
    for pts, x0, y0, x1, y1 in comps:
        frac = len(pts) / float(total_fg)
        cw = x1 - x0 + 1
        ch = y1 - y0 + 1
        near_lr_edge = (x1 < sw * edge_frac) or (x0 > sw * (1.0 - edge_frac))
        is_thin_vline = (cw <= max(6, int(sw * 0.025)) and ch >= int(sh * 0.15) and near_lr_edge)
        is_small_edge_speck = (frac < max_comp_frac and near_lr_edge)
        if is_thin_vline or is_small_edge_speck:
            for sx, sy in pts:
                for oy in range(max(0, sy * 2 - 1), min(h, sy * 2 + 3)):
                    for ox in range(max(0, sx * 2 - 1), min(w, sx * 2 + 3)):
                        px[ox, oy] = (0, 0, 0, 0)

    bbox = im.getbbox()
    if bbox:
        pad = 12
        im = im.crop((max(0, bbox[0] - pad), max(0, bbox[1] - pad), min(w, bbox[2] + pad), min(h, bbox[3] + pad)))
    return im


def rescue_31():
    # Espalda limpia sin ON RAD4R gigante ni EST. 2027 ni HEAVYWEIGHT EDITION
    html_back = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    * { box-sizing:border-box; margin:0; padding:0; }
    html, body { width:900px; height:1120px; background:transparent; display:flex; align-items:center; justify-content:center; overflow:hidden; }
    .poster {
      width:780px; padding:42px 46px 38px;
      position:relative; display:flex; flex-direction:column; align-items:center; gap:26px;
    }
    .corner { position:absolute; width:36px; height:36px; border:4px solid #D92338; }
    .tl { top:0; left:0; border-right:none; border-bottom:none; }
    .tr { top:0; right:0; border-left:none; border-bottom:none; }
    .bl { bottom:0; left:0; border-right:none; border-top:none; }
    .br { bottom:0; right:0; border-left:none; border-top:none; }
    .meta {
      width:100%; display:flex; justify-content:space-between; align-items:center;
      font-family:'Consolas',monospace; font-size:20px; font-weight:700; letter-spacing:0.20em;
      color:#D92338;
    }
    .meta span.w { color:#EFECE6; }
    .banner {
      width:100%; background:#EFECE6; color:#111116; text-align:center;
      font-family:'Arial Black','Segoe UI',sans-serif; font-size:44px; font-weight:900;
      letter-spacing:0.16em; padding:14px 20px;
    }
    .sub {
      font-family:'Consolas',monospace; font-size:18px; font-weight:700; letter-spacing:0.28em;
      color:rgba(239,236,230,0.82);
    }
    </style></head><body>
      <div class="poster">
        <div class="corner tl"></div><div class="corner tr"></div>
        <div class="corner bl"></div><div class="corner br"></div>
        <div class="meta"><span class="w">SYS // NOCTURNO.01</span><span>3.45°N · 76.53°W</span></div>
        <svg width="560" height="560" viewBox="0 0 560 560" fill="none">
          <circle cx="280" cy="280" r="245" stroke="#EFECE6" stroke-width="4" opacity="0.9"/>
          <circle cx="280" cy="280" r="185" stroke="#EFECE6" stroke-width="2.5" opacity="0.65"/>
          <circle cx="280" cy="280" r="125" stroke="#D92338" stroke-width="3" stroke-dasharray="10 8"/>
          <circle cx="280" cy="280" r="65" stroke="#EFECE6" stroke-width="2.5" opacity="0.75"/>
          <path d="M280 280 L280 35 A245 245 0 0 1 492 158 Z" fill="#D92338" opacity="0.88"/>
          <line x1="280" y1="15" x2="280" y2="545" stroke="#EFECE6" stroke-width="2.5" opacity="0.75"/>
          <line x1="15" y1="280" x2="545" y2="280" stroke="#EFECE6" stroke-width="2.5" opacity="0.75"/>
          <polygon points="280,210 330,280 280,350 230,280" fill="#111116" stroke="#EFECE6" stroke-width="5"/>
          <polygon points="280,242 308,280 280,318 252,280" fill="#D92338"/>
          <circle cx="280" cy="280" r="10" fill="#EFECE6"/>
          <circle cx="385" cy="148" r="11" fill="#EFECE6"/>
          <circle cx="176" cy="362" r="8" fill="#D92338"/>
        </svg>
        <div class="banner">FUERA DE RADAR</div>
        <div class="sub">SEÑAL NOCTURNA · SECTOR 01</div>
      </div>
    </body></html>"""
    out_b = ARTES_WEB / "arte_31_senal_nocturna_espalda.png"
    im_b = render_html_png(html_back, 900, 1120, out_b, pad=16)
    im_b = append_isotipo_below(im_b, (217, 35, 56), iso_sz=48, gap=20)
    im_b.save(out_b, "PNG", optimize=True)
    print(f"OK #31 espalda -> {im_b.size} ({out_b.stat().st_size // 1024} KB)")

    html_front = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    * { box-sizing:border-box; margin:0; padding:0; }
    html, body { width:440px; height:140px; background:transparent; display:flex; align-items:center; justify-content:center; gap:16px; overflow:hidden; }
    .txt { font-family:'Consolas',monospace; font-size:24px; font-weight:800; letter-spacing:0.20em; color:#EFECE6; white-space:nowrap; }
    .sub { font-family:'Consolas',monospace; font-size:12px; font-weight:700; letter-spacing:0.26em; color:#D92338; margin-top:4px; }
    </style></head><body>
      <svg width="56" height="56" viewBox="0 0 64 64" fill="none">
        <circle cx="32" cy="32" r="24" stroke="#EFECE6" stroke-width="3"/>
        <path d="M32 32 L32 8 A24 24 0 0 1 53 20 Z" fill="#D92338"/>
        <line x1="32" y1="2" x2="32" y2="62" stroke="#EFECE6" stroke-width="2" opacity="0.8"/>
        <line x1="2" y1="32" x2="62" y2="32" stroke="#EFECE6" stroke-width="2" opacity="0.8"/>
        <circle cx="32" cy="32" r="5" fill="#EFECE6"/>
      </svg>
      <div>
        <div class="txt">FUERA DE RADAR</div>
        <div class="sub">NOCTURNO // 01</div>
      </div>
    </body></html>"""
    out_f = ARTES_FRENTE / "front_31_senal_pecho.png"
    im_f = render_html_png(html_front, 440, 140, out_f)
    print(f"OK #31 pecho -> {im_f.size}")


def rescue_32():
    path = ARTES_WEB / "arte_32_oni_varsity.png"
    im = Image.open(path).convert("RGBA")
    # Primero limpiar las 2 líneas negras verticales del marco en los márgenes laterales
    im = remove_small_disconnected_edge_artifacts(im, edge_frac=0.18, max_comp_frac=0.025)
    im = resize_max(im, 1200)
    im.save(path, "PNG", optimize=True)
    print(f"OK #32 arte limpio -> {im.size} ({path.stat().st_size // 1024} KB)")

    html_back = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    * { box-sizing:border-box; margin:0; padding:0; }
    html, body { width:300px; height:320px; background:transparent; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:10px; overflow:hidden; }
    .kanji { font-family:'Yu Gothic UI','Meiryo',serif; font-size:96px; font-weight:900; color:#F43F5E; line-height:0.92; }
    .num { font-family:'Arial Black','Segoe UI',sans-serif; font-size:32px; font-weight:900; letter-spacing:0.24em; color:#EFECE6; padding-left:0.24em; }
    .line { width:110px; height:3px; background:#F43F5E; }
    </style></head><body>
      <div class="kanji">鬼</div>
      <div class="line"></div>
      <div class="num">ONI · 01</div>
    </body></html>"""
    out_b = ARTES_FRENTE / "back_32_oni_nape.png"
    im_b = render_html_png(html_back, 300, 320, out_b)
    im_b = append_isotipo_below(im_b, (239, 236, 230), iso_sz=44, gap=14)
    im_b.save(out_b, "PNG", optimize=True)
    print(f"OK #32 nuca -> {im_b.size}")


def rescue_33():
    path = ARTES_WEB / "arte_33_alma_tinta.png"
    im = Image.open(path).convert("RGBA")
    im = remove_small_disconnected_edge_artifacts(im, edge_frac=0.26, max_comp_frac=0.02)
    im = resize_max(im, 1200)
    im = append_isotipo_below(im, (18, 18, 22), iso_sz=44, gap=18)
    im.save(path, "PNG", optimize=True)
    print(f"OK #33 arte limpio -> {im.size} ({path.stat().st_size // 1024} KB)")

    html_front = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    * { box-sizing:border-box; margin:0; padding:0; }
    html, body { width:380px; height:150px; background:transparent; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:8px; overflow:hidden; }
    .txt { font-family:'Georgia','Times New Roman',serif; font-size:34px; font-weight:900; letter-spacing:0.22em; color:#121216; padding-left:0.22em; }
    .sub { font-family:'Consolas',monospace; font-size:13px; font-weight:700; letter-spacing:0.32em; color:#3F3F46; padding-left:0.32em; }
    </style></head><body>
      <svg width="58" height="32" viewBox="0 0 64 36" fill="none">
        <path d="M12 30 C6 18 10 6 20 4 C16 14 18 22 26 28 Z" fill="#121216"/>
        <path d="M52 30 C58 18 54 6 44 4 C48 14 46 22 38 28 Z" fill="#121216"/>
        <circle cx="32" cy="24" r="4" fill="#121216"/>
      </svg>
      <div class="txt">BLACK SOUL</div>
      <div class="sub">ALMA TINTA</div>
    </body></html>"""
    out_f = ARTES_FRENTE / "front_33_alma_pecho.png"
    im_f = render_html_png(html_front, 380, 150, out_f)
    print(f"OK #33 pecho -> {im_f.size}")


def rescue_34():
    path = ARTES_WEB / "arte_34_espiritu_rio.png"
    im = Image.open(path).convert("RGBA")
    im = resize_max(im, 1200)
    w, h = im.size
    # Desvanecer suavemente 34px en los bordes izq/der/sup/inf para eliminar cortes rectos de las nubes
    a = im.getchannel("A")
    ap = a.load()
    fade = 36
    for y in range(h):
        fy = min(1.0, y / float(fade), (h - 1 - y) / float(fade))
        for x in range(w):
            fx = min(1.0, x / float(fade), (w - 1 - x) / float(fade))
            f = fx * fy
            if f < 1.0:
                ap[x, y] = int(ap[x, y] * f)
    im.putalpha(a)
    im = append_isotipo_below(im, (103, 232, 249), iso_sz=44, gap=16)
    im.save(path, "PNG", optimize=True)
    print(f"OK #34 arte suavizado -> {im.size} ({path.stat().st_size // 1024} KB)")

    html_front = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    * { box-sizing:border-box; margin:0; padding:0; }
    html, body { width:160px; height:320px; background:transparent; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:10px; overflow:hidden; }
    .jp { writing-mode:vertical-rl; font-family:'Yu Gothic UI','Meiryo',serif; font-size:56px; font-weight:900; letter-spacing:0.16em; color:#EFECE6; line-height:1; }
    .dot { width:10px; height:10px; border-radius:50%; background:#67E8F9; }
    .sub { font-family:'Consolas',monospace; font-size:14px; font-weight:800; letter-spacing:0.22em; color:#67E8F9; padding-left:0.22em; }
    </style></head><body>
      <div class="jp">白龍</div>
      <div class="dot"></div>
      <div class="sub">HAKU</div>
    </body></html>"""
    out_f = ARTES_FRENTE / "front_34_rio_pecho.png"
    im_f = render_html_png(html_front, 160, 320, out_f)
    print(f"OK #34 pecho -> {im_f.size}")


def rescue_35():
    path = ARTES_WEB / "arte_35_refugio_lluvia.png"
    im = Image.open(path).convert("RGBA")
    im = resize_max(im, 1200)
    w, h = im.size
    px = im.load()

    # Muestrear color promedio del fondo crema/papel en esquinas/bordes para volverlo 100% transparente
    samples = []
    for x in range(10, w - 10, max(1, w // 25)):
        for y in (8, 16, h - 16, h - 9):
            r, g, b, a = px[x, y]
            if a > 120 and r > 190 and g > 180 and b > 155:
                samples.append((r, g, b))
    if samples:
        pr = sum(c[0] for c in samples) / len(samples)
        pg = sum(c[1] for c in samples) / len(samples)
        pb = sum(c[2] for c in samples) / len(samples)
    else:
        pr, pg, pb = 232.0, 224.0, 206.0

    # Preservar el blanco puro de las máscaras de los personajes (zona central x in 42%..76%, y in 42%..68%)
    for y in range(h):
        # Suave viñeta en los últimos 30px de los 4 bordes
        fy = min(1.0, y / 30.0, (h - 1 - y) / 30.0)
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            fx = min(1.0, x / 30.0, (w - 1 - x) / 30.0)
            edge_k = fx * fy
            # Distancia cromática al papel crema
            dist = math.sqrt((r - pr) ** 2 + (g - pg) ** 2 + (b - pb) ** 2)
            # Zona de máscaras blancas (Hornet + Knight) se conserva intacta
            in_char_box = (0.40 * w <= x <= 0.78 * w) and (0.38 * h <= y <= 0.72 * h)
            if not in_char_box:
                if dist < 24.0:
                    new_a = 0
                elif dist < 64.0:
                    new_a = int(a * ((dist - 24.0) / 40.0) * edge_k)
                else:
                    new_a = int(a * edge_k)
            else:
                # Dentro de la caja de personajes: eliminar solo crema muy cercano al papel, nunca blanco/rojo/negro
                if dist < 18.0 and (r - b) > 10:
                    new_a = 0
                elif dist < 34.0 and (r - b) > 10:
                    new_a = int(a * ((dist - 18.0) / 16.0))
                else:
                    new_a = a
            px[x, y] = (r, g, b, max(0, min(255, new_a)))

    bbox = im.getbbox()
    if bbox:
        im = im.crop(bbox)
    im = append_isotipo_below(im, (185, 28, 28), iso_sz=44, gap=16)
    im.save(path, "PNG", optimize=True)
    print(f"OK #35 sumi-e transparente -> {im.size} ({path.stat().st_size // 1024} KB)")

    html_front = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    * { box-sizing:border-box; margin:0; padding:0; }
    html, body { width:160px; height:320px; background:transparent; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:10px; overflow:hidden; }
    .jp { writing-mode:vertical-rl; font-family:'Yu Gothic UI','Meiryo',serif; font-size:34px; font-weight:900; letter-spacing:0.18em; color:#18181B; line-height:1; }
    .seal { border:3px solid #B91C1C; padding:5px 7px; font-family:'Yu Gothic UI','Meiryo',serif; font-size:26px; font-weight:900; color:#B91C1C; line-height:1; }
    </style></head><body>
      <div class="jp">ホロウナイト</div>
      <div class="seal">雨</div>
    </body></html>"""
    out_f = ARTES_FRENTE / "front_35_lluvia_pecho.png"
    im_f = render_html_png(html_front, 160, 320, out_f)
    print(f"OK #35 pecho -> {im_f.size}")


def rescue_36():
    path = ARTES_WEB / "arte_36_peace_never_option.png"
    im = Image.open(path).convert("RGBA")
    im = resize_max(im, 1200)
    im = append_isotipo_below(im, (239, 232, 216), iso_sz=44, gap=18)
    im.save(path, "PNG", optimize=True)
    print(f"OK #36 arte optimizado -> {im.size} ({path.stat().st_size // 1024} KB)")

    html_front = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    * { box-sizing:border-box; margin:0; padding:0; }
    html, body { width:340px; height:140px; background:transparent; display:flex; align-items:center; justify-content:center; gap:14px; overflow:hidden; }
    .txt { font-family:'Arial Black','Segoe UI',sans-serif; font-size:34px; font-weight:900; letter-spacing:0.14em; color:#EFE8D8; }
    .q { color:#F97316; }
    </style></head><body>
      <svg width="56" height="56" viewBox="0 0 64 64" fill="none">
        <path d="M12 48 L42 18 L52 12 L48 26 L22 52 Z" fill="#EFE8D8" stroke="#111116" stroke-width="2"/>
        <path d="M12 48 L6 54 L10 58 L16 52 Z" fill="#F97316"/>
      </svg>
      <div class="txt">PEACE<span class="q">?</span></div>
    </body></html>"""
    out_f = ARTES_FRENTE / "front_36_peace_pecho.png"
    im_f = render_html_png(html_front, 340, 140, out_f)
    print(f"OK #36 pecho -> {im_f.size}")


def rescue_37():
    path = ARTES_WEB / "arte_37_neon_caido.png"
    im = Image.open(path).convert("RGBA")
    im = resize_max(im, 1200)
    im = append_isotipo_below(im, (74, 222, 128), iso_sz=44, gap=18)
    im.save(path, "PNG", optimize=True)
    print(f"OK #37 arte optimizado -> {im.size} ({path.stat().st_size // 1024} KB)")

    html_front = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    * { box-sizing:border-box; margin:0; padding:0; }
    html, body { width:340px; height:150px; background:transparent; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:8px; overflow:hidden; }
    .txt { font-family:'Consolas',monospace; font-size:26px; font-weight:800; letter-spacing:0.28em; color:#EFECE6; padding-left:0.28em; }
    </style></head><body>
      <svg width="72" height="36" viewBox="0 0 72 36" fill="none">
        <path d="M14 30 C8 16 14 6 24 4 C19 13 21 21 28 28 Z" fill="#4ADE80"/>
        <path d="M58 30 C64 16 58 6 48 4 C53 13 51 21 44 28 Z" fill="#A855F7"/>
      </svg>
      <div class="txt">FALLEN</div>
    </body></html>"""
    out_f = ARTES_FRENTE / "front_37_neon_pecho.png"
    im_f = render_html_png(html_front, 340, 150, out_f)
    print(f"OK #37 pecho -> {im_f.size}")


def regenerate_posters():
    py = sys.executable
    script = str(ROOT / "scripts" / "render_feed_poster.py")

    jobs = [
        # (slug, color, front_main, main_art, main_box, f_layers, b_layers, bg_col, accent, invert_bg)
        (
            "31_senal_nocturna", "Negro", False,
            "assets/artes_web/arte_31_senal_nocturna_espalda.png",
            {"cx": 0.50, "cy": 0.47, "w": 0.48, "h": 0.62},
            [{"img": "assets/artes_frente/front_31_senal_pecho.png", "cx": 0.50, "cy": 0.34, "w": 0.30, "h": 0.12}],
            [], "#11090C", "#D92338", False,
        ),
        (
            "32_oni_varsity", "Negro", True,
            "assets/artes_web/arte_32_oni_varsity.png",
            {"cx": 0.50, "cy": 0.48, "w": 0.44, "h": 0.58},
            [],
            [{"img": "assets/artes_frente/back_32_oni_nape.png", "cx": 0.50, "cy": 0.28, "w": 0.16, "h": 0.24}],
            "#140910", "#E11D48", False,
        ),
        (
            "33_alma_tinta", "Blanco", False,
            "assets/artes_web/arte_33_alma_tinta.png",
            {"cx": 0.50, "cy": 0.48, "w": 0.46, "h": 0.60},
            [{"img": "assets/artes_frente/front_33_alma_pecho.png", "cx": 0.50, "cy": 0.34, "w": 0.26, "h": 0.12}],
            [], "#141418", "#94A3B8", True,
        ),
        (
            "34_espiritu_rio", "Negro", False,
            "assets/artes_web/arte_34_espiritu_rio.png",
            {"cx": 0.50, "cy": 0.48, "w": 0.47, "h": 0.62},
            [{"img": "assets/artes_frente/front_34_rio_pecho.png", "cx": 0.60, "cy": 0.35, "w": 0.10, "h": 0.20}],
            [], "#071418", "#22D3EE", False,
        ),
        (
            "35_refugio_lluvia", "Hueso", False,
            "assets/artes_web/arte_35_refugio_lluvia.png",
            {"cx": 0.50, "cy": 0.47, "w": 0.47, "h": 0.60},
            [{"img": "assets/artes_frente/front_35_lluvia_pecho.png", "cx": 0.60, "cy": 0.35, "w": 0.10, "h": 0.20}],
            [], "#121318", "#DC2626", True,
        ),
        (
            "36_peace_never_option", "Negro", False,
            "assets/artes_web/arte_36_peace_never_option.png",
            {"cx": 0.50, "cy": 0.47, "w": 0.46, "h": 0.60},
            [{"img": "assets/artes_frente/front_36_peace_pecho.png", "cx": 0.60, "cy": 0.34, "w": 0.22, "h": 0.10}],
            [], "#09181A", "#F97316", False,
        ),
        (
            "37_neon_caido", "Negro", False,
            "assets/artes_web/arte_37_neon_caido.png",
            {"cx": 0.50, "cy": 0.48, "w": 0.46, "h": 0.60},
            [{"img": "assets/artes_frente/front_37_neon_pecho.png", "cx": 0.60, "cy": 0.34, "w": 0.20, "h": 0.11}],
            [], "#0B1116", "#4ADE80", False,
        ),
    ]

    for slug, color, is_front, main_art, main_box, f_layers, b_layers, bg_col, accent, inv_bg in jobs:
        base_args = [
            "--color", color,
            "--main-art", main_art,
            "--main-box", json.dumps(main_box),
            "--front-layers", json.dumps(f_layers),
            "--back-layers", json.dumps(b_layers),
            "--bg-mode", "art",
            "--bg-color", bg_col,
            "--accent", accent,
            "--logo-pos", "top-right",
        ]
        if is_front:
            base_args.append("--front-main")
        if inv_bg:
            base_args.append("--invert-bg-art")

        for aspect, prefix in (("feed", "feed"), ("story", "story_poster")):
            out_rel = f"assets/redes/{prefix}_{slug}.jpg"
            subprocess.run([py, script, *base_args, "--aspect", aspect, "--out", out_rel], check=True)
            if aspect == "story":
                shutil.copy2(ROOT / out_rel, ART_BRAIN / Path(out_rel).name)


def main():
    rescue_31()
    rescue_32()
    rescue_33()
    rescue_34()
    rescue_35()
    rescue_36()
    rescue_37()
    regenerate_posters()
    print("ALL TANDA 1 (#31-#37) RESCUED OK")


if __name__ == "__main__":
    main()
