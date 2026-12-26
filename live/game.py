"""What the profile's buttons do: guess a footballer's price, or mutate the K. Pure functions, no network."""
import datetime as dt, html, json, pathlib, re
import dna

PRICES = json.loads((pathlib.Path(__file__).parent / "prices.json").read_text(encoding="utf8"))
esc = lambda s: html.escape(str(s), quote=True)
eur = lambda m: f"€{m:g}M" if m >= 1 else f"€{m*1000:.0f}K"
plural = lambda n, one, many=None: f"{n} {one if n == 1 else many or one + 's'}"
week = lambda day: "{}-W{:02}".format(*dt.date.fromisoformat(day).isocalendar()[:2])
PROFILE = "[my profile](https://github.com/17mohak)"

def upgrade(state, today):
    """Start from nothing, or from the old GPT-2 game's file. Player 0 is the worked example."""
    if "week" in state: return state
    return {"week": week(today), "round": 1, "guesses": {}, "last": {"round": 0, "guesses": {}}, "scores": {}, "edits": []}

def advance(state, today):
    if state["week"] < week(today):
        state.update(last={"round": state["round"], "guesses": state["guesses"]}, guesses={}, week=week(today), round=(state["round"] + 1) % len(PRICES))
    return state

def play(state, user, title, issue):
    """Act on one issue. Returns the reply to post."""
    m = re.fullmatch(r"\s*(price|dna):\s*([A-DGT])\s*", title, re.I)
    game, pick = (m[1].lower(), m[2].upper()) if m else (None, "")
    if game == "price" and pick in "ABCD": return guess(state, user, pick)
    if game == "dna" and pick in "ACGT":
        if any(e["user"] == user for e in state["edits"]): return f"You've already changed one base, and it's one each. Your mutation is still in the K on {PROFILE}."
        edit, reply = dna.mutate(state["edits"], user, pick, issue); state["edits"].append(edit); return reply
    return f"I couldn't read that one. Use the buttons on {PROFILE}."

def guess(state, user, pick):
    p = PRICES[state["round"]]
    if user in state["guesses"]: return f"You've already said **{eur(state['guesses'][user])}** for {p['name']}. There's a new player on Monday."
    tag = p["tags"]["ABCD".index(pick)]; right = tag == p["value"]; state["guesses"][user] = tag
    score = state["scores"].setdefault(user, [0, 0]); score[0] += right; score[1] += 1
    head = f"**Good eye.** {p['name']} was priced at **{eur(p['value'])}**." if right else f"**Nope.** You said {eur(tag)}, but {p['name']} was priced at **{eur(p['value'])}**."
    gap = p["model"] / p["value"]; verdict = "about the same" if .9 <= gap <= 1.1 else "more than the market" if gap > 1 else "less than the market"
    return (f"{head}\n\n[FairValue](https://github.com/17mohak/fairvalue), which never trained on him, said **{eur(p['model'])}**: {verdict}.\n\n"
            f"You're on {plural(score[0], 'point')} from {plural(score[1], 'guess', 'guesses')}. New player on Monday.")

# ---------- pictures ----------
def svg(w, h, title, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}"><title>{esc(title)}</title>'
            f"<style>text{{font-family:-apple-system,'Segoe UI',Helvetica,Arial,sans-serif}}</style>{body}</svg>\n")
T = lambda x, y, size, fill, s, bold=False, end=False, more="": (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}"{" font-weight=" + chr(34) + "700" + chr(34) if bold else ""}'
                                                              f'{" text-anchor=" + chr(34) + "end" + chr(34) if end else ""}{more}>{esc(s)}</text>')

def draw_player(p):
    grass = "".join(f'<rect x="{i*160}" width="160" height="330" fill="#086a48"/>' for i in range(0, 8, 2))
    lines = '<g fill="none" stroke="#fff" stroke-opacity=".28" stroke-width="4"><path d="M1040 0V330"/><circle cx="1040" cy="165" r="118"/></g><circle cx="1040" cy="165" r="7" fill="#fff" fill-opacity=".28"/>'
    size = 92 if len(p["name"]) <= 17 else 72
    return svg(1280, 330, f"What was {p['name']} worth in June 2026?", f'<rect width="1280" height="330" fill="#0a7d55"/>{grass}{lines}'
               + T(50, 84, 42, "#d8ffe9", "What was he worth in June 2026?") + T(48, 188, size, "#fff", p["name"], True) + T(50, 262, 42, "#d8ffe9", f"{p['age']}, {p['role']}, {p['club']}"))

