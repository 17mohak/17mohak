"""Draws the README artwork. Each letter of MOHAK is filled with real material from one project.
Run: python build.py   (needs fonttools, plus Georgia and Consolas installed)"""
import json, math, random, pathlib
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

OUT = pathlib.Path(__file__).parent / "assets"
DATA = json.loads((pathlib.Path(__file__).parent / "data.json").read_text(encoding="utf8"))
H = 360
f = lambda v: f"{v:.1f}".rstrip("0").rstrip(".") if "." in f"{v:.1f}" else f"{v:.1f}"

class Font:
    def __init__(s, path):
        s.t = TTFont(path); s.g = s.t.getGlyphSet(); s.c = s.t.getBestCmap(); s.u = s.t["head"].unitsPerEm
    def width(s, text, size): return sum(s.g[s.c[ord(c)]].width for c in text) * size / s.u
    def path(s, text, x, y, size):
        k = size / s.u; pen = SVGPathPen(s.g, ntos=f)
        for c in text:
            g = s.g[s.c[ord(c)]]; g.draw(TransformPen(pen, (k, 0, 0, -k, x, y))); x += g.width * k
        return pen.getCommands()

GEO, MONO = Font("C:/Windows/Fonts/georgia.ttf"), Font("C:/Windows/Fonts/consolab.ttf")

# ---------- letterforms: heavy, tiny counters, so there is room for the material ----------
SHAPES = {
 "M": (276, "M0 0H92L138 128L184 0H276V360H192V176L156 280H120L84 176V360H0Z"),
 "O": (268, "M134 0C222 0 268 62 268 180S222 360 134 360S0 298 0 180S46 0 134 0ZM134 138A42 42 0 1 0 134 222A42 42 0 1 0 134 138Z"),
 "H": (214, "M0 0H88V132H126V0H214V360H126V222H88V360H0Z"),
 "A": (254, "M76 0H178L254 360H164L154 300H100L90 360H0ZM127 104L108 220H146Z"),
 "K": (232, "M0 0H88V128L134 0H230L164 172L232 360H134L88 232V360H0Z"),
}
BASE = {"M": "#5a2be2", "O": "#0a7d55", "H": "#ffd21f", "A": "#ff5533", "K": "#5cb8ff"}

def art_M(w):
    """Six prompts, one ridge each: GPT-2's top candidates by layer. Amber is the final answer."""
    o = []; rows = DATA["traces"]; step = H / len(rows); X = lambda i: -6 + i * (w + 12) / 11
    for r, cands in enumerate(rows):
        base = (r + 1) * step - 3; Y = lambda p: base - math.sqrt(p) * step * .92
        def curve(ps):
            pts = [(X(i), Y(p)) for i, p in enumerate(ps)]; d = f"M{f(pts[0][0])} {f(pts[0][1])}"
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                m = (x0 + x1) / 2; d += f"C{f(m)} {f(y0)} {f(m)} {f(y1)} {f(x1)} {f(y1)}"
            return d
        win = curve(cands[0])
        o.append(f'<path d="{win}V{f(base)}H-6Z" fill="#ffb52e" opacity=".22"/>')
        for ps in cands[1:]:
            o.append(f'<path class="dr" style="animation-delay:{r*.12:.2f}s" pathLength="1" d="{curve(ps)}" fill="none" stroke="#c9b3ff" stroke-width="2"/>')
        o.append(f'<path class="dr" style="animation-delay:{.4+r*.12:.2f}s" pathLength="1" d="{win}" fill="none" stroke="#ffb52e" stroke-width="5" stroke-linecap="round"/>')
        o.append(f'<path class="sp" style="animation-delay:{2.4+r*.35:.2f}s" pathLength="1" d="{win}" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round"/>')
    return "".join(o)

