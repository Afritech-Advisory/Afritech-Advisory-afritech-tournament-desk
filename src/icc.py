"""FIFA Intercontinental Cup 2026 desk, rebuilt 9 Dec 2026 to the Afritech Sports method (U-17 desk structure).

Pages: the main desk (Results, Brief, Players, Radars, Teams, Match centre, Approach, Book a briefing), the radar
page, one page per club and one full report per played match. Every number comes from FotMob's Opta data in
src/data/intercontinental-cup-2026-players.json (built by tools/icc_fotmob.py) or from the facts file
src/data/intercontinental-cup-2026.json; the written analysis is src/icc_content.py. reconcile() stops the build on
any mismatch between the players' numbers, the team totals, the goals and the numbers written in the analysis.
Brand for this desk (Andrew, 8 Dec 2026): navy #041448, blue #006CD2, Montserrat only."""
import base64, html, json, math, re
import newest
import icc_content as C
import scouting
import keymoments

E = html.escape
SLUG = "intercontinental-cup-2026"
MIN_POOL = 45  # minutes for a performance to enter the radar pool
NAMED_GROUP = 10  # a group of 10 or more is scaled 5th to 95th percentile; a smaller one gets a 0-10 grade

ZA = ("data:image/svg+xml;base64," + base64.b64encode(b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 600">'
      b'<rect width="900" height="600" fill="#002395"/><rect width="900" height="300" fill="#E03C31"/>'
      b'<path d="M0 0L450 300H900M0 600L450 300" stroke="#fff" stroke-width="200" fill="none"/>'
      b'<path d="M0 0L450 300H900M0 600L450 300" stroke="#007A4D" stroke-width="120" fill="none"/>'
      b'<path d="M0 100L300 300L0 500z" fill="#FFB612"/><path d="M0 160L210 300L0 440z" fill="#000"/></svg>').decode())

TEAM_AXES = [("possession", "Possession", "%"), ("pass_acc", "Pass accuracy", "%"), ("shots", "Shots", ""),
             ("on_target", "Shots on target", ""), ("box_touches", "Touches in the box", ""), ("big_chances", "Big chances", ""),
             ("duel_pct", "Duels won", "%"), ("tackles", "Tackles", "")]

# Position-group radars: (stat key, label, how to read the raw value). Values per 90 minutes unless marked %.
GROUP_AXES = {
    "GK": [("saves", "Saves"), ("saves_box", "Saves inside the box"), ("claims", "Claims and punches"),
           ("pass_pct", "Pass accuracy %"), ("long_acc", "Long balls completed"), ("recoveries", "Recoveries")],
    "DEF": [("tackles", "Tackles"), ("interceptions", "Interceptions"), ("clearances", "Clearances"), ("duels_won", "Duels won"),
            ("aerials", "Aerial duels won"), ("pass_pct", "Pass accuracy %"), ("final_third", "Passes into the final third")],
    "MID": [("acc_passes", "Passes completed"), ("pass_pct", "Pass accuracy %"), ("final_third", "Passes into the final third"),
            ("chances", "Chances created"), ("tackles", "Tackles"), ("recoveries", "Recoveries"), ("duels_won", "Duels won")],
    "WING": [("shots", "Shots"), ("chances", "Chances created"), ("dribbles", "Dribbles completed"), ("crosses", "Crosses completed"),
             ("box_touches", "Touches in the box"), ("duels_won", "Duels won"), ("tackles", "Tackles")],
    "ST": [("shots", "Shots"), ("on_target", "Shots on target"), ("goals", "Goals"), ("box_touches", "Touches in the box"),
           ("chances", "Chances created"), ("aerials", "Aerial duels won"), ("duels_won", "Duels won")],
}
GROUP_NAME = {"GK": "Goalkeepers", "DEF": "Defenders", "MID": "Midfielders", "WING": "Wingers", "ST": "Strikers"}


# ---------- data ----------
def load(root):
    facts = json.loads((root / f"src/data/{SLUG}.json").read_text())
    P = json.loads((root / f"src/data/{SLUG}-players.json").read_text())
    return facts, {m["id"]: m for m in P["matches"]}


def nm(n):
    return C.DISPLAY.get(n, n)


def player(M, mid, name):
    return next(p for p in M[mid]["players"] if nm(p["name"]) == nm(name))


def tstat(M, mid, code, key):
    m = M[mid]; i = 0 if m["home"] == code else 1
    per, _, k = key.rpartition(":")
    if "+" in k:
        k, other = k.split("+")
        return m["team"]["all"][0][k] + m["team"]["all"][1][k]
    return m["team"][per or "all"][i][k]


def score(M, mid):
    m = M[mid]
    g = {c: 0 for c in (m["home"], m["away"])}
    for p in m["players"]:
        s = p["stats"]
        g[p["team"]] += s.get("goals") or 0
        other = m["away"] if p["team"] == m["home"] else m["home"]
        g[other] += s.get("own_goals") or 0
    return g[m["home"]], g[m["away"]]


def reconcile(facts, M):
    """Stops the build if the Opta numbers, the goals or the numbers written in the analysis disagree."""
    bad = []
    for mid, m in M.items():
        for i, code in enumerate((m["home"], m["away"])):
            ps = [p["stats"] for p in m["players"] if p["team"] == code]
            tot = m["team"]["all"][i]
            for k, tk in (("shots", "shots"), ("on_target", "on_target"), ("tackles", "tackles"), ("interceptions", "interceptions"),
                          ("clearances", "clearances"), ("saves", "saves"), ("fouls", "fouls")):
                s = sum(p.get(k) or 0 for p in ps)
                if s != tot[tk]:
                    bad.append(f"{mid} {code} {k}: players {s}, team {tot[tk]}")
            acc = sum((p.get("passes") or [0, 0])[0] for p in ps)
            if acc != tot["acc_passes"][0]:
                bad.append(f"{mid} {code} accurate passes: players {acc}, team {tot['acc_passes'][0]}")
        cm = C.MATCHES[mid]
        sc = score(M, mid)
        fm = next(x for x in facts["matches"] if x["id"] == mid)
        fs = fm["score"] if fm["home"] == m["home"] else fm["score"][::-1]  # FotMob may list the clubs the other way round
        if list(sc) != list(fs):
            bad.append(f"{mid} score: players {sc}, facts {fs}")
        for code in (m["home"], m["away"]):
            n = sum(1 for g in cm["goals"] if g["team"] == code)
            if n != sc[0 if code == m["home"] else 1]:
                bad.append(f"{mid} {code}: {n} goals written, score says {sc}")
        for g in cm["goals"]:
            p = player(M, mid, g["who"])
            key = "own_goals" if g["og"] else "goals"
            if not p["stats"].get(key):
                bad.append(f"{mid} {g['who']}: written as {key}, data has none")
            if g.get("assist") and not player(M, mid, g["assist"])["stats"].get("assists"):
                bad.append(f"{mid} assist {g['assist']}: data has none")
    for mid, who, k, want in C.CLAIMS:
        try:
            got = tstat(M, mid, who, k) if who in ("SUN", "AHL", "AUK", "PAL", "TOL") else player(M, mid, who)["stats"].get(k)
        except (StopIteration, KeyError) as e:
            bad.append(f"claim {mid} {who} {k}: not found ({e})"); continue
        if got != want:
            bad.append(f"claim {mid} {who} {k}: written {want}, data {got}")
    if bad:
        raise SystemExit("Intercontinental Cup reconciliation failed:\n  " + "\n  ".join(bad))
    return True


# ---------- small pieces ----------
def fonts(root):
    a = root / "app/assets"
    out = []
    for w in (400, 600, 700, 800):
        f = next(a.glob(f"montserrat-latin-{w}-normal-*.woff2"))
        out.append("@font-face{font-family:'Montserrat';font-style:normal;font-weight:%d;font-display:swap;src:url(data:font/woff2;base64,%s) format('woff2')}"
                   % (w, base64.b64encode(f.read_bytes()).decode()))
    return "\n".join(out)


def club(facts, c, link=None):
    if c in ("W1", "W2"):
        return E({"W1": "Winner, Derby of the Americas", "W2": "Winner, Challenger Cup"}[c])
    k = facts["clubs"][c]
    inner = f'<i class="fl fl-{k["flag"]}" role="img" aria-label="{E(k["country"])}"></i><span translate="no">{E(k["name"])}</span>'
    return f'<a class="cl" href="{link}{C.TEAMS[c]["slug"]}/">{inner}</a>' if link is not None else inner


def tn(facts, c):
    return f'<span translate="no">{E(facts["clubs"][c]["name"])}</span>'


def name_html(n):
    return f'<span translate="no">{E(nm(n))}</span>'


def pct_rank(values, v):
    others = len(values) - 1
    if others <= 0:
        return 10.0
    ahead = sum(1 for x in values if x < v)
    level = sum(1 for x in values if x == v) - 1
    return round(10 * (ahead + 0.5 * level) / others, 1)


def quantile(vals, q):
    s = sorted(vals); i = (len(s) - 1) * q; lo = int(math.floor(i)); hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (i - lo)


def fmt(v):
    return f"{v:.0f}" if abs(v - round(v)) < 0.05 else f"{v:.1f}"


# ---------- charts ----------
def team_raw(t):
    a, n = t["acc_passes"]; dw = t["duels_won"]
    return {"possession": t["possession"], "pass_acc": round(100 * a / n), "shots": t["shots"], "on_target": t["on_target"],
            "box_touches": t["box_touches"], "big_chances": t["big_chances"], "tackles": t["tackles"], "_dw": dw}


def team_rows(M):
    rows = []
    for mid, m in M.items():
        for i, c in enumerate((m["home"], m["away"])):
            r = team_raw(m["team"]["all"][i])
            o = m["team"]["all"][1 - i]["duels_won"]
            r["duel_pct"] = round(100 * r["_dw"] / (r["_dw"] + o))
            rows.append((mid, c, r))
    return rows


