"""FIFA Intercontinental Cup 2026 desk (Andrew, 8 Dec 2026): Mamelodi Sundowns, Africa's representative, is the focus.

Built from src/data/intercontinental-cup-2026.json. Every number on the page comes from that file, and every entry
there names its source. Team-style radars (used for coaches) are mid-rank percentiles 0-10 against every team
performance in the tournament so far, computed here, never typed. Brand for this desk (Andrew, 8 Dec 2026): navy
#041448, blue #006CD2, Montserrat only."""
import base64, html, json, math, pathlib

E = html.escape
SLUG = "intercontinental-cup-2026"
DESK = "https://afritech-advisory.github.io/Afritech-Advisory-afritech-tournament-desk/"

# South Africa flag (no flag-icons PNG in src/flags), drawn to the official construction.
ZA = ("data:image/svg+xml;base64," + base64.b64encode(b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 600">'
      b'<rect width="900" height="600" fill="#002395"/><rect width="900" height="300" fill="#E03C31"/>'
      b'<path d="M0 0L450 300H900M0 600L450 300" stroke="#fff" stroke-width="200" fill="none"/>'
      b'<path d="M0 0L450 300H900M0 600L450 300" stroke="#007A4D" stroke-width="120" fill="none"/>'
      b'<path d="M0 100L300 300L0 500z" fill="#FFB612"/><path d="M0 160L210 300L0 440z" fill="#000"/></svg>').decode())

AXES = [("possession", "Possession", "%"), ("pass_acc", "Pass accuracy", "%"), ("shots", "Shots", ""),
        ("on_target", "Shots on target", ""), ("chances", "Chances created", ""), ("box_touches", "Touches in the box", ""),
        ("duel_pct", "Duels won", "%"), ("tackle_pct", "Tackles won", "%")]


def fonts(root):
    a = root / "app/assets"
    out = []
    for w in (400, 600, 700, 800):
        f = next(a.glob(f"montserrat-latin-{w}-normal-*.woff2"))
        out.append("@font-face{font-family:'Montserrat';font-style:normal;font-weight:%d;font-display:swap;src:url(data:font/woff2;base64,%s) format('woff2')}"
                   % (w, base64.b64encode(f.read_bytes()).decode()))
    return "\n".join(out)


def pct(values, v):
    others = len(values) - 1
    if others <= 0:
        return 10.0
    ahead = sum(1 for x in values if x < v)
    level = sum(1 for x in values if x == v) - 1
    return round(10 * (ahead + 0.5 * level) / others, 1)


def team_rows(d):
    """One row per team performance: (match id, club code, opponent code, raw stats)."""
    rows = []
    for m in d["matches"]:
        for i, c in enumerate((m["home"], m["away"])):
            rows.append((m["id"], c, (m["away"], m["home"])[i], {k: m["stats"][k][i] for k, _, _ in AXES}))
    return rows


def radar_svg(scores, raw, size=300):
    n = len(AXES); cx = cy = size / 2; r = size * 0.34
    pt = lambda i, v: (cx + r * v / 10 * math.sin(2 * math.pi * i / n), cy - r * v / 10 * math.cos(2 * math.pi * i / n))
    g = "".join(f'<polygon points="{" ".join("%.1f,%.1f" % pt(i, lv) for i in range(n))}" class="rg"/>' for lv in (2.5, 5, 7.5, 10))
    g += "".join(f'<line x1="{cx}" y1="{cy}" x2="%.1f" y2="%.1f" class="rg"/>' % pt(i, 10) for i in range(n))
    shape = " ".join("%.1f,%.1f" % pt(i, s) for i, s in enumerate(scores))
    labels = ""
    for i in range(n):
        x, y = pt(i, 11.9)
        labels += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="13" class="rn"/><text x="{x:.1f}" y="{y + 5.5:.1f}" text-anchor="middle" class="rl" translate="no">{i + 1}</text>'
    # QA 9 Dec 2026: axis names and values sit in an HTML table under the radar, so no text on a phone is under 13px.
    rows = "".join(f'<tr><td translate="no">{i + 1}</td><td>{E(lab)}</td><td class="num" translate="no">{raw[k]:g}{u}</td><td class="num" translate="no">{scores[i]:.1f}</td></tr>'
                   for i, (k, lab, u) in enumerate(AXES))
    return (f'<svg viewBox="-20 -20 {size + 40} {size + 40}" role="img" aria-label="Team-style radar" class="radar">{g}'
            f'<polygon points="{shape}" class="rs"/>{labels}</svg>'
            f'<table class="rt"><thead><tr><th>#</th><th>Axis</th><th class="num">Value</th><th class="num">Rank 0-10</th></tr></thead><tbody>{rows}</tbody></table>')


