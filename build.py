"""Build the public pages: inline fonts, the Afritech emblem and flags so each page is self-contained,
and render the player radars from src/data/qatar-u17-2026-radars.json."""
import base64, pathlib, sys
root = pathlib.Path(__file__).parent
sys.path.insert(0, str(root / "src"))
import radar, sitebar, nations, scouting, i18n, commission, icc, newest

fonts = (root / "src/fonts.css").read_text()
emblem = "data:image/png;base64," + base64.b64encode((root / "src/emblem.png").read_bytes()).decode()
flags = "\n".join(".fl-%s{background-image:url(data:image/png;base64,%s)}" % (f.stem, base64.b64encode(f.read_bytes()).decode())
                  for f in sorted((root / "src/flags").glob("*.png")))
pages = {
    "src/qatar-u17-2026.html": ("qatar-u17-2026/index.html", {}),
    "src/index.html": ("index.html", {}),
    "src/radars.html": ("qatar-u17-2026/radars/index.html", radar.build_content(root)),
}
built = {}
for src, (out, extra) in pages.items():
    html = (root / src).read_text().replace("{{FONTS}}", fonts).replace("{{EMBLEM}}", emblem).replace("{{FLAGS}}", flags)
    for k, v in extra.items():
        html = html.replace(k, v)
    if src == "src/index.html":
        html = newest.posts(html)
    if src == "src/qatar-u17-2026.html":
        nd, sd = scouting.load(root)
        a = html.index('<div class="board">') + len('<div class="board">')
        b = html.index('</div>\n  <p class="fine" style="margin-top:12px"><a class="btn primary" href="radars/"', a)
        html = html[:a] + scouting.board_html(nd, sd) + html[b:]
        html = html.replace('<p class="note">All players on this board are under 18.',
                            '<h3 style="margin-top:22px">Goal involvements so far</h3>' + scouting.peer_svg(nd, sd) + '<p class="note">All players on this board are under 18.', 1)
        html = html.replace("{{RESULTS}}", scouting.results_html(nd, nations.flag) + '<p style="margin-top:14px"><a class="btn primary" href="stats/">Every team in numbers</a></p>')
        import motion as _mo, closing
        # Closing summary (Andrew, 11 and 13 Dec 2026): once the final is played, "Africa at Qatar 2026" follows the
        # results and the hero counter shows Africa's best finish instead of the nations still in.
        done = closing.final(nd) is not None
        html = html.replace("{{AFRICA2026}}", closing.summary_html(nd, sd, nations.flag) if done else "").replace("</style>", closing.CSS + "</style>", 1)
        still = closing.still_done(nd, nations.flag) if done else _mo.still_in(nd["nations"], nations.flag)
        html = html.replace("{{STILLIN}}", still).replace("</style>", _mo.STILL_CSS + closing.STILL_DONE_CSS + "</style>", 1)
        html = html.replace("</style>", scouting.CSS + scouting.RESULTS_CSS + "</style>", 1)
        html = html.replace("</body>", scouting.YT_LOADER + scouting.CARD_JS + "</body>", 1)
    built[out] = sitebar.inject(html, "desk", "desk")
pages_n, _ = nations.build(root, fonts, emblem, flags)
for out, html in pages_n.items():
    built[out] = sitebar.inject(html, "desk", "desk")
# FIFA Intercontinental Cup 2026 desk (Andrew, 8 Dec 2026)
for out, html in icc.build(root, flags, emblem).items():
    built[out] = sitebar.inject(html, "desk", "desk")
# Every team in numbers (Andrew, 13 Dec 2026, Gatekeeper 1D 2D): DuckDB over the match reports, inlined ECharts
import stats
stats_pages, stats_data = stats.build(root, fonts, emblem, flags)
for out, html in stats_pages.items():
    built[out] = sitebar.inject(html, "desk", "desk")
