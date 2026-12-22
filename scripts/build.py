"""Draws the top panel and buttons of the README, in a dark and a light version.

    pip install fonttools
    python scripts/build.py

Edit the text below and run it again. All text becomes vector paths, because GitHub does not load
fonts or bitmaps inside SVG images.
"""
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

HERE = Path(__file__).parent
OUT = HERE.parent / "assets"
W = 880  # about the width of a README on GitHub, so the text is shown near its real size

# ---------- Content ----------

DETAILS = [
    ("education", "Computer Science Undergraduate"),
    ("location", "Gampaha, Sri Lanka"),
    ("frontend", "React, Next.js, TypeScript, Tailwind CSS"),
    ("backend", "Node.js, Express, Laravel, PHP"),
    ("devops", "Docker, GitHub Actions, Linux, Netlify, Vercel"),
    ("community", "IEEE Computer Society, Chairperson"),
    ("building", "SyncFlow and Loomora"),
]

# ---------- Colours: GitHub's own surfaces with the README's indigo and cyan ----------


def rgb(color):
    return [int(color[i : i + 2], 16) for i in (1, 3, 5)]


def mix(a, b, share):
    """share of a, the rest b"""
    return "#" + "".join(f"{round(x * share + y * (1 - share)):02x}" for x, y in zip(rgb(a), rgb(b)))


DARK = dict(bg="#0d1117", surface="#151b23", fg="#f0f6fc", muted="#9198a1", line="#171d26", strong="#30363d", accent="#8b93ff", second="#22c3dd")
LIGHT = dict(bg="#ffffff", surface="#f6f8fa", fg="#1f2328", muted="#59636e", line="#f3f5f8", strong="#d1d9e0", accent="#4f46e5", second="#0e7490")
PRIMARY, PRIMARY_INK = "#4f46e5", "#ffffff"

# ---------- Text ----------


def num(v):
    return f"{v:.2f}".rstrip("0").rstrip(".") if "." in f"{v:.2f}" else f"{v:.2f}"


class Font:
    def __init__(self, file, weight=None, tracking=0.0):
        font = TTFont(HERE / "fonts" / file)
        if weight:
            font = instantiateVariableFont(font, {"wght": weight})
        self.glyphs, self.cmap, self.hmtx = font.getGlyphSet(), font.getBestCmap(), font["hmtx"]
        self.em, self.tracking = font["head"].unitsPerEm, tracking

    def width(self, text, size):
        return sum(self.hmtx[self.cmap[ord(c)]][0] / self.em + self.tracking for c in text) * size

    def path(self, text, size, x=0, y=0):
        pen, scale = SVGPathPen(self.glyphs, num), size / self.em
        for c in text:
            name = self.cmap[ord(c)]
            self.glyphs[name].draw(TransformPen(pen, (scale, 0, 0, -scale, x, y)))
            x += (self.hmtx[name][0] / self.em + self.tracking) * size
        return pen.getCommands()


HEAD = Font("DMSans.ttf", 300, -0.02)
BODY = Font("Inter.ttf", 400)
STRONG = Font("Inter.ttf", 500)
MONO = Font("IBMPlexMono-Medium.ttf")


SHARED = {}  # letters used in the current image: each is defined once and reused


def text(font, s, size, x, y, fill, anchor="start"):
    x -= {"start": 0, "middle": 0.5, "end": 1}[anchor] * font.width(s, size)
    scale, uses, at = size / font.em, "", 0
    for c in s:
        if c != " ":
            if (font, c) not in SHARED:
                SHARED[font, c] = (f"t{len(SHARED)}", font.path(c, font.em))
            uses += f'<use href="#{SHARED[font, c][0]}" x="{round(at)}"/>'
        at += font.width(c, font.em)
    return f'<g fill="{fill}" transform="translate({num(x)} {num(y)}) scale({scale:.5f})">{uses}</g>'


# ---------- Sheets ----------


