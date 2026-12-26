"""The K. Visitors change one base each, and the reply says what that does to the CFTR protein."""
import json, pathlib, random

HERE = pathlib.Path(__file__).parent
GENE = json.loads((HERE / "gene.json").read_text(encoding="utf8"))
SEQ, DEL, OFF, COLS, ROWS, CW, CH = (GENE[k] for k in ("seq", "deletion", "offset", "cols", "rows", "cw", "ch"))
CDNA = 1370   # SEQ[n] is c.(CDNA + n): the slice starts at base 1440 of NM_000492.4, whose coding region starts at 71
# MOHAK spelled in amino acids. O is pyrrolysine, whose codon most life reads as "stop".
NAME = [("ATG", "#5a2be2", "#fff"), ("TAG", "#0a7d55", "#fff"), ("CAT", "#ffd21f", "#1d1a05"), ("GCT", "#ff5533", "#1d1a05"), ("AAA", "#06224d", "#fff")]
AA = dict(zip((a + b + c for a in "TCAG" for b in "TCAG" for c in "TCAG"), "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG"))
FULL = dict(A="alanine", R="arginine", N="asparagine", D="aspartic acid", C="cysteine", Q="glutamine", E="glutamic acid", G="glycine", H="histidine", I="isoleucine",
            L="leucine", K="lysine", M="methionine", F="phenylalanine", P="proline", S="serine", T="threonine", W="tryptophan", Y="tyrosine", V="valine")

def sequence(edits):
    s = list(SEQ)
    for e in edits: s[e["n"]] = e["to"]
    return "".join(s)

def mutate(edits, user, base, seed):
    """Swap one visible base for `base`. Returns (edit, reply)."""
    s = sequence(edits); fresh = {e["n"] for e in edits}
    spots = [n for n in GENE["cells"] if s[n] != base and n not in fresh] or [n for n in GENE["cells"] if s[n] != base]
    n = random.Random(seed).choice(spots); c = CDNA + n; start = n - (c - 1) % 3; num = (c - 1) // 3 + 1
    old = s[start:start + 3]; new = (s[:n] + base + s[n + 1:])[start:start + 3]; a, b = AA[old], AA[new]
    if a == b: kind, says = "silent", f"Codon {num} still means {FULL.get(a, 'stop')}, so the protein wouldn't notice."
    elif b == "*": kind, says = "early stop", f"Codon {num} used to mean {FULL[a]}. Now it means stop, so the protein would be cut short there."
    elif a == "*": kind, says = "stop lost", f"Codon {num} used to mean stop. Now it means {FULL[b]}, so the protein would run on."
    else: kind, says = "new amino acid", f"Codon {num} used to mean {FULL[a]}. Now it means {FULL[b]}."
    edit = {"n": n, "from": s[n], "to": base, "user": user, "kind": kind}
    return edit, (f"**You mutated my name.** One {s[n]} in the K is now a {base}, at position {c} of the CFTR gene.\n\n{says}\n\n"
                  "It'll show up as a white square in the K at the top of [my profile](https://github.com/17mohak) in a few minutes.")

def draw(edits=(), xray=False):
    s = sequence(edits); mine = {e["n"] for e in edits}; o = []; lit = []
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
