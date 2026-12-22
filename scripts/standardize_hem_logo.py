#!/usr/bin/env python3
"""Estandariza el isotipo ON RAD4R pequeño y sutil en el borde inferior de todos los diseños activos del catálogo."""
import json
import subprocess
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
LOGOS = ROOT / "assets" / "logos"
SCRIPT = str(ROOT / "scripts" / "render_feed_poster.py")


def ensure_dark_isotipo() -> Path:
    src = LOGOS / "isotipo_radar.png"
    dst = LOGOS / "isotipo_radar_negro.png"
    im = Image.open(src).convert("RGBA")
    r, g, b, a = im.split()
    # Solo conservar silueta opaca en tinta grafito muy oscura (#18181B) para prendas claras
    dark = Image.new("RGBA", im.size, (24, 24, 27, 255))
    dark.putalpha(a)
    dark.save(dst, "PNG", optimize=True)
    return dst


def main():
    ensure_dark_isotipo()
    iso_light = "assets/logos/isotipo_radar.png"
    iso_dark = "assets/logos/isotipo_radar_negro.png"

    # (id, slug, color, front_main, front_only, main_art, main_box, f_layers, b_layers, bg_col, accent, inv_bg, iso_cx, iso_cy)
    jobs = [
        (
            "cyber-bear-neon", "27_cyber_bear_neon", "Negro", False, False,
            "assets/artes_web/arte_27_cyber_bear_neon.png",
            {"cx": 0.50, "cy": 0.47, "w": 0.47, "h": 0.60},
            [{"img": "assets/artes_frente/front_27_kuma_chest.png", "cx": 0.50, "cy": 0.34, "w": 0.30, "h": 0.14}],
            [], "#0E0D14", "#A855F7", False, 0.50, 0.922,
        ),
        (
            "racing-98-y2k", "28_racing_98_y2k", "Verde Botella", True, False,
            "assets/artes_web/arte_28_racing_98_y2k.png",
            {"cx": 0.50, "cy": 0.47, "w": 0.47, "h": 0.60},
            [],
            [{"img": "assets/artes_frente/back_28_apex_spine.png", "cx": 0.50, "cy": 0.38, "w": 0.14, "h": 0.42}],
            "#081510", "#22C55E", False, 0.50, 0.922,
        ),
        (
            "looney-trio-caos", "29_looney_trio", "Gris Jaspe", False, False,
            "assets/artes_web/arte_29_looney_trio.png",
            {"cx": 0.50, "cy": 0.47, "w": 0.47, "h": 0.62},
            [{"img": "assets/artes_frente/front_29_looney_strip.png", "cx": 0.50, "cy": 0.34, "w": 0.34, "h": 0.12}],
            [], "#14110E", "#EA580C", False, 0.50, 0.922,
        ),
        (
            "madness-skate-bunny", "30_madness_bunny", "Blanco", True, False,
            "assets/artes_web/arte_30_madness_bunny.png",
            {"cx": 0.50, "cy": 0.46, "w": 0.47, "h": 0.60},
            [],
            [{"img": "assets/artes_frente/back_30_madness_nape.png", "cx": 0.50, "cy": 0.25, "w": 0.18, "h": 0.18}],
            "#120E1D", "#8B5CF6", False, 0.50, 0.922,
        ),
        (
            "senal-nocturna-full-mangas", "31_senal_nocturna", "Negro", False, False,
            "assets/artes_web/arte_31_senal_nocturna_espalda.png",
            {"cx": 0.50, "cy": 0.47, "w": 0.48, "h": 0.62},
            [{"img": "assets/artes_frente/front_31_senal_pecho.png", "cx": 0.50, "cy": 0.34, "w": 0.30, "h": 0.12}],
            [], "#11090C", "#D92338", False, 0.50, 0.922,
        ),
        (
            "oni-varsity-01", "32_oni_varsity", "Negro", True, True,
            "assets/artes_web/arte_32_oni_varsity.png",
            {"cx": 0.425, "cy": 0.655, "w": 0.37, "h": 0.49},
            [{"img": "assets/artes_frente/front_32_oni_icon.png", "cx": 0.64, "cy": 0.32, "w": 0.13, "h": 0.13}],
            [], "#140B12", "#E11D48", False, 0.745, 0.922,
        ),
        (
            "alma-tinta", "33_alma_tinta", "Blanco", False, False,
            "assets/artes_web/arte_33_alma_tinta.png",
            {"cx": 0.50, "cy": 0.48, "w": 0.46, "h": 0.60},
            [{"img": "assets/artes_frente/front_33_alma_pecho.png", "cx": 0.50, "cy": 0.34, "w": 0.26, "h": 0.12}],
            [], "#141418", "#94A3B8", True, 0.50, 0.922,
        ),
        (
            "peace-was-never-an-option", "36_peace_never_option", "Negro", False, False,
            "assets/artes_web/arte_36_peace_never_option.png",
            {"cx": 0.50, "cy": 0.47, "w": 0.46, "h": 0.60},
            [{"img": "assets/artes_frente/front_36_peace_pecho.png", "cx": 0.60, "cy": 0.34, "w": 0.22, "h": 0.10}],
            [], "#09181A", "#F97316", False, 0.50, 0.922,
        ),
    ]

    light_colors = {"Blanco", "Hueso", "Beige", "Gris Jaspe"}

    pj = ROOT / "propuestas.json"
    pdata = json.loads(pj.read_text(encoding="utf-8"))
    pmap = {p["id"]: p for p in pdata.get("propuestas", [])}

    for pid, slug, color, is_front, is_front_only, main_art, main_box, f_layers, b_layers, bg_col, accent, inv_bg, iso_cx, iso_cy in jobs:
        iso_img = iso_dark if color in light_colors else iso_light
        iso_layer = {"img": iso_img, "cx": iso_cx, "cy": iso_cy, "w": 0.026, "h": 0.026}

        f_all = list(f_layers)
        b_all = list(b_layers)
        if is_front:
            f_all.append(iso_layer)
        else:
            b_all.append(iso_layer)

        args = [
            "--color", color,
            "--main-art", main_art,
            "--main-box", json.dumps(main_box),
            "--front-layers", json.dumps(f_all),
            "--back-layers", json.dumps(b_all),
            "--bg-mode", "art",
            "--bg-color", bg_col,
            "--accent", accent,
            "--logo-pos", "top-right",
        ]
        if is_front:
            args.append("--front-main")
        if is_front_only:
            args.append("--front-only")
        if inv_bg:
            args.append("--invert-bg-art")

        for aspect, prefix in (("feed", "feed"), ("story", "story_poster")):
            out_rel = f"assets/redes/{prefix}_{slug}.jpg"
            r = subprocess.run([sys.executable, SCRIPT, *args, "--aspect", aspect, "--out", out_rel], cwd=str(ROOT), capture_output=True, text=True)
            if r.returncode != 0:
                print(f"ERR {slug} {aspect}:", r.stderr)
                sys.exit(r.returncode)
            print(r.stdout.strip())

        if pid in pmap:
            p = pmap[pid]
            side_key = "frontLayers" if is_front else "backLayers"
            existing = [l for l in (p.get(side_key) or []) if "Isotipo Borde" not in l.get("name", "")]
            iso_3d_x = 0.18 if is_front_only else 0.0
            existing.append({
                "name": "Isotipo Borde ON RAD4R",
                "img": "./" + iso_img,
                "x": iso_3d_x,
                "y": -0.275,
                "scale": 0.040,
            })
            p[side_key] = existing

    pj.write_text(json.dumps(pdata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("OK: all 8 active catalog posters standardized with tiny bottom isotipo!")


if __name__ == "__main__":
    main()
