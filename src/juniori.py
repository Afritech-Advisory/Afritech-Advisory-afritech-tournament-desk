"""1. HNL Juniori desk (Croatia's top under-19 league, 2026/27), English and Croatian.

Andrew's Gatekeepers, 14 Dec 2026: 1D widened (table, results, leaders, radars where the data allows, a page per club
with squad by position, substitutes, coaches, players to watch and video channels), 2D (names and numbers only, no
photos, birth dates or valuations, a change line for families on every page, official or match sources only), 3D (its
own site at hnl-juniori/, linked from the desk home and the commission page), 4D (built once with the season so far,
refreshed only on Andrew's word; routine in docs/PLAYBOOK.md).

Every number is counted here from src/data/hnl-juniori-2026-27.json (one record per played match from the federation's
match reports). The build stops if the counted table differs from the published one, if goals do not add up to a
score, or if a Croatian translation is missing (src/i18n/juniori_hr.py). A value the source does not publish is shown
as not published, never as zero."""
import html, json, math, re
from collections import Counter, defaultdict

E = html.escape
SLUG = "hnl-juniori"
POOL_MIN = 270  # minutes (three full matches) before a player gets a radar (Andrew, 15 Dec 2026, Gatekeeper 2C)
CONTACT_MAIL = "andrewrukidi@gmail.com"
WA = "https://wa.me/qr/JU7PO5B5ADCOI1"
MONTHS = {"en": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
          "fr": ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."],
          "sw": ["Jan", "Feb", "Mac", "Apr", "Mei", "Jun", "Jul", "Ago", "Sep", "Okt", "Nov", "Des"],
          "pt": ["jan.", "fev.", "mar.", "abr.", "mai.", "jun.", "jul.", "ago.", "set.", "out.", "nov.", "dez."]}
# English at the root, Croatian first (14 Dec 2026), then French, Kiswahili and Brazilian Portuguese (Andrew, 16 Dec 2026:
# "HNL Juniori desk should be added to all the appropriate language pages not just the Croatian section")
LANGS = ("en", "hr", "fr", "sw", "pt")
HREFLANG = {"en": "en", "hr": "hr", "fr": "fr", "sw": "sw", "pt": "pt-BR"}
NAMES = {"en": "English", "hr": "Hrvatski", "fr": "Français", "sw": "Kiswahili", "pt": "Português"}
LABEL = {"en": "Language", "hr": "Jezik", "fr": "Langue", "sw": "Lugha", "pt": "Idioma"}


def pre(lang):
    return "" if lang == "en" else lang + "/"


class Missing(Exception):
    pass


class T:
    """Page text by its English wording. Croatian comes from src/i18n/juniori_hr.py; a gap is collected and stops the build."""
    def __init__(self, lang, d, missing):
        self.lang, self.d, self.missing = lang, d, missing

    def __call__(self, s, **kw):
        if self.lang == "en":
            t = s
        else:
            t = self.d.get(s)
            if t is None:
                self.missing.add(s)
                t = s
        return t.format(**kw) if kw else t

    def n(self, n, one, many):
        """Plural: Croatian keys "one|few|many" in the dictionary for the plural form."""
        if self.lang == "en":
            return (one if n == 1 else many).format(n=n)
        forms = self(many + "|hr").split("|")
        if self.lang != "hr":
            # French, Kiswahili and Portuguese: singular|plural (French and Portuguese take the singular for 0 and 1)
            if len(forms) < 2:
                forms = [one, many]
            return (forms[0] if n == 1 or (n == 0 and self.lang in ("fr", "pt")) else forms[1]).format(n=n)
        if len(forms) < 3:
            forms = [one, many, many]  # missing: already collected, the build stops
        k = n % 100
        f = forms[0] if n % 10 == 1 and k != 11 else forms[1] if 2 <= n % 10 <= 4 and not 12 <= k <= 14 else forms[2]
        return f.format(n=n)

    def date(self, iso, long=False):
        y, m, d = (int(x) for x in iso.split("-"))
        if self.lang == "hr":
            return f"{d}. {m}. {y}."
        return f"{d} {MONTHS[self.lang][m - 1]} {y}"


# ---------------------------------------------------------------- data and counting
def load(root):
    D = json.loads((root / "src/data/hnl-juniori-2026-27.json").read_text())
    D["club"] = {c["id"]: c for c in D["clubs"]}
    # Match summaries only from a club's own official channel (Andrew, 15 Dec 2026, Gatekeeper 2D):
    # never uploads by fans or parents. Every refresh checks each club's official feed for new ones.
    D["_vid"] = {x["match"]: x for st in D.get("sites", []) for x in st.get("videos") or []}
    af = root / "src/data/hnl-juniori-analyses.json"
    A = json.loads(af.read_text()) if af.exists() else {"analyses": [], "profiles": {}}
    D["_an"], D["_prof"] = A["analyses"], {int(k): v for k, v in A["profiles"].items()}
    D["_facts"] = {int(k): v for k, v in A.get("profile_facts", {}).items()}
    D["_reports"] = A.get("coach_reports", [])
    D["_pmatches"] = {int(k): v for k, v in A.get("profile_matches", {}).items()}
    return D


def other(s):
    return "away" if s == "home" else "home"


def count(D):
    """Players, clubs and coaches counted from the match reports. Returns (players, clubs, coaches)."""
    P = {}
    C = {c["id"]: {"p": 0, "w": 0, "d": 0, "l": 0, "gf": 0, "ga": 0, "pts": 0, "form": [], "sub_goals": 0, "fx": []} for c in D["clubs"]}
    K = defaultdict(lambda: {"p": 0, "w": 0, "d": 0, "l": 0, "rounds": []})
    for m in sorted(D["matches"], key=lambda m: (m["date"], m["time"] or "")):
        sc = {"home": m["score"][0], "away": m["score"][1]}
        # the goals must add up to the score (own goals count for the other side)
        tally = {"home": 0, "away": 0}
        for g in m["goals"]:
            tally[g["side"]] += 1  # "side" is the side the goal counts for (own goals included)
        if tally != sc:
            raise SystemExit(f"Juniori build stopped: goals in match {m['id']} do not add up to {m['score']}")
        # decisive goals: the goals that levelled the match or put the scorer's side ahead
        decisive, run = [], {"home": 0, "away": 0}
        for y in sorted(m["goals"], key=lambda y: ((y["min"] or 0), y.get("st") or 0)):
            run[y["side"]] += 1
            if run[y["side"]] - run[other(y["side"])] in (0, 1):
                decisive.append(y)
        for s in ("home", "away"):
            cid, gf, ga = m[s], sc[s], sc[other(s)]
            r = C[cid]
            res = "W" if gf > ga else "D" if gf == ga else "L"
            r["p"] += 1; r["gf"] += gf; r["ga"] += ga; r[res.lower()] += 1; r["pts"] += {"W": 3, "D": 1, "L": 0}[res]
            r["form"].append(res)
            for co in m["coach"][s]:
                k = K[(cid, co["name"])]
                k["p"] += 1; k[res.lower()] += 1; k["rounds"].append(m["round"])
            red_ids = {c["pid"] for c in m["cards"] if c["side"] == s and not c["staff"] and c["card"] in ("red", "second_yellow")}
            second = {c["pid"] for c in m["cards"] if c["side"] == s and not c["staff"] and c["card"] == "second_yellow"}
            for x in m["lineups"][s]:
                p = P.setdefault(x["id"], {"id": x["id"], "name": x["name"], "clubs": [], "gk": False, "shirts": set(), "squad": 0,
                                           "apps": 0, "starts": 0, "sub_apps": 0, "min": 0, "min_missing": 0, "goals": 0, "pens": 0,
                                           "yellow": 0, "red": 0, "bench_min": 0, "bench_goals": 0, "cs": 0, "full_gk": 0,
                                           "conceded": 0, "gk_min": 0, "cap": 0, "log": [], "on_gf": 0, "on_ga": 0,
                                           "full": 0, "full_cs": 0, "decisive": 0})
                if cid not in p["clubs"]:
                    p["clubs"].append(cid)
                p["gk"] |= x["gk"]
                if x["shirt"] is not None:
                    p["shirts"].add(x["shirt"])
                p["squad"] += 1
                if not x["played"]:
                    continue
                p["apps"] += 1; p["cap"] += x["cap"]
                p["starts" if x["start"] else "sub_apps"] += 1
                if x["min"] is None:
                    p["min_missing"] += 1
                else:
                    p["min"] += x["min"]
                    if not x["start"]:
                        p["bench_min"] += x["min"]
                # on the pitch: from kick-off or the minute he came on, to full time or the minute he went off (the same
                # convention as goals conceded by a goalkeeper)
                on = 0 if x["start"] else (x["on"] or 0)
                off = x["off"] if x["off"] is not None else 200
                p["on_gf"] += sum(1 for y in m["goals"] if y["side"] == s and on <= (y["min"] or 0) <= off)
                p["on_ga"] += sum(1 for y in m["goals"] if y["side"] == other(s) and on <= (y["min"] or 0) <= off)
                if x["start"] and x["off"] is None:
                    p["full"] += 1
                    p["full_cs"] += ga == 0
                p["decisive"] += sum(1 for y in decisive if y["pid"] == x["id"] and y["side"] == s and not y["og"])
                g = [y for y in m["goals"] if y["pid"] == x["id"] and not y["og"]]
                p["goals"] += len(g); p["pens"] += sum(y["pen"] for y in g)
                if not x["start"]:
                    p["bench_goals"] += len(g); C[cid]["sub_goals"] += len(g)
                cards = [c for c in m["cards"] if c["pid"] == x["id"] and not c["staff"]]
                # the federation's rule: a second yellow counts as one red and that match's first yellow drops out
                p["yellow"] += 0 if x["id"] in second else sum(c["card"] == "yellow" for c in cards)
                p["red"] += x["id"] in red_ids
                if x["gk"]:
                    on = 0 if x["start"] else (x["on"] or 0)
                    off = x["off"] if x["off"] is not None else 200
                    con = sum(1 for y in m["goals"] if y["side"] == other(s) and on <= (y["min"] or 0) <= off)
                    p["conceded"] += con
                    if x["min"] is not None:
                        p["gk_min"] += x["min"]
                    if x["start"] and x["off"] is None:
                        p["full_gk"] += 1
                        p["cs"] += ga == 0
                p["log"].append(m["id"])
    for cid, r in C.items():
        r["gd"] = r["gf"] - r["ga"]
    for f in D["fixtures"]:
        C[f["home"]]["fx"].append(f); C[f["away"]]["fx"].append(f)
    # the counted table must match the published one, club by club
    for row in D["table"]:
        r = C[row["club"]]
        mine = (r["p"], r["w"], r["d"], r["l"], r["gf"], r["ga"], r["pts"])
        theirs = (row["p"], row["w"], row["d"], row["l"], row["gf"], row["ga"], row["pts"])
        if mine != theirs:
            raise SystemExit(f"Juniori build stopped: counted table {mine} differs from the published table {theirs} for {row['club']}")
    return P, C, K


# ---------------------------------------------------------------- game state (decision layer)
WINDOWS = ((1, 15, "1-15"), (16, 30, "16-30"), (31, 45, "31-45+"), (46, 60, "46-60"), (61, 75, "61-75"), (76, 90, "76-90+"))