# Searchable tables trial (Andrew, 18 Dec 2026, Gatekeeper 1D 2A 3C 4C 5D): Parquet files read in the browser by DuckDB-Wasm
import tables
for out, html in tables.build(root, fonts, emblem, flags).items():
    built[out] = sitebar.inject(html, "desk", "desk")
for out, html in commission.build(root, fonts, emblem, flags).items():
    html = html.replace('<section class="s" id="get">', stats.preview(*stats_data) + '\n<section class="s" id="get">', 1)
    html = html.replace("</style>", stats.CSS + stats.PERIOD_CSS + "</style>", 1)
    built[out] = sitebar.inject(html, "desk", "desk")
# Key moments (12 Dec 2026): CSS and script only on pages that carry key-moment cards (off until enabled)
import keymoments
built = {k: keymoments.assets(v) for k, v in built.items()}
# Match motion cards (Andrew, 29 Nov 2026): score and key numbers count up once, goals-by-half bars fill.
import motion
built = {k: (v.replace("</style>", motion.CSS + "</style>", 1).replace("</body>", motion.JS + "</body>", 1) if 'class="mo-sc"' in v else v) for k, v in built.items()}
# Findable on Google, unattractive to AI crawlers and copycats (Andrew, 26 Nov 2026): every page asks not to be used for AI.
ROBOTS = '<meta name="robots" content="index,follow,noai,noimageai">'
built = {k: (v if ROBOTS in v else v.replace("</head>", ROBOTS + "</head>", 1)) for k, v in built.items()}
# Desk pages keep readers on the desk (Andrew, 23 Nov 2026, Gatekeeper A3): every outside link becomes plain text;
# the source stays named, the address is not clickable. Contact routes stay live (Andrew, 23 Nov 2026): WhatsApp,
# Afritech's and Andrew's LinkedIn pages, and Afritech Sports' own sites (home site, Player CVs, this desk).
import re as _re
DESK = "https://afritech-advisory.github.io/Afritech-Advisory-afritech-tournament-desk/"
# Afritech's own company-page posts shown under "From our LinkedIn" (Andrew, 15 Dec 2026, Gatekeeper 2C). Only these
# exact posts stay clickable; add a post here only on Andrew's word.
LINKEDIN_POSTS = tuple("https://www.linkedin.com/feed/update/urn:li:ugcPost:" + i + "/" for i in (
    "7529004929907216384", "7534761499165274112", "7537111200720015360", "7536957153824407552"))
def _local(html):
    def sub(m):
        u = m.group(1)
        if u.startswith(("https://wa.me/", DESK, "https://www.linkedin.com/company/afritech-sports-technology-and-innovation-group-limited", "https://www.linkedin.com/in/andrew-r-b1b514", *LINKEDIN_POSTS, "https://afritech-advisory.github.io/", "https://afritechsports.github.io/")):
            return m.group(0)
        return f'<span class="src-ref">{m.group(2)}</span>'
    return _re.sub(r'<a\b[^>]*?href="(https?://[^"]+)"[^>]*>(.*?)</a>', sub, html, flags=_re.S)
built = {k: _local(v) for k, v in built.items()}
# Brand v7 on every desk page (Andrew, 14 Dec 2026, Gatekeeper 1D): navy #041448, blue #006CD2, Montserrat only.
import brand7
_MONT = icc.fonts(root)
built = {k: brand7.apply(v, _MONT) for k, v in built.items()}
# English pages plus French, Kiswahili and Brazilian Portuguese copies under /fr/, /sw/ and /pt/
import runpy; runpy.run_path(str(root / 'src/i18n/make_json.py'))
english, report = i18n.build(root, built)
for out, html in english.items():
    (root / out).parent.mkdir(parents=True, exist_ok=True)
    (root / out).write_text(html)
    print(out, len(html))
