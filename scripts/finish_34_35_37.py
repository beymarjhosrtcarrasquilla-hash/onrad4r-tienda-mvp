#!/usr/bin/env python3
from collections import deque
import json
import subprocess
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = Path(r"C:\Users\beyma\Mi unidad\00_Trabajo_Activo\ON_RAD4R_Tienda\03_Insumos_Originales\Drop_03_Tanda1_20261221")
ARTES_WEB = ROOT / "assets" / "artes_web"
FEED_SCRIPT = str(ROOT / "scripts" / "render_feed_poster.py")


def ensure_arte_37():
    dst = ARTES_WEB / "arte_37_neon_caido.png"
    if dst.exists():
        return
    im = Image.open(SRC_DIR / "37_neon_caido_alas_espalda.jpg").convert("RGBA")
    w, h = im.size
    px = im.load()

    def is_bg(x, y):
        r, g, b, _ = px[x, y]
        return max(r, g, b) <= 22

    bg = [[False] * w for _ in range(h)]
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if not bg[y][x] and is_bg(x, y):
                bg[y][x] = True
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if not bg[y][x] and is_bg(x, y):
                bg[y][x] = True
                q.append((x, y))
    while q:
        cx, cy = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = cx + dx, cy + dy
            if 0 <= nx < w and 0 <= ny < h and not bg[ny][nx] and is_bg(nx, ny):
                bg[ny][nx] = True
                q.append((nx, ny))
    for y in range(h):
        for x in range(w):
            if bg[y][x]:
                px[x, y] = (0, 0, 0, 0)
            else:
                near = any(
                    0 <= x + dx < w and 0 <= y + dy < h and bg[y + dy][x + dx]
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                )
                if near:
                    r, g, b, _ = px[x, y]
                    m = max(r, g, b)
                    if m < 48:
                        t = max(0.0, min(1.0, (m - 22) / 26.0))
                        px[x, y] = (r, g, b, int(round((t ** 0.8) * 255)))
    bbox = im.getbbox()
    if bbox:
        im = im.crop((max(0, bbox[0] - 16), max(0, bbox[1] - 16), min(w, bbox[2] + 16), min(h, bbox[3] + 16)))
    im.save(dst, "PNG", optimize=True)
    print("OK arte_37_neon_caido.png ->", im.size)


def render_missing_posters():
    py = sys.executable
    specs = [
        {
            "slug": "34_espiritu_rio",
            "color": "Negro",
            "main_art": "assets/artes_web/arte_34_espiritu_rio.png",
            "main_box": {"cx": 0.50, "cy": 0.47, "w": 0.45, "h": 0.62},
            "front_layers": [{"img": "assets/logos/logo_negativo.png", "cx": 0.60, "cy": 0.30, "w": 0.14, "h": 0.05}],
            "bg_color": "#091318",
            "accent": "#2DD4BF",
        },
        {
            "slug": "35_refugio_lluvia",
            "color": "Hueso",
            "main_art": "assets/artes_web/arte_35_refugio_lluvia.png",
            "main_box": {"cx": 0.50, "cy": 0.47, "w": 0.44, "h": 0.58},
            "front_layers": [{"img": "assets/logos/logo_negro.png", "cx": 0.60, "cy": 0.30, "w": 0.14, "h": 0.05}],
            "bg_color": "#151210",
            "accent": "#B91C1C",
        },
        {
            "slug": "37_neon_caido",
            "color": "Negro",
            "main_art": "assets/artes_web/arte_37_neon_caido.png",
            "main_box": {"cx": 0.50, "cy": 0.47, "w": 0.48, "h": 0.60},
            "front_layers": [{"img": "assets/logos/logo_negativo.png", "cx": 0.60, "cy": 0.30, "w": 0.14, "h": 0.05}],
            "bg_color": "#100B16",
            "accent": "#22C55E",
        },
    ]
    for s in specs:
        for aspect, prefix in (("feed", "feed"), ("story", "story_poster")):
            out = ROOT / "assets" / "redes" / f"{prefix}_{s['slug']}.jpg"
            if out.exists():
                continue
            subprocess.run([
                py, FEED_SCRIPT,
                "--color", s["color"],
                "--main-art", s["main_art"],
                "--main-box", json.dumps(s["main_box"]),
                "--front-layers", json.dumps(s["front_layers"]),
                "--back-layers", "[]",
                "--bg-mode", "art",
                "--bg-color", s["bg_color"],
                "--accent", s["accent"],
                "--logo-pos", "top-right",
                "--aspect", aspect,
                "--out", str(out),
            ], check=True)


