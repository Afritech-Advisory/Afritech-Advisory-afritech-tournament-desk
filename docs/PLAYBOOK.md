# Afritech Tournament Desk playbook

_Same text as the afritech-tournament-desk-playbook skill (14 Dec 2026). Chat, Code and Duet run every desk from it; change it only with Andrew's approval, in both places._



Source: the FIFA U-17 World Cup Qatar 2026 desk (launched 10 Nov 2026, closed 14 Dec 2026, 131 merged pull requests) and the FIFA Intercontinental Cup 2026 desk built on the same engine from 8 Dec 2026. Full record: "Afritech Tournament Desk, U-17 World Cup Qatar 2026: project report, lessons and playbook" (Claude Doc, 14 Dec 2026). The same playbook is in the desk repository at `docs/PLAYBOOK.md`; Chat, Code and Duet all work from it.

## Who decides
- Andrew Rukidi (Director of Advisory Services, Afritech Sports) answers the Gatekeeper questions and merges every pull request with new content. Claude merges only small fixes (typo, link, unchanged rebuild) and checks the live site after.
- Gatekeeper questions come first on every new desk and every new feature: numbered "Gatekeeper N — topic", options A to D (D fullest), Claude's recommendation with a one-line reason, reply shorthand "1D 2D". A yes to "should I build X?" is not the Gatekeeper round.
- After the gates, build in one continuous pass and deliver in one sweep.

## Rules that hold on every desk
1. Minors: if any player is under 18, every card says Club MONITOR and Agent DEVELOP FIRST; no valuation, no transfer language, no contact with players or families. Grades and pizzas go public only after Andrew approves them.
2. Final scores only. A match still live, or not reported as finished by two sources, waits for the next run.
3. Fixture record: kick-off (local time), pitch or stadium and score come only from the official match report (finished match) or official match schedule (fixture). Never a preview, feed or pre-tournament schedule. The official goal minute is the record.
4. Video: any official footage counts: the organiser's highlights, official TV broadcast footage or club/team-released footage (Andrew, 17 Dec 2026), credited in Sources; never fan uploads. Footage Andrew sends in chat is used directly in the cloud session; never hold a clip or film for his computer. Clips play the official video inside the desk through the shared player; never re-upload match video except Afritech analysis films Andrew has approved. If the rights holder blocks embedding, show three key frames per goal with the self-closing "Watch the goal" tab.
5. Readers stay on the desk: no outside links except WhatsApp, Afritech Sports' and Andrew's LinkedIn, Afritech Sports' own sites and the self-closing "Watch the goal" button. The build turns other links into plain text.
6. Third parties (data providers, broadcasters, news sites, YouTube) are named only in a page's Sources section; the build checks it.
7. Languages: every desk ships in all agreed languages from launch (U-17: English, French, Kiswahili, Brazilian Portuguese). The build stops on a missing translation; one wording per term across desks.
8. Writing: Commonwealth English, Four Sentences on the first screen, stranger test, no hype words, no em dashes, sales-first customer voice, no internal language on public pages.
9. Brand (3 Dec 2026, same as the home site): Afritech logo navy #041448 and blue #006CD2 only (blue text #0059AD on light, #7DB8F2 on navy); Montserrat only, titles 800 in sentence case; no plain white or black backgrounds; body text 17 px; all text WCAG AA in light and dark mode. src/brand7.py applies it to every page at build time.
10. No public prices; quotes only after a conversation (see afritech-tournament-desk-sales).
11. Contact on every page: andrewrukidi@gmail.com and +254 723 859 787 (WhatsApp).
12. Every card in a round gets the same treatment (scores, scorers, clips, key frames), the final and non-focus matches included.

