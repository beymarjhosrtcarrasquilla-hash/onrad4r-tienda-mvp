#!/usr/bin/env python3
"""Construye el Banco de Bases Limpias 0-cuota de ON RAD4R a partir de flat_01_valle_del_fin.jpg:
  - assets/bases/flatlay_bg_concrete_9x16.jpg   (1080x1920 concreto gris limpio sin cortes ni logos)
  - assets/bases/flatlay_shirt_back_blank.png   (RGBA camiseta maestra espalda, cuello alto, escala de grises)
  - assets/bases/flatlay_shirt_front_blank.png  (RGBA camiseta maestra frente, cuello escotado real, escala de grises)
Puro Python + Pillow (cero numpy).
"""

from collections import deque
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "flatlays" / "flat_01_valle_del_fin.jpg"
OUT_DIR = ROOT / "assets" / "bases"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def avg_rgb(im: Image.Image):
    s = im.resize((24, 12))
    data = list(s.get_flattened_data())
    return [sum(c[i] for c in data) / len(data) for i in range(3)]


def rgb_to_cotton_gray(img_rgb: Image.Image, target_mid: float = 148.0, src_mid: float = 171.0) -> Image.Image:
    """Convierte algodón celeste a escala de grises maestra preservando textura, pliegues y sombras."""
    w, h = img_rgb.size
    out = Image.new("L", (w, h))
    sp = img_rgb.load()
    dp = out.load()
    gain = 1.15
    for y in range(h):
        for x in range(w):
            r, g, b = sp[x, y]
            lum = 0.25 * r + 0.55 * g + 0.20 * b
            val = target_mid + (lum - src_mid) * gain
            dp[x, y] = max(24, min(244, int(round(val))))
    return out


def build_concrete_bg(src: Image.Image, out_path: Path):
    """Genera fondo concreto gris neutro 1080x1920 usando exclusivamente concreto limpio inferior de flat_01."""
    W, H = 1080, 1920
    # Zona 100% libre de logos, texto y sombras de camisetas (solo banda inferior de ancho completo)
    band_bot = src.crop((0, 1665, 1080, 1915))  # 1080 x 250
    band_bot_inv = ImageOps.mirror(band_bot)

    canvas = Image.new("RGB", (W, H), (181, 181, 181))
    strip_h = 250
    overlap = 72
    step = strip_h - overlap
    y = 0
    i = 0
    while y < H:
        raw_strip = band_bot if (i % 2 == 0) else band_bot_inv
        if (i // 2) % 2 == 1:
            raw_strip = ImageOps.flip(raw_strip)
        g_strip = raw_strip.convert("L").resize((32, 16))
        mean_l = sum(g_strip.get_flattened_data()) / (32 * 16)
        delta = int(round(181.0 - mean_l))
        if delta != 0:
            raw_strip = raw_strip.point(lambda v, d=delta: max(0, min(255, v + d)))

        if y == 0:
            canvas.paste(raw_strip, (0, 0))
        else:
            mask = Image.new("L", raw_strip.size, 255)
            md = ImageDraw.Draw(mask)
            for oy in range(overlap):
                md.line([(0, oy), (W, oy)], fill=int(255 * oy / overlap))
            canvas.paste(raw_strip, (0, y), mask)
        y += step
        i += 1

    canvas = canvas.filter(ImageFilter.GaussianBlur(0.5))
    # Viñeteo sutil de estudio editorial (centro claro, bordes ligeramente suaves)
    vig = Image.new("L", (W, H), 238)
    vd = ImageDraw.Draw(vig)
    cx, cy = W // 2, int(H * 0.48)
    for k in range(18):
        t = k / 17.0
        rx = int(W * (0.98 - t * 0.65))
        ry = int(H * (0.78 - t * 0.50))
        val = int(238 + t * 17)
        vd.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=val)
    vig = vig.filter(ImageFilter.GaussianBlur(80))
    canvas = ImageChops.multiply(canvas, Image.merge("RGB", (vig, vig, vig)))

    canvas.save(out_path, "JPEG", quality=92, optimize=True, progressive=True)
    print(f"OK {out_path.name} ({canvas.size}) -> {out_path.stat().st_size // 1024} KB")


