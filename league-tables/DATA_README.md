# League tables data (written by a robot, do not edit)

Updated once a day by `.github/workflows/league-tables.yml` on `main`.

| File | What it holds |
|---|---|
| `fkf.csv` | Football Kenya Federation, SportPesa League (men's top flight) |
| `ferwafa.csv` | FERWAFA, women's first division (the table on ferwafa.rw) |
| `rpl.csv` | Rwanda Premier League, men's top flight (rwandapremierleague.rw) |
| `all_tables.csv` | All tables in one list |
| `status.csv` / `status.json` | Whether each table is fresh, how it was pulled and any check that failed |

Every row carries the page it came from (`source_url`) and when it was read (`pulled_at_utc`).
A table that fails its checks is never guessed: the last good copy stays and `status` says STALE.
A table read during a match keeps its last good copy too, because its totals are not final; `status` says LIVE MATCH.
