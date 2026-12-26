"""The player of the week and the mutation of the day, as pictures. Everything follows from the date."""
import datetime as dt, html, json, pathlib
import dna

PRICES = json.loads((pathlib.Path(__file__).parent / "prices.json").read_text(encoding="utf8"))
FIRST_MONDAY = dt.date(2026, 12, 21)   # the week of player 1
esc = lambda s: html.escape(str(s), quote=True)
eur = lambda m: f"€{m:g}M" if m >= 1 else f"€{m*1000:.0f}K"
player = lambda today: PRICES[(1 + (today - FIRST_MONDAY).days // 7) % len(PRICES)]

def verdict(p, tag):
    """What opening a price tag says. Only the right one gives the answer away."""
    if tag != p["value"]: return ("Too high." if tag > p["value"] else "Too low."), f"He was worth {'less' if tag > p['value'] else 'more'} than {eur(tag)}. Have another go."
    ratio = p["model"] / p["value"]; view = "about the same" if .9 <= ratio <= 1.1 else "more" if ratio > 1 else "less"
    return "Good eye.", f"FairValue never trained on him, and said {view}."

def svg(w, h, title, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}"><title>{esc(title)}</title>'
            f"<style>text{{font-family:-apple-system,'Segoe UI',Helvetica,Arial,sans-serif}}</style>{body}</svg>\n")

def T(x, y, size, fill, s, bold=False, anchor="start"):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{700 if bold else 400}" text-anchor="{anchor}">{esc(s)}</text>'

def draw_player(p):
    grass = "".join(f'<rect x="{i*160}" width="160" height="330" fill="#086a48"/>' for i in range(0, 8, 2))
    lines = '<g fill="none" stroke="#fff" stroke-opacity=".28" stroke-width="4"><path d="M1040 0V330"/><circle cx="1040" cy="165" r="118"/></g><circle cx="1040" cy="165" r="7" fill="#fff" fill-opacity=".28"/>'
    tags = "".join(f'<rect x="{i*322}" y="342" width="314" height="150" fill="#d8ffe9"/>' + T(i * 322 + 24, 390, 40, "#0a7d55", l, True) + T(i * 322 + 157, 452, 62, "#053b29", eur(t), True, "middle")
                   for i, (l, t) in enumerate(zip("ABCD", p["tags"])))
    return svg(1280, 492, f"What was {p['name']} worth in June 2026? " + ", ".join(f"{l} {eur(t)}" for l, t in zip("ABCD", p["tags"])),
               f'<rect width="1280" height="330" fill="#0a7d55"/>{grass}{lines}' + T(50, 84, 42, "#d8ffe9", "What was he worth in June 2026?")
               + T(48, 188, 92 if len(p["name"]) <= 17 else 72, "#fff", p["name"], True) + T(50, 262, 42, "#d8ffe9", f"{p['age']}, {p['role']}, {p['club']}") + tags)

def draw_result(p, tag):
    head, note = verdict(p, tag); title = f"{head} {note}"
    if tag != p["value"]: return svg(1280, 200, title, '<rect width="1280" height="200" fill="#7a2331"/>' + T(50, 98, 68, "#fff", head, True) + T(50, 156, 40, "#ffd3d8", note))
    top = max(p["value"], p["model"]); body = '<rect width="1280" height="400" fill="#053b29"/>' + T(50, 98, 68, "#fff", head, True) + T(50, 156, 40, "#b9efd3", note)
    for y, label, v, fill in ((196, "The market", p["value"], "#fff"), (290, "FairValue", p["model"], "#3ecf97")):
        body += T(50, y + 52, 40, "#b9efd3", label) + f'<rect x="290" y="{y}" width="{max(8, 720*v/top):.0f}" height="74" fill="{fill}"/>' + T(1230, y + 54, 48, "#fff", eur(v), True, "end")
    return svg(1280, 400, f"{title} The market {eur(p['value'])}, FairValue {eur(p['model'])}.", body)

def draw_mutation(e):
    head = f"Day {e['day']}: {e['from']} became {e['to']}"; note = dna.caption(e)
    return svg(1280, 210, f"{head}. {note}", '<rect width="1280" height="210" fill="#0b2f66"/>' + T(50, 98, 68, "#fff", head, True) + T(50, 162, 40, "#a9d4ff", note))

def render(today):
    """Every picture that depends on the date, by file name."""
    p = player(today); edits = dna.history(today); answers = [(l, t, verdict(p, t)) for l, t in zip("ABCD", p["tags"])]
    extra = f" The market said {eur(p['value'])} and FairValue said {eur(p['model'])}."
    text = (f"# What was {p['name']} worth in June 2026?\n\n{p['age']}, {p['role']}, {p['club']}\n\n"
            + "\n\n".join(f"<details name=\"price\">\n<summary>{l}: {eur(t)}</summary>\n\n{h} {n}{extra if t == p['value'] else ''}\n</details>" for l, t, (h, n) in answers)
            + f"\n\n# Today's mutation\n\nDay {edits[-1]['day']}: {edits[-1]['from']} became {edits[-1]['to']}. {dna.caption(edits[-1])}\n")
    return {"play.md": text, "player.svg": draw_player(p), "mutation.svg": draw_mutation(edits[-1]),
            **{f"result-{l.lower()}.svg": draw_result(p, t) for l, t, _ in answers}, **dna.pictures(edits)}
