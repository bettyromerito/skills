#!/usr/bin/env python3
"""
Modo código: dibuja un short de monitos de palito y lo exporta a MP4, sin gastar
créditos de ningún generador de video.

Uso:
    python3 render_stickman.py escenas.json salida.mp4 [--audio voz.mp3] [--sin-efectos]
                               [--volumen-efectos 0.35] [--preview carpeta]

Los efectos de sonido van integrados por defecto (whoosh al correr, boom en el temblor,
tic-tac del reloj, pop del texto...). Con --audio, la voz manda y los efectos quedan debajo.

El JSON describe el video escena por escena (ver references/modo-codigo.md).
Requiere Pillow y ffmpeg.
"""
import argparse
import json
import math
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import entorno  # noqa: E402

entorno.preparar()
from efectos_sonido import pista_de_efectos  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

FORMATOS = {"9:16": (1080, 1920), "16:9": (1920, 1080), "1:1": (1080, 1080)}
SS = 2  # supersampling para bordes suaves

FUENTES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
]


def fuente(tam):
    for f in FUENTES:
        if os.path.exists(f):
            return ImageFont.truetype(f, tam)
    return ImageFont.load_default()


def hex_rgb(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def suave(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- poses
# Ángulos en grados (0 = hacia abajo, positivo = hacia delante/derecha).
# hombro, codo (relativo), cadera, rodilla (relativo) para cada lado.
POSES = {
    "parado":       dict(bi=(-20, 8), bd=(20, -8), pi=(-6, 0), pd=(6, 0), salto=0, incl=0),
    "saludar":      dict(bi=(-125, -35), bd=(20, -8), pi=(-6, 0), pd=(6, 0), salto=0, incl=0),
    "celebrar":     dict(bi=(-130, -10), bd=(130, 10), pi=(-14, 0), pd=(14, 0), salto=0, incl=0),
    "pensar":       dict(bi=(-12, 5), bd=(40, 120), pi=(-6, 0), pd=(6, 0), salto=0, incl=-3),
    "asustado":     dict(bi=(-120, -60), bd=(120, 60), pi=(-16, 0), pd=(16, 0), salto=0, incl=-8),
    "señalar":      dict(bi=(-12, 5), bd=(95, 0), pi=(-6, 0), pd=(6, 0), salto=0, incl=0),
    "agachado":     dict(bi=(30, 60), bd=(40, 60), pi=(-60, 110), pd=(50, 100), salto=0.22, incl=20),
    "caido":        dict(bi=(-80, 0), bd=(80, 0), pi=(-30, 0), pd=(30, 0), salto=0, incl=0, tumbado=True),
    "sentado":      dict(bi=(10, 40), bd=(20, 40), pi=(90, -90), pd=(80, -90), salto=0.3, incl=0),
}
CICLOS = {"caminar": (30, 25, 0.0), "correr": (55, 70, 0.04)}  # amplitud piernas, brazos, rebote


def pose_en(nombre, t):
    """Devuelve la pose para el instante t (s). Caminar/correr/saltar son animadas."""
    if nombre in CICLOS:
        ap, ab, reb = CICLOS[nombre]
        vel = 2.2 if nombre == "caminar" else 4.0
        f = math.sin(t * vel * 2 * math.pi)
        incl = 0 if nombre == "caminar" else 14
        return dict(
            bi=(-ab * f, 20 + 40 * (nombre == "correr")),
            bd=(ab * f, 20 + 40 * (nombre == "correr")),
            pi=(ap * f, max(0, -60 * f) if nombre == "correr" else 10 * max(0, -f)),
            pd=(-ap * f, max(0, 60 * f) if nombre == "correr" else 10 * max(0, f)),
            salto=-abs(f) * reb, incl=incl)
    if nombre == "saltar":
        fase = (t * 1.2) % 1.0
        alto = math.sin(fase * math.pi) * 0.35
        return dict(bi=(-125, -15), bd=(125, 15), pi=(-20, 40), pd=(20, 40), salto=-alto, incl=0)
    if nombre == "flotar":
        return dict(bi=(-70, -10), bd=(70, 10), pi=(-8, 10), pd=(8, 10),
                    salto=-0.12 - 0.03 * math.sin(t * 2 * math.pi), incl=0)
    return POSES.get(nombre, POSES["parado"])


# ---------------------------------------------------------------- dibujo
def punto(o, ang, largo):
    a = math.radians(ang)
    return (o[0] + math.sin(a) * largo, o[1] + math.cos(a) * largo)


COLORES = {
    "negro": "#4A4A4A", "castaño": "#7A4A2A", "castano": "#7A4A2A", "marron": "#7A4A2A", "marrón": "#7A4A2A",
    "rubio": "#E8C15A", "pelirrojo": "#C8552B", "rojo": "#C0392B", "blanco": "#F2F2F2", "gris": "#9A9A9A",
    "rosa": "#E77FB3", "morado": "#8E5BC9", "violeta": "#8E5BC9", "azul": "#2E86C1", "celeste": "#7EC8E3",
    "verde": "#3FA568", "amarillo": "#F4C430", "dorado": "#F4C430", "naranja": "#E67E22", "turquesa": "#1ABC9C",
}


def color(valor, defecto="#C0392B"):
    """Acepta nombres en español ("rubio", "verde") o códigos hex ("#2E86C1")."""
    if not valor:
        valor = defecto
    valor = str(valor).strip().lower()
    valor = COLORES.get(valor, valor)
    try:
        return hex_rgb(valor)
    except ValueError:
        return hex_rgb(defecto)


def _lista(v):
    if not v:
        return []
    return v if isinstance(v, list) else [v]


def estilo_de(info):
    """Normaliza la ficha de un personaje del JSON."""
    return dict(
        acento=color(info.get("acento"), "#C0392B"),
        accesorios=_lista(info.get("accesorio")) + _lista(info.get("accesorios")),
        pelo=(info.get("pelo") or "").lower(),
        color_pelo=color(info.get("color_pelo"), "#7A4A2A"),
        ojos=color(info.get("ojos")) if info.get("ojos") else None,
        pestanas=bool(info.get("pestañas", info.get("pestanas", False))),
        ropa=(info.get("ropa") or "").lower(),
        color_ropa=color(info.get("color_ropa") or info.get("acento"), "#C0392B"),
    )


def dibujar_monito(d, cx, base_y, alto, pose, expresion, mira, look, t):
    """cx, base_y: posición de los pies. alto: altura total en px. look: estilo_de(...)"""
    g = max(4, int(alto * 0.045))          # grosor de línea
    r = alto * 0.125                        # radio cabeza
    torso = alto * 0.30
    brazo = alto * 0.17
    pierna = alto * 0.215
    negro = (17, 17, 17)

    if pose.get("tumbado"):
        cadera = (cx, base_y - g)
        cuello = (cx - torso * mira, base_y - g)
        cabeza = (cuello[0] - r * mira, cuello[1] - r * 0.6)
        d.line([cadera, cuello], fill=negro, width=g)
        for ang in (-60, -100):
            d.line([cadera, punto(cadera, ang * -mira, pierna * 1.8)], fill=negro, width=g)
        d.line([cuello, punto(cuello, 150 * -mira, brazo * 1.8)], fill=negro, width=g)
        _cabeza(d, cabeza, r, expresion, mira, look, t)
        return

    elev = pose.get("salto", 0) * alto
    cadera = (cx, base_y - pierna * 2 + elev)
    incl = pose.get("incl", 0) * mira
    cuello = punto(cadera, 180 - incl, torso)
    cabeza = punto(cuello, 180 - incl, r * 0.95)
    hombro = punto(cuello, -incl, alto * 0.08)

    def miembro(origen, ang, rel, largo, sentido):
        a1 = ang * sentido
        p1 = punto(origen, a1, largo)
        p2 = punto(p1, a1 + rel * sentido, largo)
        d.line([origen, p1, p2], fill=negro, width=g, joint="curve")
        for p in (origen, p1, p2):
            d.ellipse([p[0] - g / 2, p[1] - g / 2, p[0] + g / 2, p[1] + g / 2], fill=negro)

    ropa, cr = look["ropa"], look["color_ropa"]
    if ropa == "capa" or "capa" in look["accesorios"]:
        ondea = math.sin(t * 5) * alto * 0.03
        base_capa = punto(cadera, -incl, pierna * 1.2)
        d.polygon([(hombro[0] - g * 2.5, hombro[1]), (hombro[0] + g * 2.5, hombro[1]),
                   (base_capa[0] - mira * (alto * 0.16 + ondea), base_capa[1]),
                   (base_capa[0] - mira * alto * 0.02, base_capa[1])], fill=look["acento"] if ropa != "capa" else cr)

    for clave in ("pi", "pd"):
        a, rel = pose[clave]
        miembro(cadera, a, rel, pierna, mira)
    d.line([cadera, cuello], fill=negro, width=g)

    if ropa in ("falda", "vestido"):
        arriba = cadera if ropa == "falda" else punto(cuello, -incl, alto * 0.06)
        ancho_arriba = alto * (0.05 if ropa == "falda" else 0.045)
        largo = pierna * 0.85
        abajo = punto(cadera, -incl, largo)
        vuelo = alto * 0.13
        d.polygon([(arriba[0] - ancho_arriba, arriba[1]), (arriba[0] + ancho_arriba, arriba[1]),
                   (abajo[0] + vuelo, abajo[1]), (abajo[0] - vuelo, abajo[1])], fill=cr)
    elif ropa == "bata":
        arriba = punto(cuello, -incl, alto * 0.04)
        abajo = punto(cadera, -incl, pierna * 0.9)
        d.polygon([(arriba[0] - alto * 0.05, arriba[1]), (arriba[0] + alto * 0.05, arriba[1]),
                   (abajo[0] + alto * 0.09, abajo[1]), (abajo[0] - alto * 0.09, abajo[1])],
                  fill=(250, 250, 250), outline=negro)
        d.line([arriba, abajo], fill=(200, 200, 200), width=max(2, g // 3))
    elif ropa in ("camiseta", "playera", "remera", "polera"):
        arriba = punto(cuello, -incl, alto * 0.04)
        abajo = punto(cadera, -incl, -alto * 0.02)
        d.polygon([(arriba[0] - alto * 0.05, arriba[1]), (arriba[0] + alto * 0.05, arriba[1]),
                   (abajo[0] + alto * 0.05, abajo[1]), (abajo[0] - alto * 0.05, abajo[1])], fill=cr)

    for clave in ("bi", "bd"):
        a, rel = pose[clave]
        miembro(hombro, a, rel, brazo, mira)
    _cabeza(d, cabeza, r, expresion, mira, look, t)


def _pelo_atras(d, x, y, r, mira, look, t):
    cp, pelo = look["color_pelo"], look["pelo"]
    if pelo == "melena":
        d.rounded_rectangle([x - r * 1.18, y - r * 1.05, x + r * 1.18, y + r * 1.55], radius=r * 0.9, fill=cp)
    elif pelo == "coleta":
        vaiven = math.sin(t * 4) * r * 0.08
        cxp = x - mira * r * 1.15
        d.ellipse([cxp - r * 0.42 + vaiven, y - r * 0.55, cxp + r * 0.42 + vaiven, y + r * 1.15], fill=cp)
        d.ellipse([x - mira * r * 0.95 - r * 0.15, y - r * 0.55, x - mira * r * 0.95 + r * 0.15, y - r * 0.25], fill=look["acento"])
    elif pelo == "dos_coletas":
        for lado in (-1, 1):
            cxp = x + lado * r * 1.2
            d.ellipse([cxp - r * 0.35, y - r * 0.5, cxp + r * 0.35, y + r * 0.9], fill=cp)
    elif pelo == "rizos":
        for k in range(9):
            a = math.radians(-100 + k * 25)
            px, py = x + math.cos(a) * r * 1.0, y + math.sin(a) * r * 1.0 - r * 0.05
            d.ellipse([px - r * 0.38, py - r * 0.38, px + r * 0.38, py + r * 0.38], fill=cp)
    elif pelo in ("largo", "largo_rizado"):
        d.rounded_rectangle([x - r * 1.15, y - r * 1.0, x + r * 1.15, y + r * 2.3], radius=r * 0.8, fill=cp)


def _pelo_arriba(d, x, y, r, mira, look):
    cp, pelo = look["color_pelo"], look["pelo"]
    if not pelo or pelo in ("ninguno", "calvo", "rapado"):
        return
    if pelo == "rizos":
        for k in range(5):
            px = x - r * 0.7 + k * r * 0.35
            d.ellipse([px - r * 0.3, y - r * 1.25, px + r * 0.3, y - r * 0.65], fill=cp)
        return
    # casquete superior común
    d.chord([x - r * 1.06, y - r * 1.1, x + r * 1.06, y + r * 0.0], 180, 360, fill=cp)
    if pelo == "corto":
        d.polygon([(x + mira * r * 0.1, y - r * 0.6), (x + mira * r * 0.95, y - r * 0.45),
                   (x + mira * r * 0.6, y - r * 0.95)], fill=cp)
    elif pelo in ("punta", "erizado", "pincho"):
        for k in range(5):
            bx = x - r * 0.8 + k * r * 0.4
            d.polygon([(bx - r * 0.22, y - r * 0.85), (bx + r * 0.22, y - r * 0.85), (bx, y - r * 1.45)], fill=cp)
    elif pelo in ("melena", "largo", "largo_rizado", "coleta", "dos_coletas"):
        # flequillo de lado
        d.polygon([(x - mira * r * 0.9, y - r * 0.5), (x + mira * r * 0.85, y - r * 0.55),
                   (x + mira * r * 0.2, y - r * 0.95)], fill=cp)
    elif pelo == "moño":
        d.ellipse([x - r * 0.42, y - r * 1.65, x + r * 0.42, y - r * 0.85], fill=cp)
        d.rectangle([x - r * 0.3, y - r * 0.98, x + r * 0.3, y - r * 0.88], fill=look["acento"])


def _cabeza(d, c, r, expresion, mira, look, t):
    negro = (17, 17, 17)
    blanco = (255, 255, 255)
    x, y = c
    acento = look["acento"]
    acc = look["accesorios"]

    if "auriculares" in acc:
        d.arc([x - r * 1.2, y - r * 1.35, x + r * 1.2, y + r * 0.6], 180, 360, fill=acento, width=max(4, int(r * 0.16)))
    _pelo_atras(d, x, y, r, mira, look, t)
    d.ellipse([x - r, y - r, x + r, y + r], fill=negro)
    _pelo_arriba(d, x, y, r, mira, look)

    if "gorra" in acc:
        d.chord([x - r * 1.02, y - r * 1.05, x + r * 1.02, y + r * 0.6], 180, 360, fill=acento)
        if mira > 0:
            d.rectangle([x, y - r * 0.25, x + r * 1.25, y - r * 0.08], fill=acento)
        else:
            d.rectangle([x - r * 1.25, y - r * 0.25, x, y - r * 0.08], fill=acento)
    if "corona" in acc:
        dor = (244, 196, 48)
        base = y - r * 0.85
        pts = [(x - r * 0.6, base), (x - r * 0.6, base - r * 0.55), (x - r * 0.3, base - r * 0.25),
               (x, base - r * 0.65), (x + r * 0.3, base - r * 0.25), (x + r * 0.6, base - r * 0.55), (x + r * 0.6, base)]
        d.polygon(pts, fill=dor)
    if "lazo" in acc:
        d.polygon([(x + r * 0.5, y - r * 0.9), (x + r * 1.1, y - r * 1.3), (x + r * 1.0, y - r * 0.6)], fill=acento)
        d.polygon([(x + r * 0.5, y - r * 0.9), (x + r * 0.1, y - r * 1.4), (x - r * 0.1, y - r * 0.8)], fill=acento)
    if "bufanda" in acc:
        d.rectangle([x - r * 0.9, y + r * 0.8, x + r * 0.9, y + r * 1.1], fill=acento)
    if "auriculares" in acc:
        for lado in (-1, 1):
            d.rounded_rectangle([x + lado * r * 1.05 - r * 0.22, y - r * 0.3, x + lado * r * 1.05 + r * 0.22, y + r * 0.3],
                                radius=r * 0.12, fill=acento)

    # ojos
    sep = r * 0.36
    oy = y - r * 0.05
    ox = x + r * 0.18 * mira
    tam = r * 0.26
    grosor = max(3, int(r * 0.1))
    parpadeo = (t % 3.7) < 0.12
    for dx in (-sep, sep):
        ex = ox + dx
        exterior = 1 if dx > 0 else -1
        if expresion == "feliz":
            d.arc([ex - tam, oy - tam * 0.6, ex + tam, oy + tam * 1.2], 200, 340, fill=blanco, width=grosor)
        elif parpadeo and expresion not in ("sorpresa", "miedo"):
            d.line([ex - tam, oy, ex + tam, oy], fill=blanco, width=max(3, int(r * 0.08)))
        else:
            esc = {"sorpresa": 1.45, "miedo": 1.35, "enojado": 0.9, "triste": 1.0}.get(expresion, 1.0)
            tw, th = tam * esc, tam * esc * 1.25
            d.ellipse([ex - tw, oy - th, ex + tw, oy + th], fill=blanco)
            px = ex + tw * 0.3 * mira
            if look["ojos"]:
                ir = tw * (0.62 if expresion not in ("sorpresa", "miedo") else 0.5)
                d.ellipse([px - ir, oy - ir, px + ir, oy + ir], fill=look["ojos"])
                pr = ir * 0.5
            else:
                pr = tw * (0.35 if expresion in ("sorpresa", "miedo") else 0.5)
            d.ellipse([px - pr, oy - pr, px + pr, oy + pr], fill=negro)
            d.ellipse([px + pr * 0.2, oy - pr * 0.8, px + pr * 0.7, oy - pr * 0.3], fill=blanco)
            if "lentes" in acc:
                d.ellipse([ex - tw * 1.35, oy - th * 1.15, ex + tw * 1.35, oy + th * 1.15], outline=acento, width=max(3, int(r * 0.07)))
            if look["pestanas"]:
                for k in range(3):
                    ang = math.radians(-130 + k * 25) if exterior > 0 else math.radians(-50 - k * 25)
                    bx, by = ex + math.cos(ang) * tw, oy + math.sin(ang) * th
                    d.line([bx, by, bx + math.cos(ang) * tw * 0.55, by + math.sin(ang) * th * 0.45],
                           fill=blanco, width=max(2, int(r * 0.06)))
        # cejas (blancas para que se vean sobre la cabeza negra)
        ancho_ceja = max(3, int(r * 0.09))
        cy0 = oy - tam * 1.75
        bajo_interior = expresion in ("enojado", "decidido")
        if bajo_interior or expresion == "triste":
            caida = tam * 0.45
            izq = cy0 + (caida if (exterior > 0) == bajo_interior else 0)
            der = cy0 + (caida if (exterior < 0) == bajo_interior else 0)
            d.line([ex - tam * 1.1, izq, ex + tam * 1.1, der], fill=blanco, width=ancho_ceja)
    if expresion == "miedo":
        d.ellipse([x + r * 0.75, y - r * 0.6, x + r * 0.95, y - r * 0.3], fill=(120, 180, 230))


def texto_centrado(d, W, y, texto, tam, color, borde=(0, 0, 0)):
    f = fuente(tam)
    lineas = []
    for parrafo in texto.split("\n"):
        palabras, act = parrafo.split(), ""
        for p in palabras:
            prueba = (act + " " + p).strip()
            if d.textlength(prueba, font=f) > W * 0.86 and act:
                lineas.append(act)
                act = p
            else:
                act = prueba
        lineas.append(act)
    for i, l in enumerate(lineas):
        w = d.textlength(l, font=f)
        d.text(((W - w) / 2, y + i * tam * 1.15), l, font=f, fill=color,
               stroke_width=max(2, tam // 12), stroke_fill=borde)


# ---------------------------------------------------------------- escena
def dibujar_cuadro(W, H, esc, t, dur, personajes, tiempo_global):
    fondo = hex_rgb(esc.get("fondo", "#F4EFE6"))
    img = Image.new("RGB", (W * SS, H * SS), fondo)
    d = ImageDraw.Draw(img)
    p = t / dur if dur else 0
    WS, HS = W * SS, H * SS
    suelo = HS * esc.get("suelo", 0.78)

    if esc.get("linea_suelo", True):
        d.line([0, suelo, WS, suelo], fill=tuple(max(0, c - 40) for c in fondo), width=4 * SS)

    for obj in esc.get("objetos", []):
        _objeto(d, obj, WS, HS, suelo, t)

    for a in esc.get("acciones", []):
        info = personajes.get(a.get("personaje", ""), {})
        x0 = a.get("x", 0.5)
        x1 = a.get("hacia_x", x0)
        x = x0 + (x1 - x0) * suave(p) if a.get("pose") not in CICLOS else x0 + (x1 - x0) * p
        mira = a.get("mira", 1 if x1 >= x0 else -1)
        alto = HS * 0.30 * a.get("escala", 1.0)
        if a.get("pose") == "correr" and esc.get("efecto") == "velocidad":
            for k in range(6):
                yy = suelo - alto * (0.25 + k * 0.1)
                largo = WS * (0.08 + 0.05 * ((k * 37 + int(t * 20)) % 5))
                d.line([WS * x - mira * alto * 0.3, yy, WS * x - mira * (alto * 0.3 + largo), yy],
                       fill=color(info.get("acento"), "#C0392B"), width=3 * SS)
        dibujar_monito(d, WS * x, suelo, alto, pose_en(a.get("pose", "parado"), tiempo_global),
                       a.get("expresion", "normal"), mira, estilo_de(info), tiempo_global)

    if esc.get("efecto") == "flash" and p < 0.15:
        capa = Image.new("RGB", img.size, (255, 255, 255))
        img = Image.blend(img, capa, 1 - p / 0.15)
        d = ImageDraw.Draw(img)

    # cámara
    zoom = 1.0
    if esc.get("efecto") == "zoom_in":
        zoom = 1 + 0.25 * suave(p)
    elif esc.get("efecto") == "zoom_out":
        zoom = 1.25 - 0.25 * suave(p)
    ox = oy = 0
    if esc.get("efecto") == "temblor":
        ox = math.sin(t * 61) * 12 * SS
        oy = math.cos(t * 47) * 12 * SS
        zoom = 1.04
    if zoom != 1.0 or ox or oy:
        cx, cy = WS / 2 + ox, HS * esc.get("foco_y", 0.55) + oy
        w2, h2 = WS / zoom / 2, HS / zoom / 2
        cx = min(max(cx, w2), WS - w2)
        cy = min(max(cy, h2), HS - h2)
        img = img.crop((int(cx - w2), int(cy - h2), int(cx + w2), int(cy + h2))).resize((WS, HS))
        d = ImageDraw.Draw(img)

    if esc.get("texto"):
        tam = int(esc.get("tam_texto", 0.075 if H > W else 0.09) * min(WS, HS) * (1.6 if H > W else 1))
        tam = min(tam, int(WS * 0.11))
        entra = suave(t / 0.25) if t < 0.25 else 1
        y = HS * esc.get("texto_y", 0.12) - (1 - entra) * 40 * SS
        texto_centrado(d, WS, y, esc["texto"], tam, hex_rgb(esc.get("color_texto", "#FFD23F")))

    if esc.get("vineta"):
        capa = Image.new("L", img.size, 0)
        dc = ImageDraw.Draw(capa)
        dc.rectangle([0, 0, WS, HS], fill=90)
        dc.ellipse([-WS * 0.2, -HS * 0.1, WS * 1.2, HS * 1.1], fill=0)
        img.paste((0, 0, 0), mask=capa)

    return img.resize((W, H), Image.LANCZOS)


def _objeto(d, o, WS, HS, suelo, t):
    tipo = o.get("tipo")
    x = WS * o.get("x", 0.5)
    tam = HS * o.get("tam", 0.08)
    color = hex_rgb(o.get("color", "#2C3E50"))
    if tipo == "reloj":
        cy = HS * o.get("y", 0.3)
        d.ellipse([x - tam, cy - tam, x + tam, cy + tam], fill=(255, 255, 255), outline=(17, 17, 17), width=6 * SS)
        vel = o.get("velocidad", 1)
        for largo, f in ((0.55, 1 / 12), (0.8, 1)):
            a = math.radians(t * 360 * f * vel / 6)
            d.line([x, cy, x + math.sin(a) * tam * largo, cy - math.cos(a) * tam * largo], fill=(17, 17, 17), width=6 * SS)
    elif tipo == "edificio":
        ancho = WS * o.get("ancho", 0.12)
        alto = HS * o.get("alto", 0.3)
        d.rectangle([x - ancho / 2, suelo - alto, x + ancho / 2, suelo], fill=color)
        for fila in range(int(alto // (tam * 0.6))):
            for col in (-1, 1):
                wx = x + col * ancho * 0.22
                wy = suelo - alto + tam * 0.3 + fila * tam * 0.6
                if wy < suelo - tam * 0.3:
                    d.rectangle([wx - ancho * 0.1, wy, wx + ancho * 0.1, wy + tam * 0.25], fill=(255, 230, 150))
    elif tipo == "arbol":
        d.rectangle([x - tam * 0.12, suelo - tam * 1.2, x + tam * 0.12, suelo], fill=(110, 80, 50))
        d.ellipse([x - tam * 0.7, suelo - tam * 2.2, x + tam * 0.7, suelo - tam * 0.9], fill=color)
    elif tipo == "estrella":
        cy = HS * o.get("y", 0.2)
        brillo = 0.6 + 0.4 * math.sin(t * 6 + x)
        r = tam * 0.4 * brillo
        pts = []
        for i in range(10):
            rr = r if i % 2 == 0 else r * 0.45
            a = math.radians(i * 36 - 90)
            pts.append((x + math.cos(a) * rr, cy + math.sin(a) * rr))
        d.polygon(pts, fill=hex_rgb(o.get("color", "#FFD23F")))
    elif tipo == "rayo":
        cy = HS * o.get("y", 0.3)
        if int(t * 8) % 3 != 0:
            d.line([(x, cy - tam), (x - tam * 0.3, cy), (x + tam * 0.2, cy), (x - tam * 0.1, cy + tam)],
                   fill=hex_rgb(o.get("color", "#FFD23F")), width=10 * SS, joint="curve")
    elif tipo == "caja":
        y = HS * o.get("y", 0) if "y" in o else suelo - tam
        d.rectangle([x - tam / 2, y, x + tam / 2, y + tam], fill=color, outline=(17, 17, 17), width=4 * SS)
    elif tipo == "circulo":
        cy = HS * o.get("y", 0.3)
        d.ellipse([x - tam, cy - tam, x + tam, cy + tam], fill=color)


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("json")
    ap.add_argument("salida")
    ap.add_argument("--audio", help="locución o música para mezclar (opcional)")
    ap.add_argument("--sin-efectos", action="store_true", help="no poner efectos de sonido")
    ap.add_argument("--volumen-efectos", type=float, default=None,
                    help="volumen de los efectos (por defecto 1.0 solos, 0.35 bajo la voz)")
    ap.add_argument("--preview", help="carpeta donde guardar un PNG por escena para revisar")
    args = ap.parse_args()

    with open(args.json, encoding="utf-8") as fh:
        cfg = json.load(fh)
    W, H = FORMATOS.get(cfg.get("formato", "9:16"), FORMATOS["9:16"])
    fps = int(cfg.get("fps", 24))
    personajes = cfg.get("personajes", {})
    escenas = cfg["escenas"]
    for e in escenas:
        e.setdefault("fondo", cfg.get("fondo", "#F4EFE6"))

    if args.preview:
        os.makedirs(args.preview, exist_ok=True)
        for i, e in enumerate(escenas, 1):
            dur = float(e.get("duracion", 3))
            dibujar_cuadro(W, H, e, dur * 0.6, dur, personajes, dur * 0.6).save(
                os.path.join(args.preview, f"escena_{i:02d}.png"))

    con_efectos = not args.sin_efectos and cfg.get("sonido", True)
    hay_audio = bool(args.audio) or con_efectos
    tmp = args.salida + ".sin_audio.mp4" if hay_audio else args.salida
    cmd = [entorno.ffmpeg(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
           "-crf", "20", "-pix_fmt", "yuv420p", tmp]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    total = 0.0
    for i, e in enumerate(escenas, 1):
        dur = float(e.get("duracion", 3))
        n = int(round(dur * fps))
        for k in range(n):
            t = k / fps
            cuadro = dibujar_cuadro(W, H, e, t, dur, personajes, total + t)
            proc.stdin.write(cuadro.tobytes())
        total += dur
        print(f"escena {i}/{len(escenas)} lista ({dur:.1f} s)", file=sys.stderr)
    proc.stdin.close()
    if proc.wait() != 0:
        sys.exit("ffmpeg falló al codificar el video")

    if hay_audio:
        entradas = ["-i", tmp]
        filtros, etiquetas, idx = [], [], 1
        dir_tmp = tempfile.mkdtemp(prefix="sfx_")
        if con_efectos:
            wav = os.path.join(dir_tmp, "efectos.wav")
            pista_de_efectos(escenas, wav)
            vol = args.volumen_efectos if args.volumen_efectos is not None else (0.35 if args.audio else 1.0)
            entradas += ["-i", wav]
            filtros.append(f"[{idx}:a]volume={vol}[e]")
            etiquetas.append("[e]")
            idx += 1
        if args.audio:
            entradas += ["-i", args.audio]
            filtros.append(f"[{idx}:a]volume=1.0[v]")
            etiquetas.append("[v]")
        filtros.append(f"{''.join(etiquetas)}amix=inputs={len(etiquetas)}:duration=longest:normalize=0,apad[a]")
        r = subprocess.run([entorno.ffmpeg(), "-y", "-loglevel", "error", *entradas,
                            "-filter_complex", ";".join(filtros), "-map", "0:v", "-map", "[a]",
                            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", args.salida])
        os.remove(tmp)
        if r.returncode != 0:
            sys.exit("ffmpeg falló al mezclar el audio")
    print(f"Listo: {args.salida} ({total:.1f} s, {W}x{H}, {fps} fps)")


if __name__ == "__main__":
    main()
