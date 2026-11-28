#!/usr/bin/env python3
"""Hoja de contacto con las hojas de personaje disponibles (las de serie y, si se indica, packs subidos), con su id.
Uso: hoja_de_opciones.py --out hoja_personajes.png [--extra CARPETA_CON_PACKS]
"""
import argparse, re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent

def items(folder, base):
    out = []
    for p in sorted(Path(folder).rglob("*.md")):
        if p.name.startswith("_"): continue
        t = p.read_text(encoding="utf-8"); m = re.match(r"---\n(.*?)\n---", t, re.S)
        if not m or "tipo: personaje" not in m.group(1): continue
        d = dict((k.strip(), v.split("#")[0].strip()) for k, v in (l.split(":", 1) for l in m.group(1).splitlines() if ":" in l and not l.startswith(" ")))
        img = d.get("imagen")
        if img:
            for cand in ((base / img), (p.parent / img)):
                if cand.exists(): out.append((d.get("id", p.stem), d.get("nombre", ""), cand)); break
    return out

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--extra"); a = ap.parse_args()
    its = items(ROOT / "references" / "personajes", ROOT) + (items(a.extra, Path(a.extra)) if a.extra else [])
    if not its: raise SystemExit("No hay personajes con imagen")
    cols = 2; cw, ch, pad = 720, 480, 40; rows = -(-len(its) // cols); S = Image.new("RGB", (cols * cw, rows * (ch + pad)), "#1b1b1b"); d = ImageDraw.Draw(S)
    try: f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
    except Exception: f = None
    for i, (id_, nombre, path) in enumerate(its):
        x, y = (i % cols) * cw, (i // cols) * (ch + pad); S.paste(Image.open(path).convert("RGB").resize((cw, ch)), (x, y + pad)); d.text((x + 10, y + 8), f"{i + 1}. {id_}", fill="white", font=f)
    S.save(a.out); print(a.out)

if __name__ == "__main__": main()
