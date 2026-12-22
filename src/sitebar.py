"""Afritech Sports site bar: one shared header (Home button + menu) for pages outside the home site.
Self-contained (no fonts, images or scripts loaded), so offline match dashboards stay offline-safe."""
H = "https://afritechsports.github.io/"
# Same menu as the home site, the CV Desk and MatchIQ (21 Dec 2026): Home · What we do ▾ · Our desks ▾ · News · About us
LINKS = [("tech", "Sports Technology", H + "technology/"),
         ("adv", "Advisory Services", H + "advisory/"), ("inn", "Innovation", H + "innovation/")]
MORE = [("news", "News", H + "news/"), ("about", "About us", H + "about/")]
TD = "https://afritech-advisory.github.io/Afritech-Advisory-afritech-tournament-desk/"
MIQ = "https://afritech-advisory.github.io/afritech-matchiq/"
CVD = "https://afritech-advisory.github.io/afritech-sports-cv-desk/"
# Every desk, the same list and order on every Afritech site and in every language (Andrew, 16 Dec 2026: "All desks get
# equal treatment across board and should be easy to find"). Same order as the home site's "Our desks" menu.
DESKS = [("icc", "Intercontinental Cup Desk", TD + "intercontinental-cup-2026/"),
         ("desk", "U-17 Tournament Desk", TD),
         ("jun", "1. HNL Juniori Desk", TD + "hnl-juniori/"),
         ("cv", "CV Desk", CVD),
         ("miq", "MatchIQ library", MIQ)]
# Each desk's own address in each language: a reader on a French page goes to the French copy of every desk that has one.
DESK_LANGS = {"icc": ("fr", "sw", "pt"), "desk": ("hr", "fr", "sw", "pt"), "jun": ("hr", "fr", "sw", "pt"), "miq": ("hr", "fr", "sw", "pt"), "cv": ("hr", "fr", "sw", "pt")}


def desk_url(key, lang):
    u = dict((k, u) for k, _, u in DESKS)[key]
    if lang not in DESK_LANGS[key]:
        return u
    if key in ("icc", "desk"):
        return TD + lang + "/" + u[len(TD):]
    if key == "cv":
        return u + lang + ".html"  # the CV Desk's own address per language (21 Dec 2026)
    return u + lang + "/"