def overlay_svg(series, axes, size=300, label="Team-style radar", heads=None):
    """Polygon radar, used only to overlay two profiles (Afritech chart rule). series: [(css class, [0-10 scores], {raw})].
    Axes are numbered on the chart; the legend table under it gives each side's raw value and grade."""
    n = len(axes); cx = cy = size / 2; r = size * 0.42
    pt = lambda i, v: (cx + r * v / 10 * math.sin(2 * math.pi * i / n), cy - r * v / 10 * math.cos(2 * math.pi * i / n))
    g = "".join(f'<polygon points="{" ".join("%.1f,%.1f" % pt(i, lv) for i in range(n))}" class="rg"/>' for lv in (2.5, 5, 7.5, 10))
    g += "".join(f'<line x1="{cx}" y1="{cy}" x2="%.1f" y2="%.1f" class="rg"/>' % pt(i, 10) for i in range(n))
    shapes = "".join(f'<polygon points="{" ".join("%.1f,%.1f" % pt(i, s) for i, s in enumerate(sc))}" class="rs {cls}" style="transform-origin:{cx}px {cy}px;animation-delay:{j * 900}ms"/>'
                     for j, (cls, sc, _) in enumerate(series))
    nums = "".join(f'<text x="{pt(i, 11.3)[0]:.1f}" y="{pt(i, 11.3)[1] + 5:.1f}" text-anchor="middle" class="pn">{i + 1}</text>' for i in range(n))
    rows = "".join(f'<tr><th><b>{i + 1}</b> {E(lab)}</th>' + "".join(f'<td translate="no">{s[2][k]:g}{u} · {s[1][i]:.1f}</td>' for s in series) + "</tr>"
                   for i, (k, lab, u) in enumerate(axes))
    return (f'<svg viewBox="-24 -24 {size + 48} {size + 48}" role="img" aria-label="{E(label)}" class="radar ov">{g}{shapes}{nums}</svg>'
            f'<div class="tw"><table class="nt leg2">' + (f'<thead><tr><th></th>{"".join(f"<th>{h}</th>" for h in heads)}</tr></thead>' if heads else "")
            + f'<tbody>{rows}</tbody></table></div>')


def pizza_svg(vals, axes, scale_max, size=260):
    """Pizza chart (default player chart): one numbered slice per axis, length = score; the legend under it names each
    slice with its raw value and score. Dashed ring at 70% of the scale. vals: [(score, raw)]."""
    n = len(axes); cx = cy = size / 2; R = size * 0.44; r0 = size * 0.07
    out = [f'<circle cx="{cx}" cy="{cy}" r="{R:.1f}" class="pz-ring"/>',
           f'<circle cx="{cx}" cy="{cy}" r="{r0 + (R - r0) * 0.7:.1f}" class="pz-ref"/>']
    for i, (sc, raw) in enumerate(vals):
        a0 = 2 * math.pi * i / n - math.pi / 2 + 0.03; a1 = 2 * math.pi * (i + 1) / n - math.pi / 2 - 0.03
        rr = r0 + (R - r0) * max(sc, 0.02 * scale_max) / scale_max
        p = lambda a, rad: (cx + rad * math.cos(a), cy + rad * math.sin(a))
        x0, y0 = p(a0, r0); x1, y1 = p(a0, rr); x2, y2 = p(a1, rr); x3, y3 = p(a1, r0)
        d = f"M{x0:.1f},{y0:.1f}L{x1:.1f},{y1:.1f}A{rr:.1f},{rr:.1f} 0 0 1 {x2:.1f},{y2:.1f}L{x3:.1f},{y3:.1f}A{r0:.1f},{r0:.1f} 0 0 0 {x0:.1f},{y0:.1f}z"
        out.append(f'<path d="{d}" class="pz pz{i % 4}" style="transform-origin:{cx}px {cy}px;animation-delay:{i * 220}ms"/>')
        lx, ly = p((a0 + a1) / 2, R + 13)
        out.append(f'<text x="{lx:.1f}" y="{ly + 5:.1f}" text-anchor="middle" class="pn">{i + 1}</text>')
    leg = "".join(f'<li><b>{i + 1}</b> <span>{E(lab)}</span> <span class="lv" translate="no">{fmt(raw)} · {fmt(sc)}</span></li>'
                  for i, ((sc, raw), (k, lab)) in enumerate(zip(vals, axes)))
    return (f'<svg viewBox="-24 -24 {size + 48} {size + 48}" role="img" aria-label="Position radar" class="radar pizza">{"".join(out)}</svg>'
            f'<ol class="leg">{leg}</ol>')


def per90(p):
    s = p["stats"]; mins = s.get("minutes") or 0
    f = 90 / mins
    get = lambda k: (s.get(k) or 0)
    pair = lambda k, j=0: (s.get(k) or [0, 0])[j]
    acc, tot = pair("passes"), pair("passes", 1)
    raw = {"saves": get("saves"), "saves_box": get("saves_box"), "claims": get("high_claims") + get("punches"),
           "long_acc": pair("long_balls"), "recoveries": get("recoveries"), "tackles": get("tackles"),
           "interceptions": get("interceptions"), "clearances": get("clearances"), "duels_won": get("duels_won"),
           "aerials": pair("aerials_won"), "final_third": get("final_third"), "acc_passes": acc, "chances": get("chances"),
           "shots": get("shots"), "on_target": get("on_target"), "goals": get("goals"), "dribbles": pair("dribbles"),
           "crosses": pair("crosses"), "box_touches": get("box_touches")}
    out = {k: v * f for k, v in raw.items()}
    out["pass_pct"] = round(100 * acc / tot) if tot else 0
    return out


def pool(M):
    """Every performance of MIN_POOL minutes or more, by position group, across the whole tournament so far."""
    g = {k: [] for k in GROUP_AXES}
    for mid, m in M.items():
        for p in m["players"]:
            if (p["stats"].get("minutes") or 0) >= MIN_POOL:
                g[p["group"]].append((mid, p, per90(p)))
    return g


def group_scores(rows, axes):
    named = len(rows) >= NAMED_GROUP
    out = []
    for mid, p, v in rows:
        sc = []
        for k, _ in axes:
            col = [x[2][k] for x in rows]
            if named:
                lo, hi = quantile(col, 0.05), quantile(col, 0.95)
                s = 50.0 if hi == lo else round(max(0.0, min(100.0, 100 * (v[k] - lo) / (hi - lo))))
            else:
                s = pct_rank(col, v[k])
            sc.append((s, v[k]))
        out.append((mid, p, sc))
    return named, out


# ---------- shared page shell ----------
NAV = [("#results", "Results"), ("#brief", "Brief"), ("#players", "Players"), ("radars/", "Radars"), ("#teams", "Teams"),
       ("#matches", "Match centre"), ("#approach", "Approach"), ("../commission/", "Commission a desk")]


def nav(depth):
    up = "../" * depth
    links = "".join(f'<a href="{up}{h}">{E(t)}</a>' for h, t in NAV)
    return f'<nav class="sec" aria-label="Sections"><div class="wrap">{links}<a class="cta" href="{up}#contact">Book a briefing</a></div></nav>'


def shell(ctx, rel, title, desc, body, depth):
    canon = ctx["DESK"] + SLUG + "/" + rel
    t = ctx["tpl"]
    for k, v in (("{{TITLE}}", E(title)), ("{{DESC}}", E(desc)), ("{{CANON}}", canon), ("{{MONTSERRAT}}", ctx["fonts"]),
                 ("{{ZA}}", ZA), ("{{EMBLEM}}", ctx["emblem"]), ("{{NAV}}", nav(depth)), ("{{BODY}}", body),
                 ("{{UPDATED}}", E(ctx["facts"]["updated"])), ("{{HOME}}", "../" * depth or "./")):
        t = t.replace(k, v)
    return t


def contact_html():
    return """<section id="contact"><div class="contact">
  <h2>Book a briefing</h2>
  <p>Ask for your club's pack before the Doha games, or commission a desk for your own competition. Send us the recording of a match and we will report it to this standard.</p>
  <p><span>Email:</span> <a href="mailto:andrewrukidi@gmail.com" translate="no">andrewrukidi@gmail.com</a><br><span>Phone and WhatsApp:</span> <span translate="no">+254 723 859 787 · +1 404 578 9519</span></p>
  <div class="btns"><a class="btn primary" href="https://wa.me/qr/JU7PO5B5ADCOI1">Chat with Afritech Sports on WhatsApp</a></div>
</div></section>"""


# ---------- match report ----------
NUM_ROWS = [("possession", "Possession", "%"), ("shots", "Shots", ""), ("on_target", "Shots on target", ""),
            ("box_touches", "Touches in the opposition box", ""), ("big_chances", "Big chances", ""),
            ("acc_passes", "Accurate passes", "pair"), ("crosses", "Crosses completed", "pair"), ("tackles", "Tackles", ""),
            ("clearances", "Clearances", ""), ("blocks", "Shots blocked", ""), ("corners", "Corners", ""), ("fouls", "Fouls", "")]

CHIPS = {"GK": ["saves", "passes", "high_claims", "recoveries"],
         "DEF": ["goals", "assists", "passes", "clearances", "interceptions", "tackles", "duels_won"],
         "MID": ["goals", "assists", "passes", "final_third", "chances", "tackles", "recoveries"],
         "WING": ["goals", "assists", "shots", "chances", "dribbles", "tackles", "duels_won"],
         "ST": ["goals", "assists", "shots", "on_target", "chances", "duels_won"]}
CHIP_LABEL = {"saves": "saves", "passes": "passes", "high_claims": "claims", "recoveries": "recoveries", "goals": "goals",
              "assists": "assists", "clearances": "clearances", "interceptions": "interceptions", "tackles": "tackles",
              "duels_won": "duels won", "final_third": "into the final third", "chances": "chances created",
              "shots": "shots", "on_target": "on target", "dribbles": "dribbles"}


SING = {"saves": "save", "claims": "claim", "recoveries": "recovery", "goals": "goal", "assists": "assist",
        "clearances": "clearance", "interceptions": "interception", "tackles": "tackle", "duels won": "duel won",
        "chances created": "chance created", "shots": "shot"}


