"""French, Kiswahili and Brazilian Portuguese for the radar read lines.

radar.py writes one line per card from that player's or team's own numbers ("Strongest area, output:
6 goals in 4 matches for Spain, 5 of them against Fiji."), so the lines cannot sit in the word-for-word
dictionary. Each English pattern below is parsed back into its numbers, countries and minutes and
rewritten in the reader's language. A line no pattern covers returns None, and the build then stops
and lists it, so no English reaches a translated page."""
import re

M = r"(\d+(?:\+\d+)?)"  # a minute, e.g. 81 or 90+3


def split_list(s):
    parts = s.split(", ")
    last = parts.pop().split(" and ")
    return parts + last


def join(items, lang):
    word = {"fr": "et", "sw": "na", "pt": "e"}[lang]
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + f" {word} " + items[-1]


class L:
    """One language: country forms, plurals and the phrases."""

    def __init__(self, lang, C, le, o, do, du):
        self.lang, self.C, self._le, self._o, self._do, self._du = lang, C, le, o, do, du

    def c(self, x):
        return self.C.get(x)

    def countries(self, names):
        out = [self.c(x) for x in names]
        return out if all(out) else None

    # French forms
    def le(self, x):
        return self._le(self.c(x))

    def du(self, x):
        return self._du(self.c(x))

    def au(self, x):
        v = self._le(self.c(x))
        for a, b in (("le ", "au "), ("les ", "aux ")):
            if v.startswith(a):
                return b + v[len(a):]
        return "à " + v

    # Portuguese forms
    def o(self, x):
        return self._o(self.c(x))

    def do(self, x):
        return self._do(self.c(x))

    def pelo(self, x):
        v = self._o(self.c(x))
        if v.startswith("o "):
            return "pelo " + v[2:]
        if v.startswith("a "):
            return "pela " + v[2:]
        return "por " + v


def n_(n, one, many, lang):
    n = int(n)
    single = n < 2 if lang == "fr" else n == 1
    return one if single else many


def rule(lang, s, C, le, o, do, du, tr):
    x = L(lang, C, le, o, do, du)
    m = re.fullmatch(r"(Strongest area|Best area so far), ([a-z ]+): (.+)", s)
    if m:
        pfx = {"fr": ("Point fort", "Meilleur domaine à ce stade"), "sw": ("Eneo bora", "Eneo bora hadi sasa"),
               "pt": ("Ponto forte", "Melhor área até agora")}[lang][m[1] != "Strongest area"]
        lbl = tr(m[2][:1].upper() + m[2][1:])
        body = BODY.get(m[2])
        if not lbl or not body:
            return None
        out = body(x, m[3])
        if not out:
            return None
        sep = " : " if lang == "fr" else ": "
        return f"{pfx}, {lbl[:1].lower() + lbl[1:]}{sep}{out}"
    return second(x, s, tr)


def second(x, s, tr):
    lang = x.lang
    sep = " : " if lang == "fr" else ": "
    board = {"fr": "du tableau", "sw": "wa orodha", "pt": "do quadro"}[lang]
    ten = {"fr": "des dix africains", "sw": "wa timu kumi za Afrika", "pt": "dos dez africanos"}[lang]
    for en, who in (("the board average", board), ("the average of Africa's ten", ten)):
        if s == f"Above {en} in all six areas.":
            return {"fr": f"Au-dessus de la moyenne {who} dans les six domaines.", "sw": f"Juu ya wastani {who} katika maeneo yote sita.",
                    "pt": f"Acima da média {who} nas seis áreas."}[lang]
        if s == f"Below {en} in every area so far.":
            return {"fr": f"Sous la moyenne {who} dans tous les domaines à ce stade.", "sw": f"Chini ya wastani {who} katika kila eneo hadi sasa.",
                    "pt": f"Abaixo da média {who} em todas as áreas até agora."}[lang]
        m = re.fullmatch(f"Below {re.escape(en)}: (.+)\\.", s)
        if m:
            labels = [tr(a[:1].upper() + a[1:]) for a in split_list(m[1])]
            if not all(labels):
                return None
            labels = [a[:1].lower() + a[1:] for a in labels]
            head = {"fr": f"Sous la moyenne {who}", "sw": f"Chini ya wastani {who}", "pt": f"Abaixo da média {who}"}[lang]
            return f"{head}{sep}{join(labels, lang)}."
    return None


# ---------- the notes on where the goals came ----------

