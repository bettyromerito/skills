#!/usr/bin/env python3
"""
Comprobación del entorno. Se usa sola o la importan los otros scripts.

    python3 entorno.py      → revisa e instala lo que falte, y dice si todo está listo

Necesita: Pillow, numpy y ffmpeg. Si falta alguno, intenta instalarlo con pip.
Si no hay ffmpeg en el sistema, usa el que trae el paquete imageio-ffmpeg.
"""
import importlib
import re
import shutil
import subprocess
import sys

PAQUETES = {"PIL": "Pillow", "numpy": "numpy"}


def _pip(paquete):
    intentos = [
        [sys.executable, "-m", "pip", "install", "-q", paquete, "--break-system-packages"],
        [sys.executable, "-m", "pip", "install", "-q", paquete],
        [sys.executable, "-m", "pip", "install", "-q", "--user", paquete],
    ]
    for cmd in intentos:
        if subprocess.run(cmd, capture_output=True).returncode == 0:
            importlib.invalidate_caches()
            return True
    return False


def asegurar_paquetes():
    faltan = []
    for modulo, paquete in PAQUETES.items():
        try:
            importlib.import_module(modulo)
        except ImportError:
            print(f"Instalando {paquete}...", file=sys.stderr)
            if not _pip(paquete):
                faltan.append(paquete)
                continue
            try:
                importlib.import_module(modulo)
            except ImportError:
                faltan.append(paquete)
    return faltan


_FFMPEG = None


def ffmpeg():
    """Ruta al ejecutable de ffmpeg (del sistema o de imageio-ffmpeg)."""
    global _FFMPEG
    if _FFMPEG:
        return _FFMPEG
    ruta = shutil.which("ffmpeg")
    if not ruta:
        try:
            import imageio_ffmpeg  # noqa: F401
        except ImportError:
            print("No hay ffmpeg en el sistema; instalando imageio-ffmpeg...", file=sys.stderr)
            _pip("imageio-ffmpeg")
        try:
            import imageio_ffmpeg
            ruta = imageio_ffmpeg.get_ffmpeg_exe()
        except Exception:
            ruta = None
    if not ruta:
        sys.exit("ERROR_ENTORNO: no hay ffmpeg y no se pudo instalar. "
                 "Este Claude no puede montar video; sigue con el camino de prompts.")
    _FFMPEG = ruta
    return ruta


def _info(ruta):
    r = subprocess.run([ffmpeg(), "-hide_banner", "-i", ruta], capture_output=True, text=True)
    return r.stderr


def duracion(ruta):
    m = re.search(r"Duration: (\d+):(\d+):(\d+(?:\.\d+)?)", _info(ruta))
    if not m:
        return 0.0
    h, mi, s = m.groups()
    return int(h) * 3600 + int(mi) * 60 + float(s)


def tiene_audio(ruta):
    return bool(re.search(r"Stream #\S+.*Audio:", _info(ruta)))


def preparar():
    """Deja todo listo o termina con un mensaje claro."""
    faltan = asegurar_paquetes()
    if faltan:
        sys.exit("ERROR_ENTORNO: faltan " + ", ".join(faltan) + " y no se pudieron instalar. "
                 "Este Claude no puede dibujar el video; sigue con el camino de prompts.")
    ffmpeg()


if __name__ == "__main__":
    preparar()
    print(f"Entorno listo. ffmpeg: {ffmpeg()}")