def chips(p, n=3):
    s = p["stats"]; out = []
    for k in CHIPS[p["group"]]:
        v = s.get(k)
        if isinstance(v, list):
            if v[1]:
                out.append((f"{v[0]}/{v[1]}", CHIP_LABEL[k]))
        elif v:
            lab = CHIP_LABEL[k]
            if v == 1:
                lab = SING.get(lab, lab)
            out.append((str(v), lab))
        if len(out) == n:
            break
    return "".join(f'<span class="chip"><b translate="no">{a}</b> <span>{E(b)}</span></span>' for a, b in out)


def score_at(cm, code, home, minute):
    h = sum(1 for g in cm["goals"] if g["team"] == home and int(g["min"]) < minute)
    a = sum(1 for g in cm["goals"] if g["team"] != home and int(g["min"]) < minute)
    return (h, a) if code == home else (a, h)


def pens_html(facts, mid):
    """The shootout winner line, from the facts file, for a match decided on penalties."""
    fm = next((x for x in facts["matches"] if x["id"] == mid), None)
    if not fm or not fm.get("pens"):
        return ""
    w = fm["home"] if fm["pens"][0] > fm["pens"][1] else fm["away"]
    return f'<p class="pens"><b>{tn(facts, w)}</b> <span>win on penalties</span> <b translate="no">{max(fm["pens"])}-{min(fm["pens"])}</b></p>'


def shootout_html(facts, h, a, rounds, note):
    res = lambda r: '<span class="ok">Scored</span>' if r == "goal" else '<span class="no">Saved</span>'
    so = "".join(f'<tr><td translate="no">{i + 1}</td><td>{name_html(ph_)} {res(pr)}</td><td>{name_html(sh)} {res(sr)}</td></tr>'
                 for i, (ph_, pr, sh, sr) in enumerate(rounds))
    return (f'<p class="verdict">{E(note)}</p><div class="tw"><table class="nt"><thead><tr><th>Round</th><th>{tn(facts, h)}</th><th>{tn(facts, a)}</th></tr></thead><tbody>{so}</tbody></table></div>')


def sub_cards(facts, M, mid, link_prefix=""):
    m = M[mid]; cm = C.MATCHES[mid]; ids = {p["id"]: p for p in m["players"]}
    out = []
    for p in m["players"]:
        if p["started"]:
            continue
        s = p["stats"]; on = p["on"]
        rep = ids.get(p["replaced"])
        f, a = score_at(cm, p["team"], m["home"], on)
        fin = score(M, mid); fin = fin if p["team"] == m["home"] else fin[::-1]
        fm = next((x for x in facts["matches"] if x["id"] == mid), {})
        pw = None
        if fm.get("pens") and fin[0] == fin[1]:
            pw = (fm["pens"][0] > fm["pens"][1]) == (p["team"] == fm["home"])
        if s.get("goals"):
            read = "Changed the score: a goal."
        elif s.get("assists"):
            read = "Changed the score: an assist."
        elif (s.get("minutes") or 0) <= 2:
            read = "Came on in stoppage time: too short to judge."
        elif pw is not None and f == a:
            read = "Came on with the score level; his side won on penalties." if pw else "Came on with the score level; his side lost on penalties."
        elif f > a and fin[0] > fin[1]:
            read = "Helped protect the lead to the final whistle."
        elif f == a and fin[0] > fin[1]:
            read = "Came on with the score level; his side went on to win."
        elif f == a:
            read = "Came on with the score level; his side lost."
        else:
            read = "Came on with his side behind; the score did not change."
        out.append(f'<div class="imp"><p class="eyebrow">Substitute impact card</p><h4>{name_html(p["name"])}</h4>'
                   f'<p class="cap">{tn(facts, p["team"])} · <span>On for</span> {name_html(rep["name"]) if rep else ""} · '
                   f'<b translate="no">{on}\'</b></p>'
                   f'<p class="cap"><span>Score when he came on</span> <b translate="no">{f}-{a}</b> · <span>Full time</span> <b translate="no">{fin[0]}-{fin[1]}</b> · '
                   f'<span>Minutes</span> <b translate="no">{s.get("minutes") or 0}</b></p>'
                   f'<p class="chips">{chips(p)}</p><p><b>{E(read)}</b></p></div>')
    return "".join(out)


def ref_card(facts, M, mid):
    m = M[mid]; cm = C.MATCHES[mid]; a = m["team"]["all"]
    var = f'<dt>VAR</dt><dd translate="no">{E(cm["var_ref"])}</dd>' if cm["var_ref"] else ""
    return (f'<div class="off"><p class="eyebrow">Neutral count card</p><dl><dt>Referee</dt><dd translate="no">{E(cm["ref"])}</dd>{var}'
            f'<dt>Fouls</dt><dd translate="no">{a[0]["fouls"] + a[1]["fouls"]}</dd>'
            f'<dt>Yellow cards</dt><dd translate="no">{a[0]["yellow"] + a[1]["yellow"]}</dd>'
            f'<dt>Red cards</dt><dd translate="no">{a[0]["red"] + a[1]["red"]}</dd>'
            f'<dt>Reviewed decisions</dt><dd>{E(cm["var_count"])}</dd><dt>Added time</dt><dd>Not published</dd></dl>'
            f'<p class="cap">No grade: no public data verifies the accuracy of each decision.</p></div>')


def coach_radar(facts, M, mid):
    rows = team_rows(M); m = M[mid]; cm = C.MATCHES[mid]
    series, caps = [], []
    for cls, code in (("a", m["home"]), ("b", m["away"])):
        raw = next(r for x, c, r in rows if x == mid and c == code)
        series.append((cls, [pct_rank([r[k] for _, _, r in rows], raw[k]) for k, _, _ in TEAM_AXES], raw))
        caps.append(f'<span class="key {cls}"></span>{tn(facts, code)} · <span>Coach</span>: <span translate="no">{E(cm["coaches"][code])}</span>')
    return (f'<figure class="rad"><figcaption>{"<br>".join(caps)}</figcaption>{overlay_svg(series, TEAM_AXES, heads=[f'<span class="key {c}"></span>{tn(facts, x)}' for c, x in (("a", m["home"]), ("b", m["away"]))])}'
            f'<p class="cap">Team-style radar. Pool: <b translate="no">{len(rows)}</b> <span>team performances in the tournament so far, fewer than 10, so each axis is a 0-10 grade by rank. The raw number for each side is printed under each label.</span></p></figure>')


STILLS = "/Afritech-Advisory-afritech-tournament-desk/intercontinental-cup-2026/stills/"
VIDEO = {}
FILMS = {}   # analysis films per match: src/data/intercontinental-cup-2026-films.json
FILMDIR = "/Afritech-Advisory-afritech-tournament-desk/intercontinental-cup-2026/films/"
TELE = {}    # per-goal telestration films, from the "tele" key of the films file


def pitch_control_svg(key):
    """Key-moment pitch control (Spearman 2018, time-to-intercept form) from positions estimated on FIFA's highlights.
    Players off camera are left out; speed comes from the frame 0.5 s later."""
    d = VIDEO["pc"][key]
    L, W, vmax, react, sig = 105.0, 68.0, 5.0, 0.7, 0.45
    m = lambda x, y: (x / 100 * L, y / 100 * W)
    now = [(a, *m(x, y)) for a, x, y in d["t"]["p"]]
    later = [(a, *m(x, y)) for a, x, y in d["t5"]["p"]]
    dt = d["t5"]["t"] - d["t"]["t"]
    pl = []
    used = set()
    for a, x, y in now:
        best, bi = 9e9, None
        for j, (b, x2, y2) in enumerate(later):
            if b == a and j not in used:
                dd = math.hypot(x2 - x, y2 - y)
                if dd < best:
                    best, bi = dd, j
        vx = vy = 0.0
        if bi is not None and best <= vmax * 2 * dt:
            used.add(bi); vx, vy = (later[bi][1] - x) / dt, (later[bi][2] - y) / dt
        pl.append((a, x, y, vx, vy))
    cell, x0 = 1.5, 66.0
    cells = []
    k = math.pi / math.sqrt(3) / sig
    gx = x0
    while gx < L:
        gy = 0.0
        while gy < W:
            cx, cy = gx + cell / 2, gy + cell / 2
            ta = td = 99.0
            for a, x, y, vx, vy in pl:
                rx, ry = x + vx * react, y + vy * react
                tt = react + math.hypot(cx - rx, cy - ry) / vmax
                if a: ta = min(ta, tt)
                else: td = min(td, tt)
            pa = 1 / (1 + math.exp(-k * (td - ta)))
            cells.append((gx, gy, pa))
            gy += cell
        gx += cell
    S = 6.0  # px per metre; attacking upwards, attacker's left on the viewer's left
    X = lambda y: (W - y) * S
    Y = lambda x: (L - x) * S
    h = (L - x0) * S
    def col(p):
        a, b = (0, 108, 210), (176, 186, 204)
        return "#%02x%02x%02x" % tuple(int(b[i] + (a[i] - b[i]) * p) for i in range(3))
    r = "".join(f'<rect x="{X(gy + cell):.1f}" y="{Y(gx + cell):.1f}" width="{cell * S + .6:.1f}" height="{cell * S + .6:.1f}" fill="{col(pa)}"/>' for gx, gy, pa in cells)
    lines = (f'<g fill="none" stroke="#fff" stroke-width="2" opacity=".9"><rect x="0" y="0" width="{W * S}" height="{h}"/>'
             f'<rect x="{X(W / 2 + 20.16):.1f}" y="0" width="{40.32 * S:.1f}" height="{16.5 * S:.1f}"/>'
             f'<rect x="{X(W / 2 + 9.16):.1f}" y="0" width="{18.32 * S:.1f}" height="{5.5 * S:.1f}"/>'
             f'<rect x="{X(W / 2 + 3.66):.1f}" y="-10" width="{7.32 * S:.1f}" height="10"/></g>')
    dots = "".join(f'<circle cx="{X(y):.1f}" cy="{Y(x):.1f}" r="7" fill="{"#041448" if a else "#fff"}" stroke="{"#fff" if a else "#041448"}" stroke-width="2"/>'
                   + (f'<line x1="{X(y):.1f}" y1="{Y(x):.1f}" x2="{X(y + vy * .5):.1f}" y2="{Y(x + vx * .5):.1f}" stroke="{"#041448" if a else "#fff"}" stroke-width="2"/>' if (vx or vy) else "")
                   for a, x, y, vx, vy in pl)
    natt = sum(1 for p_ in pl if p_[0]); ndef = len(pl) - natt
    return (f'<figure class="pc"><svg viewBox="0 -12 {W * S:.0f} {h + 12:.0f}" shape-rendering="crispEdges" role="img" aria-label="Pitch control at the moment of the header">{r}{lines}{dots}</svg>'
            f'<figcaption><span class="k"><i style="background:#006CD2"></i><span>Space Sundowns would reach first</span></span>'
            f'<span class="k"><i style="background:#B0BACC"></i><span>Space Al-Ahli would reach first</span></span>'
            f'<span><span>Dots: Sundowns players dark, Al-Ahli players white; each line shows where the player is heading in the next half second.</span> '
            f'<span>Players on camera:</span> <span translate="no">{natt} + {ndef}</span>.</span>'
            f'<span class="cap">Pitch control estimated from match video by Afritech Sports. Method: Spearman (2018). Positions are accurate to about 3 metres; players off camera are left out.</span></figcaption></figure>')