def make_clean_cotton_tile(src: Image.Image, target_w: int, target_h: int, target_avg) -> Image.Image:
    """Construye un paño limpio de algodón liso sin superposiciones ni logos a partir del pecho delantero (x=200..570, y=565..855)."""
    tile_src = src.crop((200, 565, 570, 855)).convert("RGB")  # 370 x 290, 100% limpio
    # Igualar tono al promedio del dobladillo trasero
    t_avg = avg_rgb(tile_src)
    sh = [int(round(target_avg[i] - t_avg[i])) for i in range(3)]
    tp = tile_src.load()
    for y in range(tile_src.height):
        for x in range(tile_src.width):
            r, g, b = tp[x, y]
            tp[x, y] = (
                max(0, min(255, r + sh[0])),
                max(0, min(255, g + sh[1])),
                max(0, min(255, b + sh[2])),
            )

    # Ensamblar con superposición suave horizontal + vertical para cubrir target_w x target_h sin costuras
    row = Image.new("RGB", (target_w, tile_src.height))
    row.paste(tile_src, (0, 0))
    if target_w > tile_src.width:
        ext = ImageOps.mirror(tile_src)
        ov = 56
        m = Image.new("L", ext.size, 255)
        md = ImageDraw.Draw(m)
        for ox in range(ov):
            md.line([(ox, 0), (ox, ext.height)], fill=int(255 * ox / ov))
        row.paste(ext, (tile_src.width - ov, 0), m)

    full = Image.new("RGB", (target_w, target_h))
    row_h = row.height
    y_pos = 0
    flip_flag = False
    ov_y = 64
    while y_pos < target_h:
        seg = ImageOps.flip(row) if flip_flag else row
        if y_pos == 0:
            full.paste(seg, (0, 0))
        else:
            my = Image.new("L", seg.size, 255)
            myd = ImageDraw.Draw(my)
            for oy in range(ov_y):
                myd.line([(0, oy), (target_w, oy)], fill=int(255 * oy / ov_y))
            full.paste(seg, (0, y_pos), my)
        y_pos += row_h - ov_y
        flip_flag = not flip_flag
    return full


