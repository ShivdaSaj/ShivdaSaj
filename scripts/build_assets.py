#!/usr/bin/env python3
"""Build the banner, project cards and buttons in assets/.

Edit the text in the CONTENT section, then run:
    pip install fonttools
    python3 scripts/build_assets.py

Text is converted to outlines, so it looks the same on every device. Needs the
Inter and JetBrains Mono fonts installed (Debian: fonts-inter, fonts-jetbrains-mono).
"""
import math
import subprocess
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

OUT = Path(__file__).resolve().parent.parent / "assets"

# ---------------------------------------------------------------- CONTENT
NAME = ("Sajin", "Shivdas")
TAGLINE = ("Cybersecurity Expert", "Digital forensics, governance and audit")
CARDS = {
    "infosec-toolkit": ("Infosec Tools", ["700 security and engineering", "tools in one workbench. 621 run", "entirely in your browser."], "infosectools.sajinshivdas.online"),
    "compliance-hub": ("Open Compliance Hub", ["Map and assess UAE IA, ISO 27001,", "PCI DSS, NIST CSF, GDPR and", "more in one open toolkit."], "compliance.sajinshivdas.online"),
    "cissp-mindmap": ("CISSP Mindmap", ["Zoomable mindmaps for all 8", "domains, with flashcards, practice", "tests and a study plan."], "mindmap.sajinshivdas.online"),
    "forensics-atlas": ("Forensics Atlas", ["519 DFIR tools and resources,", "organised by investigation phase,", "with 22 templates."], "forensics.sajinshivdas.online"),
}
BADGES = ["MSc Cyber Security", "CISSP", "CISM", "CISA", "CRISC"]
BUTTONS = {"profile": "Profile", "linkedin": "LinkedIn", "website": "Website", "blog": "Blog", "x": "X"}

THEMES = {
    "dark": dict(bg="#1d1c20", line="#3b3a41", ink="#eef0ee", soft="#b3b4ba", dim="#6a6a73", accent="#7fd6c2", on="#0b2620"),
    "light": dict(bg="#ffffff", line="#d2d2d8", ink="#18181b", soft="#55555e", dim="#a5a5af", accent="#0b7563", on="#ffffff"),
}

# ---------------------------------------------------------------- TEXT
_fonts = {}


def font(name):
    if name not in _fonts:
        family, style = name.split(":")
        path = subprocess.check_output(["fc-match", "-f", "%{file}", f"{family}:style={style}"], text=True)
        tt = TTFont(path)
        _fonts[name] = (tt, tt.getGlyphSet(), tt.getBestCmap(), tt["head"].unitsPerEm)
    return _fonts[name]


MONO = "JetBrains Mono:Medium"
SANS, BOLD = "Inter:Medium", "Inter:Bold"


def width(s, size, f):
    _, gs, cmap, upm = font(f)
    return sum(gs[cmap[ord(c)]].width for c in s) * size / upm


def text(s, x, y, size, f, cls):
    _, gs, cmap, upm = font(f)
    k = size / upm
    pen = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for c in s:
        g = gs[cmap[ord(c)]]
        g.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        x += g.width * k
    return f'<path class="{cls}" d="{pen.getCommands()}"/>'


def svg(w, h, title, t, css, body):
    colours = "".join(f".{k}{{fill:{v}}}" for k, v in t.items() if k != "line")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
            f"<title>{title}</title><style>{colours}.edge{{fill:{t['bg']};stroke:{t['line']}}}"
            f".wire{{fill:none;stroke:{t['line']};stroke-width:1.5}}.hot{{fill:none;stroke:{t['accent']};stroke-width:2.5;stroke-linecap:round;stroke-linejoin:round}}"
            f"{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>{body}</svg>\n")