def at(x, country, minute, fem=False):
    """'Cuba after 40 minutes' in the reader's language."""
    if not x.c(country):
        return None
    return {"fr": f"contre {x.le(country)} à la {minute}e minute", "sw": f"dhidi ya {x.c(country)} dakika ya {minute}",
            "pt": f"contra {x.o(country)} aos {minute} minutos"}[x.lang]


def note(x, s, fem):
    """The tail after the team: ', 5 of them against Fiji' and its variants."""
    lang = x.lang
    if not s:
        return ""
    m = re.fullmatch(r", (\d+) of them against (.+)", s)
    if m and x.c(m[2]):
        return {"fr": f", dont {m[1]} contre {x.le(m[2])}", "sw": f", {m[1]} kati yake dhidi ya {x.c(m[2])}",
                "pt": f", {m[1]} {'delas' if fem else 'deles'} contra {x.o(m[2])}"}[lang]
    m = re.fullmatch(r", (both|all \d+) against (.+?)(?:, after (.+) minutes)?", s)
    if m and x.c(m[2]):
        mins = split_list(m[3]) if m[3] else []
        k = 2 if m[1] == "both" else int(m[1].split()[1])
        if lang == "fr":
            who = ("les deux" if k == 2 else f"{'toutes' if fem else 'tous'} les {k}")
            when = f", aux {join([a + 'e' for a in mins], lang)} minutes" if mins else ""
            return f", {who} contre {x.le(m[2])}{when}"
        if lang == "sw":
            who = (("zote mbili" if fem else "yote mawili") if k == 2 else f"{'zote' if fem else 'yote'} {k}")
            when = f", dakika ya {join(mins, lang)}" if mins else ""
            return f", {who} dhidi ya {x.c(m[2])}{when}"
        who = (("as duas" if fem else "os dois") if k == 2 else f"{'todas as' if fem else 'todos os'} {k}")
        when = f", aos {join(mins, lang)} minutos" if mins else ""
        return f", {who} contra {x.o(m[2])}{when}"
    m = re.fullmatch(r", against (.+?) after " + M + " minutes", s)
    if m:
        a = at(x, m[1], m[2])
        return a and ", " + a
    m = re.fullmatch(r", against (.+)", s)
    if m:
        names = split_list(m[1])
        if not x.countries(names):
            return None
        if lang == "fr":
            return ", contre " + join([x.le(n) for n in names], lang)
        if lang == "sw":
            return ", dhidi ya " + join([x.c(n) for n in names], lang)
        return ", contra " + join([x.o(n) for n in names], lang)
    return None


# ---------- player areas ----------

def inv(x, s):
    """'6 goals and 1 assist' in the reader's language."""
    lang = x.lang
    g = re.search(r"(\d+) goals?", s)
    a = re.search(r"(\d+) assists?", s)
    parts = []
    if g:
        n = g[1]
        parts.append({"fr": f"{n} {n_(n, 'but', 'buts', lang)}", "sw": f"{'bao' if n == '1' else 'mabao'} {n}",
                      "pt": f"{n} {n_(n, 'gol', 'gols', lang)}"}[lang])
    if a:
        n = a[1]
        parts.append({"fr": f"{n} {n_(n, 'passe décisive', 'passes décisives', lang)}",
                      "sw": f"{'pasi ya bao' if n == '1' else 'pasi za mabao'} {n}",
                      "pt": f"{n} {n_(n, 'assistência', 'assistências', lang)}"}[lang])
    return join(parts, lang)


def matches(x, k):
    return {"fr": f"{k} {n_(k, 'match', 'matchs', 'fr')}", "sw": f"mechi {k}", "pt": f"{k} {n_(k, 'jogo', 'jogos', 'pt')}"}[x.lang]


def p_count(x, s, fem):
    m = re.fullmatch(r"(.+?) in (\d+) match(?:es)? for (.+?)((?:, .*)?)\.", s)
    if not m or not x.c(m[3]):
        return None
    tail = note(x, m[4], fem)
    if tail is None:
        return None
    k, t = m[2], m[3]
    if x.lang == "fr":
        return f"{inv(x, m[1])} en {matches(x, k)} avec {x.le(t)}{tail}."
    if x.lang == "sw":
        return f"{inv(x, m[1])} katika mechi {k} {'ya' if k == '1' else 'za'} {x.c(t)}{tail}."
    return f"{inv(x, m[1])} em {matches(x, k)} {x.pelo(t)}{tail}."


