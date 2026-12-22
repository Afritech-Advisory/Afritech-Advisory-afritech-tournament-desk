"""Translate the built English desk pages into French, Kiswahili and Brazilian Portuguese.

Every visible text, the page title, descriptions and accessibility labels are looked up by their exact
English text in src/i18n/<lang>.json. A missing translation stops the build and is listed in
src/i18n/missing-<lang>.txt, so no English slips onto a translated page. Article titles in the sources
list stay in their original language. Pages are written under /fr/, /sw/ and /pt/ with the same paths."""
import json, re, pathlib
from bs4 import BeautifulSoup, NavigableString, Comment
from bs4.element import PreformattedString
import i18n_rules

NAMES = set()  # player, scorer, coach and club names, kept as written


def lookup(k, lang, d):
    if not needs(k):
        return k
    if k in d:
        return d[k]
    if lang == "hr":  # no phrase rules: every Croatian text is written out in hr.json
        return k if k in NAMES or re.fullmatch(r"[A-Z]{3}|[\w.+-]+@[\w.-]+", k) else None
    sub = lambda x: lookup(x, lang, d)
    return i18n_rules.rule(lang, k, NAMES, sub)

BASE = "https://afritech-advisory.github.io/Afritech-Advisory-afritech-tournament-desk/"
HOME = "https://afritechsports.github.io/"
LABEL = {"en": "Language", "fr": "Langue", "sw": "Lugha", "pt": "Idioma", "hr": "Jezik"}
LANGS = [("en", "English", "en"), ("fr", "Français", "fr"), ("sw", "Kiswahili", "sw"), ("pt", "Português", "pt-BR")]
# Croatian (Andrew, 21 Dec 2026, "selling pages first"): these pages only, under /hr/, from src/i18n/hr.json (edited by hand,
# not written by make_json.py). A link to a page with no Croatian copy yet opens the English one. The 1. HNL Juniori desk has
# its own Croatian pages. To add a page: put its path here and its texts in hr.json; the build stops on a missing text.
HR_PAGES = {"index.html", "commission/index.html", "tables/index.html"}
HR_LANG = ("hr", "Hrvatski", "hr")
ATTRS = ("alt", "title", "aria-label", "placeholder")
META = {("name", "description"), ("property", "og:title"), ("property", "og:description"), ("name", "twitter:title"), ("name", "twitter:description")}
LETTER = re.compile(r"[A-Za-zÀ-ÿ]{2,}")
SWITCH_CSS = """<style id="afs-lang-css">.afs-lang{background:#041448;font:600 13px/1 'Montserrat',-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Arial,sans-serif;text-align:center;padding:6px 8px}
.afs-lang a{color:#C9D6E6;text-decoration:none;padding:6px 8px;border-radius:6px;display:inline-block}.afs-lang a.on{background:#7DB8F2;color:#041448}</style>"""


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def needs(s):
    return bool(LETTER.search(s))


def skip_node(node):
    for p in node.parents:
        if p.name == "li" and "tr" in (p.get("class") or []):
            return False  # a Sources line written by the desk itself is translated (10 Dec 2026)
        if p.name in ("script", "style"):
            return True
        if p.get("translate") == "no":
            return True
        if p.name == "details" and "src" in (p.get("class") or []) and node.parent.name != "summary":
            return True
    return False


def keys(html):
    """All English strings on a page that need a translation."""
    soup = BeautifulSoup(html, "html.parser")
    out = []
    for s in soup.find_all(string=True):
        if isinstance(s, PreformattedString) or skip_node(s):
            continue
        t = norm(s)
        if t and needs(t):
            out.append(t)
    for el in soup.find_all(True):
        if any(p.get("translate") == "no" for p in [el] + list(el.parents)):
            continue
        for a in ATTRS:
            if el.has_attr(a) and needs(el[a]):
                out.append(norm(el[a]))
        if el.name == "meta":
            for k, v in META:
                if el.get(k) == v and el.get("content") and needs(el["content"]):
                    out.append(norm(el["content"]))
    return out


def langs(rel):
    """The languages this page exists in."""
    out = rel + "index.html" if rel == "" or rel.endswith("/") else rel
    return LANGS + ([HR_LANG] if out in HR_PAGES else [])


def switcher(rel, lang):
    links = []
    for code, name, _ in langs(rel):
        href = BASE + ("" if code == "en" else code + "/") + rel
        links.append(f'<a href="{href}" hreflang="{code}"{" class=on" if code == lang else ""}>{name}</a>')
    return f'<!-- afs-lang:start -->{SWITCH_CSS}<nav class="afs-lang" aria-label="' + LABEL[lang] + '">' + "".join(links) + "</nav><!-- afs-lang:end -->"