def build_shirt_back_and_front(src: Image.Image, out_back: Path, out_front: Path):
    """Extrae la camiseta espalda (lower-right de flat_01) limpia en escala de grises y genera la frente con cuello escotado real."""
    x0, y0, x1, y1 = 278, 862, 1062, 1646
    cw, ch = x1 - x0, y1 - y0
    crop = src.crop((x0, y0, x1, y1)).convert("RGB")
    px = crop.load()
    cx_local = 662 - x0  # eje central exacto de la camiseta trasera en flat_01

    # 1) Máscara inicial azul contra concreto gris
    mask = Image.new("L", (cw, ch), 0)
    mp = mask.load()
    for y in range(ch):
        for x in range(cw):
            r, g, b = px[x, y]
            if (b - r) > 16 and b > 95:
                mp[x, y] = 255

    # Cortar todo lo que queda sobre el borde superior real del cuello trasero (y < 884)
    for y in range(0, 884 - y0):
        for x in range(cw):
            mp[x, y] = 0

    # Para la mitad izquierda superior donde tocaba la camiseta delantera (y < 1105),
    # espejar silueta desde la mitad derecha limpia; el eje sigue suavemente la caída real (662 en cuello -> 669 en manga).
    mirror_y_end = 1105 - y0
    for y in range(884 - y0, min(ch, mirror_y_end)):
        cx_row = int(round(cx_local + 7.0 * min(1.0, max(0.0, (y - (940 - y0)) / 150.0))))
        right_edge = None
        for x in range(cw - 1, cx_row, -1):
            if mp[x, y] > 0:
                right_edge = x
                break
        if right_edge is None:
            for x in range(0, cx_row + 1):
                mp[x, y] = 0
        else:
            left_limit = max(0, cx_row - (right_edge - cx_row))
            for x in range(0, cx_row):
                mx = min(cw - 1, cx_row + (cx_row - x))
                if x < left_limit:
                    mp[x, y] = 0
                else:
                    mp[x, y] = mp[mx, y]
                    if y < (1088 - y0):
                        t_blend = 1.0 if y < (1048 - y0) else max(0.0, (1088 - y0 - y) / 40.0)
                        r0, g0, b0 = px[x, y]
                        r1, g1, b1 = px[mx, y]
                        px[x, y] = (
                            int(r0 * (1 - t_blend) + r1 * t_blend),
                            int(g0 * (1 - t_blend) + g1 * t_blend),
                            int(b0 * (1 - t_blend) + b1 * t_blend),
                        )
    # Limpiar exactamente la pequeña muesca central de la nuca entre los dos picos del cuello trasero (x=592..732, curva y=884->894->884)
    for x in range(max(0, 594 - x0), min(cw, 730 - x0)):
        dx = (x - cx_local) / 68.0
        curve_y = int(round((894 - y0) - 10.0 * min(1.0, dx * dx)))
        for y in range(max(0, 880 - y0), max(0, curve_y)):
            mp[x, y] = 0
    # Borrar cualquier rebaba externa de sombra del dobladillo delantero a la izquierda del borde exterior real de la manga
    for y in range(1060 - y0, min(ch, 1110 - y0)):
        # Limpiar solo fuera del contorno real de la manga (píxel oscuro gris sin azul)
        for x in range(0, max(0, 390 - x0)):
            r, g, b = px[x, y]
            if (b - r) < 28:
                mp[x, y] = 0

    # 2) Rellenar agujeros internos (el póster de Valle del Fin y ON RAD4R) via flood-fill exterior
    bg_ext = Image.new("L", (cw, ch), 0)
    bp = bg_ext.load()
    q = deque()
    for x in range(cw):
        if mp[x, 0] == 0:
            bp[x, 0] = 255
            q.append((x, 0))
        if mp[x, ch - 1] == 0:
            bp[x, ch - 1] = 255
            q.append((x, ch - 1))
    for y in range(ch):
        if mp[0, y] == 0:
            bp[0, y] = 255
            q.append((0, y))
        if mp[cw - 1, y] == 0:
            bp[cw - 1, y] = 255
            q.append((cw - 1, y))
    while q:
        qx, qy = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = qx + dx, qy + dy
            if 0 <= nx < cw and 0 <= ny < ch and bp[nx, ny] == 0 and mp[nx, ny] == 0:
                bp[nx, ny] = 255
                q.append((nx, ny))

    alpha = Image.new("L", (cw, ch), 255)
    ap = alpha.load()
    for y in range(ch):
        for x in range(cw):
            if bp[x, y] == 255:
                ap[x, y] = 0
    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))

    # 3) Reemplazar por completo el póster de Valle del Fin (x=510..832, y=1016..1468) + mini logo ON RAD4R (y=1450..1474)
    # Hacer el parche 40px más ancho en los 4 lados para que el borde interior quede 100% opaco FUERA del póster y del logo.
    back_hem = src.crop((470, 1510, 860, 1595)).convert("RGB")
    h_avg = avg_rgb(back_hem)
    pw, ph = 428, 560  # abs x=456..884, y=972..1532
    px0, py0 = 456 - x0, 972 - y0
    patch = make_clean_cotton_tile(src, pw, ph, h_avg)

    pmask = Image.new("L", (pw, ph), 0)
    # Rectángulo interior (26,26 .. pw-26,ph-26) cubre x=482..858, y=998..1506; con feather 14px queda 100% opaco desde x=496..844, y=1012..1492!
    ImageDraw.Draw(pmask).rounded_rectangle((22, 22, pw - 22, ph - 22), radius=34, fill=255)
    pmask = pmask.filter(ImageFilter.GaussianBlur(10))
    crop.paste(patch, (px0, py0), pmask)

    # Limpiar posible residuo del borde superior del cuello trasero (tab x=630..695, y=880..888)
    seam_strip = crop.crop((cx_local - 10, 884 - y0, cx_local + 10, 1005 - y0)).filter(ImageFilter.GaussianBlur(1.4))
    crop.paste(seam_strip, (cx_local - 10, 884 - y0))

    # 4) Guardar camiseta maestra ESPALDA en escala de grises RGBA
    back_gray = rgb_to_cotton_gray(crop, target_mid=148.0, src_mid=float(sum(h_avg) / 3.0))
    back_rgba = Image.merge("RGBA", (back_gray, back_gray, back_gray, alpha))
    bbox = back_rgba.getbbox()
    pad = 12
    bx0, by0, bx1, by1 = max(0, bbox[0] - pad), max(0, bbox[1] - pad), min(cw, bbox[2] + pad), min(ch, bbox[3] + pad)
    back_rgba = back_rgba.crop((bx0, by0, bx1, by1))
    back_rgba.save(out_back, "PNG", optimize=True)
    print(f"OK {out_back.name} ({back_rgba.size}) -> {out_back.stat().st_size // 1024} KB")

    # 5) Crear camiseta maestra FRENTE a partir de BACK + cuello delantero escotado REAL de flat_01 (upper-left)
    front_crop = crop.copy()
    front_alpha = alpha.copy()

    fc_x0, fc_y0, fc_x1, fc_y1 = 314, 294, 550, 424  # 236 x 130 cuello escotado real
    fcollar_orig = src.crop((fc_x0, fc_y0, fc_x1, fc_y1)).convert("RGB")
    fcollar_rgb = fcollar_orig.copy()
    fc_avg = avg_rgb(fcollar_rgb.crop((60, 96, 176, 126)))
    fsh = [int(round(h_avg[i] - fc_avg[i])) for i in range(3)]
    fcp = fcollar_rgb.load()
    for y in range(fcollar_rgb.height):
        for x in range(fcollar_rgb.width):
            r, g, b = fcp[x, y]
            fcp[x, y] = (
                max(0, min(255, r + fsh[0])),
                max(0, min(255, g + fsh[1])),
                max(0, min(255, b + fsh[2])),
            )

    fcmask = Image.new("L", fcollar_rgb.size, 0)
    ImageDraw.Draw(fcmask).ellipse((6, -16, fcollar_rgb.width - 6, fcollar_rgb.height - 6), fill=255)
    fcmask = fcmask.filter(ImageFilter.GaussianBlur(10))

    f_edge_alpha = Image.new("L", fcollar_rgb.size, 0)
    fe_px = f_edge_alpha.load()
    fco_px = fcollar_orig.load()
    for y in range(fcollar_rgb.height):
        for x in range(fcollar_rgb.width):
            r, g, b = fco_px[x, y]
            if (b - r) > 15 and b > 90:
                fe_px[x, y] = 255
    fq = deque()
    fbg = Image.new("L", fcollar_rgb.size, 0)
    fbp = fbg.load()
    for x in range(fcollar_rgb.width):
        if fe_px[x, 0] == 0:
            fbp[x, 0] = 255
            fq.append((x, 0))
    while fq:
        qx, qy = fq.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = qx + dx, qy + dy
            if 0 <= nx < fcollar_rgb.width and 0 <= ny < fcollar_rgb.height and fbp[nx, ny] == 0 and fe_px[nx, ny] == 0:
                fbp[nx, ny] = 255
                fq.append((nx, ny))
    for y in range(fcollar_rgb.height):
        for x in range(fcollar_rgb.width):
            fe_px[x, y] = 0 if fbp[x, y] == 255 else 255
    f_edge_alpha = f_edge_alpha.filter(ImageFilter.GaussianBlur(0.8))

    dest_x = cx_local - fcollar_rgb.width // 2
    dest_y = 876 - y0
    front_crop.paste(fcollar_rgb, (dest_x, dest_y), fcmask)
    fa_px = front_alpha.load()
    fea_px = f_edge_alpha.load()
    for ly in range(0, 48):
        dy = dest_y + ly
        if not (0 <= dy < ch):
            continue
        for lx in range(18, fcollar_rgb.width - 18):
            dx = dest_x + lx
            if not (0 <= dx < cw):
                continue
            fa_px[dx, dy] = min(fa_px[dx, dy], fea_px[lx, ly]) if ly < 22 else max(fa_px[dx, dy], fea_px[lx, ly])

    front_gray = rgb_to_cotton_gray(front_crop, target_mid=148.0, src_mid=float(sum(h_avg) / 3.0))
    front_rgba = Image.merge("RGBA", (front_gray, front_gray, front_gray, front_alpha))
    front_rgba = front_rgba.crop((bx0, by0, bx1, by1))
    front_rgba.save(out_front, "PNG", optimize=True)
    print(f"OK {out_front.name} ({front_rgba.size}) -> {out_front.stat().st_size // 1024} KB")


def main():
    src = Image.open(SRC).convert("RGB")
    build_concrete_bg(src, OUT_DIR / "flatlay_bg_concrete_9x16.jpg")
    build_shirt_back_and_front(
        src,
        OUT_DIR / "flatlay_shirt_back_blank.png",
        OUT_DIR / "flatlay_shirt_front_blank.png",
    )


if __name__ == "__main__":
    main()
