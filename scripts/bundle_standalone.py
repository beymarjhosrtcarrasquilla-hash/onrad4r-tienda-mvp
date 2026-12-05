#!/usr/bin/env python3
"""Empaqueta la tienda ON RAD4R MVP en un único HTML autocontenido (cero dependencias externas)
con imágenes optimizadas en base64 para uso offline y preview en Artifact."""

import base64
import io
import re
from pathlib import Path
from PIL import Image

ROOT = Path("/home/antigravity/onrad4r-tienda-mvp")
OUT_STANDALONE = ROOT / "on_rad4r_catalogo_mvp.html"


def to_data_uri(path: Path, max_dim: int | None = None, fmt: str = "WEBP", quality: int = 76) -> str:
    im = Image.open(path)
    if fmt in ("JPEG",):
        im = im.convert("RGB")
    else:
        im = im.convert("RGBA") if im.mode in ("RGBA", "LA", "P") else im.convert("RGB")
    if max_dim:
        im.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    if fmt == "WEBP":
        im.save(buf, format="WEBP", quality=quality, method=6)
        mime = "image/webp"
    elif fmt == "JPEG":
        im.save(buf, format="JPEG", quality=quality, optimize=True)
        mime = "image/jpeg"
    else:
        im.save(buf, format="PNG", optimize=True)
        mime = "image/png"
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def main():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    css = (ROOT / "styles.css").read_text(encoding="utf-8")
    cfg = (ROOT / "config.js").read_text(encoding="utf-8")
    app = (ROOT / "app.js").read_text(encoding="utf-8")

    # Replace logo path
    logo_uri = to_data_uri(ROOT / "assets" / "logos" / "logo_negativo.png", max_dim=400, fmt="PNG")
    cfg = cfg.replace("./assets/logos/logo_negativo.png", logo_uri)
    html = html.replace("./assets/logos/logo_negativo.png", logo_uri)

    # Replace mockup & art paths in config.js
    for p in sorted((ROOT / "assets" / "mockups").glob("*.jpg")):
        rel = f"./assets/mockups/{p.name}"
        uri = to_data_uri(p, max_dim=440, fmt="WEBP", quality=75)
        cfg = cfg.replace(rel, uri)

    for p in sorted((ROOT / "assets" / "artes_web").glob("*.png")):
        rel = f"./assets/artes_web/{p.name}"
        uri = to_data_uri(p, max_dim=320, fmt="WEBP", quality=80)
        cfg = cfg.replace(rel, uri)

    # Replace media kit thumbUrl & url with compact WebP preview URIs inside standalone HTML
    stem_to_thumb = {
        "carta_precios_on_rad4r_story": ROOT / "media" / "thumbs" / "carta_precios_on_rad4r_story.jpg",
        "carta_precios_on_rad4r_feed": ROOT / "media" / "thumbs" / "carta_precios_on_rad4r_feed.jpg",
        "01_historia_piel_durazno": ROOT / "media" / "thumbs" / "01_historia_piel_durazno.jpg",
        "02_historia_basica_190g": ROOT / "media" / "thumbs" / "02_historia_basica_190g.jpg",
        "03_historia_oversize_280g": ROOT / "media" / "thumbs" / "03_historia_oversize_280g.jpg",
        "04_historia_algodon_310g": ROOT / "media" / "thumbs" / "04_historia_algodon_310g.jpg",
        "05_historia_como_pedir_envio_gratis": ROOT / "media" / "thumbs" / "05_historia_como_pedir_envio_gratis.jpg",
    }
    for stem, tpath in stem_to_thumb.items():
        uri = to_data_uri(tpath, max_dim=560, fmt="WEBP", quality=78)
        cfg = cfg.replace(f"./media/thumbs/{stem}.jpg", uri)
        cfg = cfg.replace(f"./media/carta_precios/{stem}.png", uri)
        cfg = cfg.replace(f"./media/historias/{stem}.png", uri)

    # Inline CSS and JS cleanly
    html = re.sub(
        r'<link rel="stylesheet" href="\./styles\.css" />',
        lambda _: f"<style>\n{css}\n</style>",
        html,
    )
    html = re.sub(
        r'<script src="\./config\.js"></script>\s*<script src="\./app\.js"></script>',
        lambda _: f"<script>\n{cfg}\n</script>\n<script>\n{app}\n</script>",
        html,
    )

    OUT_STANDALONE.write_text(html, encoding="utf-8")
    print(f"Standalone bundled: {OUT_STANDALONE} -> {OUT_STANDALONE.stat().st_size / 1024:.1f} KB")


if __name__ == "__main__":
    main()
