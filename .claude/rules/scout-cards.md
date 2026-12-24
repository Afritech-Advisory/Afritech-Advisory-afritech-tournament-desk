---
paths:
  - "src/scouting.py"
  - "src/radar*"
  - "src/data/qatar-u17-2026-*.json"
  - "qatar-u17-2026/**"
---

# Scout cards

## Scouting merged into the desk: scout cards (Andrew, 20 Nov 2026)
The desk is a scouting system, so every nation page and the main board run on the Afritech-TSA scouting method (afritech-scouting skill, Stage 1 public-domain evidence, minors rules).
- **Who gets a card (whole-tournament exception scan of all 48 teams, after every matchday, automatically):** every African player with a goal or assist, every captain with real impact, standout goalkeepers, unusually young starters, decisive performers, plus the pre-tournament board; and from the other 38 teams every multi-goal scorer, every Player of the Match and every decisive performer. Each one goes into `src/data/qatar-u17-2026-scouting.json` (African players with `nation`, others with `country`, `code`, `flag`) and appears as a full scout card on the main board (filter: All / Africa / Rest of the world) and, for African players, on the nation page too. Final results of matches without an African side go in `src/data/qatar-u17-2026-results.json` with `pid`/`apid`, so every player's numbers compute themselves.
- **Card record:** `id` (same as the tracker prospect id), `nation`, `name`, `role` (from the squad list or line-up; leave blank if not sourced), `club`, `shirt`, `captain`, `age` only if published, `facts` (public-domain, sourced, sales-first), `fed` (WATCHLIST until grades are approved), `next` (positive next-step line), `up` and `down` (verdict ladder). Goals and assists link to players with `pid`/`apid` in the match report; tournament numbers, clips and the peer comparison are computed from the match reports, never typed.
- **Minors caps on every card:** Club MONITOR, Agent DEVELOP FIRST, no valuation, no transfer language.
- **Grades:** four-area and position pizzas and numeric grades are drafted only in the private tracker (rule 8D) and published on a card only after Andrew approves them. Until then the card says the full profile follows after the group matches.
- Every new card is also added to the tracker's `prospects` collection with status "Watch" and a dated note.
- **Every matchday run updates all of it in one pull request:** match reports for every finished African match, results file for the other matches, new and updated scout cards (Ziyad Baha-style updates to facts, next and up/down lines), nation cards, Match centre results and the board. Final scores only: a match still live or not reported as finished by two sources waits for the next run.
