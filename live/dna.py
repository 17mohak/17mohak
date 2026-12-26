"""The K. One base of it changes every day, and the caption says what that does to the CFTR protein."""
import datetime as dt, json, pathlib, random

HERE = pathlib.Path(__file__).parent
GENE = json.loads((HERE / "gene.json").read_text(encoding="utf8"))
SEQ, DEL, OFF, COLS, ROWS, CW, CH = (GENE[k] for k in ("seq", "deletion", "offset", "cols", "rows", "cw", "ch"))
CDNA = 1370   # SEQ[n] is c.(CDNA + n): the slice starts at base 1440 of NM_000492.4, whose coding region starts at 71
# MOHAK spelled in amino acids. O is pyrrolysine, whose codon most life reads as "stop".
NAME = [("ATG", "#5a2be2", "#fff"), ("TAG", "#0a7d55", "#fff"), ("CAT", "#ffd21f", "#1d1a05"), ("GCT", "#ff5533", "#1d1a05"), ("AAA", "#06224d", "#fff")]
AA = dict(zip((a + b + c for a in "TCAG" for b in "TCAG" for c in "TCAG"), "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG"))
FULL = dict(A="alanine", R="arginine", N="asparagine", D="aspartic acid", C="cysteine", Q="glutamine", E="glutamic acid", G="glycine", H="histidine", I="isoleucine",
            L="leucine", K="lysine", M="methionine", F="phenylalanine", P="proline", S="serine", T="threonine", W="tryptophan", Y="tyrosine", V="valine")

BORN = dt.date(2026, 12, 26)   # day 1
RECENT = 7                     # how many of the latest changes get a white square

def history(today):
    """Every change so far, worked out from the date alone, so there is nothing to save and a missed day fixes itself."""
    s, out = list(SEQ), []
    for day in range(1, (today - BORN).days + 2):
        rnd = random.Random(f"mohak {day}"); lately = {e["n"] for e in out[-60:]}
        n = rnd.choice([n for n in GENE["cells"] if n not in lately]); old = s[n]; new = rnd.choice([b for b in "ACGT" if b != old])
        c = CDNA + n; start = n - (c - 1) % 3; before = AA["".join(s[start:start + 3])]; s[n] = new; after = AA["".join(s[start:start + 3])]
        out.append({"day": day, "n": n, "from": old, "to": new, "codon": (c - 1) // 3 + 1, "before": before, "after": after})
    return out

def caption(e):
    if e["before"] == e["after"]: return f"Codon {e['codon']} still means {FULL.get(e['after'], 'stop')}, so nothing changes."
    return f"Codon {e['codon']} went from {FULL.get(e['before'], 'stop')} to {FULL.get(e['after'], 'stop')}."

def draw(edits=(), xray=False):
    s = list(SEQ); mine = {e["n"] for e in edits[-RECENT:]}; o = []; lit = []
    for e in edits: s[e["n"]] = e["to"]
    tint = dict.fromkeys("ACGT", "#6fb4de") if xray else {"A": "#06336b", "C": "#0b4fa8", "G": "#06336b", "T": "#0b4fa8"}
    def cell(b, x, y, fg, bg=None):
        back = f'<rect x="{x:g}" y="{y}" width="{CW+.3:.1f}" height="{CH}" fill="{bg}"/>' if bg else ""
        return f'{back}<use href="#g{b}" x="{x:g}" y="{y}" fill="{fg}"/>'
    for r in range(ROWS):
        for c in range(COLS):
            n = OFF + r * COLS + c; x, y = round(c * CW, 1), r * CH
            if n >= len(s): continue
            if 9 <= r < 14 and 1 <= c < 4:
                codon, bg, fg = NAME[r - 9]; o.append(cell(codon[c - 1], x, y, *(("#fff", "#bfe6ff44") if xray else (fg, bg))))
            elif DEL <= n < DEL + 3: lit.append(cell(s[n], x, y, *(("#04121f", "#f4fcff") if xray else ("#fff", "#ff2e63"))))
            elif n in mine: o.append(cell(s[n], x, y, *(("#04121f", "#9fd6f5") if xray else ("#06224d", "#fff"))))
            else: o.append(cell(s[n], x, y, tint[s[n]]))
    return f'{"".join(o)}<g class="lit">{"".join(lit)}</g>'

def pictures(edits):
    """Every picture that has the K in it."""
    t = lambda name: (HERE / "templates" / name).read_text(encoding="utf8")
    return {"mohak.svg": t("mohak.svg").replace("@@K@@", draw(edits)), "letter-k.svg": t("k.svg").replace("@@K@@", draw(edits)),
            "xray.svg": t("xray.svg").replace("@@K@@", draw(edits, xray=True))}
