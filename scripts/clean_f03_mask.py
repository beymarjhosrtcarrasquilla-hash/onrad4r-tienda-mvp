#!/usr/bin/env python3
"""Regenera assets/mannequins/f03_ao.png completamente limpio desde la geometría 3D real de f03.bin.
Elimina manchas magenta (zapatos) y amarillas (pantalón) aisladas y evita sangrado bilineal hacia piel.
Puro Python + struct + Pillow (cero numpy).
"""

import json
import struct
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
MAN_DIR = ROOT / "assets" / "mannequins"


def main():
    meta = json.loads((MAN_DIR / "f03.json").read_text(encoding="utf-8"))
    buf = (MAN_DIR / "f03.bin").read_bytes()
    orig_path = MAN_DIR / "f03_ao.png"
    orig_im = Image.open(orig_path).convert("RGB")
    W, H = orig_im.size
    orig_px = orig_im.load()

    V = meta["verts"]
    sc = meta["posScale"]
    p = struct.unpack_from(f"<{V * 3}h", buf, meta["posOffset"])
    u = struct.unpack_from(f"<{V * 2}H", buf, meta["uvOffset"])
    idx = struct.unpack_from(f"<{meta['indices']}H", buf, meta["idxOffset"])

    skin_mask = Image.new("L", (W, H), 0)
    pant_mask = Image.new("L", (W, H), 0)
    shoe_mask = Image.new("L", (W, H), 0)

    d_skin = ImageDraw.Draw(skin_mask)
    d_pant = ImageDraw.Draw(pant_mask)
    d_shoe = ImageDraw.Draw(shoe_mask)

    for t in range(0, len(idx), 3):
        a, b, c = idx[t], idx[t + 1], idx[t + 2]
        cx = (p[a * 3] + p[b * 3] + p[c * 3]) / (3.0 * sc)
        cy = (p[a * 3 + 1] + p[b * 3 + 1] + p[c * 3 + 1]) / (3.0 * sc)

        pts = [
            (u[k * 2] / 65535.0 * (W - 1), u[k * 2 + 1] / 65535.0 * (H - 1))
            for k in (a, b, c)
        ]
        cu = sum(pt[0] for pt in pts) / 3.0
        cv = sum(pt[1] for pt in pts) / 3.0
        ox = min(W - 1, max(0, int(round(cu))))
        oy = min(H - 1, max(0, int(round(cv))))
        _, og, ob = orig_px[ox, oy]

        # Clasificación estricta por geometría 3D + refinamiento solo en bordes legítimos
        is_shoe = (cy < -0.904) or (cy < -0.895 and ob > 128 and abs(cx) < 0.16)
        is_pant = (not is_shoe) and (abs(cx) < 0.158) and (
            (-0.904 <= cy <= -0.194) or (-0.915 < cy < -0.185 and og > 128)
        )

        if is_shoe:
            d_shoe.polygon(pts, fill=255)
        elif is_pant:
            d_pant.polygon(pts, fill=255)
        else:
            d_skin.polygon(pts, fill=255)

    # Dilatar ligeramente pantalón y zapatos SOLO sobre fondo vacío, protegiendo 2px alrededor de la piel
    skin_safe = skin_mask.filter(ImageFilter.MaxFilter(5))
    pant_dil = pant_mask.filter(ImageFilter.MaxFilter(3))
    shoe_dil = shoe_mask.filter(ImageFilter.MaxFilter(3))

    out = Image.new("RGB", (W, H), (242, 0, 0))
    out_px = out.load()
    sk_px = skin_mask.load()
    sf_px = skin_safe.load()
    pa_px = pant_mask.load()
    pd_px = pant_dil.load()
    sh_px = shoe_mask.load()
    sd_px = shoe_dil.load()

    for y in range(H):
        for x in range(W):
            if sk_px[x, y] > 0:
                out_px[x, y] = (242, 0, 0)
            elif sh_px[x, y] > 0:
                out_px[x, y] = (242, 0, 255)
            elif pa_px[x, y] > 0:
                out_px[x, y] = (242, 255, 0)
            elif sf_px[x, y] == 0:
                if sd_px[x, y] > 0:
                    out_px[x, y] = (242, 0, 255)
                elif pd_px[x, y] > 0:
                    out_px[x, y] = (242, 255, 0)

    out.save(orig_path, "PNG", optimize=True)

    # Verificación estricta sobre el PNG final
    chk = Image.open(orig_path).convert("RGB")
    cp = chk.load()
    skin_bad = 0
    leg_blue_bad = 0
    shoe_total = 0
    shoe_ok = 0

    for t in range(0, len(idx), 3):
        a, b, c = idx[t], idx[t + 1], idx[t + 2]
        cx = (p[a * 3] + p[b * 3] + p[c * 3]) / (3.0 * sc)
        cy = (p[a * 3 + 1] + p[b * 3 + 1] + p[c * 3 + 1]) / (3.0 * sc)
        cu = (u[a * 2] + u[b * 2] + u[c * 2]) / (3.0 * 65535.0)
        cv = (u[a * 2 + 1] + u[b * 2 + 1] + u[c * 2 + 1]) / (3.0 * 65535.0)
        ix = min(W - 1, max(0, int(cu * (W - 1))))
        iy = min(H - 1, max(0, int(cv * (H - 1))))

        is_vis_skin = (cy > 0.22) or (cy > 0.14 and abs(cx) < 0.08) or (cy > -0.45 and abs(cx) > 0.165)
        if is_vis_skin:
            hit = False
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    _, g, bl = cp[min(W - 1, max(0, ix + dx)), min(H - 1, max(0, iy + dy))]
                    if g > 10 or bl > 10:
                        hit = True
            if hit:
                skin_bad += 1
        elif -0.88 < cy < -0.25 and abs(cx) < 0.155:
            _, _, bl = cp[ix, iy]
            if bl > 10:
                leg_blue_bad += 1
        elif cy < -0.91:
            shoe_total += 1
            _, _, bl = cp[ix, iy]
            if bl > 200:
                shoe_ok += 1

    pct = (shoe_ok * 100.0 / shoe_total) if shoe_total else 0.0
    print(f"OK f03_ao.png regenerado ({W}x{H}, {orig_path.stat().st_size} bytes)")
    print(f"  skin_tris con G>10 o B>10 (±1px): {skin_bad}")
    print(f"  legs_pants con B>10: {leg_blue_bad}")
    print(f"  shoes (cy<-0.91) con B>200: {shoe_ok}/{shoe_total} ({pct:.2f}%)")


if __name__ == "__main__":
    main()
