#!/usr/bin/env python3
"""Une los tiempos (timing.json) con el diseño de cada escena (scenes.json) y crea spec.json.
scenes.json = lista (una entrada por escena, en orden) con: text (lista de líneas), key, visual,
  y opcionales: icons, labels, value {to,label,prefix,suffix}, bars [{v,label}], visualText, hero, fullFrame.
Uso: make_spec.py --timing timing.json --scenes scenes.json --style bento-grid [--format 9:16] [--colors '{"accent":"#FF0000"}'] [--no-exit-end] --out spec.json
"""
import argparse, json
ap = argparse.ArgumentParser()
ap.add_argument("--timing", required=True); ap.add_argument("--scenes", required=True); ap.add_argument("--style", required=True)
ap.add_argument("--format", default="9:16"); ap.add_argument("--colors", default="{}"); ap.add_argument("--no-exit-end", action="store_true"); ap.add_argument("--out", required=True)
a = ap.parse_args(); t = json.load(open(a.timing)); d = json.load(open(a.scenes))
if len(d) != len(t["scenes"]): raise SystemExit(f"scenes.json tiene {len(d)} escenas y el guion {len(t['scenes'])}. Deben coincidir.")
sc = []
for tm, ds in zip(t["scenes"], d):
    s = dict(ds); s.update(id=tm["id"], start=tm["start"], dur=tm["dur"], sentence=tm["sentence"]); sc.append(s)
json.dump({"style": a.style, "format": a.format, "fps": 30, "colors": json.loads(a.colors), "noExitEnd": a.no_exit_end, "audio": t.get("audio"), "scenes": sc}, open(a.out, "w"), ensure_ascii=False, indent=1)
print("spec.json listo:", len(sc), "escenas,", round(t["total"], 2), "s")