def alternates(rel):
    return "".join(f'<link rel="alternate" hreflang="{hl}" href="{BASE + ("" if c == "en" else c + "/") + rel}">' for c, _, hl in langs(rel)) + f'<link rel="alternate" hreflang="x-default" href="{BASE + rel}">'


def add_switch(html, rel, lang):
    """Language bar right after the Afritech Sports site bar, and hreflang links in the head."""
    html = re.sub(r"<!-- afs-lang:start -->.*?<!-- afs-lang:end -->", "", html, flags=re.S)
    html = re.sub(r'<link rel="alternate" hreflang=[^>]*>', "", html)
    html = html.replace("</head>", alternates(rel) + "</head>", 1)
    i = html.find("<!-- afs-bar:end -->")
    if i < 0:
        i = html.index(">", html.index("<body")) + 1
    else:
        i += len("<!-- afs-bar:end -->")
    return html[:i] + switcher(rel, lang) + html[i:]


def translate(html, rel, lang, d, missing):
    soup = BeautifulSoup(html, "html.parser")
    def tr(t):
        k = norm(t)
        r = lookup(k, lang, d)
        if r is not None:
            return r
        missing.add(k)
        return t
    for s in soup.find_all(string=True):
        if isinstance(s, PreformattedString) or skip_node(s):
            continue
        t = norm(s)
        if t and needs(t):
            lead = s[: len(s) - len(s.lstrip())]
            trail = s[len(s.rstrip()):]
            s.replace_with(NavigableString(lead + tr(t) + trail))
    for el in soup.find_all(True):
        if any(p.get("translate") == "no" for p in [el] + list(el.parents)):
            continue
        for a in ATTRS:
            if el.has_attr(a) and needs(el[a]):
                el[a] = tr(el[a])
        if el.name == "meta":
            for k, v in META:
                if el.get(k) == v and el.get("content") and needs(el["content"]):
                    el["content"] = tr(el["content"])
        if el.name == "a" and el.get("href", "").startswith(HOME):
            h = el["href"]
            el["href"] = h + ("&" if "?" in h else "?") + "lang=" + lang if "lang=" not in h else h
    for sc in soup.find_all("script"):
        txt = sc.string
        if txt:
            for en_s, t in d.get("__js__", {}).items():
                txt = txt.replace(en_s, t)
            sc.string = txt
    out = str(soup)
    hl = dict((c, h) for c, _, h in LANGS + [HR_LANG])[lang]
    out = re.sub(r'<html lang="[^"]*"', f'<html lang="{hl}"', out, 1)
    # canonical, og:url and the desk's own links point at this language's copy
    out = out.replace(BASE + rel + '"', BASE + lang + "/" + rel + '"')
    out = out.replace('href="' + BASE + '"', 'href="' + BASE + lang + '/"')
    return out


def sw_label_first(html):
    """Kiswahili number tiles read label first, then the value: "Pointi: 3" (Andrew, 23 Nov 2026, Gatekeeper B2)."""
    def sub(m):
        lab = m.group(4)
        lab = lab[:1].upper() + lab[1:]
        return f'{m.group(1)}<span>{lab}:</span><b{m.group(2)}>{m.group(3)}</b></div>'
    return re.sub(r'(<div(?: class="kpi")?>)<b((?: class="num")?)>([^<]*)</b><span>([^<]*)</span></div>', sub, html)


def bar_active(html):
    """Which item the English page's shared bar marks as the current page."""
    import sitebar
    m = re.search(r'<a href="([^"]+)" class=on aria-current=page>', html)
    if not m:
        return ""
    for k, _, u in sitebar.LINKS + sitebar.DESKS:
        if u == m.group(1):
            return k
    return ""


def lang_links(html, lang, rels):
    """Every link to another desk page goes to that page's copy in the same language (Andrew, 16 Dec 2026: all desks
    equal and easy to find in every language). The Juniori desk keeps its own language folders (hnl-juniori/fr/)."""
    def sub(m):
        path = m.group(1)
        if path.startswith("hnl-juniori/"):
            rest = path[len("hnl-juniori/"):]
            if rest.split("/")[0] in ("hr", "fr", "sw", "pt"):
                return m.group(0)
            return 'href="' + BASE + "hnl-juniori/" + lang + "/" + rest
        if path.split("/")[0] in ("fr", "sw", "pt", "hr", "app"):
            return m.group(0)
        if path.split("#")[0] in rels:
            return 'href="' + BASE + lang + "/" + path
        return m.group(0)
    html = re.sub(r'href="' + re.escape(BASE) + r'([^"]*)', sub, html)
    # Relative links to the Juniori desk ("hnl-juniori/", "../hnl-juniori/") would land in fr/hnl-juniori/, which does
    # not exist: send them to the desk's own copy in this language.
    return re.sub(r'href="(?:\.\./)*hnl-juniori/([^"]*)', lambda m: 'href="' + BASE + "hnl-juniori/" + lang + "/" + m.group(1), html)


