"""Every team in numbers: the FIFA U-17 World Cup Qatar 2026 statistics page (/qatar-u17-2026/stats/).

Four Sentences: for tournament organisers, scouts and technical directors following every team; they get every team
and every match in one sortable table with four headline numbers, readable on a phone with no signal; built live
through the whole tournament, 48 teams and 104 matches; one action: commission a desk for your tournament.

The numbers are computed at build time with DuckDB from the desk's own match reports (src/data), one query per file
in src/queries/. The chart is drawn with an inlined Apache ECharts build (src/vendor), never a CDN, so the page makes
no outside request. Chart labels and team names are read from the page itself, so the translated pages chart in
their own language."""
import json, html as H, re, subprocess, sys, pathlib

DUCKDB = "2.0.1"  # pinned (installed 14 Dec 2026)
ECHARTS = "src/vendor/echarts-6.1.0-bar.min.js"
DESK = "https://afritech-advisory.github.io/Afritech-Advisory-afritech-tournament-desk/"
URL = DESK + "qatar-u17-2026/stats/"
WA = "https://wa.me/qr/JU7PO5B5ADCOI1"
TITLE = "FIFA U-17 World Cup 2026: every team in numbers | Afritech Sports"
DESC = ("Every team and every match of the FIFA U-17 World Cup Qatar 2026 in one sortable table: results, goals, "
        "goals by half, clean sheets and scout cards, built live by the Afritech Tournament Desk.")

FLAG = {"Algeria": "dz", "Argentina": "ar", "Australia": "au", "Belgium": "be", "Brazil": "br", "Cameroon": "cm", "Chile": "cl",
        "China PR": "cn", "Colombia": "co", "Costa Rica": "cr", "Croatia": "hr", "Cuba": "cu", "Côte d'Ivoire": "ci", "Denmark": "dk",
        "Dominican Republic": "do", "Ecuador": "ec", "Egypt": "eg", "Fiji": "fj", "France": "fr", "Greece": "gr", "Haiti": "ht",
        "Honduras": "hn", "Italy": "it", "Jamaica": "jm", "Japan": "jp", "Korea Republic": "kr", "Mali": "ml", "Mexico": "mx",
        "Montenegro": "me", "Morocco": "ma", "Mozambique": "mz", "New Caledonia": "nc", "New Zealand": "nz", "Panama": "pa",
        "Qatar": "qa", "Republic of Ireland": "ie", "Romania": "ro", "Saudi Arabia": "sa", "Senegal": "sn", "Serbia": "rs",
        "Spain": "es", "Tajikistan": "tj", "Tanzania": "tz", "Uganda": "ug", "Uruguay": "uy", "Uzbekistan": "uz",
        "Venezuela": "ve", "Vietnam": "vn"}
STAGE = {None: 1, "Round of 32": 2, "Round of 16": 3, "Quarter-final": 4, "Semi-final": 5, "Third-place match": 6, "Final": 7}
FINISH = {1: "Winners", 2: "Runners-up", 3: "Third", 4: "Fourth", 6: "Quarter-finals", 7: "Round of 16", 8: "Round of 32", 9: "Group stage"}

