#!/usr/bin/env python3
"""Muestra de 4 s de cada estilo con una frase de prueba + una hoja de contacto con todos.
Uso: make_samples.py --out DIR [--line "Tu primer fotograma|lo decide todo." --key todo] [--scale 0.5] [--styles a,b]
"""
import argparse, json, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
from contact_sheet import sheet
STYLES = ["youtube-clean", "editorial-collage", "dark-glass", "bento-grid", "neo-brutal", "doodle-pastel"]
ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--line", default="Tu primer fotograma|lo decide todo."); ap.add_argument("--key", default="todo"); ap.add_argument("--scale", type=float, default=0.5); ap.add_argument("--styles", default=",".join(STYLES)); ap.add_argument("--format", default="9:16")
a = ap.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True); pngs, labs = [], []
for st in a.styles.split(","):
    spec = {"style": st, "format": a.format, "fps": 30, "noExitEnd": True, "scenes": [{"id": 1, "start": 0, "dur": 4.0, "text": a.line.split("|"), "key": a.key, "visual": "auto", "sentence": a.line.replace("|", " ")}]}
    d = out / st; d.mkdir(exist_ok=True); json.dump(spec, open(d / "spec.json", "w"), ensure_ascii=False)
    subprocess.run([sys.executable, str(HERE / "render.py"), "--spec", str(d / "spec.json"), "--out", str(d), "--scale", str(a.scale)], check=True)
    mp4 = d / "clips" / "scene_01_v1.mp4"; shutil_target = out / f"muestra_{st}.mp4"; shutil_target.write_bytes(mp4.read_bytes())
    png = out / f"{st}.png"; subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "2.4", "-i", str(mp4), "-frames:v", "1", str(png)], check=True); pngs.append(str(png)); labs.append(st)
sheet(pngs, labs, str(out / "hoja_de_contacto.png"), cols=len(pngs)); print("Listo:", out / "hoja_de_contacto.png")
