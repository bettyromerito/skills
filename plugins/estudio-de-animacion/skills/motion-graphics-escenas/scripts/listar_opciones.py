#!/usr/bin/env python3
"""Lista los fondos y personajes disponibles leyendo la cabecera de cada archivo.
Añadir un archivo en references/fondos/ o references/personajes/ añade una opción nueva, sin tocar nada más.
Uso: listar_opciones.py [--tipo fondo|personaje|todo] [--extra CARPETA_CON_PACKS_SUBIDOS]
"""
import argparse, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent

def head(p):
    t = p.read_text(encoding="utf-8"); m = re.match(r"---\n(.*?)\n---", t, re.S)
    d = {}
    if m:
        for line in m.group(1).splitlines():
            if ":" in line and not line.startswith(" "):
                k, v = line.split(":", 1); v = v.split("#")[0].strip(); d[k.strip()] = v
    return d

def scan(folder, label, origin):
    rows = []
    for p in sorted(Path(folder).rglob("*.md")):
        if p.name.startswith("_"): continue
        d = head(p)
        if d.get("tipo") != label: continue
        rows.append((d.get("id", p.stem), d.get("nombre", p.stem), d.get("descripcion", ""), d.get("ideal_para", ""), d.get("fondos_compatibles", d.get("personajes_compatibles", "")), origin, str(p)))
    return rows

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--tipo", default="todo"); ap.add_argument("--extra"); a = ap.parse_args()
    for label, folder, title in (("fondo", ROOT / "references" / "fondos", "FONDOS"), ("personaje", ROOT / "references" / "personajes", "PERSONAJES")):
        if a.tipo not in ("todo", label): continue
        rows = scan(folder, label, "de serie")
        if a.extra: rows += scan(a.extra, label, "pack propio")
        print(f"\n== {title} ({len(rows)}) ==")
        for i, (id_, nombre, desc, ideal, compat, origin, path) in enumerate(rows, 1):
            print(f"{i}. [{id_}] {nombre}  ({origin})\n   {desc}\n   ideal para: {ideal}\n   combina con: {compat}\n   archivo: {path}")

if __name__ == "__main__": main()
