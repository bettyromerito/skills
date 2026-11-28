#!/usr/bin/env python3
"""Une la última versión de cada escena, añade la voz (y, si se pide, los efectos) y escribe cues.md.
Uso: join.py --project DIR --spec spec.json [--audio voz.mp3] [--sfx]
Nunca sobrescribe: video_v1.mp4, video_v2.mp4...
"""
import argparse, json, re, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

def latest(clips, sid):
    best = (0, None)
    for f in clips.glob(f"scene_{sid:02d}_v*.mp4"):
        m = re.search(r"_v(\d+)\.mp4$", f.name)
        if m and int(m.group(1)) > best[0]: best = (int(m.group(1)), f)
    return best[1]

def run(cmd): subprocess.run(cmd, check=True, capture_output=True)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--project", required=True); ap.add_argument("--spec", required=True); ap.add_argument("--audio"); ap.add_argument("--sfx", action="store_true")
    a = ap.parse_args(); P = Path(a.project); clips = P / "clips"; spec = json.load(open(a.spec))
    files = []
    for sc in spec["scenes"]:
        f = latest(clips, sc["id"])
        if not f: raise SystemExit(f"Falta el clip de la escena {sc['id']}. Renderízala primero.")
        files.append(f.resolve())
    n = 1
    while (P / f"video_v{n}.mp4").exists(): n += 1
    lst = P / "_concat.txt"; lst.write_text("".join(f"file '{f}'\n" for f in files)); silent = P / "_silent.mp4"
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(silent)])
    total = sum(s["dur"] for s in spec["scenes"]); out = P / f"video_v{n}.mp4"
    cues = json.load(open(P / "cues.json")) if (P / "cues.json").exists() else []
    inputs = ["-i", str(silent)]; fc = []; maps = ["-map", "0:v"]; idx = 1; labels = []
    if a.audio: inputs += ["-i", a.audio]; fc.append(f"[{idx}:a]apad,volume=1.0[v]"); labels.append("[v]"); idx += 1
    if a.sfx:
        import sfx; sfx.write(str(P / "_sfx.wav"), sfx.track(cues, total)); inputs += ["-i", str(P / "_sfx.wav")]
        fc.append(f"[{idx}:a]volume={0.25 if a.audio else 0.8}[s]"); labels.append("[s]"); idx += 1
    if labels:
        fc.append("".join(labels) + (f"amix=inputs={len(labels)}:normalize=0:duration=longest[a]" if len(labels) > 1 else "anull[a]")); maps += ["-map", "[a]"]
        cmd = ["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(fc), *maps, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", str(out)]
    else: cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(silent), "-c", "copy", str(out)]
    run(cmd)
    for f in (lst, silent): f.unlink(missing_ok=True)
    def ts(t): return f"{int(t // 60):02d}:{t % 60:05.2f}"
    md = ["# Lista de efectos de sonido (cues)", "", "Claude no genera sonido de estudio: esta lista dice dónde poner cada efecto en tu editor. Nivel sugerido: -12 dB bajo la voz.", "", "| Tiempo | Efecto | Escena | Motivo |", "|---|---|---|---|"]
    md += [f"| {ts(c['t'])} | {c['type']} | {c['scene']} | {c['why']} |" for c in cues]
    md += ["", "Efectos incluidos en este video: " + ("sí (sintéticos, nivel -12 dB)" if a.sfx else "no (apagados por defecto)")]
    (P / "cues.md").write_text("\n".join(md), encoding="utf-8"); print(out, f"({total:.1f}s)", "· cues.md actualizado")

if __name__ == "__main__": main()