CSS = """<style id="afs-bar-css">
/* Afritech brand rule (3 Dec 2026, applied to the desk 14 Dec 2026 by src/brand7.py): navy #041448 + blue #006CD2, Montserrat only; never plain white or black backgrounds; all text AA. Matches afritechsports.github.io (see its CLAUDE.md). Full menu from 1200px, so the longer French and Portuguese labels never spill. */
.afs-bar{background:#0E1B3F;color:#fff;font:600 15px/1.2 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Arial,sans-serif;position:relative;z-index:60}
.afs-bar *{box-sizing:border-box}
.afs-in{max-width:1240px;margin:0 auto;padding:0 14px;display:flex;align-items:center;gap:6px;min-height:52px}
.afs-bar .afs-brand{display:flex;color:#fff;font-weight:800;margin-right:auto;flex-direction:column;align-items:flex-start;justify-content:center}
.afs-brand{color:#fff;text-decoration:none;font-weight:800;font-size:17px;letter-spacing:.3px;margin-right:10px;white-space:nowrap}
.afs-brand small{display:block;font-size:10px;font-weight:700;letter-spacing:1.4px;opacity:.7;text-transform:uppercase}
.afs-bar a,.afs-bar summary{color:#EEF1F7;text-decoration:none;padding:10px 9px;border-radius:8px;cursor:pointer;white-space:nowrap;display:inline-flex;align-items:center;min-height:44px}
.afs-bar a:hover,.afs-bar summary:hover{background:#1B2C55;color:#fff}
.afs-bar a.on{box-shadow:inset 0 -3px 0 #7FD39B;color:#fff;border-radius:0}
.afs-bar summary{list-style:none}.afs-bar summary::-webkit-details-marker{display:none}
.afs-links{display:none;align-items:center;gap:2px;flex:1}
.afs-links summary:after{content:" \\25BE";white-space:pre}
.afs-bar a.afs-talk{background:#16843D;color:#fff;font-weight:700;padding:10px 14px;margin-left:auto}
.afs-bar a.afs-talk:hover{background:#106A30}
.afs-dd{position:relative}
.afs-list{position:absolute;top:100%;left:0;min-width:240px;background:#0E1B3F;border-radius:0 0 12px 12px;padding:6px;box-shadow:0 14px 30px rgba(10,22,56,.45);display:flex;flex-direction:column}
.afs-list a{border-radius:8px}
.afs-list .afs-talk{margin:8px 4px 4px;justify-content:center}
.afs-lab{color:#7FD39B;font-size:11px;font-weight:800;letter-spacing:1.3px;text-transform:uppercase;padding:12px 10px 4px;border-top:1px solid rgba(255,255,255,.12);margin-top:6px}
.afs-mob{display:flex;align-items:center;margin-left:auto;gap:4px}
.afs-bar a.afs-home{font-weight:700;color:#fff}
.afs-mob a.afs-home{border:1px solid rgba(255,255,255,.28)}
.afs-mob .afs-list{left:auto;right:0}
@media (min-width:1200px){.afs-links{display:flex}.afs-mob{display:none}}
@media (max-width:1199px){.afs-bar a.afs-talk{white-space:normal;text-align:center;line-height:1.15;padding:8px 10px;max-width:58%}.afs-brand small{display:none}.afs-brand{margin-right:0;font-size:16px}.afs-in{padding:0 8px}}
@media print{.afs-bar{display:none}}
/* brand fixes v6 (29 Nov 2026): green highlight words on navy use the AA-safe soft green; buttons in one list share one width on phones; loss badges use an AA red */
.hero h1 em,.hero h2 em{color:#7FD39B}
@media (max-width:640px){.btns{flex-direction:column;align-items:stretch}.btns>a,.btns>button{width:100%;justify-content:center;text-align:center}}
.res.L{color:#B91C1C}
/* chart comparison line v7 (30 Nov 2026): the dashed average on every radar is navy on light tints and pale blue-grey on navy, so it never blends into the green player shape */
:root{--cmp:#1B2C55}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--cmp:#C9D4E5}}
:root[data-theme="dark"]{--cmp:#C9D4E5}
/* type scale v6 (29 Nov 2026), same as the home site: body text 17px with 1.65 line height on every width, secondary notes 16px, short labels 13px. Body text is never under 16px on a phone. */
html body :is(p,li,dd,blockquote){font-size:17px!important;line-height:1.65!important}
html body td{font-size:16px!important;line-height:1.5!important}
html body :is(p,li,dd,td) :is(a,span,em,strong,b,i):not(.badge):not(.src-ref):not(.chip):not(.pill):not(.tag){font-size:inherit!important}
html body :is(.fine,.note,.cap,.how,.howto,.when,.watch,.scout,.u,.d){font-size:16px!important;line-height:1.55!important}
html body :is(.kpi,.fact,.stat,.tile) > :is(span,small,p):not(.kv):not(.L), html body .kn div > span{font-size:16px!important;line-height:1.4!important}
@media (max-width:640px){html body .kn{grid-template-columns:1fr!important}html body .kn div{display:flex;align-items:baseline;gap:12px}html body .kn b{flex:0 0 auto}}
html body :is(.eyebrow,.badge,.src-ref,.swipe,.comp,.kicker,.lbl,.label,.tag,.chip,.pill){font-size:13px!important;line-height:1.35!important}
/* menu bar on laptops v8 (Andrew, 16 Dec 2026: "the desktop has no menu bar at all"): the full bar shows from 900px, compact up to 1239px, so a laptop with display scaling or a half-width window still gets the menu bar in every language */
@media (min-width:900px){.afs-links{display:flex}.afs-mob{display:none}}
@media (min-width:900px) and (max-width:1239px){.afs-bar{font-size:13.5px}.afs-bar a,.afs-bar summary{padding:10px 6px}.afs-brand small{display:none}.afs-bar .afs-brand{font-size:16px;margin-right:6px}.afs-in{padding:0 8px;gap:2px}.afs-bar a.afs-talk{white-space:nowrap;max-width:none;padding:8px 10px}}
</style>"""

