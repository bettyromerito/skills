#!/usr/bin/env python3
"""Renderiza escenas del spec a clips MP4 (un clip por escena).
Uso:
  render.py --spec spec.json --out PROYECTO [--scenes 5,6] [--scale 1.0]
  render.py --spec spec.json --out PROYECTO --report      (solo informe de texto + cues)
Cada escena se guarda como PROYECTO/clips/scene_05_v1.mp4, v2, v3... sin sobrescribir.
"""
import argparse, base64, json, os, re, subprocess, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
FONTS = ["700 20px MG-Outfit", "400 20px MG-OutfitR", "700 20px MG-InstrSans", "italic 400 20px MG-InstrSerifI", "700 20px MG-WorkSans", "700 20px MG-Bricolage", "600 20px MG-Fredoka", "400 20px MG-Luckiest"]

def dims(fmt, scale):
    W, H = (1080, 1920) if fmt == "9:16" else (1920, 1080)
    ev = lambda v: max(2, int(round(v * scale / 2)) * 2)
    return ev(W), ev(H)

def latest_version(clips, sid):
    vs = [int(m.group(1)) for f in clips.glob(f"scene_{sid:02d}_v*.mp4") if (m := re.search(r"_v(\d+)\.mp4$", f.name))]
    return max(vs) if vs else 0

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--scenes", default=""); ap.add_argument("--scale", type=float, default=1.0)
    ap.add_argument("--report", action="store_true")
    a = ap.parse_args()
    spec = json.load(open(a.spec)); out = Path(a.out); clips = out / "clips"; clips.mkdir(parents=True, exist_ok=True)
    spec["W"], spec["H"] = dims(spec.get("format", "9:16"), a.scale); fps = spec.get("fps", 30)
    want = {int(x) for x in a.scenes.split(",") if x.strip()}
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--allow-file-access-from-files", "--disable-web-security"])
        pg = b.new_page(viewport={"width": 400, "height": 400}); pg.goto((HERE / "engine.html").as_uri())
        for f in FONTS: pg.evaluate("f => document.fonts.load(f)", f)
        pg.evaluate("() => document.fonts.ready")
        pg.evaluate("s => MG.init(s)", spec)
        if a.report:
            json.dump(pg.evaluate("() => MG.report()"), open(out / "report.json", "w"), ensure_ascii=False, indent=1)
            json.dump(pg.evaluate("() => MG.cues()"), open(out / "cues.json", "w"), ensure_ascii=False, indent=1)
            print("report.json y cues.json listos"); b.close(); return
        for i, sc in enumerate(spec["scenes"]):
            if want and sc["id"] not in want: continue
            v = latest_version(clips, sc["id"]) + 1; dst = clips / f"scene_{sc['id']:02d}_v{v}.mp4"; n = max(1, round(sc["dur"] * fps))
            ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(fps), "-c:v", "png", "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-r", str(fps), "-movflags", "+faststart", str(dst)], stdin=subprocess.PIPE)
            for k in range(n):
                pg.evaluate("([i, t]) => MG.renderScene(i, t)", [i, k / fps])
                data = pg.evaluate("() => MG.canvas.toDataURL('image/png')")
                ff.stdin.write(base64.b64decode(data.split(",", 1)[1]))
            ff.stdin.close(); ff.wait(); print(f"escena {sc['id']:>2} → {dst.name} ({n} fotogramas)", flush=True)
        json.dump(pg.evaluate("() => MG.report()"), open(out / "report.json", "w"), ensure_ascii=False, indent=1)
        json.dump(pg.evaluate("() => MG.cues()"), open(out / "cues.json", "w"), ensure_ascii=False, indent=1)
        b.close()

if __name__ == "__main__": main()
