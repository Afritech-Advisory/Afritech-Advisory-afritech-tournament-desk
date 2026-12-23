"""League tables and match data you can search on a phone (/tables/): the DuckDB-Wasm trial page.

Four Sentences: for tournament organisers; they get their league table and their match results on one
page that readers search and filter on their own phone, with no app and no server; shown here on the Kenya and
Rwanda league tables and the 104 matches of the FIFA U-17 World Cup Qatar 2026, each number labelled with its source; one action:
commission a desk.

Trial for Andrew's Gatekeeper answers of 18 Dec 2026 (1D 2A 3C 4C 5D). The rows are drawn at build time from the
Parquet files in tables/data/ (written by tools/desk_parquet.py), so the whole page reads with no signal and in all
four languages. Search and the stage filter load DuckDB-Wasm (MIT, pinned) only when a reader starts to search; the
engine reads the same Parquet files in the browser and returns the keys of the matching rows, which the page then
shows. The engine comes from jsDelivr, pinned to one version, because its WebAssembly file (34 MB, about 8 MB
compressed) is too large to keep in this repository without Andrew's say-so (PR note, Gatekeeper question).

Desk feed (Andrew's yes, 18 Dec 2026): the daily league-table run refreshes the league Parquet files and rebuilds this page,
so each table shows the read time of its last pull that passed the checks. The Rwanda men's table (rpl, Rwanda Premier
League) shows once its file exists; until then the page reads as before."""
import datetime as dt, html as H, json, re

DUCKDB_WASM = "1.32.0"  # last stable npm release, 16 Dec 2025 (checked 18 Dec 2026)
DESK = "https://afritech-advisory.github.io/Afritech-Advisory-afritech-tournament-desk/"
URL = DESK + "tables/"
WA = "https://wa.me/qr/JU7PO5B5ADCOI1"
TITLE = "League tables and match data you can search on a phone | Afritech Sports"
DESC = ("The Kenya and Rwanda league tables and the 104 matches of the FIFA U-17 World Cup Qatar 2026 on one page that "
        "readers search and filter on their own phone, with no app and no server. A trial by the Afritech Tournament Desk.")

CSS = """
.tb-search{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px;display:grid;gap:12px}
.tb-search .row{display:flex;flex-wrap:wrap;gap:10px;align-items:end}
.tb-search label{display:grid;gap:4px;font-weight:600;flex:1 1 220px}
.tb-search input,.tb-search select{font:inherit;font-size:17px;min-height:44px;padding:8px 12px;border:1px solid var(--line);border-radius:10px;background:#fff;color:var(--fg)}
.tb-search input:focus-visible,.tb-search select:focus-visible{outline:3px solid #006CD2;outline-offset:1px}
.tb-search button{font:inherit;font-weight:700;min-height:44px;padding:8px 16px;border-radius:10px;border:1px solid var(--line);background:#E4EAF3;color:var(--fg);cursor:pointer}
.tb-status{margin:0;color:var(--muted);font-size:16px;min-height:1.6em}
.tb-status.err{color:#991B1B}
.tb-src{font-size:13px;font-weight:700;color:#0059AD;text-decoration:none;white-space:nowrap}
.tb-read{color:var(--muted);font-size:16px;margin:8px 2px 0}
.tb-none{display:none;color:var(--muted);margin:10px 2px 0}
.st tr[hidden]{display:none}
table.st.long td:first-child{position:static}
.tb-msg{display:none}
.tb-how{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin:0;padding:0;list-style:none}
.tb-how li{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px}
.tb-how b{display:block;font-family:var(--display);font-size:1.15rem;margin-bottom:4px}
@media (max-width:760px){.tb-how{grid-template-columns:minmax(0,1fr)}}
"""