def art_O(w):
    """Fourteen leagues. Hollow: no gap. Solid: how far the market sits above the model for non-UEFA players."""
    o = [f'<rect y="{i*45}" width="{w}" height="45" fill="#086a48"/>' for i in range(0, 8, 2)]
    o.append(f'<g fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="3"><path d="M0 180H{w}"/><circle cx="134" cy="180" r="58"/></g>')
    # One scale for every lane. Long lanes go in the wide rows, clear of the centre circle.
    n = len(DATA["gaps"]); lanes = zip([3, 10, 2, 11, 4, 9, 1, 12, 0, 13, 5, 8, 6, 7], sorted(DATA["gaps"], reverse=True))
    for i, g in sorted(lanes):
        y = 24 + i * (H - 48) / (n - 1); dy = (y - 180) / 180; half = 134 * (1 - abs(dy) ** 2.3) ** (1 / 2.3)
        x0 = 134 - half + 28; x1 = x0 + g * 660
        o.append(f'<path class="dr" style="animation-delay:{.3+i*.06:.2f}s" pathLength="1" d="M{f(x0)} {f(y)}H{f(x1)}" stroke="#d8ffe9" stroke-width="3"/>'
                 f'<circle cx="{f(x0)}" cy="{f(y)}" r="5" fill="#0a7d55" stroke="#d8ffe9" stroke-width="2.5"/>'
                 f'<circle class="sl" style="--d:{f(x0-x1)}px;animation-delay:{.3+i*.06:.2f}s" cx="{f(x1)}" cy="{f(y)}" r="8" fill="#fff"/>')
    return "".join(o)

def art_H(w):
    """The sample policy's own words, with the ones that cost you money marked."""
    size, lead = 14.5, 18; words = DATA["policy"].split(); marks = DATA["marks"]; o = []; hl = []; y = 15; k = 0; used = {}
    sp = GEO.width(" ", size); i = 0
    while y < H + 8:
        x, line = 5.0, []
        while x < w and i < len(words):
            line.append((x, words[i])); x += GEO.width(words[i], size) + sp; i += 1
        for a, (wx, t) in enumerate(line):
            if t.strip(".,;:()").lower() in marks:
                hl.append(f'<rect class="hl" style="animation-delay:{.5+k*.09:.2f}s" x="{f(wx-3)}" y="{f(y-13)}" width="{f(GEO.width(t,size)+6)}" height="17.5" fill="#ff5fa8"/>'); k += 1
        for wx, t in line:
            for c in t:
                gw = GEO.width(c, size)
                if wx < w and not (88 < wx and wx + gw < 126 and (y < 128 or y > 238)):  # skip what the letter hides
                    o.append(f'<use href="#h{used.setdefault(c, len(used))}" x="{f(wx)}" y="{y}"/>')
                wx += gw
        y += lead
    defs = "".join(f'<path id="h{n}" d="{GEO.path(c, 0, 0, size)}"/>' for c, n in used.items())
    return f'<defs>{defs}</defs>{"".join(hl)}<g fill="#1d1a05">{"".join(o)}</g>'

def art_A(w):
    """A song in strata: one layer per section, louder where it should be."""
    rnd = random.Random(7); bands = [(46,.45),(58,.7),(80,1),(62,.65),(114,1)]
    tones = ["#ff7a4f","#f0402a","#ff5533","#d92f22","#ff6a3d"]; y = 0; o = []
    for b, ((h, amp), tone) in enumerate(zip(bands, tones)):
        o.append(f'<rect y="{y}" width="{w}" height="{h+1}" fill="{tone}"/>'); mid = y + h / 2; groups = {}
        for i in range(int(w / 8) + 1):
            e = .3 + .7 * abs(math.sin(i * .33 + b * 1.7) * math.cos(i * .11 + b)); hh = h * .46 * amp * e * rnd.uniform(.6, 1)
            groups.setdefault(i % 7, []).append(f"M{i*8+3} {f(mid-hh)}V{f(mid+hh)}")
        for g, ds in groups.items():
            o.append(f'<path class="wv" style="transform-origin:0 {f(mid)}px;animation-delay:{-(g*.37+b*.5):.2f}s" d="{"".join(ds)}" stroke="#fff0e6" stroke-width="4.4" stroke-linecap="round"/>')
        y += h
    return "".join(o)

# MOHAK spelled in amino acids. O is pyrrolysine, whose codon most life reads as "stop".
NAME = [("ATG", "#5a2be2", "#fff"), ("TAG", "#0a7d55", "#fff"), ("CAT", "#ffd21f", "#1d1a05"), ("GCT", "#ff5533", "#1d1a05"), ("AAA", "#06224d", "#fff")]

