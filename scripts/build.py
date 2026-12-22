"""Draws the top panel and buttons of the README, in a dark and a light version.

    pip install fonttools
    python scripts/build.py

Edit the text below and run it again. All text becomes vector paths, because GitHub does not load
fonts or bitmaps inside SVG images. scripts/data/portrait.json comes from the portfolio's
lib/ascii-portrait.ts and lib/ascii-colors.ts.
"""
import json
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


def sheet(t, height, body, label, defs="", style=""):
    """A blueprint sheet: a fine grid with a stronger line every five cells, fading out downwards."""
    left = W / 2 % 24
    fine = "".join(f"M{num(x)} 0V{height}" for x in frange(left, W, 24)) + "".join(f"M0 {y}H{W}" for y in range(24, height, 24))
    bold = "".join(f"M{num(x)} 0V{height}" for x in frange(W / 2 % 120, W, 120)) + "".join(f"M0 {y}H{W}" for y in range(120, height, 120))
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" width="{W}" height="{height}" role="img" aria-label="{label}">'
        f'<defs><clipPath id="c"><rect width="{W}" height="{height}" rx="12"/></clipPath>'
        f'<linearGradient id="f" x2="0" y2="1"><stop offset=".45" stop-color="{t["bg"]}" stop-opacity="0"/><stop offset="1" stop-color="{t["bg"]}"/></linearGradient>{defs}</defs>{style}'
        f'<g clip-path="url(#c)"><rect width="{W}" height="{height}" fill="{t["bg"]}"/>'
        f'<g fill="none" opacity=".75"><path stroke="{t["line"]}" d="{fine}"/><path stroke="{t["strong"]}" d="{bold}"/></g>'
        f'<rect width="{W}" height="{height}" fill="url(#f)"/>{body}</g>'
        f'<rect x=".5" y=".5" width="{W - 1}" height="{height - 1}" rx="11.5" fill="none" stroke="{t["strong"]}"/></svg>'
    )


def frange(start, stop, step):
    while start < stop:
        yield start
        start += step


# ---------- Portrait: the same characters and colours as components/AsciiPortrait.tsx ----------

RAMP = " .:+*coxX#%@"
clamp = lambda v: max(0.0, min(1.0, v))


def portrait(t, dark, left, top, width):
    data = json.loads((HERE / "data/portrait.json").read_text("utf8"))
    cols, rows, cells, colors = data["cols"], data["rows"], data["cells"], data["colors"]
    cell = width / cols
    row_height = cell / data["ratio"]
    size = cell / 0.6
    used, lines = set(), []
    for row in range(rows):
        line = ""
        for col in range(cols):
            i = row * cols + col
            if cells[i] == "0":
                continue
            light = (int(cells[i], 16) - 1) / 14
            weight = 0.5 + 0.5 * (light if dark else 1 - light)
            glyph = max(1, round(weight * (len(RAMP) - 1)))
            # The page's soft edges: out at the bottom and at both sides.
            fade = clamp((1 - (row + 0.5) / rows) / 0.26) * clamp(min(col + 0.5, cols - col - 0.5) / cols / 0.14)
            alpha = (0.6 + 0.4 * glyph / (len(RAMP) - 1)) * fade
            if alpha < 0.04:
                continue
            ink = [int(colors[i * 6 + k : i * 6 + k + 2], 16) for k in (0, 2, 4)]
            luma = max(1, 0.299 * ink[0] + 0.587 * ink[1] + 0.114 * ink[2])
            shift = max(0, 1 - luma / 120) * 70 if dark else min(0, 190 - luma)
            gain = min(1, (120 + (luma - 120) * 0.45) / luma) if dark else 0.88
            # Mixed with the page here, so no character needs its own opacity.
            ink = [clamp((v + shift) * gain / 255) * 255 * alpha + p * (1 - alpha) for v, p in zip(ink, rgb(t["bg"]))]
            color = "#" + "".join(f"{min(255, round(v / 6) * 6):02x}" for v in ink)
            used.add(glyph)
            line += f'<use href="#g{glyph}" x="{num((col + 0.5) * cell)}" fill="{color}" stroke="{color}"/>'
        if line:
            lines.append(f'<g transform="translate({num(left)} {num(top + (row + 0.5) * row_height)})"><g class="r" style="animation-delay:{row * 14}ms">{line}</g></g>')
    # Centred on the middle of the lowercase letters, like textBaseline = "middle".
    glyphs = "".join(f'<path id="g{g}" d="{MONO.path(RAMP[g], size, -size * 0.3, size * 0.3)}"/>' for g in sorted(used))
    return glyphs, f'<g stroke-width="{num(cell * 0.09)}">{"".join(lines)}</g>', rows * row_height


def hero(t, dark):
    width, height, left = 480, 440, -34
    face_top = height - width / 132 / 0.7 * 81 - 8
    glyphs, face, _ = portrait(t, dark, left, face_top, width)
    body = f'<circle cx="330" cy="230" r="230" fill="url(#s)"/>{face}'
    x = 430
    body += text(MONO, "Hi, I'm", 15, x, 60, t["second"]) + text(HEAD, "Anjula Nadeeshan", 46, x - 2, 108, t["fg"])
    body += text(STRONG, "Full-Stack Developer and DevOps Enthusiast", 16, x, 142, t["accent"])
    y = 188
    for i, (label, value) in enumerate(DETAILS):
        if i:
            body += f'<path stroke="{t["strong"]}" d="M{x} {y - 21.5}H848"/>'
        body += text(MONO, label, 12.5, x, y, t["second"]) + text(BODY, value, 14, x + 92, y, t["fg"])
        y += 34
    defs = f'<radialGradient id="s"><stop stop-color="{PRIMARY}" stop-opacity="{".28" if dark else ".12"}"/><stop offset="1" stop-color="{PRIMARY}" stop-opacity="0"/></radialGradient>{glyphs}'
    # Plays once and then rests, so the page has nothing to redraw. Without animation everything is simply visible.
    style = (
        "<style>@media (prefers-reduced-motion:no-preference){.r{animation:r .7s ease-out backwards}}"
        "@keyframes r{0%{opacity:.35;transform:translateX(-10px)}}</style>"
    )
    return sheet(t, height, body, "Portrait of Anjula Nadeeshan drawn with text characters, next to a short profile", defs, style)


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
    "hero": hero,
    "button-portfolio": button("View portfolio", True),
    "button-cv": button("Download CV"),
    "button-linkedin": button("LinkedIn"),
    "button-email": button("Email"),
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
