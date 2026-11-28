#!/usr/bin/env python3
"""
Revisa e instala lo que necesita el Estudio de Animación.

    python3 revisar_equipo.py --revisar              → solo revisa y dice qué falta
    python3 revisar_equipo.py --instalar             → instala paquetes de Python y Chromium, y vuelve a revisar
    python3 revisar_equipo.py --instalar --con-voz   → además instala la voz gratis Kokoro (unos 350 MB)

Nunca usa sudo ni instala programas del sistema: esos comandos los sugiere en
"comandos_sistema" para que Claude los ejecute con permiso de la persona.
Funciona en Mac, Windows, Linux y el entorno de Claude web.
"""
import argparse
import importlib
import importlib.util
import json
import platform
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

SO = {"Darwin": "mac", "Windows": "windows", "Linux": "linux"}.get(platform.system(), "otro")
MARCA = Path.home() / ".estudio-de-animacion" / "listo.json"

# módulo de Python → paquete de pip
PAQUETES = {
    "numpy": "numpy",
    "PIL": "Pillow",
    "scipy": "scipy",
    "imageio": "imageio",
    "imageio_ffmpeg": "imageio-ffmpeg",
    "playwright": "playwright",
    "cairo": "pycairo",
}

# qué necesita cada opción del menú del estudio
OPCIONES = {
    1: {"nombre": "Stickman ¿Qué pasaría si...?", "py": ["numpy", "PIL"], "ffmpeg": "cualquiera", "chromium": False},
    2: {"nombre": "Historia cinemática de stickman", "py": ["numpy", "PIL", "scipy"], "ffmpeg": "cualquiera", "chromium": True},
    3: {"nombre": "Stickman VS", "py": ["numpy", "PIL", "cairo"], "ffmpeg": "sistema", "chromium": False},
    4: {"nombre": "Motion graphics con código", "py": ["numpy", "PIL"], "ffmpeg": "sistema", "chromium": True},
}


def tiene(modulo):
    importlib.invalidate_caches()
    try:
        return importlib.util.find_spec(modulo) is not None
    except (ImportError, ValueError):
        return False


def pip(*paquetes):
    ultimo = ""
    for extra in ([], ["--user"], ["--break-system-packages"]):
        r = subprocess.run([sys.executable, "-m", "pip", "install", "-q", *extra, *paquetes],
                           capture_output=True, text=True)
        if r.returncode == 0:
            return True, ""
        ultimo = (r.stderr or r.stdout)[-500:]
    return False, ultimo


def ffmpeg_sistema():
    return shutil.which("ffmpeg") is not None


def ffmpeg_cualquiera():
    if ffmpeg_sistema():
        return True
    if tiene("imageio_ffmpeg"):
        try:
            import imageio_ffmpeg
            return Path(imageio_ffmpeg.get_ffmpeg_exe()).exists()
        except Exception:
            return False
    return False


def chromium_ok():
    if not tiene("playwright"):
        return False
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b = p.chromium.launch()
            b.close()
        return True
    except Exception:
        return False


def kokoro_ok():
    return tiene("kokoro_onnx")


def comandos_sistema(falta_ffmpeg, falta_cairo):
    cmds = []
    if SO == "mac":
        brew = shutil.which("brew") is not None
        if not brew and (falta_ffmpeg or falta_cairo):
            cmds.append({"que": "Homebrew", "comando": "/bin/bash -c \"$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\"",
                         "nota": "La persona lo pega en la app Terminal porque pide su contraseña."})
        if falta_ffmpeg:
            cmds.append({"que": "FFmpeg", "comando": "brew install ffmpeg"})
        if falta_cairo:
            cmds.append({"que": "Cairo", "comando": "brew install cairo pkg-config"})
    elif SO == "windows":
        if falta_ffmpeg:
            cmds.append({"que": "FFmpeg", "comando": "winget install -e --id Gyan.FFmpeg --accept-source-agreements --accept-package-agreements",
                         "nota": "Después hay que cerrar y volver a abrir Claude Code."})
    elif SO == "linux":
        if falta_ffmpeg:
            cmds.append({"que": "FFmpeg", "comando": "sudo apt-get install -y ffmpeg"})
        if falta_cairo:
            cmds.append({"que": "Cairo", "comando": "sudo apt-get install -y libcairo2-dev pkg-config python3-dev"})
    return cmds