def half_time(m):
    """Half-time score counted from the goal minutes on the match report (45+ added time counts in the first half)."""
    h = {"home": 0, "away": 0}
    for g in m["goals"]:
        if g["min"] <= 45:
            h[g["side"]] += 1
    return h["home"], h["away"]


def pts(gf, ga):
    return 3 if gf > ga else 1 if gf == ga else 0


def game_state(D):
    """Per club: results by who scored first and by the half-time score, points won or dropped after the 75th minute,
    and goals for and against by 15-minute window. Everything comes from the goal minutes on the match reports."""
    G = {c["id"]: {"first": [0, 0, 0], "conceded_first": [0, 0, 0], "goalless": [0, 0, 0], "ht_lead": [0, 0, 0],
                   "ht_level": [0, 0, 0], "ht_behind": [0, 0, 0], "late_won": 0, "late_dropped": 0,
                   "win_for": [0] * len(WINDOWS), "win_against": [0] * len(WINDOWS), "late_for": 0, "late_against": 0} for c in D["clubs"]}
    L = {"matches": 0, "first_w": 0, "first_d": 0, "first_l": 0, "ht_lead": 0, "ht_lead_w": 0, "late_pts": 0, "goals": 0, "late_goals": 0}
    for m in D["matches"]:
        L["matches"] += 1
        gs = sorted(m["goals"], key=lambda g: (g["min"], g.get("st") or 0))
        ht = dict(zip(("home", "away"), half_time(m)))
        at75 = {"home": 0, "away": 0}
        for g in gs:
            if g["min"] <= 75:
                at75[g["side"]] += 1
            L["goals"] += 1; L["late_goals"] += g["min"] >= 76
        for side in ("home", "away"):
            o = other(side); cid = m[side]; g = G[cid]
            gf, ga = m["score"][0 if side == "home" else 1], m["score"][1 if side == "home" else 0]
            k = 0 if gf > ga else 1 if gf == ga else 2
            if not gs:
                g["goalless"][k] += 1
            elif gs[0]["side"] == side:
                g["first"][k] += 1
            else:
                g["conceded_first"][k] += 1
            g["ht_lead" if ht[side] > ht[o] else "ht_level" if ht[side] == ht[o] else "ht_behind"][k] += 1
            delta = pts(gf, ga) - pts(at75[side], at75[o])
            if delta > 0:
                g["late_won"] += delta
            else:
                g["late_dropped"] -= delta
            for x in gs:
                i = next(j for j, (a, b, _) in enumerate(WINDOWS) if x["min"] <= b)
                if x["side"] == side:
                    g["win_for"][i] += 1; g["late_for"] += x["min"] >= 76
                else:
                    g["win_against"][i] += 1; g["late_against"] += x["min"] >= 76
        if gs:
            fs = gs[0]["side"]; gf, ga = (m["score"][0], m["score"][1]) if fs == "home" else (m["score"][1], m["score"][0])
            L["first_w" if gf > ga else "first_d" if gf == ga else "first_l"] += 1
        if ht["home"] != ht["away"]:
            L["ht_lead"] += 1
            lead = "home" if ht["home"] > ht["away"] else "away"
            gf, ga = (m["score"][0], m["score"][1]) if lead == "home" else (m["score"][1], m["score"][0])
            L["ht_lead_w"] += gf > ga
        L["late_pts"] += sum(abs(pts(m["score"][i], m["score"][1 - i]) - pts(at75[s_], at75[other(s_)])) for i, s_ in ((0, "home"), (1, "away")))
    return G, L


def state_table(g, t):
    head = "".join(f'<th{" class=l" if x == "Game state" else ""}>{E(t(x))}</th>' for x in ("Game state", "P", "W", "D", "L", "Points per match"))
    rows = ""
    for key, lab in (("first", "Scored first"), ("conceded_first", "Conceded first"), ("goalless", "Goalless"),
                     ("ht_lead", "Ahead at half-time"), ("ht_level", "Level at half-time"), ("ht_behind", "Behind at half-time")):
        w, d, l = g[key]; n = w + d + l
        if n:
            rows += f'<tr><td class="l">{E(t(lab))}</td><td>{n}</td><td>{w}</td><td>{d}</td><td>{l}</td><td>{(3 * w + d) / n:.2f}</td></tr>'
    return f'<div class="tw"><table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>'


def window_table(g, t):
    head = f'<th class="l">{E(t("Minutes"))}</th>' + "".join(f"<th>{lab}</th>" for _, _, lab in WINDOWS)
    return (f'<div class="tw"><table><thead><tr>{head}</tr></thead><tbody>'
            f'<tr><td class="l">{E(t("Scored"))}</td>' + "".join(f"<td>{x}</td>" for x in g["win_for"]) + "</tr>"
            f'<tr><td class="l">{E(t("Conceded"))}</td>' + "".join(f"<td>{x}</td>" for x in g["win_against"]) + "</tr></tbody></table></div>")


def club_read(D, C, g, cid, t):
    """Four plain lines a coach or scout can act on, each one a count from the match reports."""
    r = C[cid]
    lines = []
    w, d, l = g["first"]
    if w + d + l:
        lines.append(t("When they score first: {w} won, {d} drawn, {l} lost.", w=w, d=d, l=l))
    w, d, l = g["conceded_first"]
    if w + d + l:
        lines.append(t("When they concede first: {w} won, {d} drawn, {l} lost.", w=w, d=d, l=l))
    lines.append(t("After the 75th minute: {a} points won and {b} points dropped; goals {f}:{c} in that last spell.", a=g["late_won"], b=g["late_dropped"], f=g["late_for"], c=g["late_against"]))
    best = max(range(len(WINDOWS)), key=lambda i: (g["win_for"][i] - g["win_against"][i], g["win_for"][i]))
    worst = min(range(len(WINDOWS)), key=lambda i: (g["win_for"][i] - g["win_against"][i], -g["win_against"][i]))
    lines.append(t("Strongest spell: minutes {a} (goals {f}:{c}). Weakest spell: minutes {b} (goals {f2}:{c2}).",
                   a=WINDOWS[best][2], f=g["win_for"][best], c=g["win_against"][best], b=WINDOWS[worst][2], f2=g["win_for"][worst], c2=g["win_against"][worst]))
    if r["gf"]:
        lines.append(t("Goals from substitutes: {b} of the club's {gf}.", b=r["sub_goals"], gf=r["gf"]))
    return "<ul>" + "".join(f"<li>{E(x)}</li>" for x in lines) + "</ul>"


def order(D, C):
    return [row["club"] for row in D["table"]]


def positions(D):
    """Squad positions: the position on the federation's match line-ups (the one most often given), then the squad list
    on the club's own website. Goalkeepers are marked on every line-up. A player with neither stays unplaced."""
    votes = defaultdict(Counter)
    for m in D["matches"]:
        for s in ("home", "away"):
            for x in m["lineups"][s]:
                if x.get("pos") in ("GK", "DEF", "MID", "FWD"):
                    votes[x["id"]][x["pos"]] += 1
    pos = {pid: c.most_common(1)[0][0] for pid, c in votes.items()}
    for st in D.get("sites", []):
        for x in st.get("players") or []:
            if x.get("semafor_id") and x["semafor_id"] not in pos and x.get("position") in ("GK", "DEF", "MID", "FWD") and not st.get("stale"):
                pos[x["semafor_id"]] = x["position"]
    D["_pos_src"] = {"lineups": len(votes), "sites": len(pos) - len(votes)}
    return pos


def site_of(D, cid):
    name = D["club"][cid]["name"]
    return next((s for s in D.get("sites", []) if s.get("club") == name), {})


# ---------------------------------------------------------------- radars
def pct(pool, key, v, low_is_good=False):
    vals = [key(q) for q in pool]
    below = sum(1 for x in vals if (x > v if low_is_good else x < v))
    eq = sum(1 for x in vals if x == v)
    return round(100 * (below + 0.5 * eq) / len(vals))


GROUP_MIN = 10  # players in the pool before a position group is compared on its own
GROUPS = (("GK", "Goalkeepers"), ("DEF", "Defenders"), ("MID", "Midfielders"), ("FWD", "Forwards"), ("OUT", "Outfield players compared together"))


def radar_axes(p, C):
    """Position-group axes (Andrew, 15 Dec 2026, Gatekeeper 1B): only numbers the official match sheet gives.
    Each entry: (label, raw value, fewer is better, how to print the raw value)."""
    cm = sum(C[c]["p"] for c in p["clubs"]) or 1
    gf = sum(C[c]["gf"] for c in p["clubs"]) or 1
    per90 = lambda x: 90 * x / p["min"] if p["min"] else 0
    share = lambda x: f"{round(100 * x)}%"
    n90 = lambda x: f"{x:.2f}"
    whole = lambda x: f"{x:.0f}"
    mins = ("Minutes", p["min"] / (90 * cm), False, share)
    start = ("Started", p["starts"] / cm, False, share)
    cards = ("Cards/90", per90(p["yellow"] + 2 * p["red"]), True, n90)
    g = p["rgrp"]
    if g == "GK":
        return [mins, start, ("Clean sheets", p["cs"] / p["full_gk"] if p["full_gk"] else 0, False, share),
                ("Conceded/90", 90 * p["conceded"] / p["gk_min"] if p["gk_min"] else 0, True, n90), cards]
    if g == "DEF":
        return [mins, start, ("Conceded on the pitch/90", per90(p["on_ga"]), True, n90),
                ("Clean sheets on the pitch", p["full_cs"] / p["full"] if p["full"] else 0, False, share), cards]
    if g == "MID":
        return [mins, start, ("Goal difference on the pitch/90", per90(p["on_gf"] - p["on_ga"]), False, n90),
                ("Goals/90", per90(p["goals"]), False, n90), cards]
    if g == "FWD":
        return [mins, start, ("Goals/90", per90(p["goals"]), False, n90), ("Goal share", p["goals"] / gf, False, share),
                ("Decisive goals", p["decisive"], False, whole), cards]
    return [mins, start, ("Goals/90", per90(p["goals"]), False, n90), ("Goal share", p["goals"] / gf, False, share), cards]


def in_pool(p):
    return p["min"] >= POOL_MIN and not p["min_missing"]


def pool_of(P, grp):
    return [q for q in P.values() if q["rgrp"] == grp and in_pool(q)]


def pizza_scores(p, P, C):
    pool = pool_of(P, p["rgrp"])
    axes = radar_axes(p, C)
    return axes, [pct(pool, lambda q, i=i: radar_axes(q, C)[i][1], v, low) for i, (_, v, low, _) in enumerate(axes)], len(pool)


