#!/usr/bin/env python3
"""
ON RAD4R — Generador Profesional de Pliegos DTF (Gang Sheet)
Estándar de producción: 58 cm de ancho útil @ 300 DPI (PNG RGBA transparente).
100% Pillow puro (sin dependencia de NumPy / instrucciones X86_V2).

Mejoras de calidad para estampado nítido y tacto suave:
1. Limpieza anti-halo de bordes alfa (evita poliamida/borde blanco fantasma).
2. Reescalado LANCZOS + micro-enfoque UnsharpMask calibrado para impresión DTF.
3. Modo opcional --knockout-black para telas negras/oscuras (reduce el "parche plástico").
4. Modo opcional --halftone para degradados/sombras respirables.
5. Empaquetado automático con márgenes de corte y metadatos DPI=300 incrustados.
6. Vista previa QA sobre fondo oscuro con regla cada 10 cm y cajas de corte.

Ejemplo de uso:
  python scripts/build_dtf_pliego.py --out out_pliego.png --preview out_preview.jpg \
      --item "assets/artes_web/arte_1.png:27" --item "assets/artes_frente/frente_1.png:9.5" \
      --knockout-black
"""
import argparse
import math
import pathlib
from typing import List, Tuple

from PIL import Image, ImageChops, ImageDraw, ImageFilter

CM_TO_INCH = 1.0 / 2.54


def cm_to_px(cm: float, dpi: int) -> int:
    return max(1, int(round(cm * CM_TO_INCH * dpi)))


def clean_alpha_and_sharpen(
    img: Image.Image,
    alpha_low: int = 20,
    alpha_high: int = 242,
    sharpen: bool = True,
) -> Image.Image:
    """Elimina semi-transparencias sucias que causan halo blanco en DTF y enfoca líneas."""
    img = img.convert("RGBA")
    r, g, b, a = img.split()
    lut = [0 if i < alpha_low else (255 if i > alpha_high else i) for i in range(256)]
    a = a.point(lut)
    out = Image.merge("RGBA", (r, g, b, a))
    if sharpen:
        rgb = out.convert("RGB").filter(
            ImageFilter.UnsharpMask(radius=1.1, percent=65, threshold=2)
        )
        rgb.putalpha(a)
        out = rgb
    return out


def knockout_black_for_dark_garment(img: Image.Image, threshold: int = 18, feather: int = 38) -> Image.Image:
    """Convierte negros puros a transparente (la tela negra pone el negro) para tacto suave."""
    img = img.convert("RGBA")
    lum = img.convert("L")
    ramp = [
        int(round(255 * max(0.0, min(1.0, (i - threshold) / max(1.0, float(feather))))))
        for i in range(256)
    ]
    mask = lum.point(ramp)
    new_a = ImageChops.multiply(img.getchannel("A"), mask)
    out = img.copy()
    out.putalpha(new_a)
    return out


def apply_subtle_halftone_alpha(img: Image.Image, cell_px: int = 10) -> Image.Image:
    """Aplica trama de semitono suave solo a zonas semi-transparentes (bordes/degradados)."""
    img = img.convert("RGBA")
    w, h = img.size
    a = img.getchannel("A")
    # Construimos un pequeño mosaico periódico 45° para evitar recorrer píxeles lentos si es posible
    tile_size = max(8, cell_px * 2)
    tile = Image.new("L", (tile_size, tile_size), 0)
    td = tile.load()
    inv = 2.0 * math.pi / float(tile_size)
    cos45 = math.cos(math.radians(45.0))
    sin45 = math.sin(math.radians(45.0))
    for y in range(tile_size):
        for x in range(tile_size):
            rx = (x * cos45 - y * sin45) * inv
            ry = (x * sin45 + y * cos45) * inv
            wave = (math.sin(rx) * math.sin(ry) + 1.0) * 127.5
            td[x, y] = int(max(0, min(255, round(wave))))

    # Repetimos el mosaico al tamaño de la imagen
    screen = Image.new("L", (w, h), 0)
    for y0 in range(0, h, tile_size):
        for x0 in range(0, w, tile_size):
            screen.paste(tile, (x0, y0))

    # Donde alpha está en zona media (12..235), usamos umbral contra el mosaico
    diff = ImageChops.subtract(a, screen)
    dots = diff.point([0 if i == 0 else 255 for i in range(256)])
    mid_mask = a.point([255 if 12 < i < 235 else 0 for i in range(256)])
    solid = a.point([255 if i >= 235 else 0 for i in range(256)])
    final_a = ImageChops.lighter(solid, ImageChops.multiply(dots, mid_mask))
    out = img.copy()
    out.putalpha(final_a)
    return out