def goal_block(facts, cm, g, i, ci=None, mid=""):
    who = name_html(g["who"])
    lab = (f'{who} <span>(own goal)</span> · <span>shot by</span> {name_html(g["from_shot"])}' if g["og"]
           else who + (f' <span class="as">(<span>assist</span> {name_html(g["assist"])})</span>' if g.get("assist") else ""))
    extra = ""
    fl = FILMS.get(mid)
    if fl and i < len(fl["goals"]):
        # per-language goal starts (goals_by_lang), falling back to goals; FILM_JS picks data-t-<lang> on each language page
        bl = "".join(f' data-t-{lg}="{ts[i]}"' for lg, ts in fl.get("goals_by_lang", {}).items() if i < len(ts))
        extra += f'<button class="clipbtn" type="button" data-film="{mid}" data-t="{fl["goals"][i]}"{bl}>&#9654; Watch the goal</button>'
    tb = TELE.get(mid, {}).get(str(i))
    if tb:
        extra += (f'<figure class="telebox" id="tele-{tb}"><video class="tele" data-base="{FILMDIR}tele/{tb}" controls playsinline preload="none" '
                  f'src="{FILMDIR}tele/{tb}-en.mp4" poster="{FILMDIR}tele/{tb}.jpg"></video>'
                  f'<figcaption class="cap"><span>Goal breakdown: the move drawn on the footage, with player rings, ball lines and slow motion, and a voice-over.</span> '
                  f'<span>Film by Afritech Sports.</span></figcaption></figure>')
    elif ci is not None and not fl:   # a film replaces the clip player
        extra += f'<button class="clipbtn" type="button" data-m="{mid}" data-i="{ci}">&#9654; Watch the goal</button>'
    if g.get("tags"):
        rows = "".join(f'<tr><td translate="no">{t} s</td><td>{name_html(w)}</td><td>{E(a)}</td><td translate="no">{z}</td><td>{E(an)}</td><td>{E(se)}</td></tr>'
                       for t, w, a, z, an, se in g["tags"])
        extra += (f'<details class="tags"><summary>Tagged moments</summary><div class="tw"><table class="nt"><thead><tr><th>Video time</th><th>Player</th><th>Action</th>'
                  f'<th>Zone</th><th>Angle</th><th>Seen</th></tr></thead><tbody>{rows}</tbody></table></div>'
                  f'<p class="cap">Estimated from match video by Afritech Sports. Zones on a 12 by 16 grid across the pitch, 16 at the goal attacked.</p></details>')
    # Key-moment pitch control is kept off the public pages (Andrew, 9 Dec 2026): estimated positions from one
    # broadcast angle did not tell the reader anything the goal breakdown film does not show better.
    return (f'<li><b translate="no">{g["min"]}\'</b> {lab} · {tn(facts, g["team"])}<br><span class="how">{E(g["how"])}</span>'
            f'{extra}</li>')


PLAY_JS = """<script>
(function(){
var state={};
function mark(m,i){document.querySelectorAll('.clipbtn[data-m="'+m+'"]').forEach(function(b){b.classList.toggle('on',+b.getAttribute('data-i')===i)})}
function play(m,i){var el=document.getElementById('pl-'+m),clips=JSON.parse(el.getAttribute('data-clips')),v=el.getAttribute('data-v'),st=state[m];
 var now=document.getElementById('now-'+m),c=clips[i];st.i=i;
 now.textContent='Now playing: '+c.l+(st.all?' ('+(i+1)+' of '+clips.length+')':'');mark(m,i);
 var last=i+1>=clips.length;
 window.afClip(el,{v:v,s:c.s,e:c.e,fb:{m:el.getAttribute('data-mt'),g:c.l,st:c.st||[]},
  next:last?null:function(){st.all=false;play(m,i+1)},
  onEnd:function(){if(st.all&&!last){setTimeout(function(){if(st.all&&st.i===i)play(m,i+1)},1200)}
   else{st.all=false;mark(m,-1);now.textContent=clips.length>1?'Clip finished. Press Play all or pick another goal.':'Clip finished.'}}})}
document.querySelectorAll('.playall').forEach(function(b){b.addEventListener('click',function(){var m=b.getAttribute('data-m');state[m]=state[m]||{};state[m].all=true;play(m,0)})});
document.querySelectorAll('button.clipbtn[data-m]').forEach(function(b){b.addEventListener('click',function(){var m=b.getAttribute('data-m');state[m]=state[m]||{};state[m].all=false;
 document.getElementById('pl-'+m).scrollIntoView({behavior:'smooth',block:'center'});play(m,+b.getAttribute('data-i'))})});
})();
</script>"""


FILM_JS = """<script>
(function(){
var lang=(document.documentElement.lang||'en').slice(0,2);if(['en','fr','sw','pt'].indexOf(lang)<0)lang='en';
document.querySelectorAll('video.film').forEach(function(v){var b=v.getAttribute('data-base');
 var q=v.getAttribute('data-q')||'';v.poster=b+'-'+lang+'.jpg'+q;v.src=b+'-'+lang+'.mp4'+q});
document.querySelectorAll('video.tele').forEach(function(v){var b=v.getAttribute('data-base');v.src=b+'-'+lang+'.mp4';
 var t=document.createElement('track');t.kind='subtitles';t.srclang=lang;t.label={en:'English',fr:'Français',sw:'Kiswahili',pt:'Português'}[lang];t.src=b+'-'+lang+'.vtt';v.appendChild(t)});
document.querySelectorAll('button.clipbtn[data-film]').forEach(function(b){b.addEventListener('click',function(){
 var v=document.getElementById('film-'+b.getAttribute('data-film'));v.scrollIntoView({behavior:'smooth',block:'center'});
 v.currentTime=+(b.getAttribute('data-t-'+lang)||b.getAttribute('data-t'));v.play()})});
})();
</script>"""


def film_link(mid, pre):
    return f' <a class="btn" href="{pre}{mid}/#film">▶ Watch the analysis film</a>' if FILMS.get(mid) else ""


def film_html(facts, mid, h, a, sc):
    fl = FILMS[mid]; base = FILMDIR + mid
    q = f'?v={fl["v"]}' if fl.get("v") else ""
    intro = f'<p class="filmintro"><span>{E(fl["intro"])}</span></p>' if fl.get("intro") else ""
    return (intro + f'<figure class="filmbox" id="film"><video class="film" id="film-{mid}" data-base="{base}" data-q="{q}" controls playsinline preload="none" '
            f'src="{base}-en.mp4{q}" poster="{base}-en.jpg{q}"></video>'
            f'<figcaption class="cap"><span>Analysis film: the goals and key moments, at real speed and in slow motion, with a tactical reconstruction.</span> '
            f'<span>Film by Afritech Sports.</span></figcaption></figure>')