def radar_svg(p, P, C, t):
    """Pizza chart, the international desk's player chart: one numbered slice per axis, its length the percentile
    against the same position group; the legend names each slice with the raw value and the percentile."""
    axes, scores, n = pizza_scores(p, P, C)
    size = 260; cx = cy = size / 2; R = size * 0.44; r0 = size * 0.07; k = len(axes)
    out = [f'<circle cx="{cx}" cy="{cy}" r="{R:.1f}" class="pz-ring"/>', f'<circle cx="{cx}" cy="{cy}" r="{r0 + (R - r0) * 0.5:.1f}" class="pz-ref"/>']
    for i, sc in enumerate(scores):
        a0 = 2 * math.pi * i / k - math.pi / 2 + 0.03; a1 = 2 * math.pi * (i + 1) / k - math.pi / 2 - 0.03
        rr = r0 + (R - r0) * max(sc, 2) / 100
        q = lambda a, rad: (cx + rad * math.cos(a), cy + rad * math.sin(a))
        x0, y0 = q(a0, r0); x1, y1 = q(a0, rr); x2, y2 = q(a1, rr); x3, y3 = q(a1, r0)
        out.append(f'<path d="M{x0:.1f},{y0:.1f}L{x1:.1f},{y1:.1f}A{rr:.1f},{rr:.1f} 0 0 1 {x2:.1f},{y2:.1f}L{x3:.1f},{y3:.1f}A{r0:.1f},{r0:.1f} 0 0 0 {x0:.1f},{y0:.1f}z" class="pz pz{i % 4}"/>')
        lx, ly = q((a0 + a1) / 2, R + 13)
        out.append(f'<text x="{lx:.1f}" y="{ly + 5:.1f}" text-anchor="middle" class="pn">{i + 1}</text>')
    leg = "".join(f'<li><b>{i + 1}</b> <span>{E(t(lab))}</span> <span class="lv">{E(show(v))} · {sc}</span></li>'
                  for i, ((lab, v, _, show), sc) in enumerate(zip(axes, scores)))
    grp = t({"GK": "goalkeepers", "DEF": "defenders", "MID": "midfielders", "FWD": "forwards", "OUT": "outfield players compared together"}[p["rgrp"]])
    cap = t("Percentile against the {n} {grp} with {m}+ minutes: the raw value first, then the percentile. Dashed ring: the middle of the group. For cards and goals conceded, fewer scores higher.", n=n, grp=grp, m=POOL_MIN)
    return (f'<figure class="rad"><svg viewBox="-24 -24 308 308" role="img" class="pizza" aria-label="{E(t("Season profile"))}: {E(p["name"])}">{"".join(out)}</svg>'
            f'<ol class="leg">{leg}</ol><figcaption>{E(cap)}</figcaption></figure>')


# ---------------------------------------------------------------- page parts
CSS = """
:root{--navy:#1B2C55;--deep:#0E1B3F;--green:#16843D;--gt:#106A30;--bg:#EEF1F7;--card:#E4EAF3;--band:#EAF4EE;--line:#C8D2E3;--fg:#14203F;--muted:#3E4A66}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:17px/1.65 Montserrat,-apple-system,"Segoe UI",Roboto,Arial,sans-serif}
.wrap{max-width:1040px;margin:0 auto;padding:0 16px}a{color:var(--navy)}
.hero{background:var(--deep);color:#F2F5FB;padding:28px 0 30px}.hero .eb{color:#7FD39B;font-size:13px;font-weight:800;letter-spacing:1.3px;text-transform:uppercase;margin:0}
.hero h1{font-size:2rem;line-height:1.2;margin:6px 0 10px}.hero p{max-width:760px;margin:8px 0}.hero .asof{font-size:16px;color:#C9D6E6}
.btns{display:flex;flex-wrap:wrap;gap:10px;margin-top:16px}.btn{display:inline-flex;align-items:center;min-height:44px;padding:10px 16px;border-radius:10px;font-weight:700;text-decoration:none}
.btn.primary{background:var(--green);color:#fff}.btn.ghost{background:#1B2C55;color:#fff}
nav.sec{position:sticky;top:0;z-index:20;background:var(--navy);overflow-x:auto;white-space:nowrap}nav.sec a{color:#EEF1F7;display:inline-block;padding:12px 12px;font-weight:700;font-size:15px;text-decoration:none}
section.s{scroll-margin-top:48px;padding:26px 0;border-bottom:1px solid var(--line)}h2{font-size:1.5rem;margin:0 0 6px}h3{font-size:1.15rem;margin:18px 0 6px}
.note{font-size:16px;color:var(--muted)}.lab{font-size:13px;font-weight:800;letter-spacing:1px;text-transform:uppercase;color:var(--gt)}
.tw{overflow-x:auto;-webkit-overflow-scrolling:touch}table{border-collapse:collapse;width:100%;font-size:16px;background:var(--card);border-radius:10px;overflow:hidden}
th,td{padding:8px 9px;text-align:right;border-bottom:1px solid var(--line);white-space:nowrap}th{background:var(--navy);color:#fff;font-size:13px;letter-spacing:.5px}
td.l,th.l{text-align:left}td.l a{font-weight:700;text-decoration:none}tr.top td{background:var(--band)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:12px}.tile{background:var(--card);border-radius:12px;padding:14px;text-decoration:none;color:var(--fg);display:block}
.tile b{display:block;font-size:1.05rem}.tile span{font-size:16px;color:var(--muted)}
.mv{margin-top:8px}.mclip{font:700 15px var(--body,system-ui);min-height:44px;padding:8px 16px;border-radius:22px;border:0;cursor:pointer;background:#006CD2;color:#fff}.mplayer{position:relative;aspect-ratio:16/9;border-radius:10px;overflow:hidden}
.res{background:var(--card);border-radius:12px;padding:12px 14px;margin:8px 0}.res .sc{display:flex;justify-content:space-between;gap:8px;font-weight:700}
.res .sc b{font-size:1.15rem;white-space:nowrap}.res .g{font-size:16px;color:var(--muted);margin-top:4px}.res .meta{font-size:13px;color:var(--muted)}
details.rd{background:var(--card);border-radius:12px;margin:8px 0;padding:4px 14px}details.rd summary{cursor:pointer;font-weight:700;padding:10px 0;min-height:44px}
.kpis{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px;margin:12px 0}.kpi{background:var(--card);border-radius:12px;padding:12px}
.kpi b{display:block;font-size:1.6rem;color:var(--navy)}.kpi span{font-size:16px;color:var(--muted)}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:12px}.card{background:var(--card);border-radius:14px;padding:14px}
.card h4{margin:0;font-size:1.1rem}.card .meta{font-size:16px;color:var(--muted);margin:2px 0 8px}.card .fed{font-size:13px;font-weight:800;color:var(--gt);letter-spacing:.6px}.card .mq{margin:10px 0 6px;padding-top:10px;border-top:1px solid var(--line,#D6DEE8)}.card .mq .anl{font-weight:700;margin:0 0 6px}.card .mq .note{margin:8px 0 0}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0}.chip{background:#fff0;border:1px solid var(--line);border-radius:99px;padding:3px 10px;font-size:16px}
.rad{margin:6px 0 0}.rad svg{width:100%;max-width:420px;display:block;margin:0 auto}.rad .rg{fill:none;stroke:#B9C5D9;stroke-width:1}
.rad .avg{fill:none;stroke:#1B2C55;stroke-width:1.2;stroke-dasharray:4 3}.rad .pl{fill:rgba(22,132,61,.28);stroke:#16843D;stroke-width:2}
.rad text{font-size:14px;fill:#14203F;font-weight:600}.pizza{width:100%;max-width:300px}.pz-ring{fill:none;stroke:#C8D2E3}.pz-ref{fill:none;stroke:#3E4A66;stroke-dasharray:4 4}
.pz0{fill:#006CD2}.pz1{fill:#0058AB}.pz2{fill:#3D8FE0}.pz3{fill:#041448}.pizza .pn{font:700 15px Montserrat,sans-serif;fill:#14203F}
.leg{list-style:none;padding:0;margin:4px 0 6px;font-size:16px}.leg li{display:grid;grid-template-columns:1.6em 1fr auto;gap:4px;padding:2px 0}.leg b{color:#0059AD}.leg .lv{font-weight:700;white-space:nowrap}.rad tspan{font-weight:800;fill:#106A30}.rad figcaption{font-size:13px;color:var(--muted);text-align:center}
.fam{background:var(--band);border-radius:12px;padding:14px;margin:18px 0}.empty{background:var(--card);border-radius:12px;padding:14px;color:var(--muted)}
.form i{display:inline-block;width:26px;height:26px;line-height:26px;border-radius:6px;text-align:center;font-style:normal;font-weight:800;font-size:13px;margin-right:3px;color:#fff}
.form .W{background:#16843D}.form .D{background:#5A6785}.form .L{background:#B91C1C}
.contact{background:var(--deep);color:#EEF1F7;border-radius:14px;padding:18px;margin:22px 0}.contact a{color:#7FD39B}
#sources ul{font-size:16px}#sources li{margin:4px 0}.src-ref{word-break:break-all}
@media (max-width:640px){.opt{display:none}.hero h1{font-size:1.6rem}th,td{padding:7px 6px}.kpis{grid-template-columns:1fr 1fr}}
"""


def lang_bar(rel, lang, base):
    links = "".join(f'<a href="{base}{pre(c)}{rel}" hreflang="{HREFLANG[c]}"{" class=on" if c == lang else ""}>{NAMES[c]}</a>'
                    for c in LANGS)
    return ('<nav class="afs-lang" aria-label="' + LABEL[lang] + '" style="background:#0E1B3F;text-align:center;padding:6px 8px;font:600 13px/1 -apple-system,Segoe UI,Arial,sans-serif">'
            + links.replace("<a ", '<a style="color:#C9D6E6;text-decoration:none;padding:6px 8px;border-radius:6px;display:inline-block" ')
            .replace(' class=on', ' class=on style="background:#7FD39B;color:#0E1B3F"') + "</nav>")


def shell(ctx, t, rel, title, desc, body, nav):
    base = ctx["DESK"] + SLUG + "/"
    canon = base + pre(t.lang) + rel
    alts = "".join(f'<link rel="alternate" hreflang="{HREFLANG[c]}" href="{base}{pre(c)}{rel}">' for c in LANGS) + f'<link rel="alternate" hreflang="x-default" href="{base}{rel}">'
    navh = "".join(f'<a href="{h}">{E(t(x))}</a>' for h, x in nav)
    return f"""<!doctype html>
<html lang="{HREFLANG[t.lang]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta property="og:type" content="website"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{canon}">
<link rel="canonical" href="{canon}">{alts}
<style>
{ctx['fonts']}
{CSS}{AN_CSS}
</style>
</head>
<body>
{lang_bar(rel, t.lang, base)}
<nav class="sec" aria-label="{E(t('Sections'))}">{navh}</nav>
{body}
{video_js(t) if 'class="mclip"' in body else ""}
</body>
</html>"""


def families(t):
    return (f'<div class="fam"><b>{E(t("For families"))}</b> {E(t("To correct anything on this page, or to have a player's name taken off the desk, email"))} '
            f'<a href="mailto:{CONTACT_MAIL}">{CONTACT_MAIL}</a> {E(t("or message"))} <a href="https://wa.me/254723859787">+254 723 859 787</a> {E(t("on WhatsApp."))}</div>')


def contact(t):
    return (f'<div class="contact" id="contact"><h2>{E(t("Talk to us"))}</h2><p>{E(t("Want a desk like this for your league or tournament, or a report on one of your matches? Send us the recording and we will report it to this standard."))}</p>'
            f'<p>{E(t("Email"))}: <a href="mailto:{CONTACT_MAIL}">{CONTACT_MAIL}</a><br>{E(t("Phone and WhatsApp"))}: +254 723 859 787 · +1 404 578 9519</p>'
            f'<div class="btns"><a class="btn primary" href="{WA}">{E(t("Chat with Afritech Sports on WhatsApp"))}</a></div></div>')