# The engine is fetched only when a reader searches or filters. Every message the script shows is read from the page
# (hidden .tb-msg spans), so each language page speaks its own language.
JS = """<script type="module">
const V='%(ver)s';
const $=id=>document.getElementById(id);
const msg=id=>$(id).textContent.trim();
const status=$('tb-status');
let engine=null,busy=null,timer=null;
const TABLES=[
 {t:'fkf',file:'fkf.parquet',key:"CAST(pos AS VARCHAR)",text:"team"},
 {t:'ferwafa',file:'ferwafa.parquet',key:"CAST(pos AS VARCHAR)",text:"team"},
 {t:'rpl',file:'rpl.parquet',key:"CAST(pos AS VARCHAR)",text:"team"},
 {t:'u17m',file:'u17_matches.parquet',key:"id",text:"home||' '||away||' '||stage||' '||coalesce(venue,'')",stage:"stage"},
 {t:'u17g',file:'u17_goals.parquet',key:"match_id||'-'||goal_no",text:"team||' '||coalesce(scorer,'')||' '||minute",
  stage:"(SELECT stage FROM read_parquet('u17_matches.parquet') m WHERE m.id=match_id)"}]
 .filter(x=>document.querySelector('table[data-tb="'+x.t+'"]'));
// The data files live once, in tables/data/; the French, Kiswahili, Portuguese and Croatian copies read them from there.
const DATA=/\/(fr|sw|pt|hr)\/tables\//.test(location.pathname)?'../../tables/data/':'data/';
const q=s=>"'"+String(s).replace(/'/g,"''")+"'";
async function load(){
  if(engine)return engine;
  if(busy)return busy;
  status.className='tb-status';status.textContent=msg('m-loading');
  busy=(async()=>{
    const duckdb=await import('https://cdn.jsdelivr.net/npm/@duckdb/duckdb-wasm@'+V+'/+esm');
    const bundle=await duckdb.selectBundle(duckdb.getJsDelivrBundles());
    const url=URL.createObjectURL(new Blob(['importScripts("'+bundle.mainWorker+'");'],{type:'text/javascript'}));
    const db=new duckdb.AsyncDuckDB(new duckdb.VoidLogger(),new Worker(url));
    await db.instantiate(bundle.mainModule,bundle.pthreadWorker);URL.revokeObjectURL(url);
    // Index loops, not for-of: the language pass swaps that English word, between spaces, inside page scripts.
    for(let i=0;i<TABLES.length;i++){const x=TABLES[i];await db.registerFileURL(x.file,new URL(DATA+x.file,location.href).href,duckdb.DuckDBDataProtocol.HTTP,false)}
    // What each row shows in this page's own language, so a reader can search in French, Kiswahili or Portuguese too.
    const shown=[];
    document.querySelectorAll('table[data-tb] tbody tr').forEach(r=>shown.push({t:r.closest('table').dataset.tb,k:r.dataset.k,s:r.textContent.replace(/\\s+/g,' ').trim()}));
    const c=await db.connect();
    // Plain SQL rows, so the engine needs no add-on download (its JSON reader would fetch one from another host).
    await c.query("CREATE TABLE shown(t VARCHAR,k VARCHAR,s VARCHAR)");
    for(let i=0;i<shown.length;i+=200)await c.query("INSERT INTO shown VALUES "+shown.slice(i,i+200).map(r=>"("+q(r.t)+","+q(r.k)+","+q(r.s)+")").join(","));
    engine=c;return c;})();
  try{return await busy}catch(e){busy=null;status.className='tb-status err';status.textContent=msg('m-failed');throw e}
}
async function run(){
  const term=$('tb-q').value.trim(),stage=$('tb-stage').value;
  if(!term&&!stage){document.querySelectorAll('table[data-tb] tbody tr').forEach(r=>r.hidden=false);
    document.querySelectorAll('.tb-none').forEach(n=>n.style.display='none');status.className='tb-status';status.textContent='';return}
  let c;try{c=await load()}catch(e){return}
  try{await find(c,term,stage)}catch(e){status.className='tb-status err';status.textContent=msg('m-failed')}
}
async function find(c,term,stage){
  const t0=performance.now(),like=q('%%'+term+'%%');let total=0;
  for(let i=0;i<TABLES.length;i++){const x=TABLES[i];
    const conds=[];
    if(term)conds.push("("+x.text+" ILIKE "+like+" OR "+x.key+" IN (SELECT k FROM shown WHERE t="+q(x.t)+" AND s ILIKE "+like+"))");
    if(stage)conds.push(x.stage?x.stage+"="+q(stage):"FALSE");
    const res=await c.query("SELECT "+x.key+" AS k FROM read_parquet('"+x.file+"') WHERE "+conds.join(' AND '));
    const keys=new Set(res.getChild('k').toArray().map(String));total+=keys.size;
    const tb=document.querySelector('table[data-tb="'+x.t+'"]');
    tb.querySelectorAll('tbody tr').forEach(r=>r.hidden=!keys.has(r.dataset.k));
    $('none-'+x.t).style.display=keys.size?'none':'block';
  }
  status.className='tb-status';
  status.textContent=msg('m-found').replace('{n}',total).replace('{ms}',Math.max(1,Math.round(performance.now()-t0)));
}
const go=()=>{clearTimeout(timer);timer=setTimeout(run,250)};
$('tb-q').addEventListener('input',go);$('tb-stage').addEventListener('change',run);
$('tb-q').addEventListener('focus',()=>{load().catch(()=>{})},{once:true});
$('tb-clear').addEventListener('click',()=>{$('tb-q').value='';$('tb-stage').value='';run()});
</script>"""

