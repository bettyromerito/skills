#!/usr/bin/env python3
"""Empaqueta un fondo o personaje propio como 'pack' reutilizable: carpeta con ficha.md + referencia.jpg y un ZIP.
La persona lo guarda y lo vuelve a subir en cualquier chat futuro; la skill lo carga como si fuera de serie.
Uso: empaquetar_pack.py --tipo personaje|fondo --ficha ficha.md [--imagen foto.png] --out CARPETA
La ficha debe empezar con la cabecera (tipo, id, nombre, descripcion) y traer un bloque LOCKED ... PROFILE en inglés.
"""
import argparse, re, shutil, zipfile
from pathlib import Path
from PIL import Image

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--tipo", required=True, choices=["fondo", "personaje"]); ap.add_argument("--ficha", required=True); ap.add_argument("--imagen"); ap.add_argument("--out", required=True); a = ap.parse_args()
    t = Path(a.ficha).read_text(encoding="utf-8"); m = re.match(r"---\n(.*?)\n---", t, re.S)
    if not m: raise SystemExit("La ficha no empieza con la cabecera --- ... ---")
    h = dict((k.strip(), v.split('#')[0].strip()) for k, v in (l.split(":", 1) for l in m.group(1).splitlines() if ":" in l and not l.startswith(" ")))
    for k in ("tipo", "id", "nombre", "descripcion"):
        if not h.get(k): raise SystemExit(f"Falta '{k}' en la cabecera de la ficha")
    if h["tipo"] != a.tipo: raise SystemExit(f"La cabecera dice tipo '{h['tipo']}' y pediste '{a.tipo}'")
    if not re.search(r"LOCKED (BACKGROUND|CHARACTER) PROFILE", t) or "```" not in t: raise SystemExit("Falta el bloque LOCKED ... PROFILE en inglés dentro de un bloque de código")
    slug = re.sub(r"[^a-z0-9-]+", "-", h["id"].lower()).strip("-"); d = Path(a.out) / f"pack-{a.tipo}-{slug}"; d.mkdir(parents=True, exist_ok=True)
    if a.imagen:
        im = Image.open(a.imagen).convert("RGB"); im.thumbnail((1536, 1536)); im.save(d / "referencia.jpg", quality=86, optimize=True)
        t = re.sub(r"^imagen:.*$", "", t, flags=re.M); t = t.replace("\n---\n", "\nimagen: referencia.jpg\n---\n", 1)
    (d / "ficha.md").write_text(t, encoding="utf-8")
    z = Path(a.out) / f"{d.name}.zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in d.iterdir(): zf.write(f, f"{d.name}/{f.name}")
    print("Pack listo:", d, "\nZIP:", z)

if __name__ == "__main__": main()
