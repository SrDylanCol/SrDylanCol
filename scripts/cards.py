"""Generate the bone-and-black project cards shown below the profile banner."""
import argparse
import math
import random
import textwrap
from html import escape
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np
from PIL import Image, ImageDraw

EDGE, BODY, PANEL, LINE = "#D9CFB8", "#EFE6D2", "#F7F2E6", "#CFC4AA"
INK, MUTED, ACCENT, DOT = "#14120E", "#6F6654", "#5C4A24", "#EFE6D2"
MONO = "ui-monospace,SFMono-Regular,Consolas,monospace"
SS = 4  # supersampling


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.im = Image.new("L", (w * SS, h * SS), 0)
        self.d = ImageDraw.Draw(self.im)

    def s(self, pts): return [(x * SS, y * SS) for x, y in pts]
    def poly(self, pts, v): self.d.polygon(self.s(pts), fill=v)
    def rect(self, x, y, w, h, v, r=0):
        self.d.rounded_rectangle([x * SS, y * SS, (x + w) * SS - 1, (y + h) * SS - 1], r * SS, fill=v)
    def circle(self, x, y, r, v): self.d.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], fill=v)
    def ellipse(self, x, y, rx, ry, v): self.d.ellipse([(x - rx) * SS, (y - ry) * SS, (x + rx) * SS, (y + ry) * SS], fill=v)
    def line(self, pts, v, w): self.d.line(self.s(pts), fill=v, width=int(w * SS), joint="curve")
    def array(self): return np.asarray(self.im.resize((self.w, self.h), Image.LANCZOS), dtype=float)


def finca(w, h):
    c = Canvas(w, h); g = h * .78
    for i in range(int(g)):                       # dusk sky, brighter at the horizon
        c.rect(0, i, w, 1, int(6 + 62 * (i / g) ** 2.6))
    c.circle(w * .77, h * .25, h * .12, 250)
    c.poly([(0, g), (0, h * .50), (w * .14, h * .34), (w * .30, h * .52), (w * .46, h * .30), (w * .66, h * .55), (w * .84, h * .40), (w, h * .54), (w, g)], 92)
    c.poly([(0, g), (0, h * .62), (w * .22, h * .54), (w * .5, h * .66), (w * .8, h * .56), (w, h * .65), (w, g)], 38)
    c.rect(0, g, w, h - g, 62)
    x, bw, top = w * .27, w * .46, h * .52
    c.rect(x, top, bw, g - top, 205)
    c.poly([(x - w * .05, top + 2), (x + bw * .16, h * .34), (x + bw * .84, h * .34), (x + bw + w * .05, top + 2)], 150)
    for k in range(1, 6):
        yy = h * .34 + (top - h * .34) * k / 6
        c.line([(x + bw * .16 - (x + bw * .16 - x + w * .05) * k / 6, yy), (x + bw * .84 + (bw * .16 + w * .05) * k / 6, yy)], 90, .8)
    c.rect(x - w * .05, top + 1, bw + w * .1, 3, 255)
    for k in (.10, .66): c.rect(x + bw * k, top + h * .08, bw * .22, h * .10, 12); c.line([(x + bw * (k + .11), top + h * .08), (x + bw * (k + .11), top + h * .18)], 220, 1)
    c.rect(x + bw * .42, top + h * .07, bw * .16, g - top - h * .07, 12)
    for k in range(6): c.rect(x - w * .035 + (bw + w * .07) * k / 5 - 1, top + 3, 2, g - top - 3, 255)
    c.rect(x - w * .05, g - 2, bw + w * .1, 3, 255)
    c.ellipse(w * .5, h * .90, w * .27, h * .055, 235); c.ellipse(w * .5, h * .90, w * .25, h * .042, 130)
    for px, ph, sc in ((w * .12, h * .36, 1), (w * .90, h * .46, .8)):   # palms
        c.line([(px, g + 3), (px + 3, (g + ph) / 2), (px, ph)], 215, 2.6)
        for a in (-170, -140, -105, -70, -35, -8, 20, 160):
            r = h * .17 * sc; a = math.radians(a)
            ex, ey = px + r * math.cos(a), ph + r * .75 * math.sin(a) + r * .30
            c.line([(px, ph), ((px + ex) / 2, (ph + ey) / 2 - r * .24), (ex, ey)], 235, 2.4)
    return c.array()


