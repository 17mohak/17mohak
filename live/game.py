"""The daily puzzle: which of four words does GPT-2 think comes next? Pure functions, no network."""
import html, json, pathlib, re, textwrap

ROUNDS = json.loads((pathlib.Path(__file__).parent / "rounds.json").read_text(encoding="utf8"))
SANS = "font-family:-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
esc = lambda s: html.escape(str(s), quote=True)
pct = lambda p: f"{p*100:.0f}%" if p >= .1 else f"{p*100:.1f}%"
best = lambda rnd: max(rnd["options"], key=lambda o: o[1])[0]
plural = lambda n, w: f"{n} {w}" + ("" if n == 1 else "s")

def new_state(today):
    # Round 0 starts out as the worked example in the "last answer" card.
    return {"day": today, "round": 1, "guesses": {}, "last": {"round": 0, "guesses": {}}, "scores": {}}

def advance(state, today):
    """Move to the next sentence if the day has changed."""
    if state["day"] < today:
        state.update(last={"round": state["round"], "guesses": state["guesses"]}, guesses={}, day=today,
                     round=(state["round"] + 1) % len(ROUNDS))
    return state

def play(state, user, title):
    """Judge one guess. Returns the reply to post."""
    m = re.fullmatch(r"\s*gpt2:\s*([A-D])\s*", title, re.I)
    if not m: return "I couldn't read that guess. Use one of the four buttons on [my profile](https://github.com/17mohak)."
    rnd = ROUNDS[state["round"]]; answer = best(rnd)
    if user in state["guesses"]:
        return f"You've already guessed **{state['guesses'][user]}** for this sentence. There's a new one tomorrow."
    word = rnd["options"]["ABCD".index(m[1].upper())][0]; right = word == answer
    state["guesses"][user] = word
    score = state["scores"].setdefault(user, [0, 0]); score[0] += right; score[1] += 1
    rows = "\n".join(f"| {'**'+w+'**' if w == answer else w} | {pct(p)} |" for w, p in sorted(rnd["options"], key=lambda o: -o[1]))
    truth = f"\n\nThe real answer is **{rnd['truth']}**, for what it's worth." if rnd["truth"] and rnd["truth"] != answer else ""
    head = f"**Yes, you read its mind.** Of those four, GPT-2 goes for **{answer}**." if right else f"**Not this time.** You said {word}, but of those four GPT-2 goes for **{answer}**."
    return (f"> {rnd['prompt']} ...\n\n{head}\n\n| Next word | GPT-2's odds |\n|---|---|\n{rows}{truth}\n\n"
            f"You have {plural(score[0], 'point')} from {plural(score[1], 'guess').replace('guesss', 'guesses')}. New sentence tomorrow.\n\n"
            "Want to watch it decide, layer by layer? That's [Synapse](https://github.com/17mohak/synapse).")

# ---------- pictures ----------
def svg(w, h, title, body, css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}"><title>{esc(title)}</title>'
            f'<style>text{{{SANS}}}{css}</style>{body}</svg>\n')

def draw_round(rnd):
    lines = textwrap.wrap(rnd["prompt"], 30); h = 172 + 84 * len(lines)
    body = f'<rect width="1280" height="{h}" fill="#5a2be2"/><text x="52" y="84" font-size="42" fill="#d9caff">What does GPT-2 think comes next?</text>'
    for i, l in enumerate(lines[:-1]): body += f'<text x="50" y="{182+i*84}" font-size="68" font-weight="700" fill="#fff">{esc(l)}</text>'
    y = 182 + (len(lines) - 1) * 84   # the blank flows after the text, so it fits whatever font the reader has
    body += (f'<text x="50" y="{y}" font-size="68" font-weight="700" fill="#fff">{esc(lines[-1])}'
             f'<tspan dx="20" class="c" fill="#ffb52e">____</tspan></text>')
    return svg(1280, h, f"What does GPT-2 think comes next? {rnd['prompt']} ...", body,
               "@media (prefers-reduced-motion:no-preference){.c{animation:c 1.4s ease-in-out infinite alternate}}@keyframes c{from{opacity:.35}}")