# ---------------------------------------------------------------- BANNER
def hero(t):
    """A fingerprint that draws itself, with minutiae marks naming the credentials."""
    w, h = 1000, 340
    b = [f'<rect class="edge" x=".5" y=".5" width="{w-1}" height="{h-1}" rx="4"/>']
    b += [text(NAME[0], 48, 128, 92, BOLD, "ink"), text(NAME[1], 48, 216, 92, BOLD, "ink")]
    b += [text(s, 52, 262 + i * 28, 20, SANS, "soft") for i, s in enumerate(TAGLINE)]
    cx, cy = 720, 176
    css = [".rg{fill:none;stroke:%s;stroke-width:3.4;stroke-linecap:round;stroke-dasharray:1;animation:rg 16s ease-in-out infinite backwards}" % t["dim"],
           "@keyframes rg{0%{stroke-dashoffset:1}9%,92%{stroke-dashoffset:0}100%{stroke-dashoffset:1}}",
           "@keyframes mk{0%,12%{opacity:0}15%,90%{opacity:1}95%,100%{opacity:0}}.mk{animation:mk 16s linear infinite backwards}"]

    def ridge(r, a):  # a whorl, stretched downwards and slightly twisted
        wob = 1 + .035 * math.sin(3 * a + r * .05) + .02 * math.sin(5 * a - r * .09)
        rx, ry = r * .8 * wob, r * (1.02 if math.sin(a) < 0 else 1.2) * wob
        return cx + rx * math.cos(a) + r * .06 * math.sin(a), cy - 8 + ry * math.sin(a)

    for i in range(1, 15):
        r = i * 8.6
        # Leave gaps at varying places so the ridges end and fork like real ones.
        gaps = sorted((i * 2.399 + k * 2 * math.pi / (1 + i // 4)) % (2 * math.pi) for k in range(1 + i // 4))
        for k, g in enumerate(gaps):
            end = gaps[k + 1] if k + 1 < len(gaps) else gaps[0] + 2 * math.pi
            a0, a1 = g + 8 / r, end - 8 / r
            n = max(6, int((a1 - a0) * 9))
            pts = [ridge(r, a0 + (a1 - a0) * j / n) for j in range(n + 1)]
            if len(pts) > 2:
                b.append(f'<path class="rg" pathLength="1" style="animation-delay:{i*.12:.2f}s" d="M' + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + '"/>')
    marks = [("CISSP", 66, -2.5, -1), ("CISM", 84, -.55, 1), ("CISA", 75, 2.6, -1), ("CRISC", 92, .55, 1)]
    for i, (label, r, a, side) in enumerate(marks):
        x, y = ridge(r, a)
        ex = cx + side * 142
        tx = ex + 8 if side > 0 else ex - 8 - width(label, 17, BOLD)
        b.append(f'<g class="mk" style="animation-delay:{i*.5}s"><rect x="{x-7:.1f}" y="{y-7:.1f}" width="14" height="14" fill="{t["bg"]}"/>'
                 f'<path class="hot" d="M{x-7:.1f} {y-7:.1f}h14v14h-14zM{x+side*7:.1f} {y:.1f}H{ex}"/>{text(label, tx, y+6, 17, BOLD, "accent")}</g>')
    return svg(w, h, "Sajin Shivdas, Cybersecurity Expert: digital forensics, governance and audit", t, "".join(css), "".join(b))


# ---------------------------------------------------------------- CARDS
def art_toolkit():
    out = []
    for r in range(5):
        for c in range(5):
            i = (r * 7 + c * 3) % 11
            hot = i in (0, 4, 7)
            style = f' style="animation-delay:{-i*.7:.1f}s"' if hot else ""
            out.append(f'<rect class="{"accent tw" if hot else "dim"}" x="{c*18}" y="{r*18}" width="13" height="13" rx="3"{"" if hot else " opacity=\".55\""}{style}/>')
    return "@keyframes tw{0%,100%{opacity:1}50%{opacity:.25}}.tw{animation:tw 5s ease-in-out infinite}", "".join(out)


def art_compliance():
    out = []
    for i in range(4):
        y = i * 23
        out.append(f'<rect class="wire" x="1" y="{y+1}" width="15" height="15" rx="3"/>'
                   f'<rect class="dim" x="25" y="{y+6}" width="{[60,46,54,38][i]}" height="5" rx="2.5" opacity=".55"/>'
                   f'<path class="hot ck" pathLength="1" style="animation-delay:{i*.9}s" d="M4.500 {y+9}l3 3 6-7"/>')
    return "@keyframes ck{0%{stroke-dashoffset:1}8%,88%{stroke-dashoffset:0}100%{stroke-dashoffset:1}}.ck{stroke-dasharray:1;animation:ck 9s ease-out infinite backwards}", "".join(out)


def art_mindmap():
    lines, dots = [], []
    for i in range(8):  # one node per CISSP domain
        a = math.radians(i * 45 + 22.5)
        x, y = 44 + 37 * math.cos(a), 44 + 37 * math.sin(a)
        lines.append(f'<path class="wire" d="M44 44L{x:.1f} {y:.1f}"/>')
        dots.append(f'<circle class="dim" cx="{x:.1f}" cy="{y:.1f}" r="6"/><circle class="accent nd" style="animation-delay:{i}s" cx="{x:.1f}" cy="{y:.1f}" r="6"/>')
    return "@keyframes nd{0%{opacity:0}5%,85%{opacity:1}100%{opacity:0}}.nd{animation:nd 12s ease infinite backwards}", "".join(lines + dots) + '<circle class="accent" cx="44" cy="44" r="10"/>'


def art_forensics():
    dots = "".join(f'<circle cx="{8+c*15}" cy="{8+r*15}" r="2.600"/>' for r in range(6) for c in range(6))
    move = "@keyframes lens{0%,100%{transform:translate(0,0)}30%{transform:translate(26px,4px)}65%{transform:translate(8px,26px)}}.lens{animation:lens 11s ease-in-out infinite}"
    return move, (f'<g class="dim" opacity=".7">{dots}</g><clipPath id="l"><circle class="lens" cx="30" cy="30" r="20"/></clipPath>'
                  f'<g clip-path="url(#l)"><g class="accent">{dots.replace("2.600", "4.400")}</g></g>'
                  '<g class="lens"><circle class="hot" cx="30" cy="30" r="20"/><path class="hot" d="M45 45l12 12" style="stroke-width:4"/></g>')


ART = {"infosec-toolkit": art_toolkit, "compliance-hub": art_compliance, "cissp-mindmap": art_mindmap, "forensics-atlas": art_forensics}


def card(key, t):
    title, lines, url = CARDS[key]
    css, art = ART[key]()
    b = ['<rect class="edge" x=".5" y=".5" width="399" height="175" rx="12"/>', text(title, 22, 42, 20, BOLD, "ink")]
    b += [text(s, 22, 71 + i * 21, 14, SANS, "soft") for i, s in enumerate(lines)]
    b += [text(url, 22, 151, 12, MONO, "accent"), f'<g transform="translate(290 28)">{art}</g>']
    for s in lines:
        assert width(s, 14, SANS) < 256, (s, width(s, 14, SANS))
    return svg(400, 176, title, t, css, "".join(b))


def pill(label, t, solid):
    w = round(width(label, 14, BOLD)) + 28
    r = f'<rect class="{"accent" if solid else "edge"}" x=".5" y=".5" width="{w-1}" height="31" rx="7"/>'
    return svg(w, 32, label, t, "", r + text(label, 14, 21, 14, BOLD, "on" if solid else "ink"))


def main():
    OUT.mkdir(exist_ok=True)
    for name, t in THEMES.items():
        files = {"hero": hero(t)}
        files |= {f"card-{k}": card(k, t) for k in CARDS}
        files |= {"badge-" + b.lower().replace(" ", "-"): pill(b, t, False) for b in BADGES}
        files |= {f"link-{k}": pill(v, t, k == "profile") for k, v in BUTTONS.items()}
        for f, s in files.items():
            (OUT / f"{f}-{name}.svg").write_text(s)


if __name__ == "__main__":
    main()