def board(w, h):
    c = Canvas(w, h)
    c.rect(w * .10, h * .09, w * .80, h * .82, 70, 4); c.rect(w * .115, h * .19, w * .77, h * .70, 14, 2)
    for k in range(3): c.circle(w * .135 + k * 5, h * .14, 1.5, 240)
    cw = w * .225
    for col, cards in enumerate(((120, 95, 70), (165, 125), (250,))):
        x = w * .14 + col * (cw + w * .025)
        c.rect(x, h * .235, cw, 3, 240, 1)
        for i, v in enumerate(cards):
            y = h * .30 + i * h * .195
            c.rect(x, y, cw, h * .165, v, 2)
            c.rect(x + 4, y + 4, cw * .55, 1.6, 10 if v > 140 else 245); c.rect(x + 4, y + 8, cw * .35, 1.6, 10 if v > 140 else 245)
    x = w * .14 + 2 * (cw + w * .025) + cw / 2; y = h * .66
    c.circle(x, y, h * .125, 250); c.line([(x - 5, y), (x - 1.5, y + 4), (x + 5.5, y - 4.5)], 0, 2.6)
    return c.array()


def city(w, h):
    c = Canvas(w, h); random.seed(4)
    c.rect(0, 0, w, h, 12)
    for gx in range(-2, 13):                       # skewed city blocks
        for gy in range(-3, 9):
            v = random.choice((55, 75, 95, 120, 60))
            p = lambda a, b: (a * 17 + b * 4.5, b * 13 - a * 2.4 + 12)
            c.poly([p(gx + .08, gy + .1), p(gx + .92, gy + .1), p(gx + .92, gy + .9), p(gx + .08, gy + .9)], v)
    c.line([(w * .20, -5), (w * .26, h * .3), (w * .17, h * .62), (w * .27, h + 5)], 0, 13)
    c.line([(w * .20, -5), (w * .26, h * .3), (w * .17, h * .62), (w * .27, h + 5)], 215, 8)
    c.line([(0, h * .86), (w * .45, h * .70), (w, h * .80)], 0, 6); c.line([(0, h * .86), (w * .45, h * .70), (w, h * .80)], 245, 2.4)
    for x, y, r in ((w * .60, h * .70, h * .19), (w * .85, h * .42, h * .085), (w * .40, h * .36, h * .075)):
        t = y - r * 1.75
        c.circle(x, t, r + 3, 0); c.poly([(x - r - 2, t + r * .4), (x + r + 2, t + r * .4), (x, y + 4)], 0)
        c.circle(x, t, r, 255); c.poly([(x - r * .92, t + r * .4), (x + r * .92, t + r * .4), (x, y)], 255); c.circle(x, t, r * .42, 0)
    return c.array()


def table(w, h):
    c = Canvas(w, h); x, y, r = w / 2, h / 2, h * .37
    for i in range(0, h, 8): c.rect(0, i, w, 4, 20)
    for i in range(0, w, 8): c.rect(i, 0, 4, h, 26)
    c.circle(x, y, r + 5, 0); c.circle(x, y, r, 235); c.circle(x, y, r * .94, 185); c.circle(x, y, r * .68, 110); c.circle(x, y, r * .65, 215)
    c.poly([(x - r * .5, y + r * .1), (x, y - r * .45), (x + r * .5, y + r * .1)], 120); c.circle(x, y + r * .06, r * .3, 150)
    c.circle(x - r * .1, y - r * .03, r * .12, 250); c.circle(x + r * .15, y + r * .12, r * .08, 250)
    fx = x - r - 19; c.rect(fx - 9, y - r, 18, 2 * r, 0, 4)
    for k in (-5, 0, 5): c.rect(fx + k - 1.1, y - r * .9, 2.2, r * .62, 250, 1)
    c.rect(fx - 6.1, y - r * .36, 12.2, 5, 250, 2); c.rect(fx - 1.6, y - r * .3, 3.2, r * 1.2, 250, 1.5)
    kx = x + r + 19; c.rect(kx - 7, y - r, 14, 2 * r, 0, 4)
    c.poly([(kx + 2, y - r * .9), (kx - 5, y - r * .45), (kx - 4, y + r * .1), (kx + 2, y + r * .1)], 250); c.rect(kx - 1.4, y, 3.4, r * .9, 250, 1.5)
    return c.array()


def dither(a):
    a = a.copy(); h, w = a.shape; out = np.zeros((h, w), bool)
    for y in range(h):
        for x in range(w):
            o = a[y, x]; n = 255 if o > 127 else 0; out[y, x] = n > 0; e = o - n
            if x + 1 < w: a[y, x + 1] += e * 7 / 16
            if y + 1 < h:
                if x: a[y + 1, x - 1] += e * 3 / 16
                a[y + 1, x] += e * 5 / 16
                if x + 1 < w: a[y + 1, x + 1] += e / 16
    return out


def dots(bits, x0, y0, cell):
    """Dots as horizontal runs; a small random share twinkles."""
    rng = np.random.default_rng(7); tw = bits & (rng.random(bits.shape) < .09); groups = []
    which = rng.integers(0, 3, bits.shape)
    for cls, m in [("", bits & ~tw)] + [(f"t t{k}", tw & (which == k)) for k in range(3)]:
        d = []
        for y in range(m.shape[0]):
            x = 0
            while x < m.shape[1]:
                if m[y, x]:
                    s = x
                    while x < m.shape[1] and m[y, x]: x += 1
                    d.append(f"M{x0 + s * cell:g} {y0 + (y + .5) * cell:g}h{(x - s) * cell - cell * .22:g}")
                else: x += 1
        groups.append(f'<path class="{cls}" d="{"".join(d)}" stroke="{DOT}" stroke-width="{cell * .82:g}" fill="none"/>')
    return "".join(groups)


