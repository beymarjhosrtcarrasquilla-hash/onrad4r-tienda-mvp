#!/usr/bin/env python3
"""Limpia los 3 activos héroe de #27 y #28 según la regla creativa de ON RAD4R (0 cuota IA):
  1. assets/artes_web/arte_27_cyber_bear_neon.png -> quita texto borroso 'RAD4R' y estampa isotipo_radar.png nítido en carmesí #D92338.
  2. assets/artes_web/arte_28_racing_98_y2k.png   -> quita '· 1998' y centra limpiamente 'NOCTURNO CIRCUIT'.
  3. assets/models/model_28_racing_98_y2k.jpg     -> elimina suavemente '· 1998' sobre la tela Verde Botella.
"""

import subprocess
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
ARTES_DIR = ROOT / "assets" / "artes_web"
LOGOS_DIR = ROOT / "assets" / "logos"
MODELS_DIR = ROOT / "assets" / "models"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"


def make_tinted_isotipo(color_rgb: tuple[int, int, int], size_px: int) -> Image.Image:
    iso = Image.open(LOGOS_DIR / "isotipo_radar.png").convert("RGBA")
    alpha = iso.getchannel("A")
    bbox = alpha.getbbox()
    if bbox:
        iso = iso.crop(bbox)
        alpha = alpha.crop(bbox)
    alpha = alpha.resize((size_px, size_px), Image.Resampling.LANCZOS)
    colored = Image.new("RGBA", (size_px, size_px), (*color_rgb, 255))
    colored.putalpha(alpha)
    return colored


def render_text_png(html: str, width: int, height: int, out_path: Path):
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


def clean_arte_27():
    path = ARTES_DIR / "arte_27_cyber_bear_neon.png"
    im = Image.open(path).convert("RGBA")
    w, h = im.size
    # Guardar respaldo de seguridad fuera de uso no requerido; limpiar franja inferior y >= 930 (marco termina en 907)
    draw = ImageDraw.Draw(im)
    draw.rectangle((0, 926, w, h), fill=(0, 0, 0, 0))
    # Estampar isotipo oficial pequeño en carmesí editorial (#D92338) centrado bajo el marco
    iso_sz = 56
    iso = make_tinted_isotipo((217, 35, 56), iso_sz)
    im.alpha_composite(iso, ((w - iso_sz) // 2, 948))
    im.save(path, "PNG", optimize=True)
    print(f"OK arte_27_cyber_bear_neon.png ({im.size}) — texto 'RAD4R' reemplazado por isotipo_radar.png carmesí {iso_sz}px")


def clean_arte_28():
    path = ARTES_DIR / "arte_28_racing_98_y2k.png"
    im = Image.open(path).convert("RGBA")
    w, h = im.size
    # Verificar hueco limpio en y=670..697; borrar únicamente la línea inferior y >= 686
    draw = ImageDraw.Draw(im)
    draw.rectangle((0, 686, w, h), fill=(0, 0, 0, 0))

    # Renderizar 'NOCTURNO CIRCUIT' nítido en crema #EFE8D8 (contorno fino editorial idéntico al estilo del arte)
    html = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    * {{ box-sizing:border-box; margin:0; padding:0; }}
    html, body {{ width:{w}px; height:64px; background:transparent; display:flex; align-items:center; justify-content:center; overflow:hidden; }}
    .lbl {{
      font-family: 'Segoe UI', 'Arial Black', Arial, sans-serif;
      font-size: 31px;
      font-weight: 900;
      letter-spacing: 0.24em;
      color: #EFE8D8;
      -webkit-text-stroke: 0.8px #3B3930;
      white-space: nowrap;
      text-align: center;
      padding-left: 0.24em;
    }}
    </style></head><body><div class="lbl">NOCTURNO CIRCUIT</div></body></html>"""

    tmp_png = ROOT / "scripts" / "_tmp_nocturno.png"
    try:
        render_text_png(html, w, 64, tmp_png)
        txt_im = Image.open(tmp_png).convert("RGBA")
        # Pegar centrado exactamente en la antigua franja vertical (y=684..748)
        bbox = txt_im.getbbox()
        if bbox:
            cropped = txt_im.crop(bbox)
            px = (w - cropped.width) // 2
            py = 696 + (32 - cropped.height) // 2
            im.alpha_composite(cropped, (px, py))
    finally:
        tmp_png.unlink(missing_ok=True)

    im.save(path, "PNG", optimize=True)
    print(f"OK arte_28_racing_98_y2k.png ({im.size}) — '· 1998' eliminado, 'NOCTURNO CIRCUIT' centrado")


def clean_model_28():
    path = MODELS_DIR / "model_28_racing_98_y2k.jpg"
    im = Image.open(path).convert("RGB")
    # Cubrir todo '· 1998' incluyendo borde inferior (x=480..568, y=710..740)
    # usando algodón Verde Botella limpio justo debajo (y=740..770, por encima del dobladillo)
    patch = im.crop((480, 740, 568, 770))
    mask = Image.new("L", patch.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((3, 3, patch.width - 3, patch.height - 3), radius=6, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(3))
    im.paste(patch, (480, 710), mask)
    im.save(path, "JPEG", quality=92, optimize=True, progressive=True)
    print(f"OK model_28_racing_98_y2k.jpg ({im.size}) — '· 1998' removido completamente")


def main():
    clean_arte_27()
    clean_arte_28()
    clean_model_28()


if __name__ == "__main__":
    main()
