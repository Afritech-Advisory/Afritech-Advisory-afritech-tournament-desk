"""Closing summary "Africa at Qatar 2026" for the U-17 main page (Andrew, 11 Dec 2026, Gatekeeper D; lead
updated 13 Dec 2026, Gatekeeper 1D: it opens with Sega Mbodji). Every number is counted from the match reports
in src/data/qatar-u17-2026-nations.json and qatar-u17-2026-results.json, never typed. Minors rules hold on
every name: no valuation, no transfer language, recommendations stay at MONITOR / DEVELOP FIRST."""
import html as H
import re
from collections import Counter

import nations as N

STAGE_RANK = {"Final": 7, "Third-place match": 6, "Semi-final": 5, "Quarter-final": 4, "Round of 16": 3, "Round of 32": 2, None: 1}
WORD = {"1st": "first", "2nd": "second", "3rd": "third", "4th": "fourth"}
BOOK = "mailto:andrewrukidi@gmail.com?subject=U-17%20World%20Cup%20briefing"


def final(nd):
    """The tournament final from the results file, once it has a final score."""
    for m in nd.get("_results", []):
        if m.get("stage") == "Final" and m.get("score"):
            return m
    return None


def _sc(m):
    return tuple(int(x) for x in m["score"].split("-"))


def record(n):
    """Played, won, drawn, lost, goals for, goals against, clean sheets; a shoot-out decides W or L, as on the nation pages."""
    r = dict(p=0, w=0, d=0, l=0, gf=0, ga=0, cs=0)
    for m in n["matches"]:
        if not m.get("score"):
            continue
        a, b = _sc(m)
        mine, theirs = (a, b) if m["home"] == n["name"] else (b, a)
        o = N.outcome(m, n["name"])
        r["p"] += 1; r["gf"] += mine; r["ga"] += theirs; r["cs"] += theirs == 0
        r[{"W": "w", "D": "d", "L": "l"}[o]] += 1
    return r


def reached(n):
    """Stage reached, from the last match played: (rank, label)."""
    last = [m for m in n["matches"] if m.get("score")][-1]
    st = last.get("stage")
    if st == "Third-place match":
        return 6, "Third place" if N.outcome(last, n["name"]) == "W" else "Fourth place"
    if st == "Final":
        return 7, "Champions" if N.outcome(last, n["name"]) == "W" else "Runners-up"
    label = {"Semi-final": "Semi-finals", "Quarter-final": "Quarter-finals", "Round of 16": "Round of 16",
             "Round of 32": "Round of 32", None: "Group stage"}[st]
    return STAGE_RANK[st], label


def placing(n):
    rank, label = reached(n)
    return {"Third place": "3rd", "Fourth place": "4th", "Champions": "1st", "Runners-up": "2nd"}.get(label)


def tallies(nd):
    """African goals and assists by player, each match counted once (Mali v Senegal sits under both nations)."""
    afr = {n["name"] for n in nd["nations"]}
    goals, assists, seen = Counter(), Counter(), set()
    for n in nd["nations"]:
        for m in n["matches"]:
            if not m.get("score") or m["id"] in seen:
                continue
            seen.add(m["id"])
            for g in m.get("goals", []):
                if g["team"] not in afr or g.get("type") == "Own goal":
                    continue
                goals[(g.get("pid") or g["who"], g["who"], g["team"])] += 1
                if g.get("apid"):
                    assists[(g["apid"], g["team"])] += 1
    return goals, assists


def _name(sd, pid):
    for p in sd["players"]:
        if p["id"] == pid:
            return p["name"]
    return None


def _pom(sd, pid, needle="Player of the Match in the third-place match"):
    for p in sd["players"]:
        if p["id"] == pid:
            return any(f.startswith(needle) for f in p.get("facts", []))
    return False


def _top(counter, k):
    """Everyone tied with the k-th best."""
    ranked = counter.most_common()
    if not ranked:
        return []
    cut = ranked[min(k, len(ranked)) - 1][1]
    return [(key, v) for key, v in ranked if v >= cut]