STYLE = ("<style>.t{animation:t 3.6s ease-in-out infinite}.t1{animation-delay:-1.2s}.t2{animation-delay:-2.4s}"
         "@keyframes t{50%{opacity:.15}}@media(prefers-reduced-motion:reduce){.t{animation:none}}</style>")

def text(x, y, s, size, fill, extra=""):
    return f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="{size}" fill="{fill}" {extra}>{escape(s)}</text>'

def svg(w, h, title, desc, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">'
            f'<title id="title">{escape(title)}</title><desc id="desc">{escape(desc)}</desc>{STYLE}{body}</svg>\n')

def frame(w, h, e):
    return (f'<rect width="{w}" height="{h}" rx="{e + 6}" fill="{EDGE}"/>'
            f'<rect x="{e}" y="{e}" width="{w - 2 * e}" height="{h - 2 * e}" rx="{e + 1}" fill="{BODY}" stroke="{LINE}"/>')

def featured():
    w, h = 1180, 430; px, py, pw, ph, cell = 35, 35, 500, 360, 2.5
    desc = "El negocio alquilaba fincas vacacionales y gestionaba todo por WhatsApp. Le construí su plataforma web, con backend propio y el catálogo en un solo lugar."
    b = frame(w, h, 13) + f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="6" fill="{INK}"/>' + dots(dither(finca(196, 140)), px + 5, py + 5, cell)
    b += f'<rect x="555" y="35" width="590" height="360" rx="6" fill="{PANEL}" stroke="{LINE}"/>'
    b += text(585, 98, "Nos fuimos de finca", 40, INK, 'font-weight="700"')
    for i, l in enumerate(textwrap.wrap(desc, 37)): b += text(585, 150 + i * 35, l, 24, "#3A3428")
    b += f'<path d="M555 345H1145" stroke="{LINE}"/><circle class="t" cx="592" cy="371" r="6" fill="#2F7D46"/>' + text(610, 378, "En producción", 20, MUTED)
    return svg(w, h, "Nos fuimos de finca", desc + " En producción.", b)

def card(name, desc, stack, art):
    w, h = 540, 720; cell = 3
    b = frame(w, h, 9) + f'<rect x="24" y="24" width="492" height="282" rx="6" fill="{INK}"/>' + dots(dither(art(160, 90)), 30, 30, cell)
    b += text(32, 362, name, 38, INK, 'font-weight="700"')
    for i, l in enumerate(textwrap.wrap(desc, 31)): b += text(32, 408 + i * 34, l, 25, "#3A3428")
    for i, l in enumerate(stack): b += text(32, 600 + i * 29, l, 21, ACCENT)
    b += f'<path d="M9 654H531" stroke="{LINE}"/>' + text(32, 690, "Ver repositorio", 21, INK, 'font-weight="700"') + text(508, 691, "→", 26, INK, 'text-anchor="end"')
    return svg(w, h, name, f"{desc} {' '.join(stack)}", b)

def button(label):
    w, h = 300, 76
    return svg(w, h, label, label, frame(w, h, 5) + text(150, 47, label, 25, INK, 'text-anchor="middle" font-weight="700"'))

CARDS = {
    "finca": featured,
    "jobdevs": lambda: card("Jobdevs", "Conecta empresas con aprendices y egresados del SENA: publican proyectos, reciben postulaciones y revisan entregas por hitos.", ["Python · Django", "PostgreSQL · Docker"], board),
    "pptmaps": lambda: card("PPTMaps", "Movilidad, clima y reportes ciudadanos de Medellín en un solo mapa, sin cruzar fuentes dispersas.", ["Python · FastAPI · React", "PostGIS · Redis"], city),
    "restoos": lambda: card("RestoOs", "Prototipo de escritorio para que restaurantes pequeños manejen mesas, cobros e inventario.", ["C# · .NET 8", "Windows Forms · SQL Server"], table),
    "email": lambda: button("Email"), "discord": lambda: button("Discord"),
}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path,
                        default=Path(__file__).resolve().parents[1] / "assets/cards-v1")
    out = parser.parse_args().output_dir
    out.mkdir(parents=True, exist_ok=True)
    for name, build in CARDS.items():
        source = build()
        ET.fromstring(source)
        (out / f"{name}.svg").write_text(source, encoding="utf-8")
    print(f"wrote {len(CARDS)} cards to {out}")


if __name__ == "__main__":
    main()