STAGES = ["Group stage", "Round of 32", "Round of 16", "Quarter-final", "Semi-final", "Third-place match", "Final"]


def _read(root):
    import duckdb
    con = duckdb.connect()
    p = lambda f: str(root / "tables" / "data" / f)
    fkf = con.execute(f"SELECT pos, team, p, w, d, l, gf, ga, gd, pts FROM read_parquet('{p('fkf.parquet')}') ORDER BY pos").fetchall()
    fer = con.execute(f"SELECT pos, team, p, gf, ga, gd, pts FROM read_parquet('{p('ferwafa.parquet')}') ORDER BY pos").fetchall()
    meta = json.loads((root / "tables" / "data" / "meta.json").read_text())
    rpl = (con.execute(f"SELECT pos, team, p, w, d, l, gf, ga, gd, pts FROM read_parquet('{p('rpl.parquet')}') ORDER BY pos").fetchall()
           if "rpl" in meta["leagues"] and (root / "tables" / "data" / "rpl.parquet").exists() else None)
    ms = con.execute(f"SELECT id, match_date, stage, home, away, home_goals, away_goals, pens FROM read_parquet('{p('u17_matches.parquet')}') "
                     "ORDER BY match_date DESC, id").fetchall()
    gs = con.execute(f"SELECT g.match_id, g.goal_no, g.minute, g.team, g.scorer, m.home, m.away, m.match_date FROM read_parquet('{p('u17_goals.parquet')}') g "
                     f"JOIN read_parquet('{p('u17_matches.parquet')}') m ON m.id = g.match_id ORDER BY m.match_date DESC, g.match_id, g.goal_no").fetchall()
    return fkf, fer, rpl, ms, gs, meta


def _head(cols):
    return "".join(f'<th scope="col" data-type="{t}" aria-sort="none"><button type="button">{H.escape(c)}</button></th>' if i else
                   f'<th scope="col">{H.escape(c)}</th>' for i, (c, t) in enumerate(cols))


def _gd(v):
    return f'<span class="{"gd-p" if v > 0 else "gd-n" if v < 0 else ""}">{"+" if v > 0 else ""}{v}</span>'


