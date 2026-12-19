"""Write the desk's league tables and U-17 match data as Parquet files for the browser-query page (tables/).

Usage: python3 tools/desk_parquet.py [--leagues <folder with the league CSVs and status.csv>] [--leagues-only]

Without --leagues the CSV files are read from the `league-tables-data` branch (written once a day by
.github/workflows/league-tables.yml), so run `git fetch origin league-tables-data` first.
Writes tables/data/<site>.parquet for each league in LEAGUES, u17_matches.parquet, u17_goals.parquet and tables/data/meta.json.

Desk feed (Andrew's yes, 18 Dec 2026): the daily league-table run calls this with --leagues-only after it publishes, then
rebuilds the site and commits the tables pages. A league that is missing or not OK that day keeps its last good file and
its old read time, so the page never shows a table that failed its checks; --leagues-only keeps the U-17 files as they are.

Nothing is computed or estimated: the league rows are the federation tables as the puller read them (each row keeps
its source page and read time), and the U-17 rows are the desk's own match reports, final scores only.
Trial for Andrew's Gatekeeper answers of 18 Dec 2026 (1D 2A 3C 4C 5D)."""
import argparse, csv, datetime as dt, io, json, pathlib, re, subprocess, sys

root = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root / "src"))
OUT = root / "tables" / "data"
YEAR = 2026
MONTHS = {m: i for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}
# The league tables the desk shows, in page order, with the number columns each one carries (after pos and team).
# rpl = Rwanda Premier League, the men's top flight (rwandapremierleague.rw), added on Andrew's pick of 18 Dec 2026 (2D).
LEAGUES = {"fkf": ["pos", "p", "w", "d", "l", "gf", "ga", "gd", "pts"],
           "ferwafa": ["pos", "p", "gf", "ga", "gd", "pts"],
           "rpl": ["pos", "p", "w", "d", "l", "gf", "ga", "gd", "pts"]}
STAGES = {None: "Group stage", "Round of 32": "Round of 32", "Round of 16": "Round of 16", "Quarter-final": "Quarter-final",
          "Semi-final": "Semi-final", "Third-place match": "Third-place match", "Final": "Final"}


def read_csv(name, folder):
    if folder:
        text = (pathlib.Path(folder) / name).read_text(encoding="utf-8")
    else:
        text = subprocess.run(["git", "show", f"origin/league-tables-data:{name}"], cwd=root, check=True,
                              capture_output=True, text=True).stdout
    return list(csv.DictReader(io.StringIO(text)))


def iso_date(s):
    """'Thursday 19 November' or '10 Dec' -> 2026-11-19. The tournament ran 19 Nov to 13 Dec 2026."""
    m = re.search(r"(\d{1,2})\s+([A-Za-z]{3})", s)
    if not m:
        raise SystemExit(f"desk_parquet: unreadable match date {s!r}")
    return dt.date(YEAR, MONTHS[m.group(2).lower()], int(m.group(1)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--leagues", help="folder holding the league CSVs and status.csv")
    ap.add_argument("--leagues-only", action="store_true", help="refresh the league files only; keep the U-17 files as they are")
    a = ap.parse_args()
    import duckdb
    OUT.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    status = {r["site"]: r for r in read_csv("status.csv", a.leagues)}
    old = json.loads((OUT / "meta.json").read_text()) if (OUT / "meta.json").exists() else {}
    meta = {"leagues": {}, "u17": old.get("u17", {})}
    for site, cols in LEAGUES.items():
        st = status.get(site)
        if not st or st["state"] != "OK":
            why = st["state"] if st else "not in today's run"
            if site in old.get("leagues", {}) and (OUT / f"{site}.parquet").exists():
                meta["leagues"][site] = old["leagues"][site]
                print(f"desk_parquet: {site} is {why!r}; its last good file stays as it is")
            else:
                print(f"desk_parquet: {site} is {why!r} and has no earlier file; it stays off the page")
            continue
        rows = read_csv(f"{site}.csv", a.leagues)
        con.execute(f"CREATE OR REPLACE TABLE {site} (pos INT, team VARCHAR, "
                    + ", ".join(f"{c} INT" for c in cols[1:]) + ", source_url VARCHAR, pulled_at_utc TIMESTAMP)")
        con.executemany(f"INSERT INTO {site} VALUES ({', '.join('?' * (len(cols) + 3))})",
                        [[int(r["pos"]), r["team"], *[int(r[c]) for c in cols[1:]], r["source_url"],
                          r["pulled_at_utc"].replace("T", " ").rstrip("Z")] for r in rows])
        n = con.execute(f"SELECT count(*), count(DISTINCT pos), min(pos), max(pos) FROM {site}").fetchone()
        assert n[0] == int(st["clubs"]) == n[1] and n[2] == 1 and n[3] == n[0], f"{site}: positions must run 1..{st['clubs']}"
        con.execute(f"COPY {site} TO '{OUT / (site + '.parquet')}' (FORMAT parquet, COMPRESSION zstd)")
        meta["leagues"][site] = {"federation": st["federation"], "competition": st["competition"], "clubs": n[0],
                                 "source_url": st["source_url"], "pulled_at_utc": st["table_pulled_at_utc"], "method": st["method"]}
    if a.leagues_only:
        return finish(meta)
    import scouting
    nd, _ = scouting.load(root)
    ms = list(scouting.all_matches(nd))
    con.execute("CREATE TABLE u17_matches (id VARCHAR, match_date DATE, stage VARCHAR, home VARCHAR, away VARCHAR, "
                "home_goals INT, away_goals INT, pens VARCHAR, venue VARCHAR)")
    con.execute("CREATE TABLE u17_goals (match_id VARCHAR, goal_no INT, minute VARCHAR, team VARCHAR, scorer VARCHAR)")
    mrows, grows = [], []
    for m in ms:
        hs, aw = (int(x) for x in m["score"].split("-"))
        mrows.append((m["id"], iso_date(m["date"]), STAGES[m.get("stage")], m["home"], m["away"], hs, aw, m.get("pens"), m.get("venue")))
        assert len(m["goals"]) == hs + aw, f"{m['id']}: goal list must match the score"
        for i, g in enumerate(m["goals"], 1):
            grows.append((m["id"], i, g["min"], g["team"], g.get("who")))
    con.executemany("INSERT INTO u17_matches VALUES (?,?,?,?,?,?,?,?,?)", mrows)
    con.executemany("INSERT INTO u17_goals VALUES (?,?,?,?,?)", grows)
    for t in ("u17_matches", "u17_goals"):
        con.execute(f"COPY (SELECT * FROM {t} ORDER BY 1, 2) TO '{OUT / (t + '.parquet')}' (FORMAT parquet, COMPRESSION zstd)")
    meta["u17"] = {"matches": len(mrows), "goals": len(grows), "first": str(min(r[1] for r in mrows)), "last": str(max(r[1] for r in mrows))}
    finish(meta)


def finish(meta):
    (OUT / "meta.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False) + "\n")
    for f in sorted(OUT.glob("*.parquet")):
        print(f.relative_to(root), f.stat().st_size, "bytes")
    print(json.dumps(meta, ensure_ascii=False))


if __name__ == "__main__":
    main()