U17_SRC = ("https://www.espn.com/soccer/team/squad/_/id/16287/croatia-u17")
CHECK_SRC = '<li>NK Osijek: {a}. <a href="https://nk-osijek.hr/en/matches/">https://nk-osijek.hr/en/matches/</a></li><li>{b}</li>'


def u17_src(t):
    return (f'<li>ESPN: {E(t("Croatia U-17 squad statistics at the FIFA U-17 World Cup Qatar 2026 (appearances, goals, assists, shots, saves)"))}. <a href="{U17_SRC}">{U17_SRC}</a></li>'
            f'<li>{E(t("Afritech Sports U-17 World Cup desk: match records and Player of the Match"))}.</li>'
            f'<li>FIFA: {E(t("U-17 World Cup round-ups for matchday 5 and the round of 32 (Player of the Match, assists)"))}.</li>'
            f'<li>HNS: {E(t("Croatia U-17 match reports from the World Cup (goals and assists)"))}. <a href="https://hns.team/en/m/u-17/">https://hns.team/en/m/u-17/</a></li>')


def sources(t, D, extra=""):
    return (f'<section id="sources" class="s"><div class="wrap"><h2>{E(t("Sources"))}</h2><ul>'
            f'<li>Hrvatski nogometni savez (HNS), Semafor: {E(t("competition page, table and the match report of every match played"))}. <a href="{E(D["source"])}">{E(D["source"])}</a></li>'
            f'{extra}<li>{E(t("Numbers counted by Afritech Sports from those match reports."))} {E(t("Not affiliated with or endorsed by the clubs or the federation."))}</li></ul></div></section>')


# Where published sources disagree with the federation match report, and what this desk shows (Andrew, 15 Dec 2026,
# Gatekeeper 1D). Third-party names appear only here, inside Sources. Checked in the 15 Dec 2026 sweep.
DISAGREE = [
    (114653601, "A results list on SofaScore showed 1-0.",
     "We show 1-1, as the federation match report and its second published copy (Udovičić 51', Jakovac 72')."),
    (114653545, "A results list on SofaScore still showed this match as postponed.", "We show it as played, 2-1, from the federation match report."),
    (114653581, "A results list on SofaScore still showed this match as postponed.", "We show it as played, 2-5, from the federation match report."),
    (114653576, "Hajduk's website gives half-time as 0:0 but lists the only goal in the 3rd minute.", "We show 1-0 at half-time, from the federation's goal minute."),
    (114653593, "Hajduk's website gives half-time as 1:0, but its own scorers make it 1:1 after 35 minutes, and it puts Echue's first goal at 7' (Dalmatinski portal: 10').",
     "We show 1-1 at half-time and the first goal at 10', as the federation match report."),
    (114653559, "Grulović's goal is at 15' on Rijeka's website and at 9' on Hajduk's website and Dalmatinski portal.", "We show 15', as the federation match report."),
    (114653585, "The first goal is at 10' on Dalmatinski portal and at 17' on Hajduk's website, Sportnet, 24sata and Tportal.", "We show 17', as the federation match report."),
    (114653555, "Hajduk's website and Dalmatinski portal call Paštar's 90+2 winner open play; Slaven Belupo's website calls it a second penalty.", "We show it as open play, as the federation match report."),
    ("varazdin", "Varaždin's website names Igor Prahić as under-19 coach and Igor Kranjec as coach of its second junior side; the federation match sheets name Igor Kranjec in all 14 matches.",
     "We name the coach on each match sheet."),
    ("dinamo", "Dinamo's website and Bjelovar.live name Milan Badelj as under-19 head coach; the federation match sheets name Antonio Šišić in 10 of 11 matches and Milan Badelj in one.",
     "We name the coach on each match sheet."),
    ("mladost-zdralovi", "Bjelovar.live names Mario Kos as Mladost Ždralovi's under-19 coach; the federation match sheets name Krešimir Ganjto in all 14 matches.",
     "We name the coach on each match sheet."),
]


def disagree_src(D, t):
    M = {m["id"]: m for m in D["matches"]}
    items = ""
    for key, what, ours in DISAGREE:
        if isinstance(key, int):
            m = M[key]
            lab = f'{E(t("Round {r}", r=m["round"]))}, {club_link(D, m["home"], 0)} {m["score"][0]}-{m["score"][1]} {club_link(D, m["away"], 0)}'
        else:
            lab = club_link(D, key, 0)
        items += f'<li>{lab}: {E(t(what))} <b>{E(t(ours))}</b></li>'
    return (f'<li id="disagree"><b>{E(t("Where sources disagree"))}</b>. {E(t("The federation match report is the record. Where another published source differs, we list it here with what this desk shows."))}<ul>{items}</ul></li>')


def club_link(D, cid, depth, lang_prefix=""):
    return f'<a href="{"../" * depth}clubs/{cid}/">{E(D["club"][cid]["short"])}</a>'


def scorers_line(D, m, t):
    out = []
    for g in m["goals"]:
        mn = f'{g["min"]}{"+" + str(g["st"]) if g.get("st") else ""}\''
        tag = f' ({t("pen.")})' if g["pen"] else f' ({t("own goal")})' if g["og"] else ""
        out.append(f'{E(g["who"])} {mn}{tag}')
    return ", ".join(out)


def result_card(D, m, t, depth):
    h, a = m["home"], m["away"]
    g = scorers_line(D, m, t)
    return (f'<div class="res"><div class="sc"><span>{club_link(D, h, depth)} <b>{m["score"][0]}-{m["score"][1]}</b> {club_link(D, a, depth)}</span></div>'
            + (f'<div class="g">{t("Goals")}: {g}</div>' if g else "")
            + f'<div class="meta">{E(t("Half-time {h}-{a}", h=half_time(m)[0], a=half_time(m)[1]))} · {E(t("Round {r}", r=m["round"]))} · {t.date(m["date"])} · {E(m["venue"])}</div>'
            + match_video(D, m, t) + '</div>')


def match_video(D, m, t):
    x = D.get("_vid", {}).get(m["id"])
    if not x:
        return ""
    return (f'<div class="mv"><button type="button" class="mclip" data-v="{E(x["v"])}">▶ {E(t("Watch the club's match summary"))}</button>'
            f'<div class="mplayer" hidden></div></div>')


VID_T = {"sound": "Sound on", "mute": "Sound off", "tap": "Tap to play", "paused": "Paused", "cont": "Continue", "replay": "Replay",
         "next": "Next goal", "done": "Video finished.", "err": "This video cannot be shown here right now.", "retry": "Try again",
         "pp": "Pause or play the video", "now": "Close it and come back",
         "hl": "This video plays on the club's official channel only. Watch it in a new tab, then come straight back.",
         "hlb": "Watch the match summary", "hla": "The club's match summary is open in a new tab. Close it when you are done and you come straight back here.",
         "hlr": "Welcome back. Read the match details below."}


def video_js(t):
    """The site's shared clip player (scouting.YT_LOADER, window.afClip) with its messages in this page's language.
    A layer over the video takes every tap, so nothing on the player itself can be pressed."""
    from scouting import YT_LOADER
    msgs = json.dumps({k: t(v) for k, v in VID_T.items()}, ensure_ascii=False)
    js = re.sub(r"var T=\{.*?\};", lambda _: "var T=Object.assign(" + re.search(r"var T=(\{.*?\});", YT_LOADER).group(1) + "," + msgs + ");", YT_LOADER, count=1)
    return js + """<script>
document.querySelectorAll('button.mclip').forEach(function(b){b.addEventListener('click',function(){
 var box=b.parentNode.querySelector('.mplayer');box.hidden=false;b.hidden=true;window.afClip(box,{v:b.getAttribute('data-v'),s:0,e:0})})});
</script>"""


def fixture_row(D, f, t, depth):
    when = t.date(f["date"]) + (f' · {f["time"]}' if f.get("time") else "")
    venue = f["venue"] if f.get("venue") and f["venue"].strip("- ") else t("venue to be confirmed")
    return (f'<tr><td class="l">{when}</td><td class="l">{club_link(D, f["home"], depth)} v {club_link(D, f["away"], depth)}</td>'
            f'<td class="l">{E(venue)}</td><td>{f["round"]}</td></tr>')


def table_html(D, C, t, depth):
    rows = ""
    for i, row in enumerate(D["table"], 1):
        cid = row["club"]; r = C[cid]
        form = "".join(f'<i class="{x}">{t(x)}</i>' for x in r["form"][-5:])
        rows += (f'<tr class="{"top" if i == 1 else ""}"><td>{i}</td><td class="l">{club_link(D, cid, depth)}</td><td>{r["p"]}</td><td>{r["w"]}</td><td>{r["d"]}</td>'
                 f'<td>{r["l"]}</td><td>{r["gf"]}:{r["ga"]}</td><td>{r["gd"]:+d}</td><td><b>{r["pts"]}</b></td><td class="l form">{form}</td></tr>')
    head = "".join(f'<th{" class=l" if c in ("Club", "Last five") else ""}>{E(t(c))}</th>' for c in ("#", "Club", "P", "W", "D", "L", "Goals", "GD", "Pts", "Last five"))
    return f'<div class="tw"><table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>'


def plist(P, key, n, flt=lambda p: True):
    return sorted([p for p in P.values() if flt(p)], key=key)[:n]


def player_club(D, p, depth):
    return " / ".join(club_link(D, c, depth) for c in p["clubs"])


def leader_table(D, rows, cols, t, depth):
    head = "".join(f'<th{" class=l" if c in ("Player", "Club") else ""}>{E(t(c))}</th>' for c, _ in cols)
    body = ""
    for i, p in enumerate(rows, 1):
        body += "<tr>" + "".join(
            f'<td>{i}</td>' if c == "#" else f'<td class="l">{E(p["name"])}</td>' if c == "Player" else
            f'<td class="l">{player_club(D, p, depth)}</td>' if c == "Club" else f"<td>{f(p)}</td>" for c, f in cols) + "</tr>"
    return f'<div class="tw"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def minutes(p):
    return f'{p["min"]}{"*" if p["min_missing"] else ""}'


def match_list(D, t, ms):
    return ", ".join(f'{D["club"][m["home"]]["short"]} {m["score"][0]}-{m["score"][1]} {D["club"][m["away"]]["short"]} ({t.date(m["date"])})'
                     for m in sorted(ms, key=lambda m: m["date"], reverse=True))


def covered(D, p, t):
    """Every match MatchIQ has covered for this player, coach reports included (Andrew, 17 Dec 2026, 1D)."""
    ids = D.get("_pmatches", {}).get(p["id"])
    if not ids:
        return ""
    mid = {m["id"]: m for m in D["matches"]}
    return f'<p class="note">{E(t("Matches MatchIQ has covered: {list}.", list=match_list(D, t, [mid[i] for i in ids])))}</p>'