def report_page(ctx, mid):
    facts, M = ctx["facts"], ctx["M"]
    m = M[mid]; cm = C.MATCHES[mid]; h, a = m["home"], m["away"]
    sc = score(M, mid); all_ = m["team"]["all"]
    hp = lambda c: f'{club(facts, c, "../")}'
    cover = (f'<section class="cover"><div class="brand2"><img src="{ctx["emblem"]}" alt="Afritech Sports logo"><span>Afritech Sports · <span>Match report</span></span></div>'
             f'<p class="eyebrow">FIFA Intercontinental Cup 2026 · <span>{E(cm["stage"])}</span></p>'
             f'<h1 class="big"><span>{hp(h)}</span> <b translate="no">{sc[0]}-{sc[1]}</b> <span>{hp(a)}</span></h1>{pens_html(facts, mid)}'
             f'<p class="meta"><span>{E(cm["date"])}</span> · <span translate="no">{E(cm["venue"])}</span> · <span>Attendance</span> <span{' translate="no"' if cm["att"][:1].isdigit() else ""}>{E(cm["att"])}</span> · '
             f'<span>Half-time</span> <span translate="no">{cm["ht"]}</span></p>'
             f'<p class="meta"><span>Kick-off</span>: <span>{E(cm["kickoff"])}</span> · <span>Shapes</span>: {tn(facts, h)} <span translate="no">{m["formation"][h]}</span>, {tn(facts, a)} <span translate="no">{m["formation"][a]}</span> · '
             f'<span>Player of the match</span>: {name_html(cm["potm"])}</p></section>')
    sec = []
    sec.append(("verdict", "Executive verdict", f'<p class="verdict">{E(cm["verdict"])}</p><p><b>Why it matters.</b> {E(cm["matters"])}</p>'))
    clips = [g for g in cm["goals"] if g.get("s") is not None]
    goals = "".join(goal_block(facts, cm, g, i, clips.index(g) if g in clips else None, mid) for i, g in enumerate(cm["goals"]))
    player = ""
    if FILMS.get(mid):
        player = film_html(facts, mid, h, a, sc)
    elif clips:
        cl = json.dumps([{"s": g["s"], "e": g["e"], "l": f'{g["min"]}\' {C.DISPLAY.get(g["who"], g["who"])}', "st": [STILLS + x for x in g.get("stills", [])][:3]} for g in clips])
        mt = f'{facts["clubs"][h]["name"]} {sc[0]}-{sc[1]} {facts["clubs"][a]["name"]}'
        lab_ = f"Play all {len(clips)} goals" if len(clips) > 1 else "Play the goal"
        player = (f'<div class="player" id="pl-{mid}" data-v="{cm["video"]}" data-mt="{E(mt)}" data-clips=\'{E(cl)}\'><div class="ph"><p>{"Each goal plays as its own clip from the official highlights, stops, and moves to the next." if len(clips) > 1 else "The goal plays as a clip from the official highlights, then stops."}</p></div></div>'
                  f'<button class="playall" type="button" data-m="{mid}">&#9654; {lab_}</button><p class="now" id="now-{mid}" aria-live="polite"></p>')
    reds = "".join(f'<li><b translate="no">{r["min"]}\'</b> <span>Red card</span>: {name_html(r["who"])} · {tn(facts, r["team"])}<br><span class="how">{E(r["how"])}</span></li>' for r in cm["red"])
    ev = "".join(f"<li>{E(x)}</li>" for x in cm["evidence"])
    gsrc = "".join(f'<li><b translate="no">{g["min"]}\'</b> {name_html(g["who"])}: <span translate="no">{E(g["src"])}</span></li>' for g in cm["goals"] if g.get("src"))
    src_extra = (f'<h4>Evidence integrity</h4><ul>{ev}</ul>' + (f'<h4>Goals</h4><ul>{gsrc}</ul>' if gsrc else "")
                 + ('<p class="cap"><span>Film footage: FIFA official broadcast, used for match analysis.</span></p>' if (FILMS.get(mid) or TELE.get(mid)) else "")
                 + (f'<p class="cap tr"><span>{E(FILMS[mid]["src"])}</span></p>' if FILMS.get(mid, {}).get("src") else "")
                 + ('<p class="cap"><span>Film reconstructions: the expected threat (xT) grid by Karun Singh (2018).</span></p>' if FILMS.get(mid) else ""))
    fmx = next((x for x in facts["matches"] if x["id"] == mid), {})
    if not cm["goals"] and fmx.get("moments"):  # a goalless match: the key moments from the facts file stand in for the goals
        goals = "".join(f'<li><b translate="no">{x["min"]}\'</b> {name_html(x["who"])} · {tn(facts, x["team"])}<br><span class="how">{E(x["how"])}</span></li>' for x in fmx["moments"])
    sec.append(("facts", "Verified facts and evidence", f'{player}<ul class="goals">{goals}{reds}</ul>'))
    tl = "".join(f'<li><b translate="no">{t if t in ("HT", "FT") else t + chr(39)}</b> {E(x)}</li>' if t not in ("HT", "FT")
                 else f'<li><b>{t}</b> {E(x)}</li>' for t, x in cm["timeline"])
    sec.append(("timeline", "Timeline and game state", f'<ol class="tl">{tl}</ol>'))
    rows = ""
    for k, lab, u in NUM_ROWS:
        hv, av = all_[0][k], all_[1][k]
        if u == "pair":
            hs, as_ = f"{hv[0]}/{hv[1]}", f"{av[0]}/{av[1]}"
        else:
            hs, as_ = f"{hv}{u}", f"{av}{u}"
        rows += f'<tr><th>{E(lab)}</th><td translate="no">{hs}</td><td translate="no">{as_}</td><td>{E(cm["meaning"][k])}</td></tr>'
    nv = f'<p class="verdict">{E(cm["numbers_verdict"])}</p>' if cm.get("numbers_verdict") else ""
    sec.append(("numbers", "The numbers", f'{nv}<div class="tw"><table class="nt"><thead><tr><th>Metric</th><th>{tn(facts, h)}</th><th>{tn(facts, a)}</th><th>What it meant</th></tr></thead><tbody>{rows}</tbody></table></div>'
               f'<p class="cap"><span>Expected goals (xG) not published for this match, so left out.</span></p>'))
    split = lambda i: f'<b translate="no">{all_[i]["shots"]}</b> <span>shots</span>: <b translate="no">{all_[i]["in_box"]}</b> <span>inside the box</span>, <b translate="no">{all_[i]["out_box"]}</b> <span>outside</span>; <b translate="no">{all_[i]["on_target"]}</b> <span>on target</span>, <b translate="no">{all_[i]["off_target"]}</b> <span>off target</span>, <b translate="no">{all_[i]["blocked"]}</b> <span>blocked</span>.'
    ch = "".join(f'<tr><td translate="no">{t}{"" if not t[0].isdigit() or t.endswith("half") else chr(39)}</td><td>{tn(facts, c)}</td><td>{E(x)}</td><td>{E(y)}</td></tr>'
                 if t[0].isdigit() and not t.endswith("half") else
                 f'<tr><td>{E(t)}</td><td>{tn(facts, c)}</td><td>{E(x)}</td><td>{E(y)}</td></tr>' for t, c, x, y in cm["chances"])
    sec.append(("shots", "Every goal and chance, and what it led to",
                f'<p>{tn(facts, h)}: {split(0)}<br>{tn(facts, a)}: {split(1)}</p><p class="cap">{E(cm["shots_note"])}</p>'
                f'<div class="tw"><table class="nt"><thead><tr><th>Minute</th><th>Team</th><th>Chance</th><th>What it led to</th></tr></thead><tbody>{ch}</tbody></table></div>'))
    ph = ""
    for code in (h, a):
        ph += f'<h4>{tn(facts, code)}</h4><div class="tw"><table class="nt ph"><thead><tr><th>Phase</th><th>What works</th><th>Where it breaks down</th></tr></thead><tbody>'
        ph += "".join(f'<tr><th>{E(p)}</th><td>{E(w)}</td><td>{E(b)}</td></tr>' for p, w, b in cm["phases"][code])
        ph += "</tbody></table></div>"
    sec.append(("phases", "Phase diagnosis", ph))
    if cm.get("shootout"):
        sec.append(("shootout", "The penalty shootout, kick by kick", shootout_html(facts, h, a, cm["shootout"], cm["shootout_note"])))
    rt = ""
    for code in (h, a):
        ps = sorted((p for p in m["players"] if p["team"] == code), key=lambda p: (not p["started"], p.get("on") or 0))
        rt += f'<h4>{tn(facts, code)}</h4><div class="tw"><table class="nt rt"><thead><tr><th>Player</th><th>Rating</th><th>Evidence</th></tr></thead><tbody>'
        for p in ps:
            r = p["stats"].get("rating")
            sub = f' <span class="cap">(<span>on</span> <span translate="no">{p["on"]}\'</span>)</span>' if not p["started"] else ""
            rt += (f'<tr><td>{name_html(p["name"])}{sub}</td><td translate="no">{"%.1f" % r if r else ""}</td>'
                   f'<td>{chips(p) if r else "<span>Too few minutes to rate</span>"}</td></tr>')
        rt += "</tbody></table></div>"
    sec.append(("ratings", "Ratings: both teams, every player",
                f'<p class="cap">Rating: match rating, 1 to 10. Evidence: the numbers behind it.</p>{rt}'))
    so = ""
    for s in cm["standouts"]:
        so += f'<div class="so"><h4>{name_html(s["name"])} · {tn(facts, s["team"])}</h4><p>{E(s["line"])}</p>'
        if s.get("mental"):
            so += '<div class="tw"><table class="nt"><thead><tr><th>Mental profile</th><th>What we saw</th><th>Reference</th></tr></thead><tbody>'
            refs = {"Desire": "Deci and Ryan (1985), self-determination", "Ability": "Ericsson (1993), deliberate practice",
                    "Positioning": "Goffman (1959), presentation of self", "Intelligence": "Goleman (1995), emotional intelligence",
                    "Exit power": "Jensen and Meckling (1976), agency theory"}
            so += "".join(f'<tr><th>{E(k)}</th><td>{E(v)}</td><td class="cap">{E(refs[k])}</td></tr>' for k, v in cm["mental"].items())
            so += f'</tbody></table></div><p><b>Recruitment read.</b> {E(cm["recruit"])}</p>'
        so += "</div>"
    eco = "".join(f'<h4><span>Club context:</span> {tn(facts, t)}</h4><div class="tw"><table class="nt"><tbody>'
                  + "".join(f'<tr><th>{E(k)}</th><td>{E(v)}</td></tr>' for k, v in C.ECOSYSTEM[t]) + "</tbody></table></div>"
                  for t in (h, a))
    sec.append(("standouts", "Standouts and recruitment read",
                so + '<p class="cap">Physical development index: next review, once tracking data (distance, sprints) is available. No grade is published until it is approved.</p>' + eco))
    co = "".join(f'<tr><td>{tn(facts, c)}</td><td translate="no">{mn}\'</td><td><b>{E(kind)}</b></td><td>{E(what)}</td><td>{E(cf)}</td></tr>' for c, mn, kind, what, cf in cm["coach"])
    sec.append(("coaches", "Coach decisions",
                f'<div class="tw"><table class="nt"><thead><tr><th>Team</th><th>Minute</th><th>Type</th><th>Decision</th><th>If they had done otherwise</th></tr></thead><tbody>{co}</tbody></table></div>'
                f'<div class="rads">{coach_radar(facts, M, mid)}</div><h4>From the bench</h4><div class="offs">{sub_cards(facts, M, mid)}</div>'))
    mo = "".join(f"<li>{E(x)}</li>" for x in cm["moments"])
    sec.append(("moments", "Critical moments and the chances story", f'<ul>{mo}</ul><p>{E(cm["xg_story"])}</p>'))
    sec.append(("discipline", "Discipline, referee and VAR", f'<p>{E(cm["discipline"])}</p><div class="offs">{ref_card(facts, M, mid)}</div>'))
    cr = "".join(f'<div class="cr{" inv" if c["inversion"] else ""}"><p class="eyebrow">{"Inversion" if c["inversion"] else "Counter-read"}</p>'
                 f'<p><b>The official story.</b> {E(c["official"])}</p><p><b>Our read.</b> {E(c["counter"])}</p><p><b>If this is right.</b> {E(c["ifright"])}</p></div>'
                 for c in cm["counter"])
    sec.append(("counter", "Counter-reads", cr))
    owner, dec, date, evd = cm["decision"]
    nx = "".join(f"<li>{E(x)}</li>" for x in cm["next"])
    sec.append(("decision", "Verdict and decision",
                f'<p class="verdict">{E(cm["final"])}</p><dl class="dc"><dt>Owner</dt><dd>{E(owner)}</dd><dt>Decision</dt><dd>{E(dec)}</dd>'
                f'<dt>Date</dt><dd>{E(date)}</dd><dt>Evidence</dt><dd>{E(evd)}</dd></dl><h4>Three next steps</h4><ol>{nx}</ol>'))
    toc = "".join(f'<a href="#{i}">{E(t)}</a>' for i, t, _ in sec)
    body = cover + f'<nav class="toc" aria-label="Report sections">{toc}</nav>' + "".join(
        f'<section id="{i}"><h2><small>{n + 2:02d}</small>{E(t)}</h2>{b}</section>' for n, (i, t, b) in enumerate(sec))
    kms = keymoments.strip(keymoments.KM, mid)
    if kms:
        body += f'<section id="key-moments">{kms}</section>' + keymoments.finder(keymoments.KM, [mid])
    body += contact_html() + sources_html(facts, src_extra)
    title = f'{facts["clubs"][h]["name"]} {sc[0]}-{sc[1]} {facts["clubs"][a]["name"]}: match report | Afritech Sports'
    desc = f'Full match report: {facts["clubs"][h]["name"]} {sc[0]}-{sc[1]} {facts["clubs"][a]["name"]}, FIFA Intercontinental Cup 2026.'
    js = FILM_JS if FILMS.get(mid) else ((scouting.YT_LOADER + PLAY_JS) if clips else "")
    return shell(ctx, f"{mid}/", title, desc, f'<main class="wrap">{body}</main>{js}', 1)