def trim_transparent(img: Image.Image) -> Image.Image:
    bbox = img.getbbox()
    return img.crop(bbox) if bbox else img


def prepare_art(
    path: pathlib.Path,
    target_width_cm: float,
    dpi: int,
    knockout_black: bool = False,
    halftone: bool = False,
) -> Image.Image:
    img = Image.open(path).convert("RGBA")
    img = trim_transparent(img)
    target_w = cm_to_px(target_width_cm, dpi)
    scale = target_w / max(1, img.width)
    target_h = max(1, int(round(img.height * scale)))
    img = img.resize((target_w, target_h), Image.Resampling.LANCZOS)
    if knockout_black:
        img = knockout_black_for_dark_garment(img)
    img = clean_alpha_and_sharpen(img, sharpen=True)
    if halftone:
        img = apply_subtle_halftone_alpha(img, cell_px=max(6, int(round(dpi / 32))))
    return trim_transparent(img)


def shelf_pack(
    items: List[Tuple[str, Image.Image]],
    sheet_w: int,
    margin_x: int,
    margin_y: int,
    gap: int,
) -> Tuple[List[Tuple[str, Image.Image, int, int]], int]:
    """Empaquetado ordenado por altura descendente para minimizar largo del metro DTF."""
    ordered = sorted(items, key=lambda kv: kv[1].height, reverse=True)
    usable_w = sheet_w - 2 * margin_x
    placed = []
    cur_x = margin_x
    cur_y = margin_y
    row_h = 0

    for label, im in ordered:
        if im.width > usable_w:
            raise ValueError(f"El arte '{label}' ({im.width}px) supera el ancho util ({usable_w}px).")
        if cur_x > margin_x and (cur_x + im.width) > (sheet_w - margin_x):
            cur_x = margin_x
            cur_y += row_h + gap
            row_h = 0
        placed.append((label, im, cur_x, cur_y))
        cur_x += im.width + gap
        row_h = max(row_h, im.height)

    total_h = cur_y + row_h + margin_y
    return placed, total_h


def build_preview(
    sheet: Image.Image,
    placed: List[Tuple[str, Image.Image, int, int]],
    dpi: int,
    preview_path: pathlib.Path,
) -> None:
    """Genera una vista previa QA sobre fondo gris oscuro con regla cada 10 cm."""
    max_prev_w = 1400
    ratio = min(1.0, max_prev_w / sheet.width)
    pw = max(1, int(sheet.width * ratio))
    ph = max(1, int(sheet.height * ratio))

    bg = Image.new("RGBA", (pw, ph), (28, 30, 36, 255))
    draw = ImageDraw.Draw(bg)

    step_10cm = cm_to_px(10.0, dpi) * ratio
    x = 0.0
    cm_val = 0
    while x < pw:
        draw.line([(x, 0), (x, ph)], fill=(52, 56, 66, 255), width=1)
        draw.text((x + 4, 4), f"{cm_val}cm", fill=(160, 170, 185, 255))
        x += step_10cm
        cm_val += 10
    y = 0.0
    cm_val = 0
    while y < ph:
        draw.line([(0, y), (pw, y)], fill=(52, 56, 66, 255), width=1)
        if cm_val > 0:
            draw.text((4, y + 2), f"{cm_val}cm", fill=(160, 170, 185, 255))
        y += step_10cm
        cm_val += 10

    small_sheet = sheet.resize((pw, ph), Image.Resampling.LANCZOS)
    bg.alpha_composite(small_sheet)

    for _, im, px, py in placed:
        rx0 = int(px * ratio)
        ry0 = int(py * ratio)
        rx1 = int((px + im.width) * ratio)
        ry1 = int((py + im.height) * ratio)
        draw.rectangle([rx0, ry0, rx1, ry1], outline=(56, 189, 248, 180), width=1)

    preview_path.parent.mkdir(parents=True, exist_ok=True)
    bg.convert("RGB").save(preview_path, quality=90)


