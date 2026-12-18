# Three open-source tools for the desks: verdict (18 Dec 2026)

Gatekeeper 1D 2A 3C 4C 5D (Andrew, 18 Dec 2026). The question came from a Dreambeans story, "Quarto 2 and DuckDB Updates for Live Scouting Reports". Each claim was checked against the project's own repository or package registry on 18 Dec 2026, and DuckDB-Wasm was run on our own data in a real browser.

## Verdict

| Tool | Verdict | Reason, one line |
|---|---|---|
| DuckDB-Wasm 1.32.0 | **Adopt** (on the trial page now) | It searched our two federation tables and 104 U-17 matches from Parquet files in the reader's browser: "Gor Mahia" came back in 589 ms on a headless Chromium test, with no server and no app. |
| Quarto 2 (q2) 2.0.54 | **Trial later** (MatchIQ report documents, not desk pages) | It installs and renders, but it is pre-release (the project says a full release is expected by January 2027) and desk pages must keep running through our own build (brand, four languages, the shared bar). |
| KoolReport 6.8.1 | **Drop** | It is a PHP framework, and GitHub Pages serves static files only, so it cannot run anywhere on our desks. |

## What was checked

### DuckDB-Wasm
- Repository `duckdb/duckdb-wasm`, MIT licence (Stichting DuckDB Foundation). GitHub tags run to v1.33.0; the npm package's last stable release is 1.32.0 (16 Dec 2025), and `latest` on npm points to a development build (1.33.1-dev57.0). The page pins 1.32.0.
- Engine size: `duckdb-eh.wasm` is 34.2 MB on disk and 7.6 MB compressed, which is what a reader downloads once, on their first search only.
- What we learned in the test: the engine does not carry its Parquet reader. On the first query it downloads it from extensions.duckdb.org (DuckDB's own extension host). The page also originally used DuckDB's JSON reader for the translated row text; that fetched another add-on, so the page now loads that text with plain SQL instead. A reader's first search therefore reaches two outside hosts: cdn.jsdelivr.net (engine) and extensions.duckdb.org (Parquet reader). Both are named in the page's Sources.
- If the engine cannot load (no signal, a blocked host), every table still shows in full and sorts by tapping a column, because the rows are written into the page at build time. The search only hides rows.

### Quarto 2 (q2)
- Repository `quarto-dev/q2`, MIT licence (Posit, PBC). Tags v2.0.50 to v2.0.54; v2.0.52 is commit b585f46 of 11 Dec 2026. Installed with `pip install quarto2`; `q2 render` turned a test `.qmd` into HTML.
- `q2 preview --share` exists (checked with `q2 --help`): it shares a live preview over an end-to-end encrypted peer-to-peer link. It is a way to show work in progress, not a way to publish a page.
- An earlier check had found no tagged release and no `--share`; both exist now.

### KoolReport
- Repository `koolreport/core`, MIT licence (KoolPHP). Tags v6.8.0 (30 Oct 2026) and v6.8.1 (15 Dec 2026); the changelog lists the 6.8.1 fixes (HTML escaping, values shown as text, PHP 7.0 or newer).
- The story mentions validators; we are still checking where those live, as none turned up in the core package's PHP source.

## Quarto 2 on a real MatchIQ report
See `docs/quarto2-matchiq-trial-2026-12.md` (Gatekeeper 3C): branded HTML works; PDF, single-file offline output and minute marks do not yet.

## What was built
- `tools/desk_parquet.py` converts the FKF and FERWAFA tables (from the `league-tables-data` branch, only when their status is OK) and the U-17 match reports to Parquet in `tables/data/`, with `meta.json` recording when each table was read.
- `src/tables.py` builds the trial page at `tables/` in English, French, Kiswahili and Brazilian Portuguese. Each table names its source and when it was read.

## Sources (opened 18 Dec 2026)
1. github.com/duckdb/duckdb-wasm (licence, tags) and registry.npmjs.org/@duckdb/duckdb-wasm (versions, dist-tags, package files)
2. github.com/quarto-dev/q2 (README, licence, tags) and pypi.org/project/quarto2
3. github.com/koolreport/core (licence, tags, CHANGELOG, source)
4. Browser test of `tables/` on headless Chromium, 18 Dec 2026