CSS = """
.kpis{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}
.kpis div{background:var(--card);border:1px solid var(--line);border-top:4px solid var(--teal);border-radius:12px;padding:14px;display:grid;gap:2px}
.kpis b{font-family:var(--display);font-size:2.4rem;line-height:1;color:var(--teal)}
.kpis span{color:var(--muted);font-size:1rem}
.chart{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px}
.chart .plot{width:100%;height:420px}
.chart .cap{color:var(--muted);font-size:.95rem;margin:6px 4px 0}
.st-wrap{overflow-x:auto;border:1px solid var(--line);border-radius:12px;background:var(--card)}
table.st{border-collapse:collapse;width:100%;min-width:760px;font-variant-numeric:tabular-nums}
.st th,.st td{padding:9px 10px;text-align:right;border-bottom:1px solid var(--line);white-space:nowrap}
.st th:first-child,.st td:first-child,.st th:nth-child(2),.st td:nth-child(2){text-align:left}
.st thead th{background:#E4EAF3;font-size:.85rem;position:sticky;top:0}
.st thead button{all:unset;cursor:pointer;font:inherit;font-weight:700;color:var(--fg)}
.st thead button:focus-visible{outline:2px solid var(--teal);outline-offset:2px}
.st th[aria-sort] button::after{content:" ↕";color:var(--muted)}
.st th[aria-sort=ascending] button::after{content:" ↑";color:var(--teal)}
.st th[aria-sort=descending] button::after{content:" ↓";color:var(--teal)}
.st td:first-child{position:sticky;left:0;background:var(--card);font-weight:600}
.st tr.af td:first-child{box-shadow:inset 4px 0 0 #16843D}
.st .fl{display:inline-block;width:22px;height:16px;border-radius:2px;background-size:cover;background-position:center;vertical-align:-2px;margin-right:6px}
.st .gd-p{color:#106A30}.st .gd-n{color:#B42318}
.chart-lbl{display:none}
.st-offer{background:var(--navy);color:var(--on-navy);border-radius:14px;padding:22px;display:flex;flex-wrap:wrap;gap:16px;align-items:center;justify-content:space-between;margin-top:26px}
.st-offer p{margin:0;max-width:60ch;color:#DCE5F0}.st-offer b{display:block;font-family:var(--display);font-size:1.5rem;color:#fff}
@media (max-width:760px){.kpis{grid-template-columns:repeat(2,minmax(0,1fr))}.chart .plot{height:520px}}
@media (max-width:420px){.kpis b{font-size:2rem}}
"""

SORT_JS = """<script>
(function(){
document.querySelectorAll('table.st[data-sort]').forEach(function(t){
  var hs=t.querySelectorAll('thead th');
  hs.forEach(function(th,i){var b=th.querySelector('button');if(!b)return;b.addEventListener('click',function(){
    var dir=th.getAttribute('aria-sort')==='descending'?'ascending':'descending';
    hs.forEach(function(x){if(x.querySelector('button'))x.setAttribute('aria-sort','none')});th.setAttribute('aria-sort',dir);
    var tb=t.tBodies[0],rows=[].slice.call(tb.rows),num=th.dataset.type==='num';
    rows.sort(function(a,b){var x=a.cells[i].dataset.v,y=b.cells[i].dataset.v;
      var c=num?(parseFloat(x)-parseFloat(y)):x.localeCompare(y);if(c===0)c=parseFloat(a.dataset.o)-parseFloat(b.dataset.o);
      return dir==='ascending'?c:-c;});
    rows.forEach(function(r){tb.appendChild(r)});});});
});
})();
</script>"""

CHART_JS = """<script>
(function(){
var el=document.getElementById('gf-chart');if(!el||!window.echarts)return;
var rows=[].slice.call(document.querySelectorAll('#st-table tbody tr'));
rows.sort(function(a,b){return (+b.dataset.gf)-(+a.dataset.gf)||(+a.dataset.o)-(+b.dataset.o)});
rows=rows.slice(0,12).reverse();
var name=function(r){return r.cells[0].textContent.trim()};
var lab=function(id){return document.getElementById(id).textContent.trim()};
var c=echarts.init(el,null,{renderer:'svg'});
c.setOption({animationDuration:900,color:['#16843D','#1B2C55'],
  textStyle:{fontFamily:getComputedStyle(document.body).fontFamily,fontSize:14,color:'#1B2C55'},
  legend:{top:0,data:[lab('lbl-gf'),lab('lbl-ga')]},tooltip:{trigger:'axis',axisPointer:{type:'shadow'}},
  grid:{left:8,right:28,top:36,bottom:8,containLabel:true},
  xAxis:{type:'value',minInterval:1,splitLine:{lineStyle:{color:'#E4EAF3'}}},
  yAxis:{type:'category',data:rows.map(name),axisTick:{show:false}},
  series:[{name:lab('lbl-gf'),type:'bar',data:rows.map(function(r){return +r.dataset.gf}),label:{show:true,position:'right'}},
          {name:lab('lbl-ga'),type:'bar',data:rows.map(function(r){return +r.dataset.ga}),label:{show:true,position:'right'}}]});
window.addEventListener('resize',function(){c.resize()});
})();
</script>"""


