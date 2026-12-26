"""Draws the README artwork. Each letter of MOHAK is filled with real material from one project.
Run: python build.py   (needs fonttools, plus Georgia and Consolas installed)"""
import json, math, pathlib
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

OUT = pathlib.Path(__file__).parent / "assets"; LIVE = OUT.parent / "live"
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
    """White Ferrari by Frank Ocean, start to finish. Read it like a page: left to right, top to bottom.
    Bars only go where the A has ink, so the whole song is visible. Only its loudness is stored, never the audio."""
    rows, pitch = 9, 4.4; rh = H / rows; slots = []
    for r in range(rows):
        t, b = r * rh + 3, (r + 1) * rh - 3; x = pitch / 2
        while x < w:
            ink = all(76 * (1 - y / 360) + 3 < x < 178 + 76 * y / 360 - 3                      # inside the outline
                      and not (104 < y < 220 and abs(x - 127) < 19 * (y - 104) / 116 + 3)      # clear of the hole
                      and not (y > 300 and 100 - (y - 300) / 6 - 3 < x < 154 + (y - 300) / 6 + 3) for y in (t, (t + b) / 2, b))
            if ink: slots.append((r, x))
            x += pitch
    song = DATA["song"]; n = len(slots); per = len(song) / n; peak = 0; levels = []
    for i in range(n):
        part = song[int(i * per):max(int((i + 1) * per), int(i * per) + 1)]; levels.append(math.sqrt(sum(v * v for v in part) / len(part)))
    peak = max(levels); tones = ["#ff7a4f", "#f0402a", "#ff5533", "#d92f22", "#ff6a3d"]
    o = [f'<rect y="{f(r*rh)}" width="{w}" height="{f(rh+1)}" fill="{tones[r % 5]}"/>' for r in range(rows)]; groups = {}
    for i, ((r, x), v) in enumerate(zip(slots, levels)):
        mid = (r + .5) * rh; h = max(.8, v / peak * (rh / 2 - 3)); groups.setdefault((r, i % 5), []).append(f"M{f(x)} {f(mid-h)}V{f(mid+h)}")
    for (r, g), ds in groups.items():
        o.append(f'<path class="wv" style="transform-origin:0 {f((r+.5)*rh)}px;animation-delay:{-(g*.52+r*.4):.2f}s" d="{"".join(ds)}" stroke="#fff" stroke-width="2.7" stroke-linecap="round"/>')
    return "".join(o)

def gene():
    """Save what live/dna.py needs to redraw the K as visitors change it: the sequence, and which cells can be seen."""
    cw, ch = 19.4, 24; cols = math.ceil(SHAPES["K"][0] / cw); hit, off = DATA["cftr_del"], DATA["cftr_off"]
    poly = [(0,0),(88,0),(88,128),(134,0),(230,0),(164,172),(232,360),(134,360),(88,232),(88,360),(0,360)]
    def inside(x, y):
        c = False
        for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
        return c
    cells = [off + r * cols + c for r in range(H // ch) for c in range(cols)
             if all(inside(c * cw + dx, r * ch + dy) for dx in (3, cw - 3) for dy in (4, ch - 4))
             and not (9 <= r < 14 and 1 <= c < 4) and not hit <= off + r * cols + c < hit + 3]
    (LIVE / "gene.json").write_text(json.dumps(dict(seq=DATA["cftr"], deletion=hit, offset=off, cols=cols, rows=H // ch, cw=cw, ch=ch, cells=cells)), encoding="utf8", newline="\n")

def art_K(w):
    """CFTR (NM_000492.4). The bases themselves are filled in by live/dna.py."""
    cw, size = 19.4, 25
    return "<defs>" + "".join(f'<path id="g{b}" d="{MONO.path(b, (cw-MONO.width(b,size))/2, 20.3, size)}"/>' for b in "ACGT") + "</defs>@@K@@"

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
@keyframes wv{from{transform:scaleY(.7)}to{transform:scaleY(1)}}
@keyframes lit{0%,55%,100%{opacity:1}78%{opacity:.35}}
@keyframes sp{from{stroke-dashoffset:.06}40%,to{stroke-dashoffset:-1.05}}"""

def letter(ch, x=0):
    w, d = SHAPES[ch]
    return (f'<clipPath id="c{ch}"><path clip-rule="evenodd" d="{d}"/></clipPath><g transform="translate({x})"><g clip-path="url(#c{ch})">'
            f'<rect width="{w}" height="{H}" fill="{BASE[ch]}"/>{ART[ch](w)}</g></g>')

def svg(w, body, title, h=H):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{title}"><title>{title}</title><style>{CSS}</style>{body}</svg>\n'

# ---------- the X-ray, shown in light mode ----------
XRAY = {"M": {"#ffb52e": "#f4fcff", "#c9b3ff": "#6fb4de"}, "O": {"#086a48": "#bfe6ff0d", "#0a7d55": "#0d2c42", "#d8ffe9": "#9fd6f5"},
        "H": {"#ff5fa8": "#d9f2ff55", "#1d1a05": "#a9d8f5"}, "K": {},
        "A": {"#ff7a4f": "#bfe6ff10", "#f0402a": "#bfe6ff26", "#ff5533": "#bfe6ff10", "#d92f22": "#bfe6ff33", "#ff6a3d": "#bfe6ff10", "#fff": "#e9f8ff"}}

def film():
    """The same letters on X-ray film: bright edges, see-through bodies, and the data showing like bone."""
    s = .955; body = ('<defs><radialGradient id="film" cx=".5" cy=".5" r=".75"><stop stop-color="#0d2a40"/><stop offset="1" stop-color="#020a12"/></radialGradient>'
                      '<filter id="soft" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="9"/></filter></defs>'
                      f'<rect width="{TOTAL}" height="420" rx="14" fill="url(#film)"/>')
    x = (TOTAL - TOTAL * s) / 2
    for ch in "MOHAK":
        w, d = SHAPES[ch]; art = ART[ch](w)
        for a, b in XRAY[ch].items(): art = art.replace(f'"{a}"', f'"{b}"')
        body += (f'<clipPath id="c{ch}"><path clip-rule="evenodd" d="{d}"/></clipPath><g transform="translate({f(x)} 38) scale({s})"><g clip-path="url(#c{ch})">'
                 f'<path d="{d}" fill="#7cc4f0" fill-opacity=".13" fill-rule="evenodd"/>{art}<path d="{d}" fill="none" stroke="#8fd4ff" stroke-width="26" opacity=".55" filter="url(#soft)"/></g>'
                 f'<path d="{d}" fill="none" stroke="#e9f8ff" stroke-width="3" stroke-linejoin="round"/></g>')
        x += (w + 9) * s
    return svg(TOTAL, body, "Mohak, X-rayed", 420)

OUT.mkdir(exist_ok=True); (LIVE / "templates").mkdir(exist_ok=True); gene(); TOTAL = sum(SHAPES[c][0] + 9 for c in "MOHAK") - 9
save = lambda path, text: path.write_text(text, encoding="utf8", newline="\n")
x, body = 0, ""
for ch in "MOHAK": body += letter(ch, x); x += SHAPES[ch][0] + 9
save(LIVE / "templates/mohak.svg", svg(TOTAL, body, "Mohak")); save(LIVE / "templates/xray.svg", film()); save(LIVE / "templates/k.svg", svg(280, letter("K"), "The letter K"))
for ch in "MOHA": save(OUT / f"{ch.lower()}.svg", svg(280, letter(ch), f"The letter {ch}"))