def english_links(html, out):
    """On a Croatian page, relative links to pages and files without a Croatian copy get their full address."""
    import posixpath
    here = posixpath.dirname(out)
    def sub(m):
        u = m.group(2)
        if re.match(r"(https?:|mailto:|tel:|#|data:|javascript:|\{)", u) or not u:
            return m.group(0)
        path, sep, rest = re.match(r"([^?#]*)([?#]?)(.*)", u, re.S).groups()
        t = posixpath.normpath(posixpath.join(here, path or "."))
        t = "" if t == "." else t + ("/" if path.endswith("/") else "")
        return f'{m.group(1)}"{BASE}{t}{sep}{rest}"'
    return re.sub(r'((?<![\w-])(?:href|src|poster)=)"([^"]*)"', sub, html)


def build(root, pages):
    """pages: {relative output path: English html}. Writes translated copies and returns English pages with the switcher."""
    report = {}
    for f in ("scouting", "nations", "results"):
        data = json.loads((root / f"src/data/qatar-u17-2026-{f}.json").read_text())
        for p in data.get("players", []):
            NAMES.update(x for x in (p["name"], p.get("club")) if x)
        for n in data.get("nations", []):
            NAMES.add(n["coach"])
            for m in n["matches"]:
                NAMES.update(g["who"] for g in m.get("goals", []))
        for m in data.get("matches", []):
            NAMES.update(g["who"] for g in m.get("goals", []))
    import icc
    NAMES.update(icc.names(root))
    NAMES.update({"Afritech Sports", "Afritech Tournament Desk", "Afritech Sports Technology and Innovation Group Limited", "WhatsApp", "html", "Olympique de Marseille", "Zamalek", "Black Bulls", "Costa do Sol", "Sydney FC"})
    rels = {(o[:-len("index.html")] if o.endswith("index.html") else o) for o in pages}
    all_pages, all_rels = pages, rels
    for code, _, _ in LANGS[1:] + [HR_LANG]:
        pages = {o: h for o, h in all_pages.items() if o in HR_PAGES} if code == "hr" else all_pages
        rels = {o[:-len("index.html")] for o in HR_PAGES} if code == "hr" else all_rels
        f = root / "src/i18n" / f"{code}.json"
        d = json.loads(f.read_text()) if f.exists() else {}
        missing = set()
        for out, html in pages.items():
            rel = out[:-len("index.html")] if out.endswith("index.html") else out
            t = translate(html, rel, code, d, missing)
            # the shared bar in this language, with every desk and home-site link going to this language's copy
            import sitebar
            if "<!-- afs-bar:start -->" in t:
                t = re.sub(r"<!-- afs-bar:start -->.*?<!-- afs-bar:end -->", lambda _: sitebar.bar_lang(bar_active(html), "desk", code), t, count=1, flags=re.S)
            if code == "hr":
                t = english_links(t, out)
            t = lang_links(t, code, rels)
            t = add_switch(t, rel, code)
            if code == "sw":
                t = sw_label_first(t)
            # Analysis films: each language page names its own film and poster in the HTML (the page script also sets them).
            t = re.sub(r'<video class="film"[^>]*>', lambda m: re.sub(r'-en\.(mp4|jpg)', rf'-{code}.\1', m.group(0)), t)
            # brand v7 again: the bar put in above carries its own colours, so without this the French, Kiswahili,
            # Portuguese and Croatian pages kept the old green and navy (21 Dec 2026)
            import brand7, icc
            t = brand7.apply(t, icc.fonts(root))
            p = root / code / out
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(t)
        mf = root / "src/i18n" / f"missing-{code}.txt"
        if missing:
            mf.write_text("\n".join(sorted(missing)) + "\n")
        elif mf.exists():
            mf.unlink()
        report[code] = len(missing)
    english = {}
    for out, html in all_pages.items():
        rel = out[:-len("index.html")] if out.endswith("index.html") else out
        english[out] = add_switch(html, rel, "en")
    return english, report
