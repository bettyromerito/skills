#!/usr/bin/env python3
"""Efectos de sonido sintéticos (numpy). Cinco sonidos, sin música, sin voz.
Uso:
  sfx.py --cues cues.json --total 12.5 --out sfx.wav     genera la pista de efectos
  sfx.py --demo DIR                                      un WAV de muestra por sonido
"""
import argparse, json, wave
import numpy as np

SR = 44100

def _env(n, attack, decay):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(attack, 1e-4)) * np.exp(-t / decay)

def whoosh():
    n = int(SR * 0.55); noise = np.random.default_rng(1).standard_normal(n); out = np.zeros(n); y = 0.0
    for i in range(n):
        f = 400 + 3600 * np.sin(np.pi * i / n) ** 2; a = 1 - np.exp(-2 * np.pi * f / SR); y += a * (noise[i] - y); out[i] = y
    env = np.sin(np.pi * np.arange(n) / n) ** 2
    return out / np.max(np.abs(out)) * env * 0.8

def click():
    n = int(SR * 0.06); t = np.arange(n) / SR; nz = np.random.default_rng(2).standard_normal(n)
    return (nz * 0.35 + np.sin(2 * np.pi * 2200 * t) * 0.6) * _env(n, 0.0005, 0.012)

def pop():
    n = int(SR * 0.16); t = np.arange(n) / SR; f = 900 * np.exp(-t * 14) + 180
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.001, 0.04) * 0.9

def impact():
    n = int(SR * 0.6); t = np.arange(n) / SR; f = 130 * np.exp(-t * 7) + 38
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.001, 0.16); nz = np.random.default_rng(3).standard_normal(n) * _env(n, 0.0005, 0.03) * 0.35
    return (body + nz) * 0.9

def ding():
    n = int(SR * 0.9); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 1318 * t) + 0.5 * np.sin(2 * np.pi * 1976 * t) + 0.25 * np.sin(2 * np.pi * 2637 * t)) * _env(n, 0.002, 0.22) * 0.45

SOUNDS = {"whoosh": whoosh, "click": click, "pop": pop, "impact": impact, "ding": ding}

def track(cues, total):
    buf = np.zeros(int(SR * (total + 1.0))); cache = {}
    for c in cues:
        s = cache.setdefault(c["type"], SOUNDS[c["type"]]()); i = int(c["t"] * SR); j = min(len(buf), i + len(s)); buf[i:j] += s[: j - i]
    buf = buf[: int(SR * total)]; m = np.max(np.abs(buf)) or 1.0
    return buf / m * 0.9

def write(path, x):
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--cues"); ap.add_argument("--total", type=float); ap.add_argument("--out"); ap.add_argument("--demo")
    a = ap.parse_args()
    if a.demo:
        import os; os.makedirs(a.demo, exist_ok=True)
        for k, f in SOUNDS.items(): write(os.path.join(a.demo, k + ".wav"), f() * 0.9)
        print("muestras en", a.demo)
    else:
        write(a.out, track(json.load(open(a.cues)), a.total)); print("pista de efectos:", a.out)