def _and(xs):
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def summary_html(nd, sd, flag):
    nats = nd["nations"]
    by = {n["name"]: n for n in nats}
    rec = {n["name"]: record(n) for n in nats}
    goals, assists = tallies(nd)
    # Lead: the top African scorer, who must also be the Player of the Match in the third-place match.
    (lead_pid, lead_name, lead_team), lead_goals = goals.most_common(1)[0]
    lead_n = by[lead_team]
    lead_m = rec[lead_team]["p"]
    best = max(nats, key=lambda n: reached(n)[0])
    best_place = placing(best)
    pom = _pom(sd, lead_pid)
    tp = [m for m in lead_n["matches"] if m.get("stage") == "Third-place match" and m.get("score")]
    tp = tp[0] if tp else None
    tp_goal = next((g for g in (tp or {}).get("goals", []) if g.get("pid") == lead_pid), None)
    opp = (tp["away"] if tp["home"] == lead_team else tp["home"]) if tp else ""

    lead_eyebrow = "Player of the Match, third-place match" if pom else "Africa's top scorer"
    bits = []
    if tp and tp_goal:
        bits.append(f"{lead_name} scored the only goal against {opp} after {tp_goal['min'].rstrip(chr(39))} minutes and was named Player of the Match."
                    if pom and _sc(tp) in ((1, 0), (0, 1)) else f"{lead_name} scored against {opp} in the third-place match.")
    # "first medal" only when our own third-place match report says so
    medal = " with their first U-17 World Cup medal" if tp and "first medal" in tp.get("story", "") else ""
    bits.append(f"{lead_goals} goals in {lead_m} matches made him Africa's top scorer at the tournament, and {lead_team} finished {WORD.get(placing(lead_n), reached(lead_n)[1].lower())}{medal}.")
    lead = (f'<article class="af-lead"><div class="af-lt"><p class="eyebrow">{H.escape(lead_eyebrow)}</p>'
            f'<h3>{flag(lead_n["flag"], lead_team)}<span>{H.escape(lead_name)}</span></h3>'
            + "".join(f"<p>{H.escape(b)}</p>" for b in bits)
            + f'<p class="af-sig"><span>Club: <b>MONITOR</b></span><span>Agent: <b>DEVELOP FIRST</b></span></p>'
            f'<a class="af-more" href="#{H.escape(lead_pid)}">His scout card and goal clips &rsaquo;</a></div>'
            f'<div class="af-big"><div><b>{lead_goals}</b><span>goals</span></div><div><b>{lead_m}</b><span>matches</span></div>'
            f'<div><b>{H.escape(best_place or "")}</b><span>{H.escape(lead_team)}, final placing</span></div></div></article>')

    # Ten nations: stage reached and record, best first.
    order = sorted(nats, key=lambda n: (-reached(n)[0], -rec[n["name"]]["w"], -(rec[n["name"]]["gf"] - rec[n["name"]]["ga"])))
    row = lambda n, r: (f'<tr><th scope="row"><a href="{n["slug"]}/">{flag(n["flag"], n["name"])}{H.escape(n["name"])}</a><span class="af-st">{H.escape(reached(n)[1])}</span></th>'
                        f'<td>{r["p"]}</td><td>{r["w"]}</td><td>{r["d"]}</td><td>{r["l"]}</td><td>{r["gf"]}</td><td>{r["ga"]}</td></tr>')
    tot = {k: sum(rec[n["name"]][k] for n in nats) for k in ("p", "w", "d", "l", "gf", "ga")}
    shared = sum(1 for m in {m["id"]: m for n in nats for m in n["matches"] if m.get("score")}.values() if m["home"] in by and m["away"] in by)
    table = ('<div class="af-tw"><table class="af-t"><caption>The ten African nations: stage reached and record</caption>'
             '<thead><tr><th scope="col">Nation and stage reached</th>'
             + "".join(f'<th scope="col">{x}</th>' for x in ("Played", "Won", "Drawn", "Lost", "Scored", "Conceded"))
             + '</tr></thead><tbody>'
             + "".join(row(n, rec[n["name"]]) for n in order)
             + f'</tbody><tfoot><tr><th scope="row">Africa</th><td>{tot["p"]}</td><td>{tot["w"]}</td><td>{tot["d"]}</td><td>{tot["l"]}</td><td>{tot["gf"]}</td><td>{tot["ga"]}</td></tr></tfoot></table></div>'
             + '<p class="fine">A match settled on penalties counts as won or lost, as in our match reports.'
             + (" Mali v Senegal counts once for each nation." if shared == 1 else "") + '</p>')

    # Africa's totals as tiles.
    stages = Counter(reached(n)[0] for n in nats)
    tiles = [(str(len(nats)), "African nations"), (f'{tot["w"]}-{tot["d"]}-{tot["l"]}', "won, drawn, lost"),
             (str(tot["gf"]), "goals scored"), (str(sum(v for k, v in stages.items() if k >= 2)), "nations into the knockout rounds")]
    tiles_html = '<div class="af-kn">' + "".join(f'<div><b>{H.escape(a)}</b><span>{H.escape(b)}</span></div>' for a, b in tiles) + "</div>"

    # Top scorers and assist providers.
    def li(name, team, v, one, many):
        return (f'<li><span class="af-n">{flag(by[team]["flag"], team)}{H.escape(name)}</span><span class="af-c">{H.escape(team)}</span>'
                f'<b>{v}</b><i>{one if v == 1 else many}</i></li>')
    sc = "".join(li(w, t, v, "goal", "goals") for (pid, w, t), v in _top(goals, 5))
    asl = "".join(li(_name(sd, pid) or pid, t, v, "assist", "assists") for (pid, t), v in _top(assists, 3))
    lists = (f'<div class="af-lists"><div><h3>Top African scorers</h3><ol class="af-ol">{sc}</ol></div>'
             f'<div><h3>Top African assist providers</h3><ol class="af-ol">{asl}</ol>'
             f'<p class="fine">Assists as recorded in our match reports.</p></div></div>')

    # What clubs should take from it: one point per nation that went furthest, each naming who to follow.
    g_of = lambda pid: next((v for (p, _, _), v in goals.items() if p == pid), 0)
    a_of = lambda pid: next((v for (p, _), v in assists.items() if p == pid), 0)
    pts = []
    s = rec[lead_team]
    narrow = [m["stage"].lower().replace("third-place match", "the third-place match").replace("round of 16", "the round of 16")
              for m in lead_n["matches"] if m.get("stage") and m.get("score") and sorted(_sc(m)) == [0, 1]]
    guard = f" and the back line that protected one-goal wins in {_and(narrow)}" if narrow else " and the back line behind him"
    pts.append((f"{lead_team}: a finisher and a defence",
                f"{lead_team} kept {s['cs']} clean sheets in {s['p']} matches on the way to {reached(lead_n)[1].lower()}. Follow {lead_name} ({lead_goals} goals){guard}."))
    mali = by.get("Mali")
    if mali:
        r = rec["Mali"]
        top_m = max(((w, v, p) for (p, w, t), v in goals.items() if t == "Mali"), key=lambda x: x[1])
        top_a = max(((_name(sd, p) or p, v) for (p, t), v in assists.items() if t == "Mali"), key=lambda x: x[1])
        lost = [m for m in mali["matches"] if m.get("score") and N.outcome(m, "Mali") == "L"]
        head = "Mali: beaten only on penalties" if lost and all(m.get("pens") for m in lost) else "Mali: a winning run"
        pts.append((head,
                    f"Mali won {r['w']} of {r['p']} matches and scored {r['gf']} goals, and went out in the quarter-finals on a shoot-out against {lead_team}. Follow {top_m[0]} ({top_m[1]} goals) and {top_a[0]} ({top_a[1]} assists)."))
    mar = by.get("Morocco")
    if mar:
        r = rec["Morocco"]
        tops = [(w, v) for (p, w, t), v in goals.items() if t == "Morocco"]
        hi = max(v for _, v in tops)
        names = [w for w, v in tops if v == hi]
        (ap, at), av = assists.most_common(1)[0]
        each = " each" if len(names) > 1 else ""
        pts.append(("Morocco: goals from several players",
                    f"Morocco scored {r['gf']} goals in {r['p']} matches. Follow {_and(names)} ({hi} goals{each}) and {_name(sd, ap)}, Africa's top assist provider with {av}."))
    others = [((w, t), v) for (p, w, t), v in goals.most_common() if reached(by[t])[0] <= 2 and v >= 3]
    if others:
        bits2 = [f"{w} ({t}, {v} goals)" for (w, t), v in others]
        pts.append(("Beyond the last eight",
                    f"Players from nations that went out in the round of 32 still finished among Africa's top scorers: {_and(bits2)}. Follow them into their next youth international window."))
    pts_html = '<div class="af-pts">' + "".join(f'<article><h3>{H.escape(h)}</h3><p>{H.escape(p)}</p></article>' for h, p in pts[:4]) + "</div>"

    f = final(nd)
    fin = ""
    if f:
        a, b = _sc(f)
        w, l, x = (f["home"], f["away"], f"{a}-{b}") if a > b else (f["away"], f["home"], f"{b}-{a}")
        txt = f"{w} won the final {x} against {l}. " + best["name"] + " finished " + WORD.get(best_place, best_place) + ", Africa's best placing at Qatar 2026."
        fin = f'<p class="sub">{H.escape(txt)}</p>'

    return ('<section class="s" id="africa-2026"><div class="s-head"><p class="eyebrow">Closing summary</p><h2>Africa at Qatar 2026</h2>'
            + fin + '<p>Every number in this section is counted from our match reports.</p></div>'
            + lead + tiles_html + '<h3 class="af-h">Stage reached and record</h3>' + table + lists
            + '<h3 class="af-h">What clubs should take from it</h3>' + pts_html
            + '<div class="af-cta"><p>All players named here are under 18. We recommend following them, never approaching them directly: every next step runs through their families and federations.</p>'
            f'<a class="btn primary" href="{BOOK}">Book a briefing</a></div></section>')