def _table(tb, cols, rows, cap, long=False):
    """rows: (key, [(sort value, cell html, is_name)])"""
    body = []
    for o, (k, cells) in enumerate(rows):
        tds = "".join((f'<th scope="row" data-v="{H.escape(str(v))}"{" translate=\"no\"" if nm else ""}>{h}</th>' if i == 0 else
                       f'<td data-v="{H.escape(str(v))}"{" translate=\"no\"" if nm else ""}>{h}</td>') for i, (v, h, nm) in enumerate(cells))
        body.append(f'<tr data-o="{o}" data-k="{H.escape(k)}">{tds}</tr>')
    return (f'<div class="st-wrap"><table class="st{" long" if long else ""}" data-sort data-tb="{tb}"><caption class="sr-only">{H.escape(cap)}</caption>'
            f'<thead><tr>{_head(cols)}</tr></thead><tbody>{"".join(body)}</tbody></table></div>')


def _read_at(s):
    t = dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ")
    return f"{t.day}/{t.month}/{t.year}, {t:%H:%M} UTC"


def content(root):
    fkf, fer, rpl, ms, gs, meta = _read(root)
    L = meta["leagues"]
    dm = lambda d: f"{d.day}/{d.month}"
    fkf_rows = [(str(r[0]), [(r[0], str(r[0]), False), (r[1], H.escape(r[1]), True)] + [(v, str(v), False) for v in r[2:8]]
                 + [(r[8], _gd(r[8]), False), (r[9], f"<b>{r[9]}</b>", False)]) for r in fkf]
    fer_rows = [(str(r[0]), [(r[0], str(r[0]), False), (r[1], H.escape(r[1]), True)] + [(v, str(v), False) for v in r[2:5]]
                 + [(r[5], _gd(r[5]), False), (r[6], f"<b>{r[6]}</b>", False)]) for r in fer]
    m_rows = [(r[0], [(r[1].isoformat(), dm(r[1]), False), (STAGES.index(r[2]), H.escape(r[2]), False), (r[3], H.escape(r[3]), False),
                      (f"{r[5]:02d}{r[6]:02d}", f"<b>{r[5]}-{r[6]}</b>", False), (r[4], H.escape(r[4]), False), (r[7] or "", r[7] or "", False)])
              for r in ms]
    g_rows = [(f"{r[0]}-{r[1]}", [(r[7].isoformat() + f"{r[1]:02d}", dm(r[7]), False), (int(re.match(r"\d+", r[2]).group()), H.escape(r[2]), False),
                                  (r[3], H.escape(r[3]), False), (r[4] or "", H.escape(r[4] or ""), True),
                                  (f"{r[5]} {r[6]}", f"{H.escape(r[5])} <span aria-hidden=\"true\">v</span> {H.escape(r[6])}", False)])
              for r in gs]
    T = lambda cols: [(c, "txt" if c in ("Club", "Team", "Stage", "Home", "Away", "Scorer", "Match", "Penalties", "Minute", "Date") else "num") for c in cols]
    fk = _table("fkf", T(["Position", "Club", "Played", "Won", "Drawn", "Lost", "Goals for", "Goals against", "Goal difference", "Points"]),
                fkf_rows, "Kenya, men's top flight, as published by the national federation")
    rp = _table("rpl", T(["Position", "Club", "Played", "Won", "Drawn", "Lost", "Goals for", "Goals against", "Goal difference", "Points"]),
                [(str(r[0]), [(r[0], str(r[0]), False), (r[1], H.escape(r[1]), True)] + [(v, str(v), False) for v in r[2:8]]
                  + [(r[8], _gd(r[8]), False), (r[9], f"<b>{r[9]}</b>", False)]) for r in rpl],
                "Rwanda, men's top flight, as published by the Rwanda Premier League") if rpl else ""
    fe = _table("ferwafa", T(["Position", "Club", "Played", "Goals for", "Goals against", "Goal difference", "Points"]),
                fer_rows, "Rwanda, women's first division, as published by the national federation")
    mt = _table("u17m", T(["Date", "Stage", "Home", "Score", "Away", "Penalties"]), m_rows, "The 104 matches of the FIFA U-17 World Cup Qatar 2026")
    gt = _table("u17g", T(["Date", "Minute", "Team", "Scorer", "Match"]), g_rows, "The 356 goals of the FIFA U-17 World Cup Qatar 2026", long=True)
    stage_opts = '<option value="">All stages</option>' + "".join(f'<option value="{H.escape(s)}">{H.escape(s)}</option>' for s in STAGES)
    none = lambda t: f'<p class="tb-none" id="none-{t}">Nothing in this table matches your search.</p>'
    rpl_sec = f"""
<section class="s" id="rwanda-men"><div class="s-head"><p class="eyebrow">Rwanda · Premier League · men's top flight</p><h2>The table, as the league publishes it</h2>
<p>Tap any column to sort it.</p></div>
{rp}{none('rpl')}
<p class="tb-read">Read on <span translate="no">{_read_at(L['rpl']['pulled_at_utc'])}</span>. <a class="tb-src" href="#src-4">Source 4</a></p>
</section>
""" if rpl else ""
    u = meta["u17"]
    return f"""
<section class="s" id="search"><div class="s-head"><p class="eyebrow">Search the tables</p><h2>Type a club, a country or a player</h2>
<p>The search runs on your own phone or computer. The first search loads the search engine once, up to 8 MB; after that every answer comes back in a moment, even with a weak signal.</p></div>
<form class="tb-search" role="search" onsubmit="return false">
<div class="row"><label for="tb-q">Search every table<input id="tb-q" type="search" autocomplete="off" placeholder="For example Gor Mahia, APR or Senegal"></label>
<label for="tb-stage">U-17 World Cup stage<select id="tb-stage">{stage_opts}</select></label>
<button type="button" id="tb-clear">Show everything</button></div>
<p class="tb-status" id="tb-status" role="status" aria-live="polite"></p>
<span class="tb-msg" id="m-loading">Loading the search engine, a one-off download of up to 8 MB.</span>
<span class="tb-msg" id="m-found">Rows found: {{n}} ({{ms}} ms, on this device).</span>
<span class="tb-msg" id="m-failed">The search could not load on this device. Every table below still shows in full.</span>
</form>
<ul class="tb-how" style="margin-top:14px">
<li><b>Nothing to install</b>Readers open the page; the search runs in their own browser, with no app and no server.</li>
<li><b>Each number has its source</b>Each table names where its numbers come from and when they were read.</li>
<li><b>Reads with no signal</b>All the rows are on the page from the first second; the search only narrows them down.</li>
</ul>
</section>

<section class="s" id="kenya"><div class="s-head"><p class="eyebrow">Kenya · SportPesa League · men's top flight</p><h2>The table, as the federation publishes it</h2>
<p>Tap any column to sort it.</p></div>
{fk}{none('fkf')}
<p class="tb-read">Read on <span translate="no">{_read_at(L['fkf']['pulled_at_utc'])}</span>. <a class="tb-src" href="#src-1">Source 1</a></p>
</section>

<section class="s" id="rwanda"><div class="s-head"><p class="eyebrow">Rwanda · women's first division</p><h2>The table, as the federation publishes it</h2>
<p>This table shows the columns our reader takes from the federation's page: played, goals and points.</p></div>
{fe}{none('ferwafa')}
<p class="tb-read">Read on <span translate="no">{_read_at(L['ferwafa']['pulled_at_utc'])}</span>. <a class="tb-src" href="#src-2">Source 2</a></p>
</section>
{rpl_sec}
<section class="s" id="u17"><div class="s-head"><p class="eyebrow">FIFA U-17 World Cup Qatar 2026</p><h2>All {u['matches']} matches and {u['goals']} goals</h2>
<p>Final scores only. A match settled on penalties shows the shoot-out score in its own column.</p></div>
{mt}{none('u17m')}
<p class="tb-read">From our match reports, 19/11 to 13/12/2026. <a class="tb-src" href="#src-3">Source 3</a></p>
<h3 style="margin-top:22px">All {u['goals']} goals, with minute and scorer</h3>
{gt}{none('u17g')}
<p class="tb-read">From our match reports. <a class="tb-src" href="#src-3">Source 3</a></p>
<div class="st-offer"><div><b>Want this for your tournament?</b><p>Your table and your results on one page that your players, families and scouts can search on their phones.</p></div><a class="btn primary" href="../commission/">Commission a desk</a></div>
</section>"""