WA = "https://wa.me/qr/JU7PO5B5ADCOI1"

HR = {"What we do": "Što radimo", "News": "Novosti", "About us": "O nama", "Home": "Početna", "Sports Technology": "Sportska tehnologija", "Advisory Services": "Savjetodavne usluge",
      "Innovation": "Inovacije", "Our desks": "Naši deskovi", "Intercontinental Cup Desk": "Desk Interkontinentalnog kupa",
      "MatchIQ library": "MatchIQ knjižnica", "1. HNL Juniori Desk": "1. HNL Juniori desk", "U-17 Tournament Desk": "Turnirski desk U-17",
      "CV Desk": "CV desk", "Talk to us": "Razgovarajmo", "Talk to us on WhatsApp": "Javite nam se na WhatsApp",
      "Technology and Innovation Group": "Technology and Innovation Group", "Menu": "Izbornik"}
FR = {"What we do": "Ce que nous faisons", "News": "Actualités", "About us": "À propos", "Home": "Accueil", "Sports Technology": "Technologie sportive", "Advisory Services": "Services de conseil",
      "Innovation": "Innovation", "Our desks": "Nos pôles d'analyse", "Intercontinental Cup Desk": "Desk Coupe intercontinentale",
      "MatchIQ library": "Bibliothèque MatchIQ", "1. HNL Juniori Desk": "Desk 1. HNL Juniori", "U-17 Tournament Desk": "Desk Tournoi U-17",
      "CV Desk": "Bureau CV", "Talk to us": "Parlez-nous", "Talk to us on WhatsApp": "Parlez-nous sur WhatsApp",
      "Technology and Innovation Group": "Technology and Innovation Group", "Menu": "Menu"}
SW = {"What we do": "Tunachofanya", "News": "Habari", "About us": "Kuhusu sisi", "Home": "Nyumbani", "Sports Technology": "Teknolojia ya Michezo", "Advisory Services": "Huduma za Ushauri",
      "Innovation": "Ubunifu", "Our desks": "Madawati yetu", "Intercontinental Cup Desk": "Dawati la Kombe la Intercontinental",
      "MatchIQ library": "Maktaba ya MatchIQ", "1. HNL Juniori Desk": "Dawati la 1. HNL Juniori", "U-17 Tournament Desk": "Dawati la Mashindano U-17",
      "CV Desk": "Dawati la CV", "Talk to us": "Ongea nasi", "Talk to us on WhatsApp": "Ongea nasi kwenye WhatsApp",
      "Technology and Innovation Group": "Technology and Innovation Group", "Menu": "Menyu"}
PT = {"What we do": "O que fazemos", "News": "Notícias", "About us": "Sobre nós", "Home": "Início", "Sports Technology": "Tecnologia Esportiva", "Advisory Services": "Consultoria",
      "Innovation": "Inovação", "Our desks": "Nossas centrais de análise", "Intercontinental Cup Desk": "Central da Copa Intercontinental",
      "MatchIQ library": "Biblioteca MatchIQ", "1. HNL Juniori Desk": "Central da 1. HNL Juniori", "U-17 Tournament Desk": "Central de Análise do Mundial Sub-17",
      "CV Desk": "Central de CV", "Talk to us": "Fale com a gente", "Talk to us on WhatsApp": "Fale com a gente no WhatsApp",
      "Technology and Innovation Group": "Technology and Innovation Group", "Menu": "Menu"}
