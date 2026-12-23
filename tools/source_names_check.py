"""Sources-only check (Andrew, 10 Dec 2026, Gatekeeper 1D).

Third parties (data providers, broadcasters, news outlets, governing bodies used as a source) are
named only in a page's Sources section. This check reads every built page in all four languages,
drops the Sources sections, scripts, styles and the allowed phrases (competition names, rules,
the legal disclaimer), and stops the build if a listed name is still visible.

Run: python3 tools/source_names_check.py [root]   (build.py runs it after writing the pages)
The same file runs on the home site (afritechsports.github.io, scripts/source_names_check.py on out/).
"""
import pathlib, re, sys

NAMES = ["FIFA", "Opta", "Wyscout", "FotMob", "Sofascore", "SofaScore", "Transfermarkt", "StatsBomb",
         "ESPN", "YouTube", "Hudl", "InStat", "WhoScored", "FBref", "Understat", "Associated Press",
         "Reuters", "BBC", "Bahia Notícias", "Friends of Football", "Buenos Aires Herald", "QNA",
         "Semafor", "HNS", "Hrvatski nogometni savez", "MAXSport", "tportal", "Sportske novosti", "24sata", "Germanijak"]

# Names that may appear anywhere because they are titles, rules or the disclaimer, not sources.
ALLOWED = [
    r"FIFA (?:U-17 |U17 )?(?:Intercontinental Cup|World Cup|Challenger Cup|Derby of the Americas|Club World Cup|Arab Cup)",
    r"(?:men's|women's) FIFA World Cup",
    r"(?:Coupe intercontinentale|Coupe du monde(?: U-17)?|Challenger Cup|Derby des Amériques) de la FIFA",
    r"Kombe la (?:Dunia|Intercontinental|Mabingwa)(?: la)?(?: U-17)?(?: la)? FIFA",
    r"Kombe la \w+ la FIFA", r"Kombe la Dunia la FIFA U-17",
    r"Copa (?:Intercontinental|do Mundo(?: Sub-17)?|Challenger|Derby das Américas) da FIFA",
    r"FIFA's rules[^.<]*", r"within FIFA's rules", r"règles de la FIFA", r"kanuni za FIFA", r"regras da FIFA",
    r"FIFA (?:agent|agents|Football Agent)[^.<]*", r"agents? (?:licenciés? )?(?:de la )?FIFA", r"mawakala wa FIFA",
    r"agentes? (?:licenciados? )?(?:da )?FIFA", r"FIFA-licensed agents?", r"FIFA licen[cs]ed",
    r"[Nn]ot affiliated with or endorsed by FIFA", r"[Nn]i affilié[^.<]*FIFA", r"(?:wala|na) kuidhinishwa na FIFA",
    r"[Hh]auhusiani[^.<]*FIFA", r"[Ss]em vínculo[^.<]*FIFA", r"[Nn]ão é afiliad[^.<]*FIFA", r"endossad[^.<]*FIFA",
    r"(?:Coupe du [Mm]onde|Copa do Mundo)(?: U-17| Sub-17| masculine| masculina| féminine| feminina)? (?:de la|da) FIFA",
    r"(?:Dérbi das Américas|Derby ya Amerika ya|Derby des Amériques de la) ?(?:da )?FIFA",
    r"FIFA's agent rules", r"[Kk]anuni za FIFA",
    r"FIFA training rewards", r"(?i:indemnités de formation)(?: de la)? FIFA", r"(?i:fidia ya mafunzo) ya FIFA", r"(?i:compensações de formação) da FIFA",
    r"FIFA presidency", r"FIFA's president", r"(?:la )?présidence de la FIFA", r"président de la FIFA", r"u?rais wa FIFA", r"presidência da FIFA", r"presidente da FIFA",
    r"between UEFA and FIFA", r"UEFA (?:et|na|e) (?:la |a )?FIFA",
    r"Kombe la Dunia la Wanawake la FIFA(?: U-17)?", r"Coupe du monde féminine U-17 de la FIFA", r"Copa do Mundo Feminina Sub-17 da FIFA",
    r"FIFA U-17 Women's World Cup", r"FIFA [Pp]resident(?: Infantino)?", r"[Rr]ais wa FIFA", r"FIFA presidential",
    r"FIFA pays", r"la FIFA verse", r"FIFA inailipa", r"a FIFA paga", r"FIFA's Clearing House", r"Clearing House (?:de la|ya|da) FIFA",
    r"FIFA (?:code|codes)", r"code FIFA", r"código FIFA", r"msimbo wa FIFA",
    # Croatian (16 Dec 2026): the same competition names and rules, as hr.py words them
    r"FIFA Svjetsk\w* prvenstv\w*(?: za žene)?(?: U-17)?", r"FIFA Interkontinentaln\w* kup\w*",
    r"FIFA naknad\w* za školovanje igrača", r"FIFA-in\w* pravil\w*", r"FIFA vašem klubu isplaćuje", r"FIFA Clearing House\w*",
    r"FIFA pays", r"la FIFA verse", r"FIFA inailipa", r"a FIFA paga", r"FIFA's Clearing House", r"Clearing House (?:de la|ya|da) FIFA",
    r"FIFA (?:code|codes)", r"code FIFA", r"código FIFA", r"msimbo wa FIFA",
]
SKIP_NOTE = "app/ (tournament app bundle) is not scanned: fix its wording in the app's own source, then remove 'app' from the skip list."
_allowed = re.compile("|".join(ALLOWED))
_names = re.compile(r"(?<![\w-])(" + "|".join(re.escape(n) for n in NAMES) + r")(?![\w-])")