def build(root, fonts, emblem, flags):
    import nations, stats
    meta = json.loads((root / "tables" / "data" / "meta.json").read_text())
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
    head = head.replace("</style>", nations.EXTRA_CSS + stats.CSS + stats.PERIOD_CSS + CSS + "</style>", 1)
    L = meta["leagues"]
    men = "rpl" in L and (root / "tables" / "data" / "rpl.parquet").exists()
    nav_rw = ('<a href="#rwanda">Rwanda, women</a><a href="#rwanda-men">Rwanda, men</a>' if men else '<a href="#rwanda">Rwanda</a>')
    src_rpl = (f'<li class="tr" id="src-4">Rwanda Premier League, men\'s top flight table (rwandapremierleague.rw), which the FERWAFA site links to, '
               f'read on <span translate="no">{_read_at(L["rpl"]["pulled_at_utc"])}</span>. A table is used only after it passes its checks: '
               'positions in order, played equals won plus drawn plus lost, goal difference and points in order.</li>\n') if men else ""
    body = f"""
<body>
<header class="bar"><div class="wrap">
  <a class="brand" href="../"><img src="{emblem}" alt="Afritech Sports emblem" width="36" height="39">Tournament Desk</a>
  <nav aria-label="Sections"><a href="#search">Search</a><a href="#kenya">Kenya</a>{nav_rw}<a href="#u17">U-17 World Cup</a><a class="cta" href="../commission/">Commission a desk</a></nav>
</div></header>

<section class="hero" id="top"><div class="wrap">
  <div>
    <p class="eyebrow">Tournament Desk · searchable tables</p>
    <h1>Your table and your results. <em>Searchable on any phone.</em></h1>
    <p class="lead">For tournament organisers: your league table and your match results on one page that players, families and scouts search and filter on their own phones, with no app to install. Shown here with the Kenya and Rwanda league tables and the 104 matches of the FIFA U-17 World Cup Qatar 2026, each number labelled with its source.</p>
    <p style="display:flex;flex-wrap:wrap;gap:10px;margin-top:18px"><a class="btn primary" href="../commission/">Commission a desk for your tournament</a><a class="btn ghost" href="{WA}" target="_blank" rel="noopener">Talk to us</a></p>
  </div>
</div></section>

<main class="wrap">
{content(root)}

<section id="sources"><div class="s"><div class="s-head"><p class="eyebrow">Sources</p><h2>Sources</h2></div>
<ol class="fine">
<li class="tr" id="src-1">Football Kenya Federation, SportPesa League table (footballkenya.org), read by the Afritech league-table reader on <span translate="no">{_read_at(L['fkf']['pulled_at_utc'])}</span>. A table is used only after it passes its checks: positions in order, played equals won plus drawn plus lost, goal difference and points in order.</li>
<li class="tr" id="src-2">Rwanda Football Federation (FERWAFA), women's first division table (ferwafa.rw), read on <span translate="no">{_read_at(L['ferwafa']['pulled_at_utc'])}</span>, with the checks that apply to its columns.</li>
<li class="tr" id="src-3">Afritech Sports desk match reports for the FIFA U-17 World Cup Qatar 2026, built from FIFA's official match reports: final scores, goal minutes and scorers.</li>
{src_rpl}<li class="tr">Search engine: DuckDB-Wasm {DUCKDB_WASM} (MIT licence), loaded from jsDelivr only when you search, with its Parquet reader from extensions.duckdb.org. The data files are Apache Parquet, kept on this desk.</li>
</ol></div></section>
</main>

<footer><div class="wrap">© Afritech Sports Technology and Innovation Group Limited.<br>Independent coverage by Afritech. Not affiliated with or endorsed by FIFA.<br><a href="../">Back to the live desk</a></div></footer>
{stats.SORT_JS}
{JS % {"ver": DUCKDB_WASM}}
</body>
</html>"""
    return {"tables/index.html": head + body}
