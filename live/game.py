"""The player of the week, as pictures in the style of mohak.codes. Everything follows from the date."""
import base64, datetime as dt, html, json, pathlib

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

FONT = base64.b64encode((pathlib.Path(__file__).parent / "font.woff2").read_bytes()).decode()
# paper, ink, soft, rule, and FairValue's green, as on the site
THEMES = {"dark": ("#080503", "#fafaf9", "#b3a9a0", "#332d28", "#9be03a"),
          "light": ("#fafaf9", "#080503", "#5e534a", "#dad7d0", "#4c8a00")}

def svg(w, h, theme, title, body):
    paper, _, _, rule, _ = THEMES[theme]
    grid = "".join(f"M{x} 0V{h}" for x in range(107, w, 107)) + "".join(f"M0 {y}H{w}" for y in range(70, h, 70))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}"><title>{esc(title)}</title>'
            f'<style>@font-face{{font-family:F;font-weight:400 700;src:url(data:font/woff2;base64,{FONT}) format("woff2")}}text{{font-family:F,system-ui,sans-serif}}</style>'
            f'<rect width="{w}" height="{h}" rx="14" fill="{paper}"/><path d="{grid}" stroke="{rule}" opacity=".35"/>{body}</svg>\n')

def T(x, y, size, fill, s, bold=False, anchor="start"):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{600 if bold else 400}" text-anchor="{anchor}">{esc(s)}</text>'

def draw_player(p, theme):
    paper, ink, soft, rule, green = THEMES[theme]
    tags = "".join(f'<rect x="{48 + i * 298}" y="312" width="286" height="140" rx="8" fill="{paper}" stroke="{rule}" stroke-width="3"/>'
                   f'<rect x="{68 + i * 298}" y="336" width="9" height="34" fill="{green}"/>' + T(90 + i * 298, 364, 34, soft, l, True)
                   + T(191 + i * 298, 424, 58, ink, eur(t), True, "middle") for i, (l, t) in enumerate(zip("ABCD", p["tags"])))
    title = f"What was {p['name']} worth in June 2026? " + ", ".join(f"{l} {eur(t)}" for l, t in zip("ABCD", p["tags"]))
    return svg(1280, 492, theme, title, T(48, 84, 38, soft, "what was he worth in June 2026?") + T(46, 190, 92 if len(p["name"]) <= 17 else 72, ink, p["name"], True)
               + f'<rect x="48" y="212" width="190" height="10" fill="{green}"/>' + T(48, 276, 36, soft, f"{p['age']}, {p['role']}, {p['club']}") + tags)

def draw_result(p, tag, theme):
    _, ink, soft, rule, green = THEMES[theme]
    head, note = verdict(p, tag); title = f"{head} {note}"
    right = tag == p["value"]
    body = T(48, 96, 68, ink, head, True) + f'<rect x="48" y="116" width="150" height="10" fill="{green if right else soft}"/>' + T(48, 176, 36, soft, note)
    if not right: return svg(1280, 210, theme, title, body)
    top = max(p["value"], p["model"])
    for y, label, v, fill in ((216, "The market", p["value"], soft), (308, "FairValue", p["model"], green)):
        body += T(48, y + 50, 40, soft, label) + f'<rect x="290" y="{y}" width="{max(8, 720*v/top):.0f}" height="72" fill="{fill}"/>' + T(1232, y + 52, 48, ink, eur(v), True, "end")
    return svg(1280, 420, theme, f"{title} The market {eur(p['value'])}, FairValue {eur(p['model'])}.", body)

def render(today):
    """Every picture that depends on the date, by file name."""
    p = player(today); answers = [(l, t, verdict(p, t)) for l, t in zip("ABCD", p["tags"])]
    extra = f" The market said {eur(p['value'])} and FairValue said {eur(p['model'])}."
    text = (f"# What was {p['name']} worth in June 2026?\n\n{p['age']}, {p['role']}, {p['club']}\n\n"
            + "\n\n".join(f"<details name=\"price\">\n<summary>{l}: {eur(t)}</summary>\n\n{h} {n}{extra if t == p['value'] else ''}\n</details>" for l, t, (h, n) in answers) + "\n")
    files = {"play.md": text}
    for theme in THEMES:
        files[f"player-{theme}.svg"] = draw_player(p, theme)
        files.update({f"result-{l.lower()}-{theme}.svg": draw_result(p, t, theme) for l, t, _ in answers})
    return files