CSS = """
#africa-2026 .af-lead{display:grid;grid-template-columns:minmax(0,1.4fr) minmax(0,1fr);gap:18px;background:var(--card);border:2px solid var(--navy);border-radius:14px;padding:20px;margin-top:6px}
.af-lead h3{display:flex;align-items:center;gap:10px;margin:4px 0 8px;font-size:1.6rem}.af-lead h3 .fl{width:30px;height:21px;border-radius:2px}
.af-lead p{margin:0 0 8px}.af-more{display:inline-block;margin-top:6px;font-weight:700;color:#106A30}
.af-sig{display:flex;flex-wrap:wrap;gap:8px;font-size:13px}.af-sig span{background:var(--soft);border-radius:6px;padding:4px 8px}
.af-big{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;align-content:center}
.af-big div,.af-kn div{background:var(--soft);border-radius:10px;padding:12px;text-align:center}
.af-big b,.af-kn b{display:block;font-family:var(--display);font-size:2.2rem;line-height:1;color:var(--navy)}
.af-big span,.af-kn span{display:block;margin-top:6px;font-size:16px;color:var(--muted);overflow-wrap:anywhere}
.af-kn{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin:16px 0 0}
.af-h{margin:26px 0 10px}
.af-tw{overflow-x:auto;-webkit-overflow-scrolling:touch;border:1px solid var(--line);border-radius:10px;background:var(--card)}
.af-t{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;font-size:16px}
.af-t caption{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}
.af-t th,.af-t td{padding:9px 10px;border-bottom:1px solid var(--line);text-align:center;white-space:nowrap}
.af-t th[scope=row],.af-t thead th:first-child{text-align:left}.af-t thead th{font-size:13px;color:var(--muted);font-weight:700}.af-st{display:block;font-size:13px;color:var(--muted);font-weight:400;margin-top:2px}
.af-t th[scope=row] a{display:inline-flex;align-items:center;gap:8px;font-weight:700}.af-t .fl{width:22px;height:15px;border-radius:2px}
.af-t tfoot th,.af-t tfoot td{font-weight:700;border-bottom:0;background:var(--soft)}
.af-lists{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px;margin-top:22px}
.af-ol{list-style:none;margin:0;padding:0;display:grid;gap:6px}
.af-ol li{display:grid;grid-template-columns:minmax(0,1fr) auto auto;gap:4px 10px;align-items:center;background:var(--card);border:1px solid var(--line);border-radius:8px;padding:8px 12px}
.af-ol .af-n{display:inline-flex;align-items:center;gap:8px;font-weight:700;min-width:0;overflow-wrap:anywhere}.af-ol .fl{width:22px;height:15px;border-radius:2px;flex:none}
.af-ol .af-c{grid-column:1;grid-row:2;font-size:13px;color:var(--muted)}
.af-ol b{grid-row:1/3;grid-column:2;font-family:var(--display);font-size:1.6rem;color:var(--navy)}.af-ol i{grid-row:1/3;grid-column:3;font-style:normal;color:var(--muted)}
.af-pts{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px}
.af-pts article{background:var(--card);border:1px solid var(--line);border-left:4px solid #16843D;border-radius:10px;padding:14px 16px}
.af-pts h3{margin:0 0 6px;font-size:1.1rem}.af-pts p{margin:0}
.af-cta{margin-top:20px;display:grid;gap:10px;justify-items:start;background:#EAF4EE;border-radius:12px;padding:16px 18px}.af-cta p{margin:0}
@media (prefers-color-scheme:dark){.af-more{color:#7FD39B}.af-big b,.af-kn b,.af-ol b{color:var(--orange-text)}.af-cta{background:var(--soft)}}
@media (max-width:760px){#africa-2026 .af-lead{grid-template-columns:1fr}.af-kn{grid-template-columns:repeat(2,minmax(0,1fr))}.af-lists{grid-template-columns:1fr}.af-t{font-size:15px}.af-t th,.af-t td{padding:8px 2px}.af-t tr>:first-child{padding-left:8px}.af-t tr>:last-child{padding-right:10px}.af-t .fl{display:none}.af-t thead th,.af-t th[scope=row]{white-space:normal}.af-t thead th{font-size:12px;hyphens:auto}}
"""


