#!/usr/bin/env python3
"""
Une los clips de un proyecto en un solo MP4, en orden, y opcionalmente le pone
la locución grabada aparte y una música de fondo bajita.

Uso:
    python3 ensamblar.py salida.mp4 clip1.mp4 clip2.mp4 ... [--formato 16:9]
                         [--voz voz.mp3] [--musica musica.mp3] [--volumen-musica 0.12]
                         [--quitar-audio-clips]

- Los clips se ordenan tal como se pasan (usa nombres con número: SEG_01, SEG_02...).
- Todos se normalizan al mismo tamaño, 30 fps y formato, aunque vengan distintos.
- Si los clips traen narración nativa y no pasas --voz, se conserva su audio.
- Con --voz, el audio de los clips se baja (o se quita con --quitar-audio-clips)
  y la locución manda.
"""
import argparse
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from entorno import duracion, ffmpeg, tiene_audio  # noqa: E402

FORMATOS = {"16:9": (1920, 1080), "9:16": (1080, 1920), "1:1": (1080, 1080)}


def correr(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("ffmpeg falló:\n" + r.stderr[-1500:])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("salida")
    ap.add_argument("clips", nargs="+")
    ap.add_argument("--formato", default="16:9", choices=FORMATOS)
    ap.add_argument("--voz")
    ap.add_argument("--musica")
    ap.add_argument("--volumen-musica", type=float, default=0.12)
    ap.add_argument("--quitar-audio-clips", action="store_true")
    a = ap.parse_args()

    for c in a.clips + [x for x in (a.voz, a.musica) if x]:
        if not os.path.exists(c):
            sys.exit(f"No encuentro el archivo: {c}")

    W, H = FORMATOS[a.formato]
    tmpdir = tempfile.mkdtemp(prefix="ensamblar_")
    normalizados = []
    for i, c in enumerate(a.clips, 1):
        out = os.path.join(tmpdir, f"n{i:03d}.mp4")
        vf = (f"scale={W}:{H}:force_original_aspect_ratio=decrease,"
              f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=black,setsar=1,fps=30")
        cmd = [ffmpeg(), "-y", "-i", c]
        if not tiene_audio(c):
            cmd += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-shortest"]
        cmd += ["-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-ac", "2", out]
        correr(cmd)
        normalizados.append(out)
        print(f"clip {i}/{len(a.clips)} normalizado ({duracion(out):.1f} s)", file=sys.stderr)

    lista = os.path.join(tmpdir, "lista.txt")
    with open(lista, "w") as fh:
        for n in normalizados:
            fh.write(f"file '{n}'\n")
    unido = os.path.join(tmpdir, "unido.mp4")
    correr([ffmpeg(), "-y", "-f", "concat", "-safe", "0", "-i", lista, "-c", "copy", unido])
    total = duracion(unido)

    if not a.voz and not a.musica:
        os.replace(unido, a.salida)
    else:
        entradas = ["-i", unido]
        mezcla, etiquetas = [], []
        idx = 1
        vol_clips = 0.0 if (a.quitar_audio_clips or a.voz) else 1.0
        if a.voz and not a.quitar_audio_clips:
            vol_clips = 0.25  # efectos de los clips por debajo de la voz
        if vol_clips > 0:
            mezcla.append(f"[0:a]volume={vol_clips}[c]")
            etiquetas.append("[c]")
        if a.voz:
            entradas += ["-i", a.voz]
            mezcla.append(f"[{idx}:a]volume=1.0[v]")
            etiquetas.append("[v]")
            idx += 1
        if a.musica:
            entradas += ["-stream_loop", "-1", "-i", a.musica]
            mezcla.append(f"[{idx}:a]volume={a.volumen_musica}[m]")
            etiquetas.append("[m]")
        mezcla.append(f"{''.join(etiquetas)}amix=inputs={len(etiquetas)}:duration=first:normalize=0[a]")
        correr([ffmpeg(), "-y", *entradas, "-filter_complex", ";".join(mezcla),
                "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                "-t", f"{total:.3f}", a.salida])
        if a.voz:
            dv = duracion(a.voz)
            if abs(dv - total) > 1.0:
                print(f"Ojo: la voz dura {dv:.1f} s y el video {total:.1f} s. "
                      "Revisa que no falte ni sobre ningún clip.", file=sys.stderr)

    print(f"Listo: {a.salida} ({duracion(a.salida):.1f} s, {W}x{H}, {len(a.clips)} clips)")


if __name__ == "__main__":
    main()