def sources_html(facts, extra=""):
    srcs = "".join((f'<li><a href="{E(s["url"])}">{E(s["name"])}</a></li>' if s.get("url") else f'<li>{E(s["name"])}</li>') for s in facts["sources"])
    return (f'<section id="sources"><h2>Sources</h2>{extra}<p class="cap">Times are given in UTC with the local time beside them. '
            f'The play-off was played on 26 August in Jeddah, which was already 27 August in New Zealand.</p><ul class="srcs" translate="no">{srcs}</ul></section>')


# ---------- scout cards ----------
SIL = '<svg viewBox="0 0 40 40" aria-hidden="true"><circle cx="20" cy="14" r="7"/><path d="M6 38c1-9 7-14 14-14s13 5 14 14z"/></svg>'


def card(facts, M, c, prefix=""):
    perf = [(mid, p) for mid, m in M.items() for p in m["players"] if nm(p["name"]) == nm(c["name"])]
    tot = lambda k: sum(p["stats"].get(k) or 0 for _, p in perf)
    apps = sum(1 for _, p in perf if (p["stats"].get("minutes") or 0) > 0)
    age = perf[0][1]["age"]
    shirt = next((p["shirt"] for _, p in perf if p["team"] == c["team"]), "")
    meta = f'{club(facts, c["team"])} · <span>{E(c["role"])}</span> · <span>No. {E(shirt)}</span> · <span>Age {age}</span>'
    nums = "".join(f'<div><b translate="no">{v}</b><span>{E(l)}</span></div>' for v, l in
                   ((tot("goals"), "Goals"), (tot("assists"), "Assists"), (tot("minutes"), "Minutes"), (apps, "Matches")))
    rated = [p["stats"]["rating"] for _, p in perf if p["stats"].get("rating")]
    read = ""
    if rated:
        read = (f'<div class="intel"><p class="ih">Tournament read</p><p class="iread"><span>Average match rating</span> '
                f'<b translate="no">{sum(rated) / len(rated):.1f}</b> <span>over</span> <b translate="no">{len(rated)}</b> '
                f'<span>{"rated match" if len(rated) == 1 else "rated matches"}</span></p></div>')
    links = "".join(f'<li><a class="clipbtn" href="{prefix}{mid}/#ratings">{tn(facts, M[mid]["home"])} <span translate="no">{"-".join(map(str, score(M, mid)))}</span> {tn(facts, M[mid]["away"])} ›</a></li>' for mid, _ in perf)
    seen = "".join(f"<li>{E(f)}</li>" for f in c["facts"])
    region = c["team"].lower()
    return (f'<article class="scard" data-region="{region}" id="p-{c["name"].lower().replace(" ", "-").replace("é", "e").replace("ñ", "n")}">'
            f'<header><div class="sil">{SIL}</div><div><h3>{name_html(c["name"])}</h3><p class="meta">{meta}</p></div></header>'
            f'<p><b>Next:</b> {E(c["next"])}</p><div class="nums">{nums}</div>{read}<ul class="gl">{links}</ul>'
            f'<h4>What we have seen</h4><ul class="seen">{seen}</ul>'
            f'<div class="ladder2"><div class="u"><b>Moves him up</b>{E(c["up"])}</div><div class="d"><b>Moves him down</b>{E(c["down"])}</div></div>'
            f'<p class="fine">Built from match data and match reports; the sources are listed on each match report. His full four-area and position profile follows after the Doha games.</p></article>')


# ---------- radar page ----------
def radars_page(ctx):
    facts, M = ctx["facts"], ctx["M"]
    G = pool(M); out = []
    for g, rows in G.items():
        axes = GROUP_AXES[g]
        named, sc = group_scores(rows, axes)
        sc.sort(key=lambda x: -(x[1]["stats"].get("rating") or 0))
        how = ("Named group of 10 or more: each slice is scaled from the group's 5th percentile (0) to its 95th percentile (100)."
               if named else "Group under 10: each slice is a 0-10 grade by rank within the group.")
        figs = "".join(f'<figure class="rad"><figcaption><b>{name_html(p["name"])}</b><span class="cap">{tn(facts, p["team"])} · '
                       f'<a href="../{mid}/#ratings">{tn(facts, M[mid]["home"])} <span translate="no">{"-".join(map(str, score(M, mid)))}</span> {tn(facts, M[mid]["away"])}</a> · '
                       f'<span translate="no">{p["stats"]["minutes"]}\'</span></span></figcaption>{pizza_svg(s, axes, 100 if named else 10)}</figure>'
                       for mid, p, s in sc)
        out.append(f'<section id="{g.lower()}"><h2><small>Pool: <span translate="no">{len(rows)}</span></small>{E(GROUP_NAME[g])}</h2>'
                   f'<p class="cap">{E(how)} Pool: every performance of 45 minutes or more in the tournament so far. Values are per 90 minutes, except pass accuracy. The raw value is printed first, then the score.</p>'
                   f'<div class="rads">{figs}</div></section>')
    rows = team_rows(M)
    coach = "".join(f'<div>{coach_radar(facts, M, mid)}<p class="cap"><a href="../{mid}/#coaches">Coach decisions in the match report ›</a></p></div>' for mid in M)
    body = (f'<section class="cover"><p class="eyebrow">FIFA Intercontinental Cup 2026</p><h1>Radars</h1>'
            f'<p>Position-group radars for every player with 45 minutes or more, ranked against the whole tournament pool, and a team-style radar for each coach. They grow after each Doha game.</p></section>'
            + "".join(out) + f'<section id="coaches"><h2><small>Pool: <span translate="no">{len(rows)}</span></small>Coaches: team-style radars</h2><div class="rads">{coach}</div></section>'
            + contact_html())
    return shell(ctx, "radars/", "Radars: FIFA Intercontinental Cup 2026 | Afritech Sports",
                 "Position-group radars for every player with 45 minutes or more at the FIFA Intercontinental Cup 2026, and a team-style radar for each coach.",
                 f'<main class="wrap">{body}</main>', 1)


# ---------- team pages ----------
def team_page(ctx, code):
    facts, M = ctx["facts"], ctx["M"]
    k = facts["clubs"][code]; t = C.TEAMS[code]
    played = [mid for mid, m in M.items() if code in (m["home"], m["away"])]
    res = [(fm["date"], light_card(facts, fm, "../", "fx")) for fm in facts["matches"] if fm["id"] not in M and code in (fm["home"], fm["away"])]
    for mid in played:
        m = M[mid]; sc = score(M, mid); cm = C.MATCHES[mid]
        res.append((cm["date"], f'<div class="fx"><p class="eyebrow">{E(cm["stage"])} · <span>{E(cm["date"])}</span></p><h3>{club(facts, m["home"], "../")} <b translate="no">{sc[0]}-{sc[1]}</b> {club(facts, m["away"], "../")}</h3>{pens_html(facts, mid)}'
                f'<p>{E(cm["verdict"])}</p><p><span>Coach</span>: <span translate="no">{E(cm["coaches"][code])}</span></p>'
                f'<p><a class="btn primary" href="../{mid}/">Full match report ›</a>{film_link(mid, "../")}</p></div>'))
    res = "".join(h for _, h in newest.first(res, lambda r: r[0]))  # the latest match on top
    fx = "".join(fixture_card(facts, f, "../") for f in facts["fixtures"] if code in (f["home"], f["away"]))
    cards = "".join(card(facts, M, c, "../") for c in C.CARDS if c["team"] == code)
    coach = "".join(coach_radar(facts, M, mid) for mid in played)
    body = (f'<section class="cover"><p class="eyebrow">FIFA Intercontinental Cup 2026 · <span>{E(k["conf"])}</span></p>'
            f'<h1>{club(facts, code)}</h1><p>{E(t["intro"])}</p></section>'
            + (f'<section id="results"><h2>Results</h2><div class="fxs">{res}</div></section>' if res else "")
            + (f'<section id="next"><h2>Coming up</h2><div class="fxs">{fx}</div></section>' if fx else "")
            + (f'<section id="players"><h2>Scout cards</h2><div class="board">{cards}</div></section>' if cards else "")
            + (f'<section id="coach"><h2>Team-style radar</h2><div class="rads">{coach}</div></section>' if coach else "")
            + ("" if played or res else '<section><p>Team report, position-group radars and scout cards after their first game.</p></section>')
            + contact_html())
    return shell(ctx, f'{t["slug"]}/', f'{k["name"]}: FIFA Intercontinental Cup 2026 | Afritech Sports',
                 f'{k["name"]} at the FIFA Intercontinental Cup 2026: results, match reports, scout cards and radars from Afritech Sports.',
                 f'<main class="wrap">{body}</main>', 1)