def main():
    ap = argparse.ArgumentParser(description="Generador profesional de pliegos DTF ON RAD4R (58 cm @ 300 DPI)")
    ap.add_argument("--item", action="append", required=True, help="Formato: ruta/al/arte.png:ancho_en_cm")
    ap.add_argument("--out", required=True, help="Ruta PNG final de producción (300 DPI)")
    ap.add_argument("--preview", default="", help="Ruta JPG opcional de vista previa QA")
    ap.add_argument("--width-cm", type=float, default=58.0, help="Ancho útil del rollo DTF en cm (default 58)")
    ap.add_argument("--dpi", type=int, default=300, help="Resolución en DPI (default 300)")
    ap.add_argument("--margin-cm", type=float, default=0.8, help="Margen de seguridad en cm (default 0.8)")
    ap.add_argument("--gap-cm", type=float, default=1.0, help="Separación de corte entre artes en cm (default 1.0)")
    ap.add_argument("--knockout-black", action="store_true", help="Elimina negro puro para tela negra (tacto suave)")
    ap.add_argument("--halftone", action="store_true", help="Aplica semitono suave en semi-transparencias")
    ap.add_argument("--cost-per-meter", type=float, default=22000.0, help="Costo ref COP/metro para reporte")
    args = ap.parse_args()

    sheet_w = cm_to_px(args.width_cm, args.dpi)
    margin = cm_to_px(args.margin_cm, args.dpi)
    gap = cm_to_px(args.gap_cm, args.dpi)

    prepared: List[Tuple[str, Image.Image]] = []
    for raw in args.item:
        if ":" not in raw:
            raise SystemExit(f"Formato invalido en --item '{raw}'. Usa ruta.png:ancho_cm")
        path_str, width_str = raw.rsplit(":", 1)
        p = pathlib.Path(path_str)
        if not p.exists():
            raise SystemExit(f"No existe el archivo: {p}")
        w_cm = float(width_str)
        im = prepare_art(p, w_cm, args.dpi, knockout_black=args.knockout_black, halftone=args.halftone)
        prepared.append((f"{p.name} ({w_cm:.1f}cm)", im))

    placed, total_h = shelf_pack(prepared, sheet_w, margin, margin, gap)
    sheet = Image.new("RGBA", (sheet_w, total_h), (0, 0, 0, 0))
    for _, im, px, py in placed:
        sheet.alpha_composite(im, dest=(px, py))

    out_path = pathlib.Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG", dpi=(args.dpi, args.dpi), optimize=False)

    length_cm = total_h / args.dpi * 2.54
    length_m = length_cm / 100.0
    used_area = sum(im.width * im.height for _, im, _, _ in placed)
    fill_pct = (used_area / max(1, sheet_w * total_h)) * 100.0
    est_cost = length_m * args.cost_per_meter

    print("=== PLIEGO DTF ON RAD4R GENERADO ===")
    print(f"Archivo:        {out_path}")
    print(f"Dimensiones:    {args.width_cm:.1f} x {length_cm:.1f} cm ({sheet_w} x {total_h} px @ {args.dpi} DPI)")
    print(f"Piezas:         {len(placed)}")
    print(f"Aprovechamiento:{fill_pct:5.1f}%")
    print(f"Costo estimado: ${est_cost:,.0f} COP (a ${args.cost_per_meter:,.0f}/m)")
    print(f"Knockout negro: {'SI' if args.knockout_black else 'NO'} | Halftone: {'SI' if args.halftone else 'NO'}")

    if args.preview:
        prev_path = pathlib.Path(args.preview)
        build_preview(sheet, placed, args.dpi, prev_path)
        print(f"Vista previa QA:{prev_path}")


if __name__ == "__main__":
    main()