def _duckdb():
    try:
        import duckdb
    except ImportError:  # the desk's scheduled runs install the pinned version themselves
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", f"duckdb=={DUCKDB}"], check=True)
        import duckdb
    return duckdb


def _minute(s):
    base, _, add = s.rstrip("'").partition("+")
    return int(base), int(add or 0)


def compute(root):
    """Load the match reports into DuckDB and run the queries in src/queries/."""
    import scouting
    duckdb = _duckdb()
    nd, sd = scouting.load(root)
    ms = list(scouting.all_matches(nd))  # every match once; the results file carries the non-African matches
    con = duckdb.connect()
    con.execute("CREATE TABLE matches (id VARCHAR, stage_rank INT, home VARCHAR, away VARCHAR, hs INT, aw INT, hp INT, ap INT)")
    con.execute("CREATE TABLE goals (match_id VARCHAR, team VARCHAR, minute INT, half INT, period INT)")
    con.execute("CREATE TABLE cards (id VARCHAR, team VARCHAR)")
    mrows, grows = [], []
    for m in ms:
        hs, aw = (int(x) for x in m["score"].split("-"))
        hp, ap = (int(x) for x in m["pens"].split("-")) if m.get("pens") else (0, 0)
        mrows.append((m["id"], STAGE[m.get("stage")], m["home"], m["away"], hs, aw, hp, ap))
        for g in m["goals"]:
            b, _ = _minute(g["min"])
            half = 1 if b <= 45 else 2
            period = min((b - 1) // 15, 2) if half == 1 else 3 + min((b - 46) // 15, 2)
            grows.append((m["id"], g["team"], b, half, period))
    con.executemany("INSERT INTO matches VALUES (?,?,?,?,?,?,?,?)", mrows)
    con.executemany("INSERT INTO goals VALUES (?,?,?,?,?)", grows)
    slug = {n["slug"]: n["name"] for n in nd["nations"]}
    con.executemany("INSERT INTO cards VALUES (?,?)", [(p["id"], slug.get(p.get("nation")) or p.get("country")) for p in sd["players"]])
    q = lambda f: (root / "src/queries" / f).read_text()
    con.execute(q("team_rows.sql"))
    cur = con.execute(q("team_table.sql"))
    cols = [d[0] for d in cur.description]
    table = [dict(zip(cols, r)) for r in cur.fetchall()]
    k = dict(zip(["matches", "goals", "per_match", "cards"], con.execute(q("kpis.sql")).fetchone()))
    periods = dict(con.execute(q("goals_by_period.sql")).fetchall())
    african = {n["name"] for n in nd["nations"]}
    assert len(table) == 48 and k["matches"] == len(ms), "statistics: every team and every match must load"
    return table, k, periods, african


def kpi_html(k):
    items = [(k["matches"], "matches, every one reported"), (48, "teams on one table"),
             (k["goals"], "goals, each with its minute"), (k["cards"], "scout cards on the board")]
    return '<div class="kpis">' + "".join(f'<div><b>{v}</b><span>{H.escape(l)}</span></div>' for v, l in items) + "</div>"


def _fl(t):
    return f'<i class="fl fl-{FLAG[t]}" role="img" aria-label="{H.escape(t)} flag"></i>'


COLS = [("Team", "txt"), ("Finish", "num"), ("Played", "num"), ("Won", "num"), ("Drawn", "num"), ("Lost", "num"),
        ("Goals for", "num"), ("Goals against", "num"), ("Goal difference", "num"), ("First-half goals", "num"),
        ("Second-half goals", "num"), ("Clean sheets", "num"), ("Scout cards", "num")]


def table_html(table, african, limit=None, sortable=True):
    head = "".join(
        (f'<th scope="col" data-type="{t}" aria-sort="none"><button type="button">{H.escape(c)}</button></th>' if sortable and i
         else f'<th scope="col">{H.escape(c)}</th>') for i, (c, t) in enumerate(COLS))
    body = []
    for o, r in enumerate(table[:limit] if limit else table):
        gd = r["gd"]
        cells = [(r["team"], _fl(r["team"]) + H.escape(r["team"])), (r["finish_rank"], H.escape(FINISH[r["finish_rank"]]))]
        cells += [(r[x], str(r[x])) for x in ("p", "w", "d", "l", "gf", "ga")]
        cells.append((gd, f'<span class="{"gd-p" if gd > 0 else "gd-n" if gd < 0 else ""}">{"+" if gd > 0 else ""}{gd}</span>'))
        cells += [(r[x], str(r[x])) for x in ("h1", "h2", "cs", "cards")]
        tds = "".join((f'<th scope="row" data-v="{H.escape(str(v))}">{h}</th>' if i == 0 else f'<td data-v="{v}">{h}</td>')
                      for i, (v, h) in enumerate(cells))
        body.append(f'<tr data-o="{o}" data-gf="{r["gf"]}" data-ga="{r["ga"]}"{" class=\"af\"" if r["team"] in african else ""}>{tds}</tr>')
    attr = ' data-sort id="st-table"' if sortable else ""
    cap = "Every team at the tournament, in finishing order" if not limit else f"The top {limit} teams, in finishing order"
    return (f'<div class="st-wrap"><table class="st"{attr}><caption class="sr-only">{cap}</caption>'
            f'<thead><tr>{head}</tr></thead><tbody>{"".join(body)}</tbody></table></div>')


def period_html(periods):
    labels = ["1-15", "16-30", "31-45", "46-60", "61-75", "76-90"]
    top = max(periods.values())
    bars = "".join(f'<div class="mo-row"><span>{l}</span><i style="width:{100 * periods.get(i, 0) / top:.0f}%"></i><b>{periods.get(i, 0)}</b></div>'
                   for i, l in enumerate(labels))
    return bars


def build(root, fonts, emblem, flags):
    import nations
    table, k, periods, african = compute(root)
    src = (root / "src/qatar-u17-2026.html").read_text()
    head = src[:src.index("</head>") + len("</head>")].replace("{{FONTS}}", fonts).replace("{{FLAGS}}", flags)
    head = re.sub(r"<title>.*?</title>", f"<title>{H.escape(TITLE)}</title>", head, 1, flags=re.S)
    for pat, val in ((r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{H.escape(DESC)}">'),
                     (r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{H.escape(TITLE)}">'),
                     (r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{H.escape(DESC)}">'),
                     (r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{URL}">'),
                     (r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{URL}">'),
                     (r'<meta name="twitter:title" content="[^"]*">', ""), (r'<meta name="twitter:description" content="[^"]*">', "")):
        head = re.sub(pat, val, head, 1)
    head = head.replace("</style>", nations.EXTRA_CSS + CSS + PERIOD_CSS + "</style>", 1)
    ech = (root / ECHARTS).read_text()
    lbl = '<span class="chart-lbl" id="lbl-gf">Goals for</span><span class="chart-lbl" id="lbl-ga">Goals against</span>'
    body = f"""
<body>
<header class="bar"><div class="wrap">
  <a class="brand" href="../"><img src="{emblem}" alt="Afritech Sports emblem" width="36" height="39">Tournament Desk</a>
  <nav aria-label="Sections"><a href="#numbers">Numbers</a><a href="#goals">Goals</a><a href="#table">Every team</a><a href="../">Live desk</a><a class="cta" href="../../commission/">Commission a desk</a></nav>
</div></header>

<section class="hero" id="top"><div class="wrap">
  <div>
    <p class="eyebrow">FIFA U-17 World Cup Qatar 2026 · 19 November to 13 December</p>
    <h1>Every team, every match. <em>One table.</em></h1>
    <p class="lead">For tournament organisers, scouts and technical directors: all 48 teams and all 104 matches in one table you can sort, with the four numbers that sum up the tournament. Built live by our desk through the whole tournament, and it reads on a phone with no signal.</p>
    <p style="display:flex;flex-wrap:wrap;gap:10px;margin-top:18px"><a class="btn primary" href="../../commission/">Commission a desk for your tournament</a><a class="btn ghost" href="{WA}" target="_blank" rel="noopener">Talk to us</a></p>
  </div>
</div></section>

<main class="wrap">
<section class="s" id="numbers"><div class="s-head"><p class="eyebrow">The tournament in four numbers</p><h2>Italy are champions, and Senegal won their first medal</h2>
<p>Italy beat Spain 3-1 in the final. Senegal beat France 1-0 for third place, their first U-17 World Cup medal.</p></div>
{kpi_html(k)}</section>

<section class="s" id="goals"><div class="s-head"><p class="eyebrow">Goals</p><h2>Who scored most, and who conceded</h2>
<p>The twelve teams with the most goals, against the goals they let in.</p></div>
<figure class="chart">{lbl}<div class="plot" id="gf-chart" role="img" aria-label="Goals for and goals against, the twelve highest-scoring teams"></div>
<figcaption class="cap">Source: Afritech Sports desk match reports, all 104 matches, final scores only.</figcaption></figure>
<h3 style="margin-top:22px">When the goals came</h3>
<figure class="chart"><div class="mo-bars periods" role="img" aria-label="Goals in each 15-minute period of the match">{period_html(periods)}</div>
<figcaption class="cap">Goals in each 15-minute period. Added time counts in the period it was added to. Source: Afritech Sports desk match reports.</figcaption></figure>
</section>

<section class="s" id="table"><div class="s-head"><p class="eyebrow">Every team</p><h2>All 48 teams, sorted your way</h2>
<p>Tap any column to sort it. A match settled on penalties counts as a draw, as in the official records. African teams are marked in green.</p></div>
{table_html(table, african)}
<p class="cap" style="color:var(--muted);margin-top:8px">Source: Afritech Sports desk match reports, built from the official match reports of all 104 matches. Scout cards: the players on our scouting board for each team.</p>
<div class="st-offer"><div><b>Want this for your tournament?</b><p>Every team, every match and every standout player, live through your tournament, in four languages.</p></div><a class="btn primary" href="../../commission/">Commission a desk</a></div>
</section>

<section id="sources"><div class="s"><div class="s-head"><p class="eyebrow">Sources</p><h2>Sources</h2></div>
<ul class="fine"><li class="tr">Scores, scorers and goal minutes: FIFA's official match reports for all 104 matches, as recorded on this desk's match reports.</li>
<li class="tr">Scout cards: the Afritech Sports scouting board for the FIFA U-17 World Cup Qatar 2026.</li></ul></div></section>
</main>

<footer><div class="wrap">© Afritech Sports Technology and Innovation Group Limited.<br>Independent coverage by Afritech. Not affiliated with or endorsed by FIFA.<br><a href="../">Back to the live desk</a></div></footer>
<script>{ech}</script>
{SORT_JS}{CHART_JS}
</body>
</html>"""
    return {"qatar-u17-2026/stats/index.html": head + body}, (table, k, african)


PERIOD_CSS = """
.periods{display:grid;gap:8px;padding:6px 4px}
.periods .mo-row{display:grid;grid-template-columns:64px 1fr 40px;align-items:center;gap:10px}
.periods .mo-row span{color:var(--muted);font-variant-numeric:tabular-nums}
.periods .mo-row i{display:block;height:18px;border-radius:4px;background:#16843D}
.periods .mo-row b{font-variant-numeric:tabular-nums}
.sr-only{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
"""


def preview(table, k, african):
    """The 2D preview on the commission page: the four numbers, the top 10 rows and a link to the full page."""
    return f"""
<section class="s" id="stats"><div class="s-head"><p class="eyebrow">Every team in numbers</p><h2>One table for the whole tournament</h2>
<p>Built live through the whole U-17 World Cup: every team and every match, on one table that sorts itself.</p></div>
{kpi_html(k)}
<div style="margin-top:14px">{table_html(table, african, limit=10, sortable=False)}</div>
<p style="margin-top:12px"><a class="btn primary" href="../qatar-u17-2026/stats/">See all 48 teams</a></p>
</section>"""
