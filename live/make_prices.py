"""Pull the players for the weekly game from FairValue's API and save them to prices.json."""
import json, pathlib, random, urllib.request

NAMES = """Erling Haaland|Luka Modrić|Harry Kane|Lamine Yamal|Mohamed Salah|Arda Güler|Virgil van Dijk|Cole Palmer|Robert Lewandowski|Victor Osimhen
Rodri|Pau Cubarsí|Manuel Neuer|Bukayo Saka|Antoine Griezmann|Khvicha Kvaratskhelia|Casemiro|Phil Foden|Alphonso Davies|Jude Bellingham|Kyle Walker
Viktor Gyökeres|David de Gea|Michael Olise|Scott McTominay|Trent Alexander-Arnold|Alisson|Vitinha|James Milner|Alexander Isak|Marcus Rashford|Nico Paz
Thibaut Courtois|Declan Rice|Antonio Rüdiger|Jamal Musiala|Christian Pulisic|Raphinha|Gianluigi Donnarumma|Kylian Mbappé""".replace("\n", "|").split("|")

def nice(v):   # the kind of round number a price tag would show, in millions
    step = 10 if v >= 100 else 5 if v >= 20 else 1 if v >= 5 else .5
    return max(.5, round(v / step) * step)

req = urllib.request.Request("https://fairvalue.web.app/api/players", headers={"User-Agent": "profile-readme"})
people = json.load(urllib.request.urlopen(req, timeout=60))["players"]; out = []
for name in NAMES:
    p = max((q for q in people if q["name"] == name), key=lambda q: q["market_value_eur"])
    assert p["estimate"]["source"] == "heldout", name   # the model must not have trained on him
    real = p["market_value_eur"] / 1e6; rank = random.Random(name).randrange(4)
    tags = {real}; k = 1
    while len(tags) < 4:   # `rank` tags below the real one and the rest above, but nothing sillier than 220
        lo, hi = nice(min(tags) / 1.4), max(nice(max(tags) * 1.4), max(tags) + .5)
        below = lo < min(tags) and (sum(t < real for t in tags) < rank or hi > 220)
        tags.add(lo if below else hi)
    out.append(dict(name=name, age=int(p["age"]), role=p["sub_position"].lower(), club=p["club"], value=real, model=round(p["estimate"]["value"] / 1e6, 1), tags=sorted(tags)))
(pathlib.Path(__file__).parent / "prices.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf8", newline="\n")
for q in out: print(q["name"], q["value"], q["tags"], "model", q["model"])
