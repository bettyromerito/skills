#!/usr/bin/env python3
"""Reparte el guion en escenas con sus tiempos.
Uso:
  timing.py --script guion.txt --out timing.json [--audio voz.mp3] [--hold-end 1.0]
El guion tiene una frase por línea (una escena por frase).
Con audio: mide con ffprobe y ffmpeg silencedetect y corta en las pausas.
Sin audio: 150 palabras por minuto (0,4 s por palabra), video mudo.
Ninguna escena dura menos de 1,5 s.
"""
import argparse, json, re, subprocess

MIN = 1.5
WPS = 150 / 60.0

def words(s): return len(re.findall(r"\S+", s))

def probe(audio):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", audio], capture_output=True, text=True)
    return float(r.stdout.strip())

def silences(audio, noise="-32dB", d=0.18):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", audio, "-af", f"silencedetect=noise={noise}:d={d}", "-f", "null", "-"], capture_output=True, text=True)
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    return [(a, b) for a, b in zip(st, en)]

def enforce_min(bounds, total):
    # bounds = tiempos de corte intermedios, ordenados. Empuja los que dejen escenas < MIN.
    out, prev = [], 0.0
    for i, b in enumerate(bounds):
        b = max(b, prev + MIN)
        remaining = len(bounds) - i
        b = min(b, total - MIN * remaining)
        out.append(b); prev = b
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--script", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--audio"); ap.add_argument("--hold-end", type=float, default=0.0)
    a = ap.parse_args()
    sents = [l.strip() for l in open(a.script, encoding="utf-8") if l.strip()]
    n = len(sents); wc = [max(1, words(s)) for s in sents]; mode = "audio" if a.audio else "script"
    if a.audio:
        total = probe(a.audio); sil = silences(a.audio)
        # inicio real de la voz: fin de un silencio que arranca en 0
        lead = sil[0][1] if sil and sil[0][0] < 0.05 else 0.0
        cands = [(s + e) / 2 for s, e in sil if s > 0.05 and e < total - 0.05]
        cum = [sum(wc[: i + 1]) / sum(wc) for i in range(n - 1)]
        span = total - lead; targets = [lead + c * span for c in cum]; cuts, used = [], set()
        for t in targets:
            best = min(((abs(c - t), k) for k, c in enumerate(cands) if k not in used and (not cuts or c > cuts[-1] + 0.2)), default=None)
            if best and best[0] < span * 0.12: used.add(best[1]); cuts.append(cands[best[1]])
            else: cuts.append(t)
        cuts = enforce_min(sorted(cuts), total); edges = [0.0] + cuts + [total]
        note = f"audio {total:.2f}s, {len(sil)} pausas detectadas"
    else:
        durs = [max(MIN, w / WPS) for w in wc]; edges = [0.0]
        for d in durs: edges.append(edges[-1] + d)
        note = "sin audio: 150 palabras por minuto, video mudo"
    if a.hold_end > 0: edges[-1] += a.hold_end
    scenes = [{"id": i + 1, "sentence": sents[i], "start": round(edges[i], 3), "dur": round(edges[i + 1] - edges[i], 3), "words": wc[i]} for i in range(n)]
    json.dump({"mode": mode, "total": round(edges[-1], 3), "note": note, "audio": a.audio, "scenes": scenes}, open(a.out, "w"), ensure_ascii=False, indent=1)
    print(note); [print(f"  {s['id']:>2}. {s['start']:6.2f}–{s['start']+s['dur']:6.2f}  ({s['dur']:.2f}s)  {s['sentence'][:60]}") for s in scenes]

if __name__ == "__main__": main()