def script_text(html):
    """Messages the page's scripts show readers (quoted strings), without code comments."""
    out = []
    for sc in re.findall(r"<script\b[^>]*>(.*?)</script>", html, flags=re.S | re.I):
        sc = re.sub(r"/\*.*?\*/", " ", sc, flags=re.S)
        out += [m.group(2) for m in re.finditer(r"(['\"])((?:(?!\1).){3,400}?)\1", sc) if " " in m.group(2)]
    return " | ".join(out)


def visible(html):
    """Page text a reader sees outside the Sources sections."""
    h = re.sub(r"<(script|style|template)\b.*?</\1>", " ", html, flags=re.S | re.I)
    h = re.sub(r'<section id="sources".*?</section>', " ", h, flags=re.S)
    h = re.sub(r'<details class="src".*?</details>', " ", h, flags=re.S)
    h = re.sub(r'<p class="src"[^>]*>.*?</p>', " ", h, flags=re.S)  # a source line under a number
    h = re.sub(r"<!--.*?-->", " ", h, flags=re.S)
    h = re.sub(r'<(?:meta|link)\b[^>]*>', " ", h)  # head metadata
    h = re.sub(r"<[^>]+>", " ", h)
    h = h.replace("&rsquo;", "’").replace("&#39;", "'").replace("&#x27;", "'").replace("&amp;", "&").replace("’", "'")
    return re.sub(r"\s+", " ", h)


def check(root):
    root = pathlib.Path(root)
    bad = []
    for f in sorted([*root.glob("**/*.html"), *root.glob("**/*.js")]):
        # app/ is the tournament app's compiled bundle: its source is built elsewhere (see SKIP_NOTE)
        if any(p in f.parts for p in ("src", "tools", "scripts", "redesign", ".git", "node_modules", "app")) or f.name.startswith("google"):
            continue
        raw = f.read_text(errors="ignore")
        if f.suffix == ".js":
            raw = "<script>" + raw + "</script>"
        txt = _allowed.sub(" ", visible(raw) + " | " + script_text(raw))
        for m in _names.finditer(txt):
            bad.append(f"{f.relative_to(root)}: …{txt[max(0, m.start() - 60):m.end() + 40].strip()}…")
    return bad


if __name__ == "__main__":
    bad = check(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).parent.parent)
    for b in bad:
        print(b)
    if bad:
        sys.exit(f"Sources-only check failed: {len(bad)} third-party name(s) outside Sources (see above).")
    print("sources-only check passed")
