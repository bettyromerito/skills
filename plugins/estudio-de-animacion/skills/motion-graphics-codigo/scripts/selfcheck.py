#!/usr/bin/env python3
"""Autochequeo: texto en pantalla vs guion, zona segura, palabras por línea y fotograma central de cada escena.
Uso: selfcheck.py --project DIR --spec spec.json   (antes: render.py ya escribió report.json)
Escribe PROYECTO/selfcheck.md y PROYECTO/contact_sheet.png. Después MIRA la hoja de contacto con Read.
"""
import argparse, json, re, subprocess, sys, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from contact_sheet import sheet

def clean(s): return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn")
def words(s): return [t for t in re.sub(r"[^a-z0-9ñ\s]", " ", clean(s)).split() if t]

def latest(clips, sid):
    best = (0, None)
    for f in clips.glob(f"scene_{sid:02d}_v*.mp4"):
        m = re.search(r"_v(\d+)\.mp4$", f.name)
        if m and int(m.group(1)) > best[0]: best = (int(m.group(1)), f)
    return best[1]

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--project", required=True); ap.add_argument("--spec", required=True); a = ap.parse_args()
    P = Path(a.project); spec = json.load(open(a.spec)); rep = {r["id"]: r for r in json.load(open(P / "report.json"))}; probs, notes = [], []; frames, labels = [], []
    (P / "frames").mkdir(exist_ok=True)
    for sc in spec["scenes"]:
        sid = sc["id"]; script = set(words(sc.get("sentence", ""))); r = rep.get(sid, {}); shown = list(sc["text"] if isinstance(sc["text"], list) else sc["text"].split("\n")) + list(sc.get("labels", [])) + ([sc["visualText"]] if sc.get("visualText") else []) + ([sc["value"]["label"]] if sc.get("value", {}).get("label") else [])
        extra = [w for w in words(" ".join(shown)) if w not in script]
        if extra and not sc.get("allowExtra"): probs.append(f"Escena {sid}: palabras en pantalla que no están en el guion: {', '.join(sorted(set(extra)))}")
        if sc.get("key") and not all(w in words(" ".join(sc["text"])) for w in words(sc["key"])): probs.append(f"Escena {sid}: la palabra clave «{sc['key']}» no aparece en el texto de la escena")
        if r.get("maxWordsPerLine", 0) > 6: probs.append(f"Escena {sid}: más de 6 palabras en una línea")
        if r.get("outsideSafe"): probs.append(f"Escena {sid}: {r['outsideSafe']} palabra(s) fuera de la zona segura")
        if sc["dur"] < 1.5: probs.append(f"Escena {sid}: dura {sc['dur']:.2f}s (mínimo 1,5 s)")
        f = latest(P / "clips", sid)
        if f:
            png = P / "frames" / f"scene_{sid:02d}_mid.png"; subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{min(max(1.5, sc['dur'] * 0.6), sc['dur'] - 0.5):.2f}", "-i", str(f), "-frames:v", "1", str(png)], check=True)
            frames.append(str(png)); labels.append(f"escena {sid} · {f.stem.split('_')[-1]} · {r.get('fontSize', '?')}px")
        else: probs.append(f"Escena {sid}: sin clip")
    if frames: sheet(frames, labels, str(P / "contact_sheet.png"), cols=4)
    md = ["# Autochequeo", ""] + ([f"- ⚠ {p}" for p in probs] if probs else ["- Texto, zona segura y palabras por línea: todo en orden."]) + ["", "Falta el paso visual: abre contact_sheet.png y busca texto cortado, solapado o mal escrito."]
    (P / "selfcheck.md").write_text("\n".join(md), encoding="utf-8"); print("\n".join(md))
    sys.exit(1 if probs else 0)

if __name__ == "__main__": main()