def fixture_card(facts, f, link=""):
    sun = ' sun' if "SUN" in (f["home"], f["away"]) else ""
    return (f'<div class="fx{sun}" id="{f["id"]}"><p class="eyebrow">{E(f["name"])}</p><h3>{club(facts, f["home"], link) if f["home"] in C.TEAMS else club(facts, f["home"])} <span class="v">v</span> '
            f'{club(facts, f["away"], link) if f["away"] in C.TEAMS else club(facts, f["away"])}</h3>'
            f'<p><span>{E(f["date"])}</span> · <span translate="no">{E(f["venue"])}</span></p>'
            f'<p class="times"><span>Kick-off</span>: <b translate="no">{f["doha"]}</b> <span>Doha</span> · <b translate="no">{f["sast"]}</b> <span>Pretoria</span> · '
            f'<b translate="no">{f["eat"]}</b> <span>Nairobi</span> · <b translate="no">{f["utc"]}</b> <span translate="no">UTC</span></p>'
            f'<p class="cap">Desk update, position-group radars and full match report after the final whistle.</p></div>')


# ---------- result cards for matches whose Opta player feed is not in yet ----------
def ref_html(ref):
    """Referee name stays as written; the country in brackets is translated."""
    m = re.match(r"^(.*) \((.*)\)$", ref)
    if not m:
        return f'<span translate="no">{E(ref)}</span>'
    return f'<span translate="no">{E(m.group(1))}</span> (<span>{E(m.group(2))}</span>)'


def light_card(facts, fm, link="", cls="match"):
    """A finished match from the facts file alone (published reports and team stats). The full report, ratings and
    radars follow once the FotMob (Opta) player feed is in src/data/intercontinental-cup-2026-players.json."""
    h, a = fm["home"], fm["away"]
    fl = FILMS.get(fm["id"])
    def fbtn(i):   # a film on a result card: each goal jumps the film to its start (per language where timings differ)
        if not fl or i >= len(fl["goals"]):
            return ""
        bl = "".join(f' data-t-{lg}="{ts[i]}"' for lg, ts in fl.get("goals_by_lang", {}).items() if i < len(ts))
        return f'<button class="clipbtn" type="button" data-film="{fm["id"]}" data-t="{fl["goals"][i]}"{bl}>&#9654; Watch the goal</button>'
    gl = "".join(f'<li><b translate="no">{g["min"]}\'</b> {name_html(g["who"])}'
                 + (f' <span class="as">(<span>assist</span> {name_html(g["assist"])})</span>' if g.get("assist") else "")
                 + f'<br><span class="how">{E(g["how"])}</span>{fbtn(i)}</li>' for i, g in enumerate(fm["goals"]))
    mo = "".join(f'<li><b translate="no">{m["min"]}\'</b> {name_html(m["who"])} <span class="cap">({tn(facts, m["team"])})</span>'
                 f'<br><span class="how">{E(m["how"])}</span></li>' for m in fm.get("moments", []))
    if mo:
        gl += f'</ul><h4>Key moments</h4><ul class="goals">{mo}'
    pens = ""
    if fm.get("pens"):
        w = h if fm["pens"][0] > fm["pens"][1] else a
        pens = (f'<p class="pens"><b>{tn(facts, w)}</b> <span>win on penalties</span> '
                f'<b translate="no">{max(fm["pens"])}-{min(fm["pens"])}</b></p>')
    kn = "".join(f'<div><b>{E(v)}</b><span>{E(k)}</span></div>' for k, v in fm["keys"])
    an = "".join(f"<li>{E(x)}</li>" for x in fm["analysis"])
    srcs = ", ".join(next(x["name"] for x in facts["sources"] if x["id"] == i) for i in fm["src"])
    return (f'<article class="{cls}" id="{fm["id"]}"><p class="meta"><span>{E(fm["stage"])}</span> · <span>{E(fm["date"])}</span> · <span translate="no">{E(fm["venue"])}</span></p>'
            f'<h3 class="sc"><span>{club(facts, h, link)}</span> <b translate="no">{fm["score"][0]}-{fm["score"][1]}</b> <span>{club(facts, a, link)}</span></h3>{pens}'
            f'<p>{E(fm["story"])}</p>{film_html(facts, fm["id"], h, a, fm["score"]) + FILM_JS if fl else ""}<ul class="goals">{gl}</ul><div class="kn">{kn}</div><ul>{an}</ul>'
            f'<p><b>{E(fm["scout"])}</b></p>'
            f'<p class="cap"><span>From the bench:</span> <span>{E(fm["bench"])}</span></p>'
            f'<p class="cap"><span>Discipline:</span> <span>{E(fm["discipline"])}</span> <span>Referee:</span> {ref_html(fm["ref"])}. '
            f'<span>Coaches:</span> <span translate="no">{E(fm["coaches"][h])}</span> ({tn(facts, h)}, <span translate="no">{fm["shape"][h]}</span>), '
            f'<span translate="no">{E(fm["coaches"][a])}</span> ({tn(facts, a)}, <span translate="no">{fm["shape"][a]}</span>).</p>'
            + (f'<p class="cap">Player ratings, position-group radars and the pass map follow once the per-player data is in.</p>'
               f'<p><a class="btn primary" href="{link}{fm["id"]}/">Full match report ›</a></p>' if fm["id"] in C.TEAM_REPORTS else
               f'<p class="cap">Full match report, player ratings and position-group radars follow once the player data is in.</p>')
            + (f'<p class="cap tr"><span>{E(fl["src"])}</span></p>' if fl and fl.get("src") else "")
            + f'<p class="src"><span>Sources</span>: <span translate="no">{E(srcs)}</span>.</p></article>')


# ---------- team-level report: the match is in the facts file, the per-player feed is not in yet ----------
TEAM_ROWS = [("possession", "Possession", "%"), ("shots", "Shots", ""), ("on_target", "Shots on target", ""),
             ("passes", "Accurate passes", "pair"), ("corners", "Corners", ""), ("offsides", "Offsides", ""),
             ("tackles", "Tackles", ""), ("clearances", "Clearances", ""), ("saves", "Saves", ""), ("fouls", "Fouls", "")]