def draw_option(word):
    return svg(640, 104, word, f'<rect width="640" height="104" fill="#ffb52e"/><text x="320" y="68" font-size="46" font-weight="700" fill="#24104f" text-anchor="middle">{esc(word)}</text>')

def draw_answer(last):
    rnd = ROUNDS[last["round"]]; answer = best(rnd); top = max(p for _, p in rnd["options"]); votes = list(last["guesses"].values())
    body = '<rect width="640" height="430" fill="#2b1466"/><text x="32" y="54" font-size="28" fill="#d9caff">Last answer</text>'
    lines = textwrap.wrap(f"{rnd['prompt']} {answer}", 34)
    if len(lines) > 2: lines = textwrap.wrap(f"{rnd['prompt']} {answer}", 40)
    for i, l in enumerate(lines[:2]): body += f'<text x="32" y="{102+i*40}" font-size="32" font-weight="700" fill="#fff">{esc(l)}</text>'
    for i, (w, p) in enumerate(sorted(rnd["options"], key=lambda o: -o[1])):
        y = 176 + i * 60; n = votes.count(w); win = w == answer
        body += (f'<rect x="32" y="{y}" width="{max(4, 168*p/top):.0f}" height="48" fill="{"#ffb52e" if win else "#6d48d8"}"/>'
                 f'<text x="214" y="{y+34}" font-size="28" font-weight="700" fill="#fff">{esc(w)}</text>'
                 f'<text x="608" y="{y+34}" font-size="26" fill="#d9caff" text-anchor="end">{pct(p)}</text>'
                 + (f'<text x="520" y="{y+34}" font-size="24" fill="#d9caff" text-anchor="end">{plural(n, "pick")}</text>' if n else ""))
    return svg(640, 430, f"Last answer: {rnd['prompt']} {answer}", body)

def draw_players(scores):
    top = sorted(scores.items(), key=lambda s: (-s[1][0], s[1][1], s[0].lower()))[:5]
    body = '<rect width="640" height="430" fill="#2b1466"/><text x="32" y="54" font-size="28" fill="#d9caff">Best mind readers</text>'
    if not top: body += '<text x="32" y="112" font-size="38" font-weight="700" fill="#fff">Nobody yet.</text><text x="32" y="160" font-size="38" font-weight="700" fill="#ffb52e">Go first.</text>'
    for i, (user, (pts, n)) in enumerate(top):
        y = 116 + i * 64; name = user if len(user) <= 20 else user[:19] + "…"
        wide = sum(33 if c in "mwMW" else 21 for c in name) > 440   # squeeze names that would hit the score
        body += (f'<text x="32" y="{y}" font-size="34" font-weight="700" fill="{"#ffb52e" if i == 0 else "#fff"}"{' textLength="430" lengthAdjust="spacingAndGlyphs"' if wide else ''}>{esc(name)}</text>'
                 f'<text x="608" y="{y}" font-size="30" fill="#d9caff" text-anchor="end">{pts} of {n}</text>')
    return svg(640, 430, "Best mind readers: " + (", ".join(f"{u} {p} of {n}" for u, (p, n) in top) or "nobody yet"), body)

def render(state):
    """Every file the profile shows, by name."""
    rnd = ROUNDS[state["round"]]; words = [w for w, _ in rnd["options"]]
    link = "https://github.com/17mohak/17mohak/issues/new?title=gpt2%3A+{}&body=Submit+this+and+the+answer+will+show+up+below+shortly."
    text = f"# What does GPT-2 think comes next?\n\n> {rnd['prompt']} ...\n\n" + "\n".join(f"- [{w}]({link.format(l)})" for l, w in zip("ABCD", words)) + "\n"
    return {"state.json": json.dumps(state, indent=1), "round.svg": draw_round(rnd), "round.md": text, "answer.svg": draw_answer(state["last"]),
            "players.svg": draw_players(state["scores"]), **{f"{l.lower()}.svg": draw_option(w) for l, w in zip("ABCD", words)}}