def draw_button(label, bg, fg, w=640):
    return svg(w, 104, label, f'<rect width="{w}" height="104" fill="{bg}"/><text x="{w//2}" y="70" font-size="50" font-weight="700" fill="{fg}" text-anchor="middle">{esc(label)}</text>')

def draw_answer(last):
    p = PRICES[last["round"]]; n = len(last["guesses"]); hit = sum(g == p["value"] for g in last["guesses"].values()); top = max(p["value"], p["model"])
    body = '<rect width="640" height="400" fill="#053b29"/>' + T(32, 54, 28, "#b9efd3", "Last player") + T(32, 104, 40, "#fff", p["name"], True)
    for y, label, v, fill in ((146, "The market", p["value"], "#fff"), (236, "FairValue", p["model"], "#3ecf97")):
        body += f'<rect x="32" y="{y}" width="{max(6, 330*v/top):.0f}" height="60" fill="{fill}"/>' + T(608, y + 28, 26, "#b9efd3", label, end=True) + T(608, y + 60, 32, "#fff", eur(v), True, True)
    body += T(32, 360, 28, "#b9efd3", f"{hit} of {plural(n, 'guess', 'guesses')} got it" if n else "That's how it works. This week's is open.")
    return svg(640, 400, f"Last player: {p['name']}. Market {eur(p['value'])}, FairValue {eur(p['model'])}", body)

def draw_scouts(scores):
    top = sorted(scores.items(), key=lambda s: (-s[1][0], s[1][1], s[0].lower()))[:5]
    body = '<rect width="640" height="400" fill="#053b29"/>' + T(32, 54, 28, "#b9efd3", "Best scouts")
    if not top: body += T(32, 112, 40, "#fff", "Nobody yet.", True) + T(32, 162, 40, "#3ecf97", "Go first.", True)
    for i, (user, (pts, n)) in enumerate(top):
        name = user if len(user) <= 20 else user[:19] + "…"; wide = sum(33 if c in "mwMW" else 21 for c in name) > 440   # squeeze names that would hit the score
        y = 114 + i * 60; body += T(32, y, 34, "#3ecf97" if i == 0 else "#fff", name, True, more=' textLength="430" lengthAdjust="spacingAndGlyphs"' if wide else "") + T(608, y, 30, "#b9efd3", f"{pts} of {n}", end=True)
    return svg(640, 400, "Best scouts: " + (", ".join(f"{u} {a} of {b}" for u, (a, b) in top) or "nobody yet"), body)

def draw_mutations(edits):
    n = len(edits); body = '<rect width="1280" height="210" fill="#0b2f66"/>'
    head = "The K is untouched. Be the first." if not n else f"{plural(n, 'base')} changed so far"
    if n:
        e = edits[-1]; user = e["user"] if len(e["user"]) <= 16 else e["user"][:15] + "…"
        note = f"Latest: {user} swapped {e['from']} for {e['to']} ({e['kind']})"
    else: note = "Pick a letter to swap one in."
    return svg(1280, 210, f"{head} {note}", body + T(50, 98, 64, "#fff", head, True) + T(50, 162, 38, "#a9d4ff", note))

def render(state):
    """Every picture that depends on what visitors have done, by file name."""
    p = PRICES[state["round"]]; link = "https://github.com/17mohak/17mohak/issues/new?title={}%3A+{}&body=Submit+this+and+the+answer+will+show+up+below+shortly."
    text = (f"# What was {p['name']} worth in June 2026?\n\n{p['age']}, {p['role']}, {p['club']}\n\n" + "\n".join(f"- [{eur(t)}]({link.format('price', l)})" for l, t in zip("ABCD", p["tags"]))
            + "\n\n# Mutate the K\n\nSwap one base of the CFTR gene for:\n\n" + "\n".join(f"- [{b}]({link.format('dna', b)})" for b in "ACGT") + "\n")
    return {"state.json": json.dumps(state, indent=1), "play.md": text, "player.svg": draw_player(p), "answer.svg": draw_answer(state["last"]), "scouts.svg": draw_scouts(state["scores"]),
            "mutations.svg": draw_mutations(state["edits"]), **{f"price-{l.lower()}.svg": draw_button(eur(t), "#d8ffe9", "#053b29") for l, t in zip("ABCD", p["tags"])},
            **{f"base-{b.lower()}.svg": draw_button(b, "#5cb8ff", "#06224d", 300) for b in "ACGT"}, **dna.pictures(state["edits"])}