def club(d, c):
    if c in ("W1", "W2"):
        return E({"W1": "Winner, Derby of the Americas", "W2": "Winner, Challenger Cup"}[c])
    k = d["clubs"][c]
    return f'<i class="fl fl-{k["flag"]}" role="img" aria-label="{E(k["country"])}"></i><span translate="no">{E(k["name"])}</span>'


def src(d, sid):
    s = next(x for x in d["sources"] if x["id"] == sid)
    return f'<span class="srcref" translate="no">{E(s["name"])}</span>'


def match_html(d, m, rows):
    h, a = m["home"], m["away"]
    goals = "".join(
        f'<li><b translate="no">{E(g["min"])}\'</b> <span translate="no">{E(g["who"])}</span>'
        + (f' <span class="as">(<span>assist</span> <span translate="no">{E(g["assist"])}</span>)</span>' if g.get("assist") else "")
        + f' · <span translate="no">{E(d["clubs"][g["team"]]["name"])}</span><br><span class="how">{E(g["how"])}</span></li>' for g in m["goals"])
    reds = "".join(f'<li><b translate="no">{E(r["min"])}\'</b> <span>Red card</span>: <span translate="no">{E(r["who"])}</span></li>' for r in m.get("red", []))
    keys = "".join(f'<div><b>{E(v)}</b><span>{E(k)}</span></div>' for k, v in m["keys"])
    an = "".join(f"<li>{E(x)}</li>" for x in m["analysis"])
    st = m["stats"]
    bars = ""
    for k, lab, u in AXES[:6] + [("fouls", "Fouls", "")]:
        hv, av = st[k]; tot = (hv + av) or 1
        bars += (f'<div class="bar"><span class="bl">{E(lab)}</span><span class="bv" translate="no">{hv:g}{u}</span>'
                 f'<span class="track"><i style="width:{100 * hv / tot:.1f}%"></i></span><span class="bv" translate="no">{av:g}{u}</span></div>')
    radars = ""
    for mid, c, o, raw in rows:
        if mid != m["id"]:
            continue
        sc = [pct([r[3][k] for r in rows], raw[k]) for k, _, _ in AXES]
        coach = m.get("coaches", {}).get(c)
        who = f'<span>Coach</span>: <span translate="no">{E(coach)}</span>'
        radars += f'<figure class="rad"><figcaption><b>{club(d, c)}</b><span class="cap">{who}</span></figcaption>{radar_svg(sc, raw)}</figure>'
    meta = f'<span>{E(m["date"])}</span> · <span>{E(m["stage"])}</span> · <span translate="no">{E(m["venue"])}</span> · <span>Attendance</span> <span translate="no">{E(m["att"])}</span>'
    if m.get("shape"):
        meta += f' · <span translate="no">{E(d["clubs"][h]["name"])} {E(m["shape"][h])}, {E(d["clubs"][a]["name"])} {E(m["shape"][a])}</span>'
    return f"""<article class="match" id="{m['id']}">
  <p class="meta">{meta}</p>
  <h3 class="sc"><span>{club(d, h)}</span> <b translate="no">{m['score'][0]}–{m['score'][1]}</b> <span>{club(d, a)}</span></h3>
  <p>{E(m['story'])}</p>
  <div class="kn">{keys}</div>
  <h4>Goals</h4><ul class="goals">{goals}{reds}</ul>
  <h4>Match numbers</h4><p class="cap"><span translate="no">{E(d['clubs'][h]['name'])}</span> <span>left</span>, <span translate="no">{E(d['clubs'][a]['name'])}</span> <span>right</span>. <span>Source:</span> {src(d, st['src'])}</p>
  <div class="bars">{bars}</div>
  <h4>Coaches: team-style radars</h4>
  <p class="cap">Each axis is a 0-10 rank against every team performance in the tournament so far. The table under each radar gives the match figure and its rank.</p>
  <div class="rads">{radars}</div>
  <h4>What it means</h4><ul>{an}</ul>
  <p class="scout">{E(m['scout'])}</p>
</article>"""


