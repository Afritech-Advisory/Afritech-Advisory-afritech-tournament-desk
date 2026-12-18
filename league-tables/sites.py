"""The league pages, checked by hand in a browser (FKF and FERWAFA on 14 Dec 2026, RPL on 18 Dec 2026).

HNS Semafor was dropped from the daily run on 18 Dec 2026 (Andrew's pick): its Cloudflare
bot protection blocks GitHub's servers."""

SITES = {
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
    "rpl": {
        "federation": "Rwanda Premier League (FERWAFA's men's top flight)",
        "competition": "Rwanda Premier League / BK Pro League (men's top flight)",
        "url": "https://rwandapremierleague.rw/table",
        "expected_teams": 18,
        "columns": ["pos", "team", "p", "w", "d", "l", "gf", "ga", "gd", "pts"],
        "agent_hint": (
            "Read the 'League Table' for the current season with Round 'All rounds' and venue 'All': "
            "position, team, P, W, D, L, GF, GA, GD, PTS for every club. Ignore 'Last 5' and 'Next 3'."
        ),
    },
}