def p_share(x, s):
    m = re.fullmatch(r"(\d+) of (.+)'s (\d+) goals(?:, against (.+?) after " + M + r" minutes)?\.", s)
    if not m or not x.c(m[2]):
        return None
    tail = ""
    if m[4]:
        a = at(x, m[4], m[5])
        if not a:
            return None
        tail = ", " + a
    g, t, tg = m[1], m[2], m[3]
    return {"fr": f"{g} des {tg} buts {x.du(t)}{tail}.", "sw": f"{g} kati ya mabao {tg} ya {x.c(t)}{tail}.",
            "pt": f"{g} dos {tg} gols {x.do(t)}{tail}."}[x.lang]


def p_decisive(x, s):
    lang = x.lang
    m = re.fullmatch(r"his only goal, against (.+?) after " + M + r" minutes, levelled the match or put (.+) ahead\.", s)
    if m:
        a, t = at(x, m[1], m[2]), m[3]
        if not a or not x.c(t):
            return None
        return {"fr": f"son seul but, {a}, a égalisé ou donné l'avantage {x.au(t)}.",
                "sw": f"bao lake pekee, {a}, lilisawazisha au kuiweka {x.c(t)} mbele.",
                "pt": f"seu único gol, {a}, empatou o jogo ou colocou {x.o(t)} na frente."}[lang]
    m = re.fullmatch(r"(both|all \d+) of his goals levelled the match or put (.+) ahead\.", s)
    if m and x.c(m[2]):
        k, t = (2 if m[1] == "both" else int(m[1].split()[1])), m[2]
        if lang == "fr":
            return (f"ses deux buts ont égalisé ou donné l'avantage {x.au(t)}." if k == 2
                    else f"ses {k} buts ont tous égalisé ou donné l'avantage {x.au(t)}.")
        if lang == "sw":
            return f"mabao yake yote {'mawili' if k == 2 else k} yalisawazisha au kuiweka {x.c(t)} mbele."
        return (f"os seus dois gols empataram o jogo ou colocaram {x.o(t)} na frente." if k == 2
                else f"todos os seus {k} gols empataram o jogo ou colocaram {x.o(t)} na frente.")
    m = re.fullmatch(r"(\d+) of his (\d+) goals levelled the match or put (.+) ahead\.", s)
    if m and x.c(m[3]):
        d, g, t = m[1], m[2], m[3]
        one = d == "1"
        if lang == "fr":
            return f"{d} de ses {g} buts {'a' if one else 'ont'} égalisé ou donné l'avantage {x.au(t)}."
        if lang == "sw":
            return f"{d} kati ya mabao yake {g} {'lilisawazisha' if one else 'yalisawazisha'} au kuiweka {x.c(t)} mbele."
        return f"{d} dos seus {g} gols {'empatou' if one else 'empataram'} o jogo ou {'colocou' if one else 'colocaram'} {x.o(t)} na frente."
    return None


def p_opposition(x, s):
    lang = x.lang
    m = re.fullmatch(r"his only goal involvement, against (.+?) after " + M + r" minutes, came against a side that has won a match here\.", s)
    if m:
        a = at(x, m[1], m[2])
        if not a:
            return None
        return {"fr": f"sa seule contribution décisive, {a}, est venue face à une équipe qui a déjà gagné un match ici.",
                "sw": f"mchango wake pekee wa bao, {a}, ulikuja dhidi ya timu iliyoshinda mechi hapa.",
                "pt": f"sua única participação em gol, {a}, veio contra uma seleção que já venceu aqui."}[lang]
    m = re.fullmatch(r"(both|all \d+) of his goal involvements came against sides that have won a match here\.", s)
    if m:
        k = 2 if m[1] == "both" else int(m[1].split()[1])
        if lang == "fr":
            return (f"ses deux contributions décisives sont venues face à des équipes qui ont déjà gagné un match ici." if k == 2
                    else f"ses {k} contributions décisives sont toutes venues face à des équipes qui ont déjà gagné un match ici.")
        if lang == "sw":
            return f"michango yake yote {'miwili' if k == 2 else k} ya mabao ilikuja dhidi ya timu zilizoshinda mechi hapa."
        return (f"as suas duas participações em gols vieram contra seleções que já venceram aqui." if k == 2
                else f"todas as suas {k} participações em gols vieram contra seleções que já venceram aqui.")
    m = re.fullmatch(r"(\d+) of his (\d+) goal involvements came against sides that have won a match here\.", s)
    if m:
        v, n = m[1], m[2]
        one = v == "1"
        return {"fr": f"{v} de ses {n} contributions décisives {'est venue' if one else 'sont venues'} face à des équipes qui ont déjà gagné un match ici.",
                "sw": f"{v} kati ya michango yake {n} ya mabao {'ulikuja' if one else 'ilikuja'} dhidi ya timu zilizoshinda mechi hapa.",
                "pt": f"{v} das suas {n} participações em gols {'veio' if one else 'vieram'} contra seleções que já venceram aqui."}[lang]
    return None