def fixtures_html(d):
    out = ""
    for f in d["fixtures"]:
        sun = ' class="fx sun"' if "SUN" in (f["home"], f["away"]) else ' class="fx"'
        out += (f'<div{sun} id="{f["id"]}"><p class="eyebrow">{E(f["name"])}</p><h3>{club(d, f["home"])} <span class="v">v</span> {club(d, f["away"])}</h3>'
                f'<p><span>{E(f["date"])}</span> · <span translate="no">{E(f["venue"])}</span></p>'
                f'<p class="times"><span>Kick-off</span>: <b translate="no">{f["doha"]}</b> <span>Doha</span> · <b translate="no">{f["sast"]}</b> <span>Pretoria</span> · '
                f'<b translate="no">{f["eat"]}</b> <span>Nairobi</span> · <b translate="no">{f["utc"]}</b> <span translate="no">UTC</span></p>'
                f'<p class="cap">Desk update, position-group radars and match report after the final whistle.</p></div>')
    return out


def officials_html(d):
    out = ""
    for o in d["officials"]:
        m = next(x for x in d["matches"] if x["id"] == o["match"])
        ref = o["ref"]
        ref_h = f'<span translate="no">{E(ref)}</span>' if "(" in ref else f"<span>{E(ref)}</span>"
        out += (f'<div class="off"><p class="eyebrow"><span translate="no">{E(d["clubs"][m["home"]]["name"])} {m["score"][0]}–{m["score"][1]} {E(d["clubs"][m["away"]]["name"])}</span></p>'
                f'<dl><dt>Referee</dt><dd>{ref_h}</dd><dt>Fouls</dt><dd translate="no">{o["fouls"]}</dd>'
                f'<dt>Yellow cards</dt><dd translate="no">{o["yellow"]}</dd><dt>Red cards</dt><dd translate="no">{o["red"]}</dd>'
                f'<dt>Reviewed decisions</dt><dd>{E(o["var"])}</dd><dt>Added time</dt><dd>{E(o["added"])}</dd></dl></div>')
    return out


def impact_html(d):
    out = ""
    for i in d["impact"]:
        out += (f'<div class="imp"><p class="eyebrow">Substitute impact card</p><h3 translate="no">{E(i["who"])}</h3>'
                f'<p class="cap"><span translate="no">{E(d["clubs"][i["team"]]["name"])}</span></p><p>{E(i["line"])}</p><p class="cap"><span>Source:</span> {src(d, i["src"])}</p></div>')
    return out


def page(root, d, emblem):
    rows = team_rows(d)
    played = "".join(match_html(d, m, rows) for m in d["matches"])
    srcs = "".join(f'<li><a href="{E(s["url"])}">{E(s["name"])}</a></li>' for s in d["sources"])
    tpl = (root / "src/icc.html").read_text()
    return (tpl.replace("{{MONTSERRAT}}", fonts(root)).replace("{{EMBLEM}}", emblem).replace("{{ZA}}", ZA)
            .replace("{{UPDATED}}", E(d["updated"])).replace("{{PLAYED}}", played).replace("{{FIXTURES}}", fixtures_html(d))
            .replace("{{OFFICIALS}}", officials_html(d)).replace("{{IMPACT}}", impact_html(d)).replace("{{SOURCES}}", srcs))


def build(root, flags, emblem):
    d = json.loads((root / f"src/data/{SLUG}.json").read_text())
    html_ = page(root, d, emblem).replace("{{FLAGS}}", flags)
    return {f"{SLUG}/index.html": html_}


def names(root):
    d = json.loads((root / f"src/data/{SLUG}.json").read_text())
    out = {c["name"] for c in d["clubs"].values()}
    for m in d["matches"]:
        out.update(m.get("coaches", {}).values())
        for g in m["goals"]:
            out.update(x for x in (g["who"], g.get("assist")) if x)
    return out
