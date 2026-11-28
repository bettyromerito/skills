#!/usr/bin/env python3
"""Hoja de contacto: junta imágenes con su etiqueta. Uso: contact_sheet.py --out hoja.png --cols 4 img1.png img2.png ..."""
import argparse
from PIL import Image, ImageDraw, ImageFont

def sheet(paths, labels, out, cols=4, cell=360):
    ims = [Image.open(p).convert("RGB") for p in paths]; r = ims[0].height / ims[0].width; cw, ch = cell, int(cell * r); rows = -(-len(ims) // cols); pad = 36
    S = Image.new("RGB", (cols * cw, rows * (ch + pad)), "#222"); d = ImageDraw.Draw(S)
    try: f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
    except Exception: f = None
    for i, im in enumerate(ims):
        x, y = (i % cols) * cw, (i // cols) * (ch + pad); S.paste(im.resize((cw, ch)), (x, y + pad)); d.text((x + 8, y + 6), labels[i], fill="white", font=f)
    S.save(out); return out

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--cols", type=int, default=4); ap.add_argument("imgs", nargs="+"); a = ap.parse_args()
    sheet(a.imgs, [p.split("/")[-1] for p in a.imgs], a.out, a.cols)
