"""Draws the README images in the style of anjulanadeeshan.me, in a dark and a light version.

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

STACK = [
    ("01 User interface", ["HTML", "CSS", "Tailwind CSS"]),
    ("02 Frontend", ["Next.js", "React", "TypeScript", "JavaScript"]),
    ("03 Backend and APIs", ["NestJS", "Node.js", "Express", "Laravel", "PHP"]),
    ("04 Database", ["Prisma", "PostgreSQL", "MongoDB", "MySQL"]),
    ("05 Deployment", ["Docker", "Linux", "Netlify", "Vercel"]),
    ("06 Tools", ["Git", "GitHub Actions", "Figma"]),
]
MAIN = {"React", "Next.js", "TypeScript", "Node.js", "Laravel"}

ABOUT = [
    "I'm a Computer Science undergraduate at the University of Jaffna.",
    "I build full-stack web applications, from responsive interfaces to secure APIs, database systems and admin dashboards.",
    "I lead the IEEE Computer Society student chapter as Chairperson.",
]
DETAILS = [
    ("Location", "Gampaha, Sri Lanka"),
    ("Education", "University of Jaffna"),
    ("Degree", "BSc (Hons) in Computer Science"),
    ("Learning", "DevOps, CI/CD and deployments"),
    ("Availability", "Open to internships and roles"),
]
PROJECTS = [  # file, title, summary, stack, status
    ("syncflow", "SyncFlow", "Keeps a student's projects, deadlines, time and logbook in one place.", "Next.js, NestJS, PostgreSQL, Prisma", "In progress"),
    ("loomora", "Loomora", "A fashion storefront with a protected admin workspace to run it.", "React, Node.js, Express, MongoDB", "Live"),
    ("coolcodex", "CoolCodex", "Website for a software company building POS, ERP, mobile and cloud solutions.", "React, Tailwind CSS", "Live"),
    ("salon-vindy", "Salon Vindy", "Lets salon customers check prices and book on WhatsApp from a phone.", "Next.js, TypeScript, Tailwind CSS", "Live"),
    ("serendia-gems", "Serendia Gems", "Presents Sri Lankan gemstones to buyers with collections and product pages.", "Next.js, TypeScript, team project", "Live"),
    ("wms", "Warehouse Management", "Stock, suppliers, invoices and point of sale, built by a team.", "React, TypeScript, Laravel, PHP", "In progress"),
]

# ---------- Colours, from the portfolio's globals.css ----------


def rgb(color):
    return [int(color[i : i + 2], 16) for i in (1, 3, 5)]


def mix(a, b, share):
    """share of a, the rest b"""
    return "#" + "".join(f"{round(x * share + y * (1 - share)):02x}" for x, y in zip(rgb(a), rgb(b)))


DARK = dict(bg="#1d1a18", surface="#26221f", fg="#f3f1ee", muted="#b5b0a9", line="#36312d", strong="#4a443f", accent="#5cb8ff", green="#4cc77a")
LIGHT = dict(bg="#fcfbfa", surface="#ffffff", fg="#322e2b", muted="#5c5854", line="#eeedeb", strong="#dad7d3", accent="#0069b4", green="#1b7f3e")
DARK["wire"], DARK["wire_strong"] = mix(DARK["muted"], DARK["bg"], 0.38), mix(DARK["muted"], DARK["bg"], 0.85)
LIGHT["wire"], LIGHT["wire_strong"] = mix(LIGHT["muted"], LIGHT["bg"], 0.5), mix(LIGHT["fg"], LIGHT["bg"], 0.75)
SIGNAL, SIGNAL_INK = "#f8c03f", "#322e2b"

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

    def wrap(self, text, size, width):
        lines = [""]
        for word in text.split():
            longer = f"{lines[-1]} {word}".strip()
            if lines[-1] and self.width(longer, size) > width:
                lines.append(word)
            else:
                lines[-1] = longer
        return lines


HEAD = Font("DMSans.ttf", 300, -0.02)
TITLE = Font("DMSans.ttf", 400, -0.02)
BODY = Font("Inter.ttf", 400)
STRONG = Font("Inter.ttf", 500)
MONO = Font("IBMPlexMono-Medium.ttf")
ICONS = json.loads((HERE / "data/icons.json").read_text("utf8"))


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


def chip_width(name):
    return 41 + MONO.width(name, 11.5)


def chip(t, name, x, y, strong=False):
    """A tool with its logo; x and y are the top left corner, 30 high."""
    ink = t["fg"] if strong else t["muted"]
    return (
        f'<rect x="{num(x + 0.5)}" y="{num(y + 0.5)}" width="{num(chip_width(name) - 1)}" height="29" rx="4" fill="{t["surface"]}" stroke="{t["wire_strong"] if strong else t["wire"]}"/>'
        f'<path fill="{ink}" transform="translate({num(x + 10)} {num(y + 8)}) scale(.5833)" d="{ICONS[name]}"/>' + text(MONO, name, 11.5, x + 31, y + 19, ink)
    )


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


def heading(t, eyebrow, title):
    return text(MONO, eyebrow, 13, 32, 44, t["accent"]) + text(HEAD, title, 38, 31, 86, t["fg"])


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


POINTS = [(36, 25), (68, 44), (30, 63), (62, 84)]
LINKS = [(0, 1), (1, 2), (2, 3), (0, 2), (1, 3)]


def hero(t, dark):
    width, top = 476, 86
    left = (W - width) / 2
    glyphs, face, height = portrait(t, dark, left, top, width)
    body = f'<circle cx="{left + width * .8}" cy="{top + height * .5}" r="230" fill="url(#s)"/>'
    body += text(HEAD, "Hi, I'm Anjula Nadeeshan", 54, W / 2, 66, t["fg"], "middle") + face
    for tools, mirrored in ((["Next.js", "React", "TypeScript", "Tailwind CSS"], False), (["Node.js", "Express", "MongoDB", "Docker"], True)):
        at = [(W - x * left / 100 if mirrored else x * left / 100, top + y * height / 100) for x, y in POINTS]
        body += f'<path class="e" fill="none" stroke="{t["wire"]}" d="' + "".join(f"M{num(at[a][0])} {num(at[a][1])}L{num(at[b][0])} {num(at[b][1])}" for a, b in LINKS) + '"/>'
        for name, (x, y) in zip(tools, at):
            x = max(12, min(W - 12 - chip_width(name), x - chip_width(name) / 2))
            body += f'<g class="e">{chip(t, name, x, y - 15)}</g>'
    y, a, b = 110, left + width * 0.2, left + width * 0.8
    body += f'<path stroke="{t["accent"]}" d="M{num(a - 36)} {y - 3.5}h36M{num(b)} {y - 3.5}h36"/>'
    body += text(MONO, "Gampaha, Sri Lanka", 11.5, a - 44, y, t["muted"], "end") + text(MONO, "IEEE CS SBC UOJ Chairperson", 11.5, b + 44, y, t["muted"])
    y = top + height + 18
    body += text(MONO, "Full-Stack Developer", 14, W / 2, y, t["accent"], "middle")
    body += text(BODY, "I build SaaS and e-commerce apps with React, Next.js, Node.js and Laravel.", 16, W / 2, y + 28, t["muted"], "middle")
    defs = f'<radialGradient id="s"><stop stop-color="#09f" stop-opacity=".16"/><stop offset="1" stop-color="#09f" stop-opacity="0"/></radialGradient>{glyphs}'
    # Plays once and then rests, so the page has nothing to redraw. Without animation everything is simply visible.
    style = (
        "<style>@media (prefers-reduced-motion:no-preference){.r{animation:r .7s ease-out backwards}.e{animation:e .8s 1.1s ease-out backwards}}"
        "@keyframes r{0%{opacity:.35;transform:translateX(-10px)}}@keyframes e{0%{opacity:.35}}</style>"
    )
    return sheet(t, round(y + 54), body, "Portrait of Anjula Nadeeshan drawn with text characters", defs, style)


def about(t, dark):
    body, y = heading(t, "About", "Behind the code."), 126
    for paragraph in ABOUT:
        for line in BODY.wrap(paragraph, 15, 372):
            body += text(BODY, line, 15, 32, y, t["muted"])
            y += 24
        y += 10
    end, y = y, 58
    for i, (label, value) in enumerate(DETAILS):
        if i:
            body += f'<path stroke="{t["strong"]}" d="M456 {y - 25.5}H848"/>'
        body += text(MONO, label, 12, 456, y, t["muted"])
        x = 570
        if label == "Availability":
            body += f'<circle cx="{x + 4}" cy="{y - 5}" r="4" fill="{t["green"]}"/>'
            x += 16
        body += text(STRONG, value, 14, x, y, t["fg"])
        y += 42
    return sheet(t, max(end, y) + 4, body, "About")


def stack(t, dark):
    body, y = heading(t, "Tech stack", "How I build."), 116
    for i, (label, tools) in enumerate(STACK):
        if i:
            body += f'<path stroke="{t["line"]}" d="M32 {y - 8.5}H848"/>'
        body += text(MONO, label, 12, 32, y + 19, t["muted"])
        x = 208
        for name in tools:
            if x > 208:
                body += f'<path stroke="{t["wire"]}" d="M{num(x - 14)} {y + 15.5}h14"/>'
            body += chip(t, name, x, y, name in MAIN)
            x += chip_width(name) + 14
        y += 47
    return sheet(t, y + 10, body, "Tech stack")


def projects_heading(t, dark):
    return sheet(t, 116, heading(t, "Work", "Featured projects"), "Featured projects")


def card(title, summary, tools, status):
    def draw(t, dark):
        w, h = 432, 176
        body = text(TITLE, title, 24, 24, 46, t["fg"])
        tone = t["green"] if status == "Live" else t["accent"]
        right = w - 24 - MONO.width(status, 11.5)
        body += f'<circle cx="{num(right - 10)}" cy="38" r="3.5" fill="{tone}"/>' + text(MONO, status, 11.5, right, 42, t["muted"])
        for i, line in enumerate(BODY.wrap(summary, 15, w - 48)):
            body += text(BODY, line, 15, 24, 80 + i * 23, t["muted"])
        body += f'<path stroke="{t["line"]}" d="M24 128.5H{w - 24}"/>' + text(MONO, tools, 11.5, 24, 152, t["muted"])
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{title}">'
            f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="11.5" fill="{t["surface"]}" stroke="{t["strong"]}"/>{body}</svg>'
        )

    return draw


def button(label, primary=False):
    def draw(t, dark):
        w = round(STRONG.width(label, 14) + 38)
        fill, edge, ink = (SIGNAL, SIGNAL, SIGNAL_INK) if primary else (t["surface"], t["strong"], t["fg"])
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 42" width="{w}" height="42" role="img" aria-label="{label}">'
            f'<rect x=".5" y=".5" width="{w - 1}" height="41" rx="6" fill="{fill}" stroke="{edge}"/>{text(STRONG, label, 14, w / 2, 26, ink, "middle")}</svg>'
        )

    return draw


images = {"hero": hero, "about": about, "stack": stack, "projects": projects_heading}
images |= {f"project-{file}": card(*rest) for file, *rest in PROJECTS}
images |= {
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
