"""
Efectos de sonido sintetizados (sin descargar nada, sin derechos de autor de terceros).
Los usa render_stickman.py para poner sonido automático según lo que pasa en cada escena.

Efectos: pop, whoosh, boom, impacto, tic, boing, subida, pasos, tension, brillo.
"""
import wave

import numpy as np

SR = 48000
_rng = np.random.default_rng(7)


def _t(seg):
    return np.arange(int(SR * seg)) / SR


def _env(n, ataque=0.005, caida=None):
    """Envolvente: ataque rápido y caída exponencial."""
    t = np.arange(n) / SR
    a = np.clip(t / max(ataque, 1e-4), 0, 1)
    if caida is None:
        return a
    return a * np.exp(-t / caida)


def _paso_bajo(x, ventana):
    ventana = max(1, int(ventana))
    k = np.ones(ventana) / ventana
    return np.convolve(x, k, mode="same")


def _ruido(n):
    return _rng.uniform(-1, 1, n)


def _barrido(f0, f1, seg):
    t = _t(seg)
    f = np.geomspace(f0, f1, len(t))
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def pop():
    s = _barrido(900, 280, 0.09)
    return s * _env(len(s), 0.002, 0.03) * 0.7


def whoosh(seg=0.55):
    n = int(SR * seg)
    r = _ruido(n)
    banda = _paso_bajo(r, 6) - _paso_bajo(r, 60)
    forma = np.sin(np.linspace(0, np.pi, n)) ** 2
    return banda * forma * 1.6


def boom(seg=0.9):
    t = _t(seg)
    grave = np.sin(2 * np.pi * np.cumsum(np.geomspace(90, 38, len(t))) / SR)
    golpe = _paso_bajo(_ruido(len(t)), 40) * 3
    return (grave * _env(len(t), 0.004, 0.28) + golpe * _env(len(t), 0.002, 0.06)) * 0.9


def impacto():
    s = boom(0.6) * 0.8
    brillo_ = _ruido(len(s)) * _env(len(s), 0.001, 0.04) * 0.35
    return s + brillo_


def tic(agudo=True):
    t = _t(0.035)
    f = 2400 if agudo else 1700
    return np.sin(2 * np.pi * f * t) * _env(len(t), 0.0005, 0.006) * 0.6


def boing():
    t = _t(0.4)
    f = 220 + 160 * np.exp(-t * 6) * (1 + 0.4 * np.sin(2 * np.pi * 18 * t))
    s = np.sin(2 * np.pi * np.cumsum(f) / SR)
    return s * _env(len(t), 0.003, 0.15) * 0.5


def subida(seg=1.5):
    s = _barrido(220, 1100, seg) * 0.25
    r = _ruido(len(s))
    aire = (_paso_bajo(r, 4) - _paso_bajo(r, 30)) * 0.5
    forma = np.linspace(0, 1, len(s)) ** 2
    return (s + aire) * forma


def pasos(seg, ritmo):
    """Golpecitos suaves al caminar o correr. ritmo = pasos por segundo."""
    n = int(SR * seg)
    out = np.zeros(n)
    golpe_t = _t(0.06)
    golpe = (np.sin(2 * np.pi * 110 * golpe_t) + _paso_bajo(_ruido(len(golpe_t)), 20) * 2) * _env(len(golpe_t), 0.001, 0.015) * 0.35
    paso = 1.0 / ritmo
    k = 0.0
    while k < seg:
        i = int(k * SR)
        fin = min(n, i + len(golpe))
        out[i:fin] += golpe[:fin - i]
        k += paso
    return out


def tension(seg=1.4):
    t = _t(seg)
    s = sum(np.sin(2 * np.pi * f * t) for f in (73.4, 77.8, 110.0))
    forma = np.minimum(1, t / 0.25) * np.exp(-np.maximum(0, t - seg * 0.6) * 4)
    return s / 3 * forma * 0.5


def brillo():
    t = _t(0.7)
    s = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * (6 + i * 2)) for i, f in enumerate((1320, 1760, 2640)))
    return s / 3 * np.clip(t / 0.003, 0, 1) * 0.5


EFECTOS = {
    "pop": pop, "whoosh": whoosh, "boom": boom, "impacto": impacto, "boing": boing,
    "subida": subida, "tension": tension, "brillo": brillo,
    "tic": lambda: tic(True),
}


def _poner(pista, sonido, en):
    i = int(en * SR)
    if i >= len(pista) or i < 0:
        return
    fin = min(len(pista), i + len(sonido))
    pista[i:fin] += sonido[:fin - i]


def efectos_automaticos(escena, dur):
    """Decide qué sonidos lleva una escena según lo que pasa en ella.
    Devuelve una lista de (sonido_np, segundo_relativo)."""
    lista = []
    efecto = escena.get("efecto")
    poses = [a.get("pose", "parado") for a in escena.get("acciones", [])]
    expresiones = [a.get("expresion", "normal") for a in escena.get("acciones", [])]
    tipos_obj = [o.get("tipo") for o in escena.get("objetos", [])]

    if escena.get("texto"):
        lista.append((pop(), 0.02))
    if efecto == "temblor":
        lista.append((boom(), 0.0))
    if efecto == "flash":
        lista.append((impacto(), 0.0))
    if efecto == "zoom_in":
        lista.append((subida(min(dur * 0.8, 2.0)), max(0.0, dur - min(dur * 0.8, 2.0) - 0.1)))
    if efecto == "zoom_out":
        lista.append((whoosh(0.7), 0.0))
    if "correr" in poses or efecto == "velocidad":
        lista.append((whoosh(0.6), 0.05))
        lista.append((pasos(dur, 8.0) * 0.8, 0.0))
    elif "caminar" in poses:
        lista.append((pasos(dur, 4.4) * 0.6, 0.0))
    if "saltar" in poses:
        k = 0.0
        while k < dur - 0.2:
            lista.append((boing(), k + 0.05))
            k += 1 / 1.2
    if "reloj" in tipos_obj:
        k, agudo = 0.15, True
        while k < dur:
            lista.append((tic(agudo), k))
            agudo = not agudo
            k += 0.5
    if "rayo" in tipos_obj:
        lista.append((impacto() * 0.7, 0.1))
    if "estrella" in tipos_obj or "celebrar" in poses:
        lista.append((brillo(), 0.15))
    if ("miedo" in expresiones or "asustado" in poses) and efecto != "temblor":
        lista.append((tension(min(dur, 1.6)), 0.0))
    return lista


def pista_de_efectos(escenas, ruta_wav, sonido_global=True):
    """Crea un WAV con todos los efectos del video. Devuelve la duración en segundos."""
    total = sum(float(e.get("duracion", 3)) for e in escenas)
    pista = np.zeros(int(SR * total) + SR)
    inicio = 0.0
    for e in escenas:
        dur = float(e.get("duracion", 3))
        if sonido_global and e.get("sonido_auto", True):
            for s, en in efectos_automaticos(e, dur):
                _poner(pista, s, inicio + en)
        for manual in e.get("sonidos", []):
            f = EFECTOS.get(manual.get("tipo"))
            if f:
                _poner(pista, f() * float(manual.get("volumen", 1.0)), inicio + float(manual.get("en", 0)))
        inicio += dur
    pista = pista[: int(SR * total)]
    pico = np.max(np.abs(pista)) or 1.0
    if pico > 0.9:
        pista = pista / pico * 0.9
    datos = (pista * 32767).astype(np.int16)
    estereo = np.repeat(datos[:, None], 2, axis=1)
    with wave.open(ruta_wav, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(estereo.tobytes())
    return total
