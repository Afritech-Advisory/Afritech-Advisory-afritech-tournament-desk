# Open-source league-table puller

Replaces a paid browser agent for reading live league tables from federation sites.

**Sites:** FKF (Kenya, SportPesa League), FERWAFA (Rwanda, women's first division, on ferwafa.rw) and the Rwanda Premier League (men's top flight, on rwandapremierleague.rw, which ferwafa.rw links to). HNS Semafor (Croatia) was dropped on 18 Dec 2026 because its Cloudflare protection blocks GitHub's servers.

**How it works, every day at 04:17 UTC (free GitHub Actions):**
1. `pull_tables.py` opens each page in headless Chromium with Playwright (Apache-2.0), declines cookie banners, and reads the table with a fixed scraper.
2. `checks.py` tests every table: club count, positions 1..n, GF-GA=GD, W+D+L=P, league goals for = against, wins = losses, points in order.
3. Only a site that fails goes to `ai_fallback.py`: Browser Use (MIT) drives the browser with a local open-weight model (Qwen2.5 7B through Ollama) on the same runner. No paid key, no sign-up. Its table must pass the same checks.
4. Results go to the `league-tables-data` branch. The Google Sheet reads them from there.

Nothing is filled in or guessed. If both steps fail, the last good table stays and the status says STALE; the run turns red so GitHub emails the owner.

**During a match:** the Rwanda Premier League site counts a match in its totals while it is still being played, and shows the score beside both clubs. The puller then takes nothing from the page: the last good table stays, the status says LIVE MATCH, the AI step is skipped and the run stays green. If the last good table is more than 3 days old, it says STALE and the run turns red. `python league-tables/test_live.py` tests this without the internet.

**Run it by hand:** Actions → League tables → Run workflow. To test the AI agent on a site, type its key (`fkf`, `ferwafa`, `rpl`) in the box.

**Change a page address:** edit `sites.py`.

**Desk feed (on since Andrew's yes, 18 Dec 2026):** after each daily run publishes, the same run refreshes the desk's searchable tables page (`tables/`, with its French, Kiswahili, Portuguese and Croatian copies): `tools/desk_parquet.py --leagues out --leagues-only` writes the league Parquet files, `build.py` rebuilds the site, and only the tables pages and their data are committed to `main`. A league that failed its checks keeps its last good table and its old read time. The run summary ends with a "Desk feed:" line. A pull request's test run never feeds the desk.