# 1. HNL Juniori desk (Andrew, 14 Dec 2026, Gatekeeper 1D 2D 3D 4D): its own site at hnl-juniori/, English at the root and
# Croatian, French, Kiswahili and Brazilian Portuguese at hnl-juniori/<lang>/ (Andrew, 16 Dec 2026: every desk gets equal
# treatment in every language), built from src/data/hnl-juniori-2026-27.json with its own dictionaries; it does not go
# through the four-language pass above. Same bar, robots line and stay-on-the-desk links as every desk page.
import juniori


def _jlang(out):
    out = out.replace("\\", "/")
    return next((c for c in juniori.LANGS[1:] if f"/{c}/" in out), "en")


juniori_pages = juniori.build(root, fonts, DESK)
for out, html in juniori_pages.items():
    html = _local(sitebar.inject(html, "jun", "desk", _jlang(out)))
    html = brand7.apply(html, _MONT)
    html = html if ROBOTS in html else html.replace("</head>", ROBOTS + "</head>", 1)
    (root / out).parent.mkdir(parents=True, exist_ok=True)
    (root / out).write_text(html)
print("juniori pages:", len(juniori_pages), "(" + ", ".join(juniori.NAMES[c] for c in juniori.LANGS) + " complete)")
missing = {k: v for k, v in report.items() if v}
if missing:
    sys.exit("Missing translations (see src/i18n/missing-<lang>.txt): " + ", ".join(f"{k} {v}" for k, v in missing.items()))
# sitemap.xml at the repo root: every page in all four languages, with hreflang alternates
import datetime as _dt
_today = _dt.date.today().isoformat()
_rows = []
for out in sorted(english):
    rel = out[:-len("index.html")] if out.endswith("index.html") else out
    alts = "".join(f'<xhtml:link rel="alternate" hreflang="{hl}" href="{DESK + ("" if c == "en" else c + "/") + rel}"/>' for c, _, hl in i18n.langs(rel))
    for c, _, _ in i18n.langs(rel):
        _rows.append(f'<url><loc>{DESK + ("" if c == "en" else c + "/") + rel}</loc><lastmod>{_today}</lastmod>{alts}</url>')
for out in sorted(k for k in juniori_pages if _jlang(k) == "en"):
    rel = out[len(juniori.SLUG) + 1:-len("index.html")]
    alts = "".join(f'<xhtml:link rel="alternate" hreflang="{juniori.HREFLANG[c]}" href="{DESK + juniori.SLUG + "/" + juniori.pre(c) + rel}"/>' for c in juniori.LANGS)
    for c in juniori.LANGS:
        _rows.append(f'<url><loc>{DESK + juniori.SLUG + "/" + juniori.pre(c) + rel}</loc><lastmod>{_today}</lastmod>{alts}</url>')
(root / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(_rows) + "\n</urlset>\n")
print("translations complete:", ", ".join(report))
# Sources-only check (Andrew, 10 Dec 2026, Gatekeeper 1D): third parties are named only in a Sources section
import subprocess as _sp
if _sp.run([sys.executable, str(root / "tools/source_names_check.py"), str(root)]).returncode:
    sys.exit("Build stopped: a third-party name appears outside a Sources section.")
# Script-string check (10 Dec 2026): a translated message that sits inside a quoted script string must not carry a
# straight apostrophe ("n'est"), or the page's script stops and the clip player breaks. Use the curly ’ instead.
import json as _json
def _js_strings(d):
    for k, v in d.items():
        if isinstance(v, dict):
            yield from _js_strings(v)
        elif len(k) > 1 and k[0] == k[-1] == "'":
            yield v
_bad = [(l, v[:70]) for l in ("fr", "sw", "pt") for v in _js_strings(_json.loads((root / f"src/i18n/{l}.json").read_text()))
        if "'" in v[1:-1]]
if _bad:
    sys.exit("Build stopped: straight apostrophe inside a script string: " + "; ".join(f"{l}: {v}" for l, v in _bad))
print("script-string check passed")