WORDS = {"hr": HR, "fr": FR, "sw": SW, "pt": PT}


def bar_lang(active="", src="site", lang="en"):
    """The bar in the page's language (Croatian from 16 Dec 2026, Gatekeeper 2C; French, Kiswahili and Portuguese the
    same day). Home-site links go to that language's address of each page (afritechsports.github.io/technology/fr.html
    and so on) and every desk link goes to that desk's copy in the same language where it has one."""
    import re
    b = bar(active, src)
    if lang == "en":
        return b
    for en, tr in sorted(WORDS[lang].items(), key=lambda kv: -len(kv[0])):
        b = re.sub(r'>(&#8962; |&#9776; )?' + re.escape(en) + r'<', lambda m: '>' + (m.group(1) or '') + tr + '<', b)
    b = re.sub(r'href="' + re.escape(H) + r'(technology/|advisory/|innovation/|news/|about/)?"', lambda m: f'href="{H}{m.group(1) or ""}{lang}.html"', b)
    for k, _, u in DESKS:
        b = b.replace(f'href="{u}"', f'href="{desk_url(k, lang)}"')
    return b.replace('aria-label="Afritech Sports"', f'aria-label="Afritech Sports" lang="{lang}"', 1)


def bar_hr(active="", src="site"):
    return bar_lang(active, src, "hr")


def bar(active="", src="site"):
    # Desk pages keep the full bar (Home, Menu, sections, Our desks): these are Afritech Sports' own sites, which stay
    # live under the contact-routes rule (Andrew, 23 Nov 2026). "Talk to us" on desk pages goes straight to WhatsApp.
    talk = WA if src == "desk" else H + "?src=" + src + "#talk"
    prim = "".join(f'<a href="{u}"{" class=on aria-current=page" if k == active else ""}>{t}</a>' for k, t, u in LINKS)
    more = "".join(f'<a href="{u}">{t}</a>' for k, t, u in MORE)
    desks = "".join(f'<a href="{u}"{" class=on aria-current=page" if k == active else ""}>{t}</a>' for k, t, u in DESKS)
    js = ("<script>(function(){document.addEventListener('click',function(e){document.querySelectorAll('.afs-bar details[open]')"
          ".forEach(function(d){if(!d.contains(e.target))d.open=false})})})();</script>")
    return (f'<!-- afs-bar:start -->{CSS}<nav class="afs-bar" aria-label="Afritech Sports"><div class="afs-in">'
            f'<a class="afs-brand" href="{H}">Afritech Sports<small>Technology and Innovation Group</small></a>'
            f'<div class="afs-links"><a class="afs-home" href="{H}">Home</a>'
            f'<details class="afs-dd"><summary>What we do</summary><div class="afs-list">{prim}</div></details>'
            f'<details class="afs-dd"><summary>Our desks</summary><div class="afs-list">{desks}</div></details>{more}'
            f'<a class="afs-talk" href="{talk}">Talk to us</a></div>'
            f'<div class="afs-mob"><a class="afs-home" href="{H}">&#8962; Home</a><details class="afs-dd"><summary>&#9776; Menu</summary><div class="afs-list">'
            f'<a href="{H}">Home</a><span class="afs-lab">What we do</span>{prim}<span class="afs-lab">Our desks</span>{desks}<span class="afs-lab">Afritech Sports</span>{more}'
            f'<a class="afs-talk" href="{talk}">Talk to us on WhatsApp</a></div></details></div>'
            f'</div></nav>{js}<!-- afs-bar:end -->')

def inject(html, active, src, lang="en"):
    import re
    html = re.sub(r"<!-- afs-bar:start -->.*?<!-- afs-bar:end -->", "", html, flags=re.S)
    i = html.index("<body"); j = html.index(">", i) + 1
    return html[:j] + bar_lang(active, src, lang) + html[j:]
