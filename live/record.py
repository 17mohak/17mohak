"""A year of GitHub contributions as a white vinyl record. One groove per week, oldest at the rim, so it plays in order."""
import datetime as dt, html, math

W, H, CX, CY, R0, R1 = 1280, 640, 320, 320, 282, 112
TRACKS = {"synapse": "Synapse", "fairvalue": "FairValue", "the-fine-print": "The Fine Print", "strata": "Strata", "biosync": "BioSync"}
INK = ["#e4e1d8", "#a8d5a0", "#5fae68", "#2c7a45", "#0f3f26"]   # blank groove, then quiet days to loud ones
level = lambda n: 0 if n == 0 else 1 if n < 4 else 2 if n < 10 else 3 if n < 25 else 4
QUERY = "query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{totalContributions weeks{firstDay contributionDays{contributionCount}}}}%s}}" % (
    "".join(f' t{i}:repository(name:"{r}"){{createdAt}}' for i, r in enumerate(TRACKS)))

def arc(r, a, b):
    p = lambda t: f"{CX + r*math.cos(t):.1f} {CY + r*math.sin(t):.1f}"
    return f"M{p(a)}A{r:.1f} {r:.1f} 0 0 1 {p(b)}"

def draw(user):
    cal = user["contributionsCollection"]["contributionCalendar"]; weeks = cal["weeks"]; total = cal["totalContributions"]; pitch = (R0 - R1) / len(weeks); inks = {}
    for i, w in enumerate(weeks):
        r = R0 - (i + .5) * pitch
        for d, day in enumerate(w["contributionDays"]):
            a = -math.pi / 2 + d * 2 * math.pi / 7; inks.setdefault(level(day["contributionCount"]), []).append(arc(r, a, a + 2 * math.pi / 7))
    grooves = "".join(f'<path d="{"".join(ds)}" stroke="{INK[k]}" stroke-width="{pitch*(.35 if k == 0 else .92):.2f}" fill="none"/>' for k, ds in sorted(inks.items()))
    disc = (f'<circle cx="{CX}" cy="{CY}" r="298" fill="#fbfaf6"/><g class="spin">{grooves}<circle cx="{CX}" cy="{CY}" r="96" fill="#0f3f26"/>'
            f'<text x="{CX}" y="{CY-34}" font-size="34" font-weight="800" fill="#fbfaf6" text-anchor="middle">Mohak</text><text x="{CX}" y="{CY+58}" font-size="24" fill="#a8d5a0" text-anchor="middle">Side A</text></g>'
            f'<circle cx="{CX}" cy="{CY}" r="9" fill="#f26a1b"/>')
    # The needle sits in this week's groove.
    r = R1 + pitch / 2; t = .42; nx, ny = CX + r * math.cos(t), CY + r * math.sin(t); px, py = 640, 74
    arm = (f'<path d="M{px} {py}L{px-16} 330L{nx:.0f} {ny:.0f}" fill="none" stroke="#2a1206" stroke-width="11" stroke-linejoin="round" stroke-linecap="round"/><circle cx="{px}" cy="{py}" r="34" fill="#2a1206"/><circle cx="{px}" cy="{py}" r="13" fill="#f26a1b"/>'
           f'<g transform="translate({nx:.0f} {ny:.0f}) rotate({math.degrees(math.atan2(330-ny, px-16-nx)):.0f})"><rect x="-8" y="-13" width="48" height="26" rx="4" fill="#2a1206"/></g>')
    born = sorted((dt.date.fromisoformat(user[f"t{i}"]["createdAt"][:10]), name) for i, name in enumerate(TRACKS.values()) if user.get(f"t{i}"))
    side = f'<text x="736" y="118" font-size="66" font-weight="800" fill="#2a1206">My year, side A</text><text x="738" y="172" font-size="36" fill="#2a1206">{total} contributions</text>'
    for i, (d, name) in enumerate(born):
        y = 266 + i * 74; side += f'<text x="738" y="{y}" font-size="44" font-weight="700" fill="#2a1206">{i+1}</text><text x="792" y="{y}" font-size="44" font-weight="700" fill="#fff">{html.escape(name)}</text><text x="1232" y="{y}" font-size="36" fill="#2a1206" text-anchor="end">{d:%b}</text>'
    title = f"{total} GitHub contributions in the last year, pressed as a white vinyl record. Tracks: " + ", ".join(n for _, n in born)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{title}"><title>{title}</title><style>text{{font-family:-apple-system,\'Segoe UI\',Helvetica,Arial,sans-serif}}'
            f'@media (prefers-reduced-motion:no-preference){{.spin{{transform-origin:{CX}px {CY}px;animation:spin 24s linear infinite}}}}@keyframes spin{{to{{transform:rotate(360deg)}}}}</style>'
            f'<rect width="{W}" height="{H}" fill="#f26a1b"/>{disc}{arm}{side}</svg>\n')
