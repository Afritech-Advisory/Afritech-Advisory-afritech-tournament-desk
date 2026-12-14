"""The three federation pages, checked by hand in a browser on 14 Dec 2026."""

SITES = {
    "hns": {
        "federation": "HNS (Croatian Football Federation)",
        "competition": "SuperSport HNL (men's top flight)",
        "url": "https://semafor.hns.family/natjecanja/114137140/supersport-hnl/",
        "expected_teams": 10,
        "columns": ["pos", "team", "p", "w", "d", "l", "gf", "ga", "gd", "pts"],
        "agent_hint": (
            "The page is in Croatian. If a cookie banner shows, press 'Odbijam' (decline). "
            "Scroll to the section headed 'Ljestvica' and read the 'Ukupno' (overall) table. "
            "Columns: Poz=pos, Klub=team, Uk=p, Pob=w, Ner=d, Por=l, G+=gf, G-=ga, GR=gd, Bod=pts."
        ),
    },
    "fkf": {
        "federation": "FKF (Football Kenya Federation)",
        "competition": "SportPesa League (men's top flight)",
        "url": "https://footballkenya.org/sportpesa-league/table",
        "expected_teams": 18,
        "columns": ["pos", "team", "p", "w", "d", "l", "gf", "ga", "gd", "pts"],
        "agent_hint": (
            "If a cookie notice shows, press 'Decline'. If an 'Install FKF' box shows, press 'Not now'. "
            "Read the 'Overall' league table: P, W, D, L, GF, GA, GD, Pts for every club."
        ),
    },
    "ferwafa": {
        "federation": "FERWAFA (Rwanda Football Federation)",
        "competition": "Women's first division (the table on ferwafa.rw, headed 'Women')",
        "url": "https://www.ferwafa.rw/men-first-division-table/12/1/3",
        "expected_teams": 12,
        "columns": ["pos", "team", "p", "gf", "ga", "gd", "pts"],
        "agent_hint": (
            "Read the league table under the heading 'Women' (columns #, Team, P, GF, GA, GD, Pts). "
            "This table has no W, D or L columns; leave those empty."
        ),
    },
}