def art_K(w):
    """CFTR (NM_000492.4). Red: the three bases lost in the commonest cystic fibrosis mutation.
    The five coloured codons below them are not CFTR. They are written over it, and spell MOHAK."""
    cw, ch, size = 19.4, 24, 25; cols = math.ceil(w / cw); seq = DATA["cftr"]; hit = DATA["cftr_del"]; o = []; lit = []
    tint = {"A": "#06336b", "C": "#0b4fa8", "G": "#06336b", "T": "#0b4fa8"}; rows = H // ch; off = DATA["cftr_off"]
    for r in range(rows):
        for c in range(cols):
            n = off + r * cols + c
            if n >= len(seq): continue
            x, y, b = c * cw, r * ch, seq[n]
            if 9 <= r < 14 and 1 <= c < 4:
                codon, bg, fg = NAME[r - 9]; b = codon[c - 1]
                o.append(f'<rect x="{f(x)}" y="{y}" width="{cw+.3:.1f}" height="{ch}" fill="{bg}"/><use href="#g{b}" x="{f(x)}" y="{y}" fill="{fg}"/>')
            elif hit <= n < hit + 3:
                lit.append(f'<rect x="{f(x)}" y="{y}" width="{cw+.3:.1f}" height="{ch}" fill="#ff2e63"/><use href="#g{b}" x="{f(x)}" y="{y}" fill="#fff"/>')
            else: o.append(f'<use href="#g{b}" x="{f(x)}" y="{y}" fill="{tint[b]}"/>')
    defs = "".join(f'<path id="g{b}" d="{MONO.path(b, (cw-MONO.width(b,size))/2, 20.3, size)}"/>' for b in "ACGT")
    return f'<defs>{defs}</defs>{"".join(o)}<g class="lit">{"".join(lit)}</g>'

ART = {"M": art_M, "O": art_O, "H": art_H, "A": art_A, "K": art_K}
CSS = """@media (prefers-reduced-motion:no-preference){
.dr{stroke-dasharray:1.01;animation:dr 1.6s cubic-bezier(.3,0,.1,1) both}
.sl{animation:sl 1.6s cubic-bezier(.3,0,.1,1) both}
.hl{transform-box:fill-box;transform-origin:0 0;animation:hl .45s cubic-bezier(.3,0,.1,1) both}
.wv{animation:wv 2.6s ease-in-out infinite alternate}
.lit{animation:lit 2.8s ease-in-out infinite}
.sp{stroke-dasharray:.05 1.2;stroke-dashoffset:.06;animation:sp 7s linear infinite}}
@media (prefers-reduced-motion:reduce){.sp{display:none}}
@keyframes dr{from{stroke-dashoffset:1.01}to{stroke-dashoffset:0}}
@keyframes sl{from{transform:translateX(var(--d))}}
@keyframes hl{from{transform:scaleX(0)}}
@keyframes wv{from{transform:scaleY(.45)}to{transform:scaleY(1)}}
@keyframes lit{0%,55%,100%{opacity:1}78%{opacity:.35}}
@keyframes sp{from{stroke-dashoffset:.06}40%,to{stroke-dashoffset:-1.05}}"""

def letter(ch, x=0):
    w, d = SHAPES[ch]
    return (f'<clipPath id="c{ch}"><path clip-rule="evenodd" d="{d}"/></clipPath><g transform="translate({x})"><g clip-path="url(#c{ch})">'
            f'<rect width="{w}" height="{H}" fill="{BASE[ch]}"/>{ART[ch](w)}</g></g>')

def svg(w, body, title):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {H}" role="img" aria-label="{title}"><title>{title}</title><style>{CSS}</style>{body}</svg>\n'

OUT.mkdir(exist_ok=True); x, body = 0, ""
for ch in "MOHAK": body += letter(ch, x); x += SHAPES[ch][0] + 9
(OUT / "mohak.svg").write_text(svg(x - 9, body, "Mohak"), encoding="utf8")
for ch in "MOHAK": (OUT / f"{ch.lower()}.svg").write_text(svg(280, letter(ch), f"The letter {ch}"), encoding="utf8")
for p in sorted(OUT.glob("*.svg")): print(p.name, p.stat().st_size // 1024, "KB")