def revisar(con_voz=False):
    py_ok = sys.version_info >= (3, 9)
    mods = {m: tiene(m) for m in PAQUETES}
    ff_sis = ffmpeg_sistema()
    ff_cual = ffmpeg_cualquiera()
    chrom = chromium_ok()

    listas = []
    for n, req in OPCIONES.items():
        ok = py_ok and all(mods[m] for m in req["py"])
        ok = ok and (ff_sis if req["ffmpeg"] == "sistema" else ff_cual)
        ok = ok and (chrom or not req["chromium"])
        if ok:
            listas.append(n)

    filas = [
        ("Python " + platform.python_version(), py_ok),
        ("FFmpeg (arma el video)", ff_sis),
        ("Chromium (dibuja los fotogramas)", chrom),
        ("Cairo (dibujo del Stickman VS)", mods["cairo"]),
    ]
    for m, paquete in PAQUETES.items():
        if m not in ("cairo", "playwright", "imageio_ffmpeg"):
            filas.append((f"Paquete {paquete}", mods[m]))
    if con_voz:
        filas.append(("Voz gratis Kokoro", kokoro_ok()))

    print(f"Computadora: {SO}")
    for texto, ok in filas:
        print(("✅ " if ok else "❌ ") + texto)
    if not ff_sis and ff_cual:
        print("ℹ️  No hay FFmpeg del sistema, pero el de imageio-ffmpeg sirve para las opciones 1 y 2.")

    faltan_py = [PAQUETES[m] for m, ok in mods.items() if not ok]
    resultado = {
        "so": SO,
        "python": sys.executable,
        "opciones_listas": listas,
        "opciones_pendientes": [n for n in OPCIONES if n not in listas],
        "faltan_paquetes_python": faltan_py,
        "falta_chromium": not chrom,
        "falta_ffmpeg_sistema": not ff_sis,
        "comandos_sistema": comandos_sistema(not ff_sis, not mods["cairo"] and SO != "windows"),
    }
    if con_voz:
        resultado["falta_voz_kokoro"] = not kokoro_ok()

    if listas:
        MARCA.parent.mkdir(parents=True, exist_ok=True)
        MARCA.write_text(json.dumps({
            "opciones": listas,
            "so": SO,
            "python": sys.executable,
            "revisado": datetime.now().isoformat(timespec="seconds"),
        }, ensure_ascii=False, indent=2), encoding="utf-8")
        resultado["archivo_listo"] = str(MARCA)

    print("\n--- JSON ---")
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
    return resultado


def instalar(con_voz=False):
    faltan = [p for m, p in PAQUETES.items() if not tiene(m) and m != "cairo"]
    if faltan:
        print("Instalando:", ", ".join(faltan))
        ok, err = pip(*faltan)
        if not ok:
            print("❌ No se pudieron instalar:", ", ".join(faltan), "\n", err)

    if not tiene("cairo"):
        print("Instalando pycairo...")
        ok, err = pip("pycairo")
        if not ok:
            print("❌ pycairo no se instaló. En Mac: brew install cairo pkg-config. "
                  "En Linux: sudo apt-get install -y libcairo2-dev pkg-config python3-dev. "
                  "Después vuelve a correr --instalar.\n", err[-300:])

    if tiene("playwright") and not chromium_ok():
        print("Descargando Chromium para Playwright (puede tardar un par de minutos)...")
        subprocess.run([sys.executable, "-m", "playwright", "install", "chromium"])
        if not chromium_ok() and SO == "linux":
            subprocess.run([sys.executable, "-m", "playwright", "install-deps", "chromium"])

    if con_voz and not kokoro_ok():
        print("Instalando la voz gratis Kokoro...")
        ok, err = pip("kokoro-onnx")
        if not ok:
            print("❌ Kokoro no se instaló:\n", err[-300:])

    print()
    return revisar(con_voz)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Revisa e instala lo que necesita el Estudio de Animación.")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--revisar", action="store_true", help="solo revisar (por defecto)")
    g.add_argument("--instalar", action="store_true", help="instalar paquetes de Python y Chromium")
    ap.add_argument("--con-voz", action="store_true", help="incluir la voz gratis Kokoro")
    a = ap.parse_args()
    if a.instalar:
        instalar(a.con_voz)
    else:
        revisar(a.con_voz)