def p_late(x, s):
    m = re.fullmatch(r"(\d+) goal involvements? from the 75th minute, the latest against (.+?) after " + M + r" minutes\.", s)
    if not m:
        return None
    a = at(x, m[2], m[3])
    if not a:
        return None
    n = m[1]
    return {"fr": f"{n} {n_(n, 'contribution décisive', 'contributions décisives', 'fr')} à partir de la 75e minute, la dernière {a}.",
            "sw": f"{'mchango' if n == '1' else 'michango'} {n} {'wa bao' if n == '1' else 'ya mabao'} kuanzia dakika ya 75, wa mwisho {a}.",
            "pt": f"{n} {n_(n, 'participação em gol', 'participações em gols', 'pt')} a partir dos 75 minutos, a última {a}."}[x.lang]


# ---------- team areas ----------

def goals(x, n):
    return {"fr": f"{n} {n_(n, 'but', 'buts', 'fr')}", "sw": f"{'bao' if n == '1' else 'mabao'} {n}", "pt": f"{n} {n_(n, 'gol', 'gols', 'pt')}"}[x.lang]


def t_for(x, s):
    m = re.fullmatch(r"(\d+) goals? in (\d+) match(?:es)?\.", s)
    return m and {"fr": f"{goals(x, m[1])} en {matches(x, m[2])}.", "sw": f"{goals(x, m[1])} katika mechi {m[2]}.",
                  "pt": f"{goals(x, m[1])} em {matches(x, m[2])}."}[x.lang]


def t_against(x, s):
    m = re.fullmatch(r"(\d+) conceded in (\d+) match(?:es)?\.", s)
    if not m:
        return None
    n = m[1]
    return {"fr": f"{n} {n_(n, 'but encaissé', 'buts encaissés', 'fr')} en {matches(x, m[2])}.",
            "sw": f"{'bao' if n == '1' else 'mabao'} {n} {'la' if n == '1' else 'ya'} kufungwa katika mechi {m[2]}.",
            "pt": f"{n} {n_(n, 'gol sofrido', 'gols sofridos', 'pt')} em {matches(x, m[2])}."}[x.lang]


def t_set(x, s):
    m = re.fullmatch(r"(\d+) of (\d+) goals? from penalties and set pieces\.", s)
    return m and {"fr": f"{m[1]} des {m[2]} buts sur penalty ou coup de pied arrêté.",
                  "sw": f"{m[1]} kati ya mabao {m[2]} kutokana na penalti na mipira ya kutengwa.",
                  "pt": f"{m[1]} dos {m[2]} gols de pênalti e bola parada."}[x.lang]


def t_late(x, s):
    m = re.fullmatch(r"(\d+) goals? in the last 15 minutes\.", s)
    return m and {"fr": f"{goals(x, m[1])} dans le dernier quart d'heure.", "sw": f"{goals(x, m[1])} katika dakika 15 za mwisho.",
                  "pt": f"{goals(x, m[1])} nos últimos 15 minutos."}[x.lang]


def t_points(x, s):
    m = re.fullmatch(r"(\d+) points? won after falling behind\.", s)
    if not m:
        return None
    n = m[1]
    return {"fr": f"{n} {n_(n, 'point gagné', 'points gagnés', 'fr')} après avoir été menée au score.",
            "sw": f"pointi {n} baada ya kuwa nyuma.",
            "pt": f"{n} {n_(n, 'ponto conquistado', 'pontos conquistados', 'pt')} depois de sair atrás."}[x.lang]


def t_clean(x, s):
    m = re.fullmatch(r"(\d+) in (\d+) match(?:es)?\.", s)
    return m and {"fr": f"{m[1]} sur {matches(x, m[2])}.", "sw": f"mechi {m[1]} kati ya {m[2]} bila kuruhusu bao.",
                  "pt": f"{m[1]} em {matches(x, m[2])}."}[x.lang]


BODY = {
    "output": lambda x, s: p_count(x, s, fem=False),
    "finishing share": p_share,
    "creation": lambda x, s: p_count(x, s, fem=True),
    "decisive goals": p_decisive,
    "opposition quality": p_opposition,
    "late impact": p_late,
    "goals for": t_for,
    "goals against": t_against,
    "set pieces": t_set,
    "late goals": t_late,
    "points from behind": t_points,
    "clean sheets": t_clean,
}
