"""A year of GitHub contributions as rock. One layer per week, oldest at the bottom, one speck per contribution."""
import datetime as dt, html, math, random

W, H, TOP = 1280, 400, 46
LETTERS = {"M": "synapse", "O": "fairvalue", "H": "the-fine-print", "A": "strata", "K": "biosync"}
INK = {"M": "#5a2be2", "O": "#0a7d55", "H": "#ffd21f", "A": "#ff5533", "K": "#5cb8ff"}
# One colour per calendar month, so neighbouring months never match.
ROCK = ["#d9a441", "#8c3b3b", "#e8c98f", "#5b3a6e", "#d9703a", "#3f6f73", "#c9594a", "#efd9a7", "#74456b", "#e09b4f", "#2f5866", "#b8463f"]
QUERY = "query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{totalContributions weeks{firstDay contributionDays{contributionCount}}}}%s}}" % (
    "".join(f' {k}:repository(name:"{v}"){{createdAt}}' for k, v in LETTERS.items()))

def draw(user):
    cal = user["contributionsCollection"]["contributionCalendar"]; total = cal["totalContributions"]
    weeks = [(dt.date.fromisoformat(w["firstDay"]), sum(d["contributionCount"] for d in w["contributionDays"])) for w in cal["weeks"]]
    born = {k: dt.date.fromisoformat(user[k]["createdAt"][:10]) for k in LETTERS if user.get(k)}
    seam = 1.3; scale = (H - TOP - 34 - seam * len(weeks)) / max(total, 1)
    fold = lambda x, y: 20 * math.sin(x / 210 + .6) + 9 * math.sin(x / 83 + y / 60) + (y - H / 2) * .06 * math.sin(x / 400)
    edge = lambda y: [(x, y + fold(x, y)) for x in range(0, W + 1, 32)]
    path = lambda pts: "L".join(f"{x} {yy:.1f}" for x, yy in pts)
    y = H - 34; out = [f'<rect width="{W}" height="{H}" y="{TOP}" fill="none"/>', f'<path d="M{path(edge(y - 1))}L{W} {H}L0 {H}Z" fill="#241a2e"/>']; fossils = []; months = {}
    for i, (start, n) in enumerate(weeks):
        rnd = random.Random(start.isoformat()); h = seam + n * scale; top = y - h; tone = ROCK[start.month - 1] if n else "#241a2e"
        out.append(f'<path d="M{path(edge(y + 1.2))}L{path(edge(top)[::-1])}Z" fill="{tone}"/>')
        if n:
            if i % 2: out.append(f'<path d="M{path(edge(y))}L{path(edge(top)[::-1])}Z" opacity=".16"/>')   # tell one week from the next
            light = start.month in (1, 3, 8, 10); specks = ""
            for s in range(n):
                x = (s + rnd.random()) / n * (W - 12) + 6; yy = top + 2 + rnd.random() * max(h - 4, 0)
                specks += f"M{x:.0f} {yy + fold(x, yy):.1f}h0"
            out.append(f'<path d="{specks}" stroke="{"#5b3416" if light else "#ffeccb"}" stroke-width="3.6" stroke-linecap="round" opacity=".8"/>')
        a, b = months.get((start.year, start.month), (y, y)); months[start.year, start.month] = (max(a, y), top)
        for k, d in born.items():
            if start <= d < start + dt.timedelta(7): fossils.append((k, d, (y + top) / 2))
        y = top
    for (yr, mo), (a, b) in months.items():
        if a - b > 24:
            ty = (a + b) / 2; light = mo in (1, 3, 8, 10); tone = ROCK[mo - 1]
            out.append(f'<text x="22" y="{ty + fold(60, ty) + 8:.0f}" font-size="24" font-weight="700" fill="{"#3a1f0c" if light else "#fff"}" stroke="{tone}" stroke-width="7" paint-order="stroke">{dt.date(yr, mo, 1):%B}</text>')
    fossils.sort(key=lambda f: f[1])
    for i, (k, d, fy) in enumerate(fossils):
        x = 300 + i * 205; yy = fy + fold(x, fy)
        out.append(f'<g transform="translate({x} {yy:.0f}) rotate({[-14, 11, -8, 16, -10][i % 5]})"><circle r="31" fill="#241a2e"/><circle r="31" fill="none" stroke="#ffeccb" stroke-width="3"/>'
                   f'<text y="14" font-size="40" font-weight="900" text-anchor="middle" fill="{INK[k] if k not in "MO" else {"M": "#b79bff", "O": "#4fd6a2"}[k]}">{k}</text></g>')
    title = f"{total} GitHub contributions in the last year, drawn as layers of rock"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{title}"><title>{title}</title>'
            f"<style>text{{font-family:-apple-system,'Segoe UI',Helvetica,Arial,sans-serif}}</style>{''.join(out)}</svg>\n")