def team_report_page(ctx, mid):
    facts = ctx["facts"]; fm = next(x for x in facts["matches"] if x["id"] == mid); tr = C.TEAM_REPORTS[mid]
    h, a = fm["home"], fm["away"]; sc = fm["score"]
    hp = lambda c: f'{club(facts, c, "../")}'
    pens = ""
    if fm.get("pens"):
        w = h if fm["pens"][0] > fm["pens"][1] else a
        pens = f'<p class="pens"><b>{tn(facts, w)}</b> <span>win on penalties</span> <b translate="no">{max(fm["pens"])}-{min(fm["pens"])}</b></p>'
    cover = (f'<section class="cover"><div class="brand2"><img src="{ctx["emblem"]}" alt="Afritech Sports logo"><span>Afritech Sports · <span>Match report</span></span></div>'
             f'<p class="eyebrow">FIFA Intercontinental Cup 2026 · <span>{E(fm["stage"])}</span></p>'
             f'<h1 class="big"><span>{hp(h)}</span> <b translate="no">{sc[0]}-{sc[1]}</b> <span>{hp(a)}</span></h1>{pens}'
             f'<p class="meta"><span>{E(fm["date"])}</span> · <span translate="no">{E(fm["venue"])}</span> · <span>Attendance</span> <span>{E(fm["att"])}</span> · '
             f'<span>Half-time</span> <span translate="no">{fm["ht"]}</span></p>'
             f'<p class="meta"><span>Kick-off</span>: <span>{E(tr["kickoff"])}</span> · <span>Shapes</span>: {tn(facts, h)} <span translate="no">{fm["shape"][h]}</span>, {tn(facts, a)} <span translate="no">{fm["shape"][a]}</span> · '
             f'<span>Player of the match</span>: {name_html(tr["potm"])}</p>'
             f'<p class="cap">Team report. Player ratings, position-group radars and the pass map follow in the next update, once the per-player data is in.</p></section>')
    sec = []
    sec.append(("verdict", "Executive verdict", f'<p class="verdict">{E(tr["verdict"])}</p><p><b>Why it matters.</b> {E(tr["matters"])}</p>'))
    mo = "".join(f'<li><b translate="no">{m["min"]}\'</b> {name_html(m["who"])} · {tn(facts, m["team"])}<br><span class="how">{E(m["how"])}</span></li>' for m in fm["moments"])
    sec.append(("facts", "Verified facts and key moments", f'<ul class="goals">{mo}</ul>'))
    tl = "".join(f'<li><b>{t}</b> {E(x)}</li>' if t in ("HT", "FT") else f'<li><b translate="no">{t}\'</b> {E(x)}</li>' for t, x in tr["timeline"])
    sec.append(("timeline", "Timeline and game state", f'<ol class="tl">{tl}</ol>'))
    T = fm["team"]; rows = ""
    for k, lab, u in TEAM_ROWS:
        hv, av = T[h][k], T[a][k]
        hs, as_ = (f"{hv[0]}/{hv[1]}", f"{av[0]}/{av[1]}") if u == "pair" else (f"{hv}{u}", f"{av}{u}")
        rows += f'<tr><th>{E(lab)}</th><td translate="no">{hs}</td><td translate="no">{as_}</td><td>{E(tr["meaning"][k])}</td></tr>'
    sec.append(("numbers", "The numbers", f'<p class="verdict">{E(tr["meaning"]["clearances"])}</p>'
               f'<div class="tw"><table class="nt"><thead><tr><th>Metric</th><th>{tn(facts, h)}</th><th>{tn(facts, a)}</th><th>What it meant</th></tr></thead><tbody>{rows}</tbody></table></div>'
               f'<p class="cap"><span>Expected goals (xG) not published for this match, so left out.</span></p>'))
    ph = ""
    for code in (h, a):
        ph += f'<h4>{tn(facts, code)}</h4><div class="tw"><table class="nt ph"><thead><tr><th>Phase</th><th>What works</th><th>Where it breaks down</th></tr></thead><tbody>'
        ph += "".join(f'<tr><th>{E(p_)}</th><td>{E(w)}</td><td>{E(b)}</td></tr>' for p_, w, b in tr["phases"][code])
        ph += "</tbody></table></div>"
    sec.append(("phases", "Phase diagnosis", ph))
    sec.append(("shootout", "The penalty shootout, kick by kick", shootout_html(facts, h, a, tr["shootout"], tr["shootout_note"])))
    co = "".join(f'<tr><td>{tn(facts, c)}</td><td translate="no">{mn}\'</td><td><b>{E(kind)}</b></td><td>{E(what)}</td><td>{E(cf)}</td></tr>' for c, mn, kind, what, cf in tr["coach"])
    sec.append(("coaches", "Coach decisions",
                f'<p class="cap"><span>Coaches:</span> <span translate="no">{E(fm["coaches"][h])}</span> ({tn(facts, h)}), <span translate="no">{E(fm["coaches"][a])}</span> ({tn(facts, a)}).</p>'
                f'<div class="tw"><table class="nt"><thead><tr><th>Team</th><th>Minute</th><th>Type</th><th>Decision</th><th>What it led to</th></tr></thead><tbody>{co}</tbody></table></div>'))
    mm = "".join(f"<li>{E(x)}</li>" for x in tr["moments"])
    sec.append(("moments", "Critical moments and the chances story", f'<ul>{mm}</ul><p>{E(tr["chances_story"])}</p>'))
    sec.append(("discipline", "Discipline and referee", f'<p>{E(tr["discipline"])}</p><p><span>Referee:</span> {ref_html(fm["ref"])}.</p>'))
    cr = "".join(f'<div class="cr{" inv" if c["inversion"] else ""}"><p class="eyebrow">{"Inversion" if c["inversion"] else "Counter-read"}</p>'
                 f'<p><b>The official story.</b> {E(c["official"])}</p><p><b>Our read.</b> {E(c["counter"])}</p><p><b>If this is right.</b> {E(c["ifright"])}</p></div>'
                 for c in tr["counter"])
    sec.append(("counter", "Counter-reads", cr))
    owner, dec, date, evd = tr["decision"]
    nx = "".join(f"<li>{E(x)}</li>" for x in tr["next"])
    sec.append(("decision", "Verdict and decision",
                f'<p class="verdict">{E(tr["final"])}</p><dl class="dc"><dt>Owner</dt><dd>{E(owner)}</dd><dt>Decision</dt><dd>{E(dec)}</dd>'
                f'<dt>Date</dt><dd>{E(date)}</dd><dt>Evidence</dt><dd>{E(evd)}</dd></dl><h4>Three next steps</h4><ol>{nx}</ol>'))
    toc = "".join(f'<a href="#{i}">{E(t)}</a>' for i, t, _ in sec)
    body = cover + f'<nav class="toc" aria-label="Report sections">{toc}</nav>' + "".join(
        f'<section id="{i}"><h2><small>{n + 2:02d}</small>{E(t)}</h2>{b}</section>' for n, (i, t, b) in enumerate(sec))
    ev = "".join(f"<li>{E(x)}</li>" for x in tr["evidence"])
    body += contact_html() + sources_html(facts, f'<h4>Evidence integrity</h4><ul>{ev}</ul>')
    title = f'{facts["clubs"][h]["name"]} {sc[0]}-{sc[1]} {facts["clubs"][a]["name"]}: match report | Afritech Sports'
    desc = f'Match report: {facts["clubs"][h]["name"]} {sc[0]}-{sc[1]} {facts["clubs"][a]["name"]}, FIFA Intercontinental Cup 2026.'
    return shell(ctx, f"{mid}/", title, desc, f'<main class="wrap">{body}</main>', 1)


# ---------- main page ----------
def main_page(ctx):
    facts, M = ctx["facts"], ctx["M"]
    res = [(fm["date"], light_card(facts, fm)) for fm in facts["matches"] if fm["id"] not in M]
    for mid in ("pal-sun", "pal-tol", "sun-ahl", "ahl-auk"):
        m = M[mid]; sc = score(M, mid); cm = C.MATCHES[mid]; t = m["team"]["all"]
        sc_line = "".join(f'<li><b translate="no">{g["min"]}\'</b> {name_html(g["who"])}'
                          + (' <span>(own goal)</span>' if g["og"] else (f' <span class="as">(<span>assist</span> {name_html(g["assist"])})</span>' if g.get("assist") else ""))
                          + "</li>" for g in cm["goals"])
        acc = lambda i: f'{t[i]["acc_passes"][0]}'
        vs = lambda a, b: f'<span translate="no">{a}</span> <span>to</span> <span translate="no">{b}</span>'  # "to" is translated
        tiles = [(f'<span translate="no">{t[0]["possession"]}%</span>', "Possession, " + facts["clubs"][m["home"]]["name"]),
                 (vs(t[0]["on_target"], t[1]["on_target"]), "Shots on target"),
                 (vs(t[0]["box_touches"], t[1]["box_touches"]), "Touches in the opposition box")]
        kn = "".join(f'<div><b>{v}</b><span>{E(l)}</span></div>' for v, l in tiles)
        res.append((cm["date"], f'<article class="match"><p class="meta"><span>{E(cm["stage"])}</span> · <span>{E(cm["date"])}</span></p>'
                f'<h3 class="sc"><span>{club(facts, m["home"], "")}</span> <b translate="no">{sc[0]}-{sc[1]}</b> <span>{club(facts, m["away"], "")}</span></h3>{pens_html(facts, mid)}'
                f'<p>{E(cm["verdict"])}</p>{f'<ul class="goals">{sc_line}</ul>' if sc_line else ""}<div class="kn">{kn}</div>'
                f'<p><a class="btn primary" href="{mid}/">Full match report ›</a>{film_link(mid, "")}</p></article>'))
    res = "".join(h for _, h in newest.first(res, lambda r: r[0]))  # the latest match on top
    cards = "".join(card(facts, M, c) for c in C.CARDS)
    teams = "".join(f'<a class="tm" href="{C.TEAMS[c]["slug"]}/">{club(facts, c)}<span class="cap">{E(facts["clubs"][c]["conf"])}</span></a>' for c in ("SUN", "AHL", "AUK", "TOL", "PAL", "PSG"))
    fx = "".join(fixture_card(facts, f) for f in facts["fixtures"])
    tpl = ctx["main"]
    body = (tpl.replace("{{RESULTS}}", res).replace("{{CARDS}}", cards).replace("{{TEAMS}}", teams).replace("{{FIXTURES}}", fx)
            .replace("{{NALL}}", str(len(C.CARDS))).replace("{{CLUBFILT}}", "".join(
                f'<button type="button" data-f="{t.lower()}" aria-pressed="false"><span translate="no">{E(facts["clubs"][t]["name"])}</span> ({n})</button>'
                for t in ("SUN", "AHL", "AUK", "TOL", "PAL", "PSG") for n in [sum(1 for c in C.CARDS if c["team"] == t)] if n))
            .replace("{{CONTACT}}", contact_html()).replace("{{SOURCES}}", sources_html(facts)).replace("{{UPDATED}}", E(facts["updated"]))
            .replace("{{EMBLEM}}", ctx["emblem"]))
    return shell(ctx, "", "FIFA Intercontinental Cup 2026: Afritech Sports Tournament Desk",
                 "A live desk after every game of the FIFA Intercontinental Cup 2026, built for analysis and recruitment staff at clubs worldwide, with all six champions covered.",
                 body, 0)


def build(root, flags, emblem, desk="https://afritech-advisory.github.io/Afritech-Advisory-afritech-tournament-desk/"):
    facts, M = load(root)
    reconcile(facts, M)
    VIDEO.clear(); VIDEO.update(json.loads((root / "src/data/intercontinental-cup-2026-video.json").read_text()))
    fp = root / "src/data/intercontinental-cup-2026-films.json"
    fd = json.loads(fp.read_text()) if fp.exists() else {}
    hold = fd.get("hold", {})   # films Andrew has not watched yet stay off the desk
    FILMS.clear(); FILMS.update({k: v for k, v in fd.get("films", {}).items() if k not in hold.get("films", [])})
    TELE.clear(); TELE.update({k: v for k, v in fd.get("tele", {}).items() if k not in hold.get("tele", [])})
    tpl = (root / "src/icc.html").read_text().replace("{{FLAGS}}", flags)
    ctx = dict(facts=facts, M=M, emblem=emblem, fonts=fonts(root), DESK=desk, tpl=tpl,
               main=(root / "src/icc_main.html").read_text())
    out = {f"{SLUG}/index.html": main_page(ctx), f"{SLUG}/radars/index.html": radars_page(ctx)}
    for mid in M:
        out[f"{SLUG}/{mid}/index.html"] = report_page(ctx, mid)
    for mid in C.TEAM_REPORTS:
        if mid not in M:
            out[f"{SLUG}/{mid}/index.html"] = team_report_page(ctx, mid)
    for code, t in C.TEAMS.items():
        out[f"{SLUG}/{t['slug']}/index.html"] = team_page(ctx, code)
    return out


def names(root):
    facts, M = load(root)
    out = {c["name"] for c in facts["clubs"].values()}
    for mid, m in M.items():
        out.update(nm(p["name"]) for p in m["players"])
        out.update(C.MATCHES[mid]["coaches"].values())
    out.update({"Al-Ahli", "Auckland", "Sundowns", "Mamelodi Sundowns", "Toluca", "Palmeiras", "VAR"})
    return out