def update_propuestas():
    p_file = ROOT / "propuestas.json"
    data = json.loads(p_file.read_text(encoding="utf-8"))
    new_items = [
        {
            "id": "espiritu-del-rio",
            "code": "34",
            "fecha": "2026-12-21",
            "titulo": "Espíritu del Río",
            "subcollection": "Anime Místico · Drop Cali",
            "story": "Silueta monumental de dragón oriental en espalda protagonista sobre tela negra, con escamas perladas, crines turquesa luminosas y detalles lila neón frente a una pequeña silueta humana.",
            "tendenciaCali": "Corte Boxy 250g ideal para gráfica vertical de dragón con brillos turquesa que destacan en noche y estudio.",
            "edition": "anime",
            "editionLabel": "Anime & Manga",
            "tipo_estampado": "full",
            "frontMain": False,
            "frontLayers": [{"name": "Logo Pecho ON RAD4R", "img": "./assets/logos/logo_negativo.png", "x": 0.088, "y": 0.082, "scale": 0.24}],
            "defaultBase": "boxy_250",
            "curatedColors": ["Negro", "Azul Oscuro", "Gris Oscuro"],
            "previewUrl": "./assets/redes/feed_34_espiritu_rio.jpg",
            "artUrl": "./assets/artes_web/arte_34_espiritu_rio.png",
            "promoUrl": "./assets/redes/story_poster_34_espiritu_rio.jpg",
        },
        {
            "id": "refugio-en-la-lluvia-sumie",
            "code": "35",
            "fecha": "2026-12-21",
            "titulo": "Refugio en la Lluvia (Sumi-e)",
            "subcollection": "Sumi-e Culto · Drop Cali",
            "story": "Escena poética estilo acuarela sumi-e japonesa en espalda protagonista sobre tela hueso/crema: dos personajes con máscara bajo una hoja de loto en la lluvia con sello rojo tradicional.",
            "tendenciaCali": "Pieza de autor para gramaje pesado 310g en tonos Hueso y Arena con estética minimalista oriental.",
            "edition": "minimalista",
            "editionLabel": "Minimalista, Culto & Frases",
            "tipo_estampado": "full",
            "frontMain": False,
            "frontLayers": [{"name": "Logo Pecho ON RAD4R", "img": "./assets/logos/logo_negro.png", "x": 0.088, "y": 0.082, "scale": 0.24}],
            "defaultBase": "heavy_310",
            "curatedColors": ["Hueso", "Beige", "Blanco", "Arena"],
            "previewUrl": "./assets/redes/feed_35_refugio_lluvia.jpg",
            "artUrl": "./assets/artes_web/arte_35_refugio_lluvia.png",
            "promoUrl": "./assets/redes/story_poster_35_refugio_lluvia.jpg",
        },
        {
            "id": "neon-caido-alas",
            "code": "37",
            "fecha": "2026-12-21",
            "titulo": "Neón Caído (Alas)",
            "subcollection": "Cyber Anime · Drop Cali",
            "story": "Ilustración anime dark en espalda protagonista sobre tela negra: personaje con alas negras emplumadas y acentos neón verde ácido y magenta.",
            "tendenciaCali": "Contraste neón verde/magenta pensado para resaltar sobre algodón negro pesado 250g.",
            "edition": "anime",
            "editionLabel": "Anime & Manga",
            "tipo_estampado": "full",
            "frontMain": False,
            "frontLayers": [{"name": "Logo Pecho ON RAD4R", "img": "./assets/logos/logo_negativo.png", "x": 0.088, "y": 0.082, "scale": 0.24}],
            "defaultBase": "oversize_250",
            "curatedColors": ["Negro", "Gris Oscuro", "Acid Carbón"],
            "previewUrl": "./assets/redes/feed_37_neon_caido.jpg",
            "artUrl": "./assets/artes_web/arte_37_neon_caido.png",
            "promoUrl": "./assets/redes/story_poster_37_neon_caido.jpg",
        },
    ]
    existing_codes = {p.get("code") for p in data["propuestas"]}
    for it in new_items:
        if it["code"] not in existing_codes:
            data["propuestas"].append(it)
    data["updatedAt"] = "2026-12-21T17:55:00-05:00"
    p_file.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    missing = []
    for item in data["propuestas"]:
        if item.get("code") in ("31", "32", "33", "34", "35", "36", "37"):
            for k in ("previewUrl", "artUrl", "promoUrl"):
                v = item.get(k)
                if v and not (ROOT / v.lstrip("./")).exists():
                    missing.append((item["code"], k, v))
            for lk in ("frontLayers", "backLayers", "sleeveLayers"):
                for lyr in item.get(lk, []):
                    if not (ROOT / lyr["img"].lstrip("./")).exists():
                        missing.append((item["code"], lk, lyr["img"]))
    print("Missing in #31-#37:", missing)
    assert not missing, f"Missing: {missing}"
    print("ALL 7 (#31-#37) VALIDATED OK")


if __name__ == "__main__":
    ensure_arte_37()
    render_missing_posters()
    update_propuestas()