## Phase 0: Commission and gate (T-21 to T-14)
- [ ] Gatekeeper round: tournament and edition, teams in focus, languages, reader, one action, video source and format, public or private desk, film standard, launch date.
- [ ] Four Sentences for this desk's reader, in the buyer's words, passed by the stranger test.
- [ ] Video condition confirmed: every match recorded and shared, or official highlights, broadcast or club/team footage available per match. Note where files will land (chat uploads in the cloud session, Andrew's Afritech_Video folder or a shared Drive folder).
- [ ] Minors check and, for organiser desks, guardian consent route.
- [ ] Drive folder: Afritech Sports Projects > <desk name>. Duet channel for the desk. Sync-log entry opened.

## Phase 1: Build and test (T-14 to T-1)
- [ ] Desk folder from the template in the desk repo: data files (nations or teams, results, scouting), page sources, translations, build, `tools/desk_precheck.py`, `tools/source_names_check.py`, brand and type-scale blocks. Branch from main, one PR.
- [ ] Squads, coaches and fixtures with kick-off and pitch from the official schedule.
- [ ] Embed test on one official highlights video in the clip player. If refused, key frames and the self-closing tab are on from the first match.
- [ ] Dry run on one past match end to end: report, clips, key frames, scout card, all languages, phone check at 390 px.
- [ ] Tools tested on a real match; any tool that cannot do its job is dropped before launch (ChatGPT could not play match video on the U-17 desk).
- [ ] Scheduled tasks created, each with a stop date, a health line in its final message and a check that its own branch or PR does not already exist:
  - Morning run (results, reports, cards; one PR)
  - Video run (get official highlights, broadcast or club footage in the cloud session or on Andrew's computer, pre-check, clips, key frames; one PR); steps in afritech-desk-video-catchup
  - Evening run (late results, next fixtures, What to watch; one PR)
  - Daily QA (open PRs and age, conflicts, task health, leaks, pre-check warnings, whole-page read)
- [ ] Searchable tables page where the desk has league tables or match data (added 18 Dec 2026, Gatekeeper 1A 2D 3C): `tools/desk_parquet.py` writes the data as Parquet to `tables/data/`, and `src/tables.py` builds `tables/`, searched in the reader's browser by DuckDB-Wasm 1.32.0 (engine from cdn.jsdelivr.net, Parquet reader from extensions.duckdb.org, both named in Sources). Rows are drawn at build time, so the tables read and sort with no signal. Linked from the desk home, the desk's section menu and the commission page. Test every language copy in a real browser, not only English. The nightly league-table run keeps it fresh (desk feed, from 19 Dec 2026): it rebuilds and commits only `tables/` and its language copies, and a league that fails its checks keeps its last good table and read time.
- [ ] Gate: Andrew merges the launch PR. Home-site News item.

## Phase 2: Live coverage (every matchday)
- [ ] Morning: confirm results (official match report + second source), match report per focus match (story, keyNumbers, analysis, scout line, decisions), results file for other matches, new and updated scout cards, Results first on the main page. One PR.
- [ ] Video run: pre-check first, work only from its plan, one agent per match, hard limit 6 matches or 60 minutes; s/t/e and three key frames per goal; key moments for a goalless match. One PR and the QA pack.
- [ ] Evening: late results and next fixtures (kick-off and pitch filled for the next three days).
- [ ] Every matchday PR is flagged to Andrew with a merge-by time; a PR older than a day is reported in the daily QA. When the desk looks stale, check open PRs first.
- [ ] After each merge: phone check of the changed pages in all languages.
- [ ] Daily QA reports "Desk QA: all clear" or "<n> issues, <m> fixed", then leaks, faults, undone tasks with owners, run health and Andrew's numbered steps. A missed scheduled run is reported the same day with a push notification.

## Phase 3: Knockouts
- [ ] What to watch card on every focus knockout fixture before kick-off (two cues from the desk's own reports, one player with a scout card).
- [ ] Campaign close card on a team's page the day it goes out (results, goals by half, what worked, where it broke down, players to follow).
- [ ] Shoot-outs count as won or lost everywhere, through one outcome function.
- [ ] Whole-page read at the end of each round, top to bottom on a phone, all languages.

## Phase 4: Close (final day + 1)
- [ ] Final and third-place match carry the same treatment as every other card (scorers, goal clips, key frames).
- [ ] Closing summary computed from the data (records, stage reached, top scorers and assist providers, points for clubs, one action); hero, counters, dates and footer read as finished, in the past tense.
- [ ] Desk home: the desk's card moves from the live list to Finished (ENDED tag) in every language, and no heading, search description (`meta description`) or link-preview description (`og:description`) still says live once nothing is live; check at 390 px in every language and on the live site after the merge.
- [ ] Every scheduled desk task switched off or ended by its date guard; one-off tasks that already did their work are switched off.
- [ ] Every open PR merged, closed or handed to Andrew with a decision question.
- [ ] Close pack: internal project report with lessons, client case study (no internal language, no prices), staff training guide; Claude Doc, PDF in the Drive project folder and a standalone HTML copy; QA'd by an independent agent before filing.
- [ ] Memory, skills, the desk repo playbook and the sync log updated; Duet told by copy-paste prompt.

## Data model (desk repo)
- `src/data/<desk>-nations.json`: per team, `matches` with `id`, `date`, `time`, `venue`, `home`, `away`, `score`, `pens` (shoot-out), `stage`, `video` (official highlights URL), `goals` (`min`, `team`, `who`, `pid`, `apid`, `type`, `how`, `s`, `t`, `e`, `stills`), `moments` for a goalless match, `story`, `keyNumbers`, `analysis`, `scout`, `decisions`, `close`.
- `src/data/<desk>-results.json`: other matches with `goals` (`pid`/`apid`); a match here may also carry `video` and goal `s`/`t`/`e`/`stills`, and its card then shows "Watch the goal" (since 14 Dec 2026).
- `src/data/<desk>-scouting.json`: cards with `id`, `nation` or `country`/`code`/`flag`, `name`, `role`, `club`, `shirt`, `captain`, `age` (only if published), `facts`, `fed`, `next`, `up`, `down`. Numbers, clips and comparisons are computed, never typed.
- Key frames: `<desk>/stills/<match id>-<goal no>-<1..3>.jpg`, 640 px wide.
- Build: `python3 build.py` (must print translations complete, sources-only check passed, script-string check passed). Pre-check: `python3 tools/desk_precheck.py` (0 errors before any PR).
- Pull requests: REST only, `gh api repos/<owner>/<repo>/pulls -f title=... -f head=... -f base=main -F body=@file`; attach the repo with add_repo (access push) first.

## Surfaces
- Claude Code: builds features, pages and films; opens PRs. Desk builds go to Code with one structured prompt that carries every approval.
- Claude Chat: QA, fixes, clip timing (cloud session, or Andrew's computer when the device bridge is on), reports and plans.
- Claude Duet: one channel per desk; posts and outreach only once the desk is ready (desk videos first, then the carousel).
- Every surface logs desk work in the sync log and reads it before starting, so nothing is done twice.
- Desk tour films (a narrated walkthrough of a live desk page for LinkedIn or a briefing): `tools/video-tour/` (README there). Only facts from the live page, test frames before the full render, and the GIF and end-card still always sent with the MP4. Worked example: the U-17 desk tour (Drive, Afritech Sports Projects > LinkedIn kits). Added 15 Dec 2026 with Andrew's approval (move plan, 4D).

## Lessons from the U-17 desk (14 Dec 2026)
1. Silent stops (21 to 22 Nov no updates; video task switched off on 11 Dec) are worse than loud failures: every run reports health; the daily QA lists every desk task.
2. Work waiting on a person becomes the bottleneck: Claude downloads and times clips from day one (22 of 41 matches unclipped on 5 Dec until this changed).
3. Standards set mid-tournament cost rebuilds: languages, brand, writing rules, sources-only and the fixture record go into the template before launch.
4. A schedule is not the record (three fixture faults found by an outside QA on 11 Dec).
5. Checking only the change misses what the reader sees: the final's missing clips, results order and closing tense were all visible on the whole page.
6. A one-off task can repeat finished work: it checks for its own branch or PR first.
7. Close cleanly: no open PRs or running tasks left without an owner. At the U-17 close, two video catch-up tasks and a recurring daily QA were still enabled with no end date: give every desk task an end date or a switch-off step when it is created.
8. A close report is QA'd by an independent agent against the repo, the API and the logs before it is filed: on 14 Dec it caught overclaims (every match, every team, in-desk playback) that a client could have disproved.

## Lessons from the searchable tables trial (18 Dec 2026)
1. The language pass swaps JS dictionary entries inside page scripts as plain text (" of " became " sur " and broke the French, Kiswahili and Portuguese search), so page scripts use index loops, not for-of, and every language copy is tested in a real browser before the PR.
2. Language copies sit one folder deeper than the English page: shared data files are addressed from their one home (`tables/data/`), never copied per language.
3. A browser engine's add-ons are downloads too: DuckDB-Wasm fetches its Parquet reader from a second host on the first query. Name every outside host in Sources, and prove the whole path works end to end before saying it does.
4. A tool is judged on a real deliverable: Quarto 2 made a branded HTML page of a MatchIQ report but no PDF and no single offline file, so the current report build stays (re-test 20 Jan 2027, `docs/quarto2-matchiq-trial-2026-12.md`).

## Lessons from closing the Intercontinental Cup and U-17 desks (19 Dec 2026)
1. Before building from a QA list, check the repositories' recent PRs and main: the 18 Dec QA items (Finished section, PLAN.md out of the public repos) were already merged by an overnight run, so the job was a check, not a rebuild.
2. Moving desks to Finished is not the whole close: the front-page heading and its search and link-preview descriptions still said "live" in four languages. Read every line of the desk home, including meta tags, for words that are no longer true.
3. A pull request for Andrew to merge is opened ready for review, not as a draft: GitHub will not merge a draft, so his merge did not go through on 19 Dec 2026. Confirm the merge through the GitHub API before checking the live site, then check the live pages in every language (GitHub Pages took about a minute).
4. Wording "live" stays where it is still true: the app link offers live scores, so it keeps the word.

## Refresh the Juniori desk (1. HNL Juniori, added 14 Dec 2026)
Run only when Andrew says so (Gatekeeper 4D): no scheduled or automatic checks.
1. Collect from the federation's match centre (competition 114526424): the `detaljno/` page (table, fixtures, scorers, cards, apps) and every new match report. Fetch through a normal browser fetch (TinyFish `fetch_content` worked on 14 Dec 2026); never get around Cloudflare or any other block. Write clubs.json, table.json, matches.json and fixtures.json in the same shape as the first collection (the first collection's parsers and REPORT.md are the reference; keep the minutes rule "event at minute X = X-1 minutes", as the federation counts).
   Keep each line-up player's `position` exactly as the match report gives it (goalkeeper, defender, midfielder, forward, or the Croatian term): the import maps it to GK/DEF/MID/FWD for the radars by position (Andrew, 15 Dec 2026).
2. Optional: refresh club_sites.json from the clubs' own sites (U19 squad positions, staff, official channels). Mark a page from an older season `stale: true`; it is then not used.
3. `python3 tools/juniori_import.py <collection folder> --as-of YYYY-MM-DD` writes `src/data/hnl-juniori-2026-27.json`.
4. `python3 build.py`. It stops if the counted table differs from the published one, if a match's goals do not add up to its score, or if Croatian wording is missing (add it to `src/i18n/juniori_hr.py`).
5. Phone check at 390 px of the home, leaders and two club pages in English and Croatian, then one PR for Andrew to merge. Note any value the source still does not publish (assists, saves, formations, half-time scores).