def still_done(nd, flag):
    """Hero counter once the final is played: Africa's best placing instead of '0 still in'."""
    nats = nd["nations"]
    best = max(nats, key=lambda n: reached(n)[0])
    place = placing(best) or reached(best)[1]
    segs = "".join(f'<span class="sg {"in" if n is best else "done"}">{flag(n["flag"], n["name"])}<em translate="no">{H.escape(n["code"])}</em></span>'
                   for n in sorted(nats, key=lambda n: -reached(n)[0]))
    f = final(nd)
    when = re.sub(r"\bDec$", "December", f["date"]) if f else ""
    return (f'<div class="still"><div class="st-num"><b>{H.escape(place)}</b></div>'
            f'<p class="st-lab">{H.escape(best["name"])}: Africa’s best finish at Qatar 2026</p>'
            f'<div class="st-bar">{segs}</div>'
            f'<p class="st-cap">Africa started with {len(nats)} of the 48 places. The final was played on {when}.</p>'
            f'<p class="st-cap"><a href="#africa-2026">Read the closing summary</a></p></div>')


STILL_DONE_CSS = """
.sg.done{background:rgba(255,255,255,.06)}.sg.done .fl{filter:grayscale(1);opacity:.35}.sg.done em{color:#8FA0BF}
.st-cap a{color:#7FD39B;font-weight:700}
"""
