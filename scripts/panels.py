#!/usr/bin/env python3
"""Generate self-contained animated terminal panels. Python standard library only."""

import argparse
from html import escape
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = ROOT / "assets/panels-v1"
NAMES = ("projects", "finca", "finca-mobile", "mrrobot", "jobdevs", "pptmaps", "restoos", "stack", "stack-mobile", "contact")
PALETTES = {
    "dark": {"bg": "#020604", "panel": "#04120A", "line": "#16452A",
             "text": "#D6FFE0", "muted": "#91B39D", "accent": "#00FF41"},
    "light": {"bg": "#F0FDF4", "panel": "#FFFFFF", "line": "#A4CDB0",
              "text": "#052E16", "muted": "#42654C", "accent": "#15803D"},
}
PROJECTS = (
    ("finca", "Nos fuimos de finca", "EN PRODUCCIÓN",
     ("Alquiler de fincas para vacaciones.", "Antes, todo se gestionaba por WhatsApp."), "PRIVATE / PRODUCTION"),
    ("mrrobot", "MrRobot", "NO INICIADO",
     ("Pentesting con IA", "Idea de sistema RAG"), "AI / RAG"),
    ("jobdevs", "Jobdevs", "REPOSITORIO",
     ("Empresas y talento SENA:", "postulaciones y entregas por hitos."), "SOURCE / 02"),
    ("pptmaps", "PPTMaps", "REPOSITORIO",
     ("Movilidad en Medellín:", "datos y alertas en un solo mapa."), "SOURCE / 03"),
    ("restoos", "RestoOs", "REPOSITORIO",
     ("Prototipo para restaurantes:", "mesas, cobros e inventario local."), "SOURCE / 04"),
)


def text(x, y, value, size=14, color="text", weight=400, **attrs):
    """Keep all user-facing strings escaped, including XML attribute values."""
    extra = " ".join(f'{k.replace("_", "-")}="{escape(str(v), quote=True)}"'
                     for k, v in attrs.items())
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
            f'fill="{{{color}}}" {extra}>{escape(value)}</text>')


def pulse(x, y):
    return (f'<circle cx="{x}" cy="{y}" r="3" fill="{{accent}}"/>'
            f'<circle class="motion" cx="{x}" cy="{y}" r="6" fill="none" '
            'stroke="{accent}" opacity="0.4">'
            '<animate attributeName="r" values="4;11" dur="3s" repeatCount="indefinite"/>'
            '<animate attributeName="opacity" values="0.5;0" dur="3s" repeatCount="indefinite"/>'
            '</circle>')


def shell(width, height, title, description, body, theme):
    """A shared visual frame; motion is decorative and never gates readable content."""
    palette = PALETTES[theme]
    markup = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}"
viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">
<title id="title">{escape(title)}</title>
<desc id="desc">{escape(description)}</desc>
<defs>
  <linearGradient id="surface" x2="1" y2="1">
    <stop stop-color="{{panel}}"/><stop offset="1" stop-color="{{bg}}"/>
  </linearGradient>
  <linearGradient id="beam"><stop stop-color="{{accent}}" stop-opacity="0"/>
    <stop offset="0.5" stop-color="{{accent}}" stop-opacity="0.6"/>
    <stop offset="1" stop-color="{{accent}}" stop-opacity="0"/></linearGradient>
  <pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse">
    <path d="M28 0H0V28" fill="none" stroke="{{line}}" stroke-opacity="0.3"/>
  </pattern>
  <clipPath id="bounds"><rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="14"/></clipPath>
</defs>
<style>
  text {{ font-family: 'DejaVu Sans Mono', 'Liberation Mono', Consolas, monospace; }}
  @media (prefers-reduced-motion: reduce) {{ .motion {{ display: none; }} }}
</style>
<g clip-path="url(#bounds)">
  <rect width="{width}" height="{height}" fill="url(#surface)"/>
  <rect width="{width}" height="{height}" fill="url(#grid)"/>
  <rect x="0" y="0" width="{width}" height="3" fill="{{accent}}" opacity="0.55"/>
  <rect class="motion" width="180" height="3" fill="url(#beam)">
    <animate attributeName="x" values="-180;{width}" dur="7s" repeatCount="indefinite"/>
  </rect>
  {body}