def mq_block(D, p, t, depth):
    """MatchIQ numbers from a published match profile (Andrew, 15 Dec 2026: "any Anwar Suljic info on cv or matches
    should go on the website"). Only for players with an entry in profile_facts; numbers are copied from that profile."""
    f = D["_facts"].get(p["id"])
    if not f:
        return ""
    m = next(x for x in D["matches"] if x["id"] == f["match"])
    title = f'{D["club"][m["home"]]["short"]} {m["score"][0]}-{m["score"][1]} {D["club"][m["away"]]["short"]}'
    chips = [t(f["role"]), t.n(f["actions"], "{n} action logged", "{n} actions logged"),
             t("{won} of {n} dribbles won", won=f["dribbles_won"], n=f["dribbles"]),
             t.n(f["carries"], "{n} carry forward", "{n} carries forward"), t.n(f["sot"], "{n} shot on target", "{n} shots on target")]
    links = []
    if D["_prof"].get(p["id"]):
        links.append(f'<a href="{E(D["_prof"][p["id"]])}">{E(t("Match profile and player films"))}</a>')
    if f.get("films_club"):
        links.append(f'<a href="{"../" * depth}clubs/{f["films_club"]}/#analysis">{E(t("Player films on the {club} page", club=D["club"][f["films_club"]]["short"]))}</a>')
    return (f'<div class="mq"><p class="anl">{E(t("From his MatchIQ match profile: {match}, {m} minutes", match=title, m=f["min"]))}</p>'
            f'<div class="chips">{"".join(f"<span class=chip>{E(c)}</span>" for c in chips)}</div>{covered(D, p, t)}'
            f'<p class="note">{" · ".join(links)}</p></div>')


def player_card(D, p, P, C, t, depth, pos=None):
    lab = {"GK": "Goalkeeper", "DEF": "Defender", "MID": "Midfielder", "FWD": "Forward"}.get(p["grp"])
    meta = [t(lab)] if lab else []
    meta.append(" / ".join(D["club"][c]["short"] for c in p["clubs"]))
    if p["shirts"]:
        meta.append(t("shirt") + " " + ", ".join(str(s) for s in sorted(p["shirts"])))
    chips = [t.n(p["apps"], "{n} appearance", "{n} appearances"), t("{n} minutes", n=minutes(p)), t.n(p["goals"], "{n} goal", "{n} goals")]
    if p["gk"]:
        chips.append(t.n(p["cs"], "{n} clean sheet", "{n} clean sheets"))
    if p["sub_apps"]:
        chips.append(t("{n} off the bench", n=p["sub_apps"]))
    rad = radar_svg(p, P, C, t) if in_pool(p) else ""
    return (f'<article class="card"><h4>{E(p["name"])}</h4><p class="meta">{" · ".join(E(x) for x in meta)}</p>'
            f'<div class="chips">{"".join(f"<span class=chip>{E(c)}</span>" for c in chips)}</div>{rad}{mq_block(D, p, t, depth)}'
            f'<p class="fed">{E(t("Club MONITOR · Agent DEVELOP FIRST"))}</p></article>')