def sheet(t, height, body, label, defs=""):
    """A blueprint sheet: a fine grid with a stronger line every five cells, fading out downwards."""
    left = W / 2 % 24
    fine = "".join(f"M{num(x)} 0V{height}" for x in frange(left, W, 24)) + "".join(f"M0 {y}H{W}" for y in range(24, height, 24))
    bold = "".join(f"M{num(x)} 0V{height}" for x in frange(W / 2 % 120, W, 120)) + "".join(f"M0 {y}H{W}" for y in range(120, height, 120))
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" width="{W}" height="{height}" role="img" aria-label="{label}">'
        f'<defs><clipPath id="c"><rect width="{W}" height="{height}" rx="12"/></clipPath>'
        f'<linearGradient id="f" x2="0" y2="1"><stop offset=".45" stop-color="{t["bg"]}" stop-opacity="0"/><stop offset="1" stop-color="{t["bg"]}"/></linearGradient>{defs}</defs>'
        f'<g clip-path="url(#c)"><rect width="{W}" height="{height}" fill="{t["bg"]}"/>'
        f'<g fill="none" opacity=".75"><path stroke="{t["line"]}" d="{fine}"/><path stroke="{t["strong"]}" d="{bold}"/></g>'
        f'<rect width="{W}" height="{height}" fill="url(#f)"/>{body}</g>'
        f'<rect x=".5" y=".5" width="{W - 1}" height="{height - 1}" rx="11.5" fill="none" stroke="{t["strong"]}"/></svg>'
    )


def frange(start, stop, step):
    while start < stop:
        yield start
        start += step


def intro(t, dark):
    height, x = 290, 430
    body = f'<circle cx="150" cy="145" r="300" fill="url(#s)"/>'
    body += text(MONO, "Hi, I'm", 15, 34, 112, t["second"]) + text(HEAD, "Anjula Nadeeshan", 46, 32, 160, t["fg"])
    body += text(STRONG, "Full-Stack Developer and DevOps Enthusiast", 16, 34, 194, t["accent"])
    y = 48
    for i, (label, value) in enumerate(DETAILS):
        if i:
            body += f'<path stroke="{t["strong"]}" d="M{x} {y - 21.5}H848"/>'
        body += text(MONO, label, 12.5, x, y, t["second"]) + text(BODY, value, 14, x + 92, y, t["fg"])
        y += 34
    defs = f'<radialGradient id="s"><stop stop-color="{PRIMARY}" stop-opacity="{".28" if dark else ".12"}"/><stop offset="1" stop-color="{PRIMARY}" stop-opacity="0"/></radialGradient>'
    return sheet(t, height, body, "Anjula Nadeeshan, Full-Stack Developer and DevOps Enthusiast", defs)


def button(label, primary=False):
    def draw(t, dark):
        w = round(STRONG.width(label, 14) + 38)
        fill, edge, ink = (PRIMARY, PRIMARY, PRIMARY_INK) if primary else (t["surface"], t["strong"], t["fg"])
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 42" width="{w}" height="42" role="img" aria-label="{label}">'
            f'<rect x=".5" y=".5" width="{w - 1}" height="41" rx="6" fill="{fill}" stroke="{edge}"/>{text(STRONG, label, 14, w / 2, 26, ink, "middle")}</svg>'
        )

    return draw


images = {
    "intro": intro,
    "link-portfolio": button("View portfolio", True),
    "link-cv": button("Download CV"),
    "link-linkedin": button("LinkedIn"),
    "link-email": button("Email"),
}
OUT.mkdir(exist_ok=True)
for name, draw in images.items():
    for theme, tokens in (("dark", DARK), ("light", LIGHT)):
        file = OUT / f"{name}-{theme}.svg"
        SHARED.clear()
        svg = draw(tokens, theme == "dark")
        letters = "".join(f'<path id="{i}" d="{d}"/>' for i, d in SHARED.values())
        file.write_text(svg.replace("</svg>", f"<defs>{letters}</defs></svg>"), "utf8", newline="\n")
        print(f"{file.name}  {file.stat().st_size / 1024:.0f} KB")
