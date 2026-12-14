# Open-source league-table puller

Replaces a paid browser agent for reading live league tables from federation sites.

**Sites:** HNS Semafor (SuperSport HNL), FKF (SportPesa League), FERWAFA (women's first division; the men's BK Pro League table is not on ferwafa.rw).

**How it works, every day at 04:17 UTC (free GitHub Actions):**
1. `pull_tables.py` opens each page in headless Chromium with Playwright (Apache-2.0), declines cookie banners, and reads the table with a fixed scraper.
2. `checks.py` tests every table: club count, positions 1..n, GF-GA=GD, W+D+L=P, league goals for = against, wins = losses, points in order.
3. Only a site that fails goes to `ai_fallback.py`: Browser Use (MIT) drives the browser with a local open-weight model (Qwen2.5 7B through Ollama) on the same runner. No paid key, no sign-up. Its table must pass the same checks.
4. Results go to the `league-tables-data` branch. The Google Sheet reads them from there.

Nothing is filled in or guessed. If both steps fail, the last good table stays and the status says STALE; the run turns red so GitHub emails the owner.

**Run it by hand:** Actions → League tables → Run workflow. To test the AI agent on a site, type its key (`hns`, `fkf`, `ferwafa`) in the box.

**Change a page address:** edit `sites.py`.