# ---------------------------------------------------------------- U-17 World Cup link (15 Dec 2026)
def u17(D, P, t, depth, cid=None):
    """Croatia's U-17 World Cup players who play in this league, with their tournament and league numbers."""
    U = D.get("_u17")
    if not U:
        return ""
    rows = [x for x in U["players"] if x["id"] in P and (cid is None or cid in P[x["id"]]["clubs"])]
    if not rows:
        return ""
    up = "../" * (1 + (t.lang != "en") + depth) + "qatar-u17-2026/"
    rows.sort(key=lambda x: (-(x["g"] or 0), -(x["app"] or 0), x["name"]))
    head = "".join(f'<th{" class=l" if c in ("Player", "Club") else ""}>{E(t(c))}</th>'
                   for c in ("Player", "Club", "U-17 apps (off the bench)", "U-17 goals", "U-17 assists", "Shots (on target)", "Saves (conceded)", "League minutes", "League goals"))
    dash = "–"
    body = ""
    for x in rows:
        q = P[x["id"]]
        nm = E(x["name"])
        if x.get("card"):
            nm = f'<a href="{up}#{x["card"]}">{nm}</a>'
        if x["pom"]:
            nm += f' <span class="chip">{E(t.n(len(x["pom"]), "Player of the Match", "Player of the Match {n} times"))}</span>'
        gk = x["pos"] == "G"
        app = dash if x["app"] is None else f'{x["app"]} ({x["sub"]})'
        goals = dash if gk or x["g"] is None else x["g"]
        assists = dash if x.get("a") is None else x["a"]
        shots = dash if gk or x["shot"] is None else f'{x["shot"]} ({x["sog"]})'
        saves = f'{x["sv"]} ({x["ga"]})' if gk and x["app"] else dash
        body += (f'<tr><td class="l">{nm}</td><td class="l">{player_club(D, q, depth)}</td><td>{app}</td>'
                 f'<td>{goals}</td><td>{assists}</td><td>{shots}</td><td>{saves}</td><td>{minutes(q)}</td><td>{q["goals"]}</td></tr>')
    lead = ""
    if cid is None:
        allg = sum(x["g"] or 0 for x in U["players"] if x["pos"] != "G")
        n_sq = len(U["players"]) + len(U["not_in_league"])
        top = sorted([x for x in rows if x["g"]], key=lambda x: -x["g"])[:3]
        tg = sum(x["g"] for x in top); tm = sum(P[x["id"]]["min"] for x in top)
        lead = (f'<div class="kpis"><div class="kpi"><b>{len(rows)}/{n_sq}</b><span>{E(t("of Croatia's U-17 World Cup squad play in this league"))}</span></div>'
                f'<div class="kpi"><b>{allg}/16</b><span>{E(t("of Croatia's tournament goals scored by them"))}</span></div>'
                f'<div class="kpi"><b>{tm}</b><span>{E(t("league minutes this season for the top three scorers"))}</span></div></div>'
                f'<p>{E(t("Croatia reached the round of 16 in Qatar. Their three leading scorers from this league ({a}) scored {g} goals at the tournament and have {m} league minutes between them this season, so for them the tournament is the larger sample. Scouts reading this league's numbers should read the tournament numbers next to them.", a=", ".join(x["name"] for x in top), g=tg, m=tm))}</p>')
    else:
        lead = f'<p>{E(t("Players from this club who went to the U-17 World Cup in Qatar with Croatia, with their tournament numbers next to their league season."))}</p>'
    return (f'<section class="s" id="u17"><div class="wrap"><h2>{E(t("From the U-17 World Cup"))}</h2>{lead}'
            f'<div class="tw"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'
            f'<p class="note">{E(t("Tournament numbers cover Croatia's five matches; goals are checked against our U-17 World Cup desk's match records. An assist counts only when a match report names it, so one more assist credited to Benkotić in the published statistics waits until a report confirms it. A dash means the number does not apply or was not published. Players are matched to this league by name and club."))}</p>'
            f'<div class="btns"><a class="btn primary" href="{up}">{E(t("Open the U-17 World Cup desk"))}</a></div></div></section>')


# ---------------------------------------------------------------- pages
def home(ctx, D, P, C, K, t):
    rounds = sorted({m["round"] for m in D["matches"]})
    last = max(rounds)
    lm = [m for m in D["matches"] if m["round"] == last]
    latest = "".join(result_card(D, m, t, 0) for m in sorted(lm, key=lambda m: (m["date"], m["time"]), reverse=True))
    allr = ""
    for r in sorted(rounds, reverse=True):
        ms = sorted([m for m in D["matches"] if m["round"] == r], key=lambda m: (m["date"], m["time"]), reverse=True)
        allr += f'<details class="rd"><summary>{E(t("Round {r}", r=r))} · {t.n(len(ms), "{n} match", "{n} matches")}</summary>{"".join(result_card(D, m, t, 0) for m in ms)}</details>'
    nxt = sorted(D["fixtures"], key=lambda f: (f["date"], f.get("time") or ""))[:6]
    fx = "".join(fixture_row(D, f, t, 0) for f in nxt)
    fxh = "".join(f'<th class="l">{E(t(c))}</th>' for c in ("Date", "Match", "Venue")) + f'<th>{E(t("Round"))}</th>'
    goals = sum(m["score"][0] + m["score"][1] for m in D["matches"])
    top = plist(P, lambda p: (-p["goals"], p["min"]), 5, lambda p: p["goals"] > 0)
    cs = plist(P, lambda p: (-p["cs"], -p["full_gk"]), 5, lambda p: p["gk"] and p["cs"] > 0)
    tiles = "".join(f'<a class="tile" href="clubs/{cid}/"><b>{E(D["club"][cid]["name"])}</b><span>{E(t("{pos}. place · {pts} points", pos=i, pts=C[cid]["pts"]))}</span></a>'
                    for i, cid in enumerate(order(D, C), 1))
    body = f"""<header class="hero"><div class="wrap">
<p class="eb">{E(t("Croatia · under-19 league · season 2026/27"))}</p>
<h1>{E(t("1. HNL Juniori desk"))}</h1>
<p>{E(t("For parents, coaches and scouts following Croatia's top under-19 league: the table, every result, the leaders and a page for each of the 16 clubs, with every player's appearances, minutes and goals."))}</p>
<p>{E(t("Every number is counted from the official match report of each of the {n} matches played so far, and the counted table matches the published one club for club.", n=len(D["matches"])))}</p>
<p class="asof">{E(t("As of {d}. Last result included: {l}. The league resumes after the winter break; this desk is refreshed with the season.", d=t.date(D["as_of"]), l=t.date(D["last_result"])))}</p>
<div class="btns"><a class="btn primary" href="#clubs">{E(t("Find your club"))}</a><a class="btn ghost" href="leaders/">{E(t("See the leaders"))}</a></div>
</div></header>
<section class="s" id="table"><div class="wrap"><h2>{E(t("Table"))}</h2>
<div class="kpis"><div class="kpi"><b>{len(D["matches"])}</b><span>{E(t("matches played"))}</span></div><div class="kpi"><b>{goals}</b><span>{E(t("goals"))}</span></div>
<div class="kpi"><b>{goals / len(D["matches"]):.2f}</b><span>{E(t("goals per match"))}</span></div><div class="kpi"><b>{len([p for p in P.values() if p["apps"]])}</b><span>{E(t("players used"))}</span></div></div>
{table_html(D, C, t, 0)}
<p class="note">{E(t("Clubs have not all played the same number of matches: rearranged matches are listed under What's next."))}</p></div></section>
{decides(D, C, t)}
<section class="s" id="results"><div class="wrap"><h2>{E(t("Results"))}</h2><h3>{E(t("Round {r}", r=last))}</h3>{latest}<h3>{E(t("Every round"))}</h3>{allr}</div></section>
<section class="s" id="next"><div class="wrap"><h2>{E(t("What's next"))}</h2><div class="tw"><table><thead><tr>{fxh}</tr></thead><tbody>{fx}</tbody></table></div>
<p class="note">{E(t("Kick-off times are local time in Croatia, from the official schedule."))}</p></div></section>
<section class="s" id="leaders"><div class="wrap"><h2>{E(t("Leaders"))}</h2><h3>{E(t("Goals"))}</h3>
{leader_table(D, top, [("#", None), ("Player", None), ("Club", None), ("Goals", lambda p: p["goals"]), ("Minutes", minutes)], t, 0)}
<h3>{E(t("Clean sheets"))}</h3>
{leader_table(D, cs, [("#", None), ("Player", None), ("Club", None), ("Clean sheets", lambda p: p["cs"]), ("Full matches", lambda p: p["full_gk"])], t, 0)}
<div class="btns"><a class="btn primary" href="leaders/">{E(t("All leaders, bench impact and radars"))}</a><a class="btn ghost" href="radars/">{E(t("Radars by position"))}</a></div></div></section>
{u17(D, P, t, 0)}
<section class="s" id="clubs"><div class="wrap"><h2>{E(t("Clubs"))}</h2><p class="note">{E(t("Each club page has the squad by position, substitutes, the coach's record, players to watch and the club's own channels."))}</p><div class="grid">{tiles}</div>{families(t)}</div></section>
<section class="s" id="method"><div class="wrap"><h2>{E(t("How the numbers are counted"))}</h2>{method(t)}</div></section>
{sources(t, D, disagree_src(D, t) + u17_src(t) + CHECK_SRC.format(a=E(t("its website carries the federation match sheet of every league match, used as a second copy for the check")), b=E(t("Club websites of GNK Dinamo, HNK Hajduk, HNK Rijeka, NK Osijek, NK Slaven Belupo and NK Varaždin: their own match reports, used to check half-time scores"))))}
<div class="wrap">{contact(t)}</div>"""
    nav = [("#table", "Table"), ("#decides", "What decides matches"), ("#results", "Results"), ("#next", "What's next"), ("leaders/", "Leaders"), ("radars/", "Radars"), ("#u17", "U-17 World Cup"), ("#clubs", "Clubs"), ("#contact", "Talk to us")]
    title = t("1. HNL Juniori desk 2026/27: table, results, leaders and clubs | Afritech Sports")
    desc = t("Croatia's top under-19 league counted from the official match reports: table, every result, leaders and a page for each club.")
    return shell(ctx, t, "", title, desc, body, nav)


def decides(D, C, t):
    G, L = D["_gs"]
    fm = L["first_w"] + L["first_d"] + L["first_l"]
    kp = (f'<div class="kpis"><div class="kpi"><b>{round(100 * L["first_w"] / fm)}%</b><span>{E(t("of matches with a goal were won by the side that scored first"))}</span></div>'
          f'<div class="kpi"><b>{round(100 * L["ht_lead_w"] / L["ht_lead"])}%</b><span>{E(t("of half-time leaders went on to win"))}</span></div>'
          f'<div class="kpi"><b>{round(100 * L["late_goals"] / L["goals"])}%</b><span>{E(t("of all goals came after the 75th minute"))}</span></div>'
          f'<div class="kpi"><b>{L["late_pts"]}</b><span>{E(t("league points changed hands after the 75th minute"))}</span></div></div>')
    head = "".join(f'<th{" class=l" if x == "Club" else ""}>{E(t(x))}</th>' for x in ("Club", "Scored first (W-D-L)", "Conceded first (W-D-L)", "Late points won", "Late points dropped", "Goals after 75'"))
    rows = ""
    for cid in order(D, C):
        g = G[cid]
        rows += (f'<tr><td class="l">{club_link(D, cid, 0)}</td><td>{"-".join(map(str, g["first"]))}</td><td>{"-".join(map(str, g["conceded_first"]))}</td>'
                 f'<td>{g["late_won"]}</td><td>{g["late_dropped"]}</td><td>{g["late_for"]}:{g["late_against"]}</td></tr>')
    return (f'<section class="s" id="decides"><div class="wrap"><h2>{E(t("What decides matches"))}</h2>'
            f'<p>{E(t("For coaches preparing a match and scouts judging a player's team: how results in this league turn on the first goal, the half-time score and the last quarter of an hour."))}</p>'
            f'{kp}<div class="tw"><table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>'
            f'<p class="note">{E(t("Counted from the goal minutes in all {n} match reports. Late points: points a club gained or lost between the score at 75 minutes and the final whistle.", n=L["matches"]))}</p></div></section>')


def method(t):
    items = [
        t("Minutes follow the federation's own count: a player who comes on or goes off in minute X is credited with X-1 minutes before it."),
        t("Cards follow the federation's rule: a second yellow counts as one red, and that match's first yellow drops out."),
        t("A clean sheet goes to the goalkeeper who played the whole match without conceding."),
        t("Radars compare a player with every player in the same position group who has {m} or more minutes: goalkeepers, defenders, midfielders, forwards, and outfield players whose position is not published. Each slice is a percentile from 0 to 100; for cards and goals conceded, fewer scores higher.", m=POOL_MIN),
        t("Positions come from the federation's match line-ups, then from the squad list on the club's own website. A player with neither is not given a position."),
        t("On the pitch means from kick-off, or the minute a player came on, to full time, or the minute he went off. A decisive goal is one that levelled the match or put the scorer's side ahead."),
        t("Half-time scores and game states are counted from the goal minutes in each match report; a goal in minute 45 or its added time counts in the first half."),
        t("Line-ups, scores and coaches were checked against a second published copy of the federation match sheet for 84 of the 109 matches: all 84 agree. Half-time scores stated in 38 club match reports were compared too: 36 agree, and in the two that differ the federation's goal minutes stand."),
        t("Where another published source disagrees with the federation match report, the difference and what this desk shows are listed under Sources, in Where sources disagree."),
        t("Assists and goalkeeper saves are not published in this league's match reports, so this desk does not show them rather than guess."),
        t("An asterisk next to minutes means one match report did not give a minute for a player's red card, so that match is left out of the total."),
        t("Match videos come only from a club's own official channel, checked at every update; uploads by fans or parents are never used."),
        t("All players in this league are under 19 and some are under 18: names and numbers only, no photos, no dates of birth, no valuations."),
    ]
    return "<ul>" + "".join(f"<li>{E(x)}</li>" for x in items) + "</ul>"


def covers(D, t):
    rounds = max(m["round"] for m in D["matches"])
    return f'<p class="note">{E(t("This table covers all {n} matches played so far, rounds 1 to {r}. Three matches from those rounds are still to be played, so Dinamo, Istra 1961, Rijeka and Trnje have fewer matches.", n=len(D["matches"]), r=rounds))}</p>'


def leaders(ctx, D, P, C, K, t):
    top = plist(P, lambda p: (-p["goals"], p["min"]), 20, lambda p: p["goals"] > 0)
    cs = plist(P, lambda p: (-p["cs"], -p["full_gk"]), 15, lambda p: p["gk"] and p["full_gk"] > 0)
    bench = plist(P, lambda p: (-p["bench_goals"], -p["bench_min"]), 15, lambda p: p["sub_apps"] > 0)
    mins = plist(P, lambda p: (-p["min"],), 15, lambda p: p["apps"] > 0)
    LEAD = {"GK": lambda p: (-p["cs"] / max(p["full_gk"], 1), -p["min"]), "DEF": lambda p: (90 * p["on_ga"] / p["min"], -p["min"]),
            "MID": lambda p: (-(p["on_gf"] - p["on_ga"]) / p["min"], -p["min"]), "FWD": lambda p: (-p["goals"] / p["min"], -p["min"]),
            "OUT": lambda p: (-p["goals"] / p["min"], -p["min"])}
    LEAD_TXT = {"GK": "Best clean-sheet rate", "DEF": "Fewest goals conceded on the pitch per 90", "MID": "Best goal difference on the pitch per 90",
                "FWD": "Most goals per 90", "OUT": "Most goals per 90"}
    radp = ""
    for g, lab in GROUPS:
        pool = sorted(pool_of(P, g), key=LEAD[g])[:3]
        if pool:
            radp += (f'<h3>{E(t(lab))} <span class="note">({E(t(LEAD_TXT[g]))})</span></h3>'
                     f'<div class="cards">{"".join(player_card(D, p, P, C, t, 1) for p in pool)}</div>')
    body = f"""<header class="hero"><div class="wrap"><p class="eb">{E(t("1. HNL Juniori · season 2026/27"))}</p><h1>{E(t("Leaders"))}</h1>
<p>{E(t("Goals, clean sheets, minutes and the players who changed matches from the bench, counted from all {n} match reports.", n=len(D["matches"])))}</p>
<p class="asof">{E(t("As of {d}.", d=t.date(D["as_of"])))}</p><div class="btns"><a class="btn ghost" href="../">{E(t("Back to the desk"))}</a></div></div></header>
<section class="s" id="goals"><div class="wrap"><h2>{E(t("Goals"))}</h2>
{leader_table(D, top, [("#", None), ("Player", None), ("Club", None), ("Goals", lambda p: p["goals"]), ("Penalties", lambda p: p["pens"]), ("Minutes", minutes), ("Minutes per goal", lambda p: round(p["min"] / p["goals"]))], t, 1)}
{covers(D, t)}</div></section>
<section class="s" id="keepers"><div class="wrap"><h2>{E(t("Clean sheets"))}</h2>
{leader_table(D, cs, [("#", None), ("Player", None), ("Club", None), ("Clean sheets", lambda p: p["cs"]), ("Full matches", lambda p: p["full_gk"]), ("Conceded", lambda p: p["conceded"])], t, 1)}
{covers(D, t)}
<p class="empty">{E(t("Goalkeeper saves are not published in this league's match reports, so there is no saves table."))}</p></div></section>
<section class="s" id="assists"><div class="wrap"><h2>{E(t("Assists"))}</h2><p class="empty">{E(t("Assists are not published in this league's match reports. This table fills when an official source publishes them."))}</p></div></section>
<section class="s" id="bench"><div class="wrap"><h2>{E(t("Bench impact"))}</h2><p class="note">{E(t("Goals scored after coming on, then minutes played as a substitute."))}</p>
{leader_table(D, bench, [("#", None), ("Player", None), ("Club", None), ("Off the bench", lambda p: p["sub_apps"]), ("Bench minutes", lambda p: p["bench_min"]), ("Goals off the bench", lambda p: p["bench_goals"])], t, 1)}
{covers(D, t)}</div></section>
<section class="s" id="minutes"><div class="wrap"><h2>{E(t("Most minutes"))}</h2>
{leader_table(D, mins, [("#", None), ("Player", None), ("Club", None), ("Appearances", lambda p: p["apps"]), ("Starts", lambda p: p["starts"]), ("Minutes", minutes)], t, 1)}
{covers(D, t)}</div></section>
<section class="s" id="radars"><div class="wrap"><h2>{E(t("Radars by position"))}</h2><p class="note">{E(t("The top three in each position group with {m} or more minutes, on the number that matters most for the position. Every player with {m}+ minutes is on the Radars page and on their club page.", m=POOL_MIN))}</p>
{radp}<div class="btns"><a class="btn primary" href="../radars/">{E(t("All radars by position"))}</a></div>{families(t)}</div></section>
<section class="s" id="method"><div class="wrap"><h2>{E(t("How the numbers are counted"))}</h2>{method(t)}</div></section>
{sources(t, D)}
<div class="wrap">{contact(t)}</div>"""
    nav = [("../", "Desk"), ("#goals", "Goals"), ("#keepers", "Clean sheets"), ("#bench", "Bench impact"), ("#radars", "Radars"), ("../radars/", "Radars by position"), ("#contact", "Talk to us")]
    return shell(ctx, t, "leaders/", t("Leaders: 1. HNL Juniori 2026/27 | Afritech Sports"),
                 t("Top scorers, clean sheets, bench impact and player radars in Croatia's under-19 league, counted from the official match reports."), body, nav)



def radars(ctx, D, P, C, K, t):
    """Radars by position, laid out like the international desk's Radars page: one section per position group."""
    secs, nav = "", [("../", "Desk"), ("../leaders/", "Leaders")]
    total = 0
    for g, lab in GROUPS:
        pool = sorted(pool_of(P, g), key=lambda p: (-p["min"], p["name"]))
        if not pool:
            continue
        total += len(pool)
        secs += (f'<section class="s" id="{g.lower()}"><div class="wrap"><h2>{E(t(lab))} <span class="note">({len(pool)})</span></h2>'
                 f'<p class="note">{E(t(GROUP_NOTE[g]))}</p><div class="cards">{"".join(player_card(D, p, P, C, t, 1) for p in pool)}</div></div></section>')
        nav.append((f"#{g.lower()}", lab))
    nav.append(("#contact", "Talk to us"))
    placed = sum(1 for p in P.values() if p["grp"] in ("DEF", "MID", "FWD") and p["apps"])
    body = f"""<header class="hero"><div class="wrap"><p class="eb">{E(t("1. HNL Juniori · season 2026/27"))}</p><h1>{E(t("Radars by position"))}</h1>
<p>{E(t("For coaches and scouts comparing like with like: every player with {m} or more minutes, set against the other players in the same position, from the official match reports.", m=POOL_MIN))}</p>
<p>{E(t("{n} players have a radar. Each slice is a percentile from 0 to 100 within the position group; the raw number sits beside it.", n=total))}</p>
<p class="asof">{E(t("As of {d}.", d=t.date(D["as_of"])))}</p><div class="btns"><a class="btn primary" href="#gk">{E(t("Start with the goalkeepers"))}</a><a class="btn ghost" href="../">{E(t("Back to the desk"))}</a></div></div></header>
<section class="s" id="how"><div class="wrap"><h2>{E(t("How to read the radars"))}</h2>
<p>{E(t("The match reports give minutes, starts, goals, cards and the minute of every goal and substitution. They do not give tackles, passes or shots, so each position is read through what the reports do give: clean sheets and goals conceded for goalkeepers, goals conceded with the player on the pitch for defenders, goal difference with the player on the pitch for midfielders, and goals for forwards."))}</p>
<p class="note">{E(t("Outfield positions are known for {n} of the outfield players who have played. A position group is compared on its own once it has 10 players with {m}+ minutes; until then its players are compared with the other outfield players.", n=placed, m=POOL_MIN))}</p></div></section>
{secs}
<section class="s" id="method"><div class="wrap"><h2>{E(t("How the numbers are counted"))}</h2>{method(t)}{families(t)}</div></section>
{sources(t, D)}
<div class="wrap">{contact(t)}</div>"""
    return shell(ctx, t, "radars/", t("Radars by position: 1. HNL Juniori 2026/27 | Afritech Sports"),
                 t("Goalkeeper, defender, midfielder and forward radars for every player with {m}+ minutes in Croatia's under-19 league, from the official match reports.", m=POOL_MIN), body, nav)


GROUP_NOTE = {
    "GK": "Minutes, starts, clean sheets per full match in goal, goals conceded per 90 and cards per 90.",
    "DEF": "Minutes, starts, goals conceded per 90 with him on the pitch, clean sheets in the matches he played in full, and cards per 90.",
    "MID": "Minutes, starts, the team's goal difference per 90 with him on the pitch, his goals per 90 and cards per 90.",
    "FWD": "Minutes, starts, goals per 90, his share of the club's goals, decisive goals and cards per 90.",
    "OUT": "Outfield players whose position is not published, or whose position group has fewer than 10 players to compare: minutes, starts, goals per 90, share of the club's goals and cards per 90. A published position shows on the card.",
}


# ---------------------------------------------------------------- MatchIQ video analyses (Andrew, 15 Dec 2026, 7D + Gatekeeper 1A)
def analysis_section(D, P, t, cid):
    """Afritech Sports' own MatchIQ films for a club: every analysis on the page of the club it was made for, and the
    public match film on the opponent's page. Films play here; the full analysis opens on the MatchIQ library."""
    mid = {m["id"]: m for m in D["matches"]}
    items = [a for a in D.get("_an", []) if cid in (mid[a["match"]]["home"], mid[a["match"]]["away"])]
    if not items:
        return ""
    def film(base, f, label):
        src = base + f.get(t.lang, f["en"])  # films exist in English and Croatian; other languages show the English film
        return (f'<div class="anf {f["shape"]}"><video controls playsinline preload="none" poster="{E(base + f["poster"])}" aria-label="{E(label)}">'
                f'<source src="{E(src)}" type="video/mp4"></video></div>')
    out = ""
    for a in sorted(items, key=lambda a: mid[a["match"]]["date"], reverse=True):
        m = mid[a["match"]]; base = a["page"]
        h, w = D["club"][m["home"]]["short"], D["club"][m["away"]]["short"]
        title = f'{h} {m["score"][0]}-{m["score"][1]} {w}'
        own = cid == a["for"]
        mf = a["match_film"]
        blk = (f'<article class="an"><h3>{E(title)}</h3><p class="note">{E(t("Round {r} · {d}", r=m["round"], d=t.date(m["date"])))}</p>'
               f'<p>{E(t(a["summary"]))}</p><div class="anrow"><div><p class="anl">{E(t("Match film"))}</p>{film(base, mf, t("Match film") + ": " + title)}'
               f'<p class="note">{E(t("Film language: {l}.", l=t(mf["langs"])))}</p></div>')
        pf = a.get("player_film")
        if own and pf:
            pname = P[pf["pid"]]["name"] if pf["pid"] in P else ""
            prof = D["_prof"].get(pf["pid"])
            blk += (f'<div><p class="anl">{E(t("Player film: {name}", name=pname))}</p>{film(base, pf, t("Player film: {name}", name=pname))}'
                    + (f'<p><a href="{E(prof)}">{E(t("{name}: match profile", name=pname))}</a></p>' if prof else "") + '</div>')
        blk += (f'</div><div class="btns"><a class="btn primary" href="{E(base)}">{E(t("Open the full analysis"))}</a></div></article>')
        out += blk
    intro = (t("Afritech Sports has made MatchIQ video analyses of {n} of this club's matches, from the club's own match recordings. The films and the match numbers are public; the staff notes stay private.", n=len(items))
             if all(a["for"] == cid for a in items) else
             t("Afritech Sports made a MatchIQ video analysis of this club's match against NK Trnje, from NK Trnje's match recording. The public match film plays here."))
    reps = [mid[r["match"]] for r in D.get("_reports", []) if r["for"] == cid]
    if reps:
        out += f'<p class="note">{E(t("MatchIQ coach reports for the club\'s staff also cover {list}. Those reports stay private.", list=match_list(D, t, reps)))}</p>'
    return (f'<section class="s" id="analysis"><div class="wrap"><h2>{E(t("Video analysis"))}</h2><p class="note">{E(intro)}</p>{out}</div></section>')


AN_CSS = (".an{border:1px solid var(--line,#D6DEE8);border-radius:12px;padding:16px;margin:14px 0;background:var(--card,#E4EAF3)}"
          ".an h3{margin:0 0 4px}.anrow{display:grid;gap:16px;margin:10px 0}@media(min-width:760px){.anrow{grid-template-columns:1fr 1fr}}"
          ".anl{font-weight:700;margin:0 0 6px}.anf{background:#041448;border-radius:10px;overflow:hidden}.anf video{width:100%;height:100%;display:block;object-fit:contain;background:#041448}"
          ".anf.wide{aspect-ratio:16/9}.anf.four{aspect-ratio:4/5;max-width:360px}")


CHANNEL_NAMES = (("site", "Official website"), ("youtube", "YouTube"), ("facebook", "Facebook"), ("instagram", "Instagram"), ("club_tv", "Club TV"))


def club(ctx, D, P, C, K, t, cid, pos):
    c = D["club"][cid]; r = C[cid]
    rank = order(D, C).index(cid) + 1
    squad = [p for p in P.values() if cid in p["clubs"]]
    used = [p for p in squad if p["apps"]]
    coaches = sorted([(n, k) for (cc, n), k in K.items() if cc == cid], key=lambda x: -x[1]["p"])
    coach_rows = "".join(f'<tr><td class="l">{E(n)}</td><td>{k["p"]}</td><td>{k["w"]}</td><td>{k["d"]}</td><td>{k["l"]}</td>'
                         f'<td class="l">{E(t("rounds {a} to {b}", a=min(k["rounds"]), b=max(k["rounds"])))}</td></tr>' for n, k in coaches)
    ch = "".join(f'<th{" class=l" if x in ("Coach", "Matches named") else ""}>{E(t(x))}</th>' for x in ("Coach", "P", "W", "D", "L", "Matches named"))
    site = site_of(D, cid)
    # staff from the club's site only when it is this season's: not marked stale, and its head coach is the coach
    # named on the club's latest match report
    latest = max((m for m in D["matches"] if cid in (m["home"], m["away"])), key=lambda m: m["date"])
    now_coach = {x["name"] for x in latest["coach"]["home" if latest["home"] == cid else "away"]}
    staff = site.get("staff") or []
    heads = {x["name"] for x in staff if x.get("role_en") == "Head coach"}
    if site.get("stale") or site.get("staff_stale") or site.get("staff_stale_possible") or not heads or not heads <= now_coach:
        staff = []
    staff_html = ("<p>" + E(t("Staff listed on the club's website:")) + " " + "; ".join(f'{E(s["name"])} ({E(t(s["role_en"]) if s.get("role_en") else E(s.get("role_hr", "")))})' for s in staff) + "</p>") if staff else ""
    # players to watch: the three with the most goals (then minutes) and the goalkeeper with the most clean sheets
    watch = sorted([p for p in used if not p["gk"]], key=lambda p: (-p["goals"], -p["min"]))[:3]
    gk = sorted([p for p in used if p["gk"]], key=lambda p: (-p["cs"], -p["min"]))[:1]
    cards = "".join(player_card(D, p, P, C, t, 2, pos.get(p["id"])) for p in watch + gk)
    rest = [p for p in sorted(used, key=lambda p: -p["min"]) if p not in watch + gk and p["min"] >= POOL_MIN and not p["min_missing"]]
    more = "".join(player_card(D, p, P, C, t, 2, pos.get(p["id"])) for p in rest)
    groups = {"GK": [], "DEF": [], "MID": [], "FWD": [], "": []}
    for p in sorted(squad, key=lambda p: (-p["min"], p["name"])):
        groups["GK" if p["gk"] else pos.get(p["id"], "")].append(p)
    have_pos = any(groups[k] for k in ("DEF", "MID", "FWD"))
    sq_head = "".join(f'<th{" class=l" if x == "Player" else " class=opt" if x in ("Shirt", "Starts") else ""}>{E(t(x))}</th>' for x in ("Player", "Shirt", "Apps", "Starts", "Minutes", "Goals", "Yellow", "Red"))
    def prof_link(p):
        u = D["_prof"].get(p["id"])
        return f' · <a href="{E(u)}">{E(t("match profile"))}</a>' if u else ""
    def sq(rows):
        return "".join(f'<tr><td class="l">{E(p["name"])}{"" if len(p["clubs"]) == 1 else " *"}{prof_link(p)}</td><td class="opt">{", ".join(str(s) for s in sorted(p["shirts"])) or "-"}</td><td>{p["apps"]}</td><td class="opt">{p["starts"]}</td>'
                       f'<td>{minutes(p)}</td><td>{p["goals"]}</td><td>{p["yellow"]}</td><td>{p["red"]}</td></tr>' for p in rows)
    squad_html = ""
    for k, lab in (("GK", "Goalkeepers"), ("DEF", "Defenders"), ("MID", "Midfielders"), ("FWD", "Forwards"), ("", "Outfield players" if not have_pos else "Position not listed by the club")):
        if groups[k]:
            squad_html += f'<h3>{E(t(lab))} <span class="note">({len(groups[k])})</span></h3><div class="tw"><table><thead><tr>{sq_head}</tr></thead><tbody>{sq(groups[k])}</tbody></table></div>'
    pos_note = t("Goalkeepers are named on the match reports. Outfield positions come from the squad list on the club's own website.") if have_pos else \
        t("Goalkeepers are named on the match reports. The club does not publish its under-19 squad by position, so outfield players are listed together.")
    subs = sorted([p for p in used if p["sub_apps"]], key=lambda p: (-p["bench_goals"], -p["bench_min"]))
    sub_rows = "".join(f'<tr><td class="l">{E(p["name"])}</td><td>{p["sub_apps"]}</td><td>{p["bench_min"]}</td><td>{p["bench_goals"]}</td></tr>' for p in subs)
    subh = "".join(f'<th{" class=l" if x == "Player" else ""}>{E(t(x))}</th>' for x in ("Player", "Off the bench", "Bench minutes", "Goals off the bench"))
    ms = sorted([m for m in D["matches"] if cid in (m["home"], m["away"])], key=lambda m: m["date"], reverse=True)
    res = "".join(result_card(D, m, t, 2) for m in ms)
    fx = "".join(fixture_row(D, f, t, 2) for f in sorted(r["fx"], key=lambda f: f["date"])[:5])
    fxh = "".join(f'<th class="l">{E(t(x))}</th>' for x in ("Date", "Match", "Venue")) + f'<th>{E(t("Round"))}</th>'
    chs = site.get("channels") or {}
    if site.get("official_site"):
        chs = dict(chs, site=site["official_site"])
    ch_items = "".join(f'<li>{E(t(lab))}: <a href="{E(chs[k])}">{E(chs[k])}</a></li>' for k, lab in CHANNEL_NAMES if chs.get(k))
    nv = len(site.get("videos") or [])
    ch_html = (f'<p>{E(t("Match videos and news from the club come out on its own channels, listed in this page's Sources."))}</p>'
               + (f'<p>{E(t("The club's official channel publishes summaries of its under-19 matches: {n} play on this page, on their result cards under Results.", n=nv))} '
                  f'<a href="#matches">{E(t("Go to the results"))}</a></p>' if nv else "") if ch_items
               else f'<p class="empty">{E(t("No official club channel could be confirmed yet."))}</p>')
    extra = ""
    if ch_items:
        extra += f'<li>{E(t("The club's official channels"))}:<ul>{ch_items}</ul></li>'
    if nv:
        extra += (f'<li>{E(t("Match summary videos: the club's official channel, {ch}, checked {d}; scores in each title agree with the federation's match report", ch=site["videos_checked"]["channel"], d=t.date(site["videos_checked"]["date"])))}.<ul>'
                  + "".join(f'<li>{E(x["title"])}: https://www.youtube.com/watch?v={E(x["v"])}</li>' for x in site["videos"]) + '</ul></li>')
    if site.get("squad_page_url"):
        extra += f'<li>{E(t("Squad list and positions: the club's website"))}. <a href="{E(site["squad_page_url"])}">{E(site["squad_page_url"])}</a></li>'
    multi = any(len(p["clubs"]) > 1 for p in squad)
    body = f"""<header class="hero"><div class="wrap"><p class="eb">{E(t("1. HNL Juniori · season 2026/27"))}</p><h1>{E(c["name"])}</h1>
<p>{E(t("{pos}. place, {pts} points from {p} matches: {w} won, {d} drawn, {l} lost, goals {gf}:{ga}.", pos=rank, pts=r["pts"], p=r["p"], w=r["w"], d=r["d"], l=r["l"], gf=r["gf"], ga=r["ga"]))}</p>
<p>{E(t("{n} players have played for the club this season. This page shows each of them by position, with appearances, minutes and goals from the official match reports.", n=len(used)))}</p>
<p class="asof">{E(t("As of {d}.", d=t.date(D["as_of"])))}</p><div class="btns"><a class="btn primary" href="#watch">{E(t("Players to watch"))}</a><a class="btn ghost" href="../../">{E(t("Back to the desk"))}</a></div></div></header>
{analysis_section(D, P, t, cid)}
<section class="s" id="read"><div class="wrap"><h2>{E(t("The read for coaches and scouts"))}</h2>{club_read(D, C, D["_gs"][0][cid], cid, t)}
<h3>{E(t("Results by game state"))}</h3>{state_table(D["_gs"][0][cid], t)}<h3>{E(t("When the goals come"))}</h3>{window_table(D["_gs"][0][cid], t)}
<p class="note">{E(t("Counted from the goal minutes in the club's match reports."))}</p></div></section>
{u17(D, P, t, 2, cid)}
<section class="s" id="watch"><div class="wrap"><h2>{E(t("Players to watch"))}</h2><p class="note">{E(t("The three outfield players with the most goals (then most minutes) and the goalkeeper with the most clean sheets. Radars show for players with {m}+ minutes.", m=POOL_MIN))}</p><div class="cards">{cards}</div>
{('<h3>' + E(t("Player cards")) + '</h3><p class="note">' + E(t("Every other player with {m}+ minutes this season.", m=POOL_MIN)) + '</p><div class="cards">' + more + '</div>') if more else ""}</div></section>
<section class="s" id="squad"><div class="wrap"><h2>{E(t("Squad by position"))}</h2><p class="note">{E(pos_note)}</p>{squad_html}
{"<p class=note>" + E(t("* also played for another club in this league this season; numbers are for the whole season.")) + "</p>" if multi else ""}</div></section>
<section class="s" id="subs"><div class="wrap"><h2>{E(t("Substitutes"))}</h2><p class="note">{E(t("Goals from the bench this season: {n}.", n=r["sub_goals"]))}</p>
<div class="tw"><table><thead><tr>{subh}</tr></thead><tbody>{sub_rows}</tbody></table></div></div></section>
<section class="s" id="coach"><div class="wrap"><h2>{E(t("Coaches"))}</h2><p class="note">{E(t("Head coach as named on each match report, with the club's record in those matches."))}</p>
<div class="tw"><table><thead><tr>{ch}</tr></thead><tbody>{coach_rows}</tbody></table></div>{staff_html}
<p class="note">{E(t("Formations are not published in this league's match reports."))}</p></div></section>
<section class="s" id="matches"><div class="wrap"><h2>{E(t("Results and fixtures"))}</h2>{"<div class=tw><table><thead><tr>" + fxh + "</tr></thead><tbody>" + fx + "</tbody></table></div>" if fx else ""}{res}</div></section>
<section class="s" id="video"><div class="wrap"><h2>{E(t("Video channels"))}</h2>{ch_html}{families(t)}</div></section>
{sources(t, D, extra + (u17_src(t) if u17(D, P, t, 2, cid) else ""))}
<div class="wrap">{contact(t)}</div>"""
    nav = [("../../", "Desk")] + ([("#analysis", "Video analysis")] if analysis_section(D, P, t, cid) else []) + [("#read", "The read"), ("#watch", "Players to watch"), ("#squad", "Squad"), ("#subs", "Substitutes"), ("#coach", "Coaches"), ("#matches", "Results"), ("#contact", "Talk to us")]
    return shell(ctx, t, f"clubs/{cid}/", t("{club}: under-19 squad, results and coach | 1. HNL Juniori | Afritech Sports", club=c["name"]),
                 t("{club} in Croatia's under-19 league: squad by position, minutes, goals, substitutes and the coach's record, from the official match reports.", club=c["name"]), body, nav)


def names(root):
    D = load(root)
    out = {c["name"] for c in D["clubs"]} | {c["short"] for c in D["clubs"]}
    for m in D["matches"]:
        for s in ("home", "away"):
            out |= {x["name"] for x in m["lineups"][s]} | {x["name"] for x in m["coach"][s]}
    return out


def build(root, fonts, desk):
    """Returns {output path: html} for English (hnl-juniori/...) and every other language (hnl-juniori/<lang>/...)."""
    import sys
    sys.path.insert(0, str(root / "src/i18n"))
    import juniori_hr
    D = load(root)
    P, C, K = count(D)
    D["_gs"] = game_state(D)
    uf = root / "src/data/hnl-juniori-u17.json"
    D["_u17"] = json.loads(uf.read_text()) if uf.exists() else None
    pos = positions(D)
    for p in P.values():
        p["grp"] = "GK" if p["gk"] else pos.get(p["id"]) if pos.get(p["id"]) in ("DEF", "MID", "FWD") else "OUT"
    # a position group is compared on its own once it has GROUP_MIN players in the pool (the international desk's rule
    # for named groups); until then its players are compared with the other outfield players, labelled with their position
    big = {g for g in ("GK", "DEF", "MID", "FWD") if sum(1 for p in P.values() if p["grp"] == g and in_pool(p)) >= GROUP_MIN}
    for p in P.values():
        p["rgrp"] = p["grp"] if p["grp"] in big else "OUT"
    ctx = {"fonts": fonts, "DESK": desk}
    import juniori_tr
    dicts = {"en": {}, "hr": juniori_hr.HR, "fr": juniori_tr.FR, "sw": juniori_tr.SW, "pt": juniori_tr.PT}
    pages, gaps = {}, {}
    for lang in LANGS:
        missing = gaps.setdefault(lang, set())
        t = T(lang, dicts[lang], missing)
        p = SLUG + "/" + pre(lang)
        pages[p + "index.html"] = home(ctx, D, P, C, K, t)
        pages[p + "leaders/index.html"] = leaders(ctx, D, P, C, K, t)
        pages[p + "radars/index.html"] = radars(ctx, D, P, C, K, t)
        for c in D["clubs"]:
            pages[p + f"clubs/{c['id']}/index.html"] = club(ctx, D, P, C, K, t, c["id"], pos)
    stop = []
    for lang in LANGS[1:]:
        mf = root / f"src/i18n/missing-juniori-{lang}.txt"
        if gaps[lang]:
            mf.write_text("\n".join(sorted(gaps[lang])) + "\n")
            stop.append(f"{lang} {len(gaps[lang])}")
        elif mf.exists():
            mf.unlink()
    if stop:
        raise SystemExit("Juniori build stopped, translations missing (see src/i18n/missing-juniori-<lang>.txt): " + ", ".join(stop))
    return pages