</g>
<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="14" fill="none" stroke="{{line}}"/>
</svg>
'''
    for key, value in palette.items():
        markup = markup.replace("{" + key + "}", value)
    return markup


def section(theme):
    body = text(28, 32, "01 / PROJECT EXPLORER", 11, "muted", letter_spacing=2)
    body += text(28, 70, "$ ls projects/", 27, "text", 700)
    body += text(28, 100, "Producción, experimentación y código.", 14, "muted")
    body += text(758, 53, "04 PROYECTOS", 16, "accent", 700)
    body += text(758, 81, "SELECT / EXPLORE", 11, "muted")
    body += pulse(925, 29)
    return shell(960, 124, "Proyectos de Dylan Ospina",
                 "Cuatro proyectos destacados. Selecciona una tarjeta para explorar su repositorio cuando sea público.",
                 body, theme)


def project(data, index, theme, compact=False):
    slug, name, status, lines, label = data
    featured = slug == "finca"
    wide = featured and not compact
    width, height = (960, 240) if wide else (470, 272)
    body = text(26, 31, f"PROJECT / {index:02d}", 11, "muted", letter_spacing=2)
    body += pulse(width - 28, 27)
    body += text(26, 81, name, 32 if wide else 28, "text", 700)
    body += f'<path d="M26 101H{width - 26}" stroke="{{line}}"/>'
    body += text(26, 128, status, 11, "accent", 700, letter_spacing=1.5)
    for row, line in enumerate(lines):
        body += text(26, 158 + row * 23, line, 14, "muted")
    body += f'<path d="M26 {height - 53}H{width - 26}" stroke="{{line}}"/>'
    body += text(26, height - 25, label, 10, "muted", letter_spacing=1)
    body += text(width - 146, height - 25, "PRIVADO" if featured else "VER CÓDIGO >",
                 11, "accent", 700)
    if wide:
        # A schematic, not live telemetry: visible even when motion is disabled.
        for row in range(4):
            y = 57 + row * 30
            body += (f'<path d="M650 {y}h32l15 -10h66l15 10h110" '
                     'stroke="{line}" fill="none"/>')
            body += f'<circle cx="{718 + row * 33}" cy="{y - 10}" r="3" fill="{{accent}}"/>'
        body += text(650, 182, "PRODUCTION / PRIVATE SOURCE", 11, "muted")
        body += ('<circle class="motion" r="4" fill="{accent}">'
                 '<animateMotion path="M650 57h32l15 -10h66l15 10h110" '
                 'dur="5s" repeatCount="indefinite"/></circle>')
    else:
        # Wireframe geometry is intentionally abstract: no unverified product UI.
        body += ('<g fill="none" stroke="{accent}" opacity="0.35">'
                 '<path d="M353 48v-9h14m44 0h14v9m0 48v9h-14m-44 0h-14v-9"/>'
                 '<path d="M389 44l26 15v30l-26 15-26-15V59zM363 59l26 15 26-15M389 74v30"/>'
                 '<circle cx="389" cy="74" r="41" stroke="{line}"/>'
                 '</g><g class="motion" fill="{accent}">'
                 '<circle cx="389" cy="33" r="2.5"/>'
                 f'<animateTransform attributeName="transform" type="rotate" '
                 f'from="0 389 74" to="360 389 74" dur="{18 + index * 2}s" '
                 'repeatCount="indefinite"/></g>')
        # Staggered scanning ticks add movement without hiding or flashing text.
        body += (f'<path class="motion" d="M{width - 90} 27h34" stroke="{{accent}}" '
                 'stroke-dasharray="6 8" opacity="0.6">'
                 f'<animate attributeName="stroke-dashoffset" values="0;-28" dur="{3 + index}s" '
                 'repeatCount="indefinite"/></path>')
    return shell(width, height, name, " · ".join((status, *lines)), body, theme)


def stack(theme, compact=False):
    body = text(28, 34, "02 / ENGINEERING TOOLKIT", 11, "muted", letter_spacing=2)
    body += text(28, 74, "$ cat tech-stack.yaml", 27, "text", 700)
    groups = (
        ("01", "BACKEND", ("Python / Django", "FastAPI / Node.js")),
        ("02", "FRONTEND", ("JavaScript / React", "HTML / CSS")),
        ("03", "DATABASES", ("PostgreSQL", "MySQL")),
        ("04", "TOOLS / INFRA", ("Docker / Linux / Bash", "Git / GitHub Actions")),
    )
    symbols = (
        'M0 0h68v46H0zM0 12h68M10 6h3m5 0h3m5 0h3M24 23l-8 7 8 7m20-14 8 7-8 7',
        'M0 0h68v46H0zM0 12h68M8 21h15v17H8zM32 22h27m-27 8h27m-27 8h16',
        'M4 8c0-12 60-12 60 0s-60 12-60 0v30c0 12 60 12 60 0V8M4 23c0 12 60 12 60 0',
        'M0 10l34-14 34 14-34 14zM0 23l34 14 34-14M0 36l34 14 34-14',
    )
    for i, (number, label, lines) in enumerate(groups):
        x = 12 if compact else 24 + (i % 2) * 466
        y = 100 + (i if compact else i // 2) * 154
        body += (f'<rect x="{x}" y="{y}" width="446" height="134" rx="8" '
                 'fill="{panel}" stroke="{line}"/>')
        body += text(x + 18, y + 28, number, 11, "accent", 700)
        body += text(x + 57, y + 28, label, 12, "muted", letter_spacing=1)
        for row, line in enumerate(lines):
            body += text(x + 18, y + 64 + row * 27, line, 17, "text", 700)
        body += (f'<g transform="translate({x + 350} {y + 51})" fill="none" '
                 f'stroke="{{accent}}" stroke-width="1.5" opacity="0.35"><path d="{symbols[i]}"/></g>')
        body += (f'<path d="M{x + 18} {y + 117}h410" stroke="{{line}}"/>'
                 f'<path class="motion" d="M{x + 18} {y + 117}h410" stroke="{{accent}}" '
                 'stroke-dasharray="28 382" opacity="0.65">'
                 f'<animate attributeName="stroke-dashoffset" values="410;0" dur="{6 + i}s" '
                 'repeatCount="indefinite"/></path>')
    width, height = (470, 754) if compact else (960, 446)
    body += text(28, height - 22, "FULL STACK / COLOMBIA / UTC-5", 11, "muted", letter_spacing=1)
    body += pulse(width - 35, height - 25)
    return shell(width, height, "Stack de desarrollo Full Stack",
                 "Python, Django, FastAPI, Node.js, JavaScript, React, HTML, CSS, PostgreSQL, MySQL, Docker, Linux, Bash, Git y GitHub Actions.",
                 body, theme)


def contact(theme):
    body = text(28, 33, "03 / OPEN A CHANNEL", 11, "muted", letter_spacing=2)
    body += text(28, 74, "$ connect --socials", 27, "text", 700)
    body += text(28, 103, "GitHub / Discord / Email", 14, "muted")
    body += text(685, 62, "COLOMBIA / UTC-5", 15, "accent", 700)
    body += pulse(925, 29)
    return shell(960, 126, "Contacto de Dylan Ospina",
                 "Canales de contacto: GitHub, Discord y correo electrónico. Enlaces debajo del panel.",
                 body, theme)


def generate(output):
    """Write only this generator's owned assets; leave the main banner untouched."""
    output.mkdir(parents=True, exist_ok=True)
    for theme in PALETTES:
        assets = {"projects": section(theme), "stack": stack(theme), "contact": contact(theme),
                  "finca-mobile": project(PROJECTS[0], 0, theme, compact=True),
                  "stack-mobile": stack(theme, compact=True)}
        assets.update({data[0]: project(data, i, theme) for i, data in enumerate(PROJECTS)})
        for name, svg in assets.items():
            (output / f"{name}-{theme}.svg").write_text(svg, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT,
                        help="output directory (default: assets/panels-v1 under the repository root)")
    args = parser.parse_args()
    generate(args.output_dir)
    print(f"wrote {len(NAMES) * len(PALETTES)} panels to {args.output_dir}")


if __name__ == "__main__":
    main()
