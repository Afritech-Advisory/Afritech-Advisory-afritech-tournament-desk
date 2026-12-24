---
paths:
  - "tools/desk_precheck.py"
  - "src/keymoments.py"
  - "src/data/**"
  - "intercontinental-cup-2026/films/**"
  - "qatar-u17-2026/stills/**"
---

# Video run

## Video run: pre-check first, hard limit, one agent per match (Andrew, 5 Dec 2026, Gatekeeper 1D 2D 3D 4D 5D)
- Before looking at any video, run `python tools/desk_precheck.py --video-dir "C:\Users\andre\Afritech_Video" --scoreboard --max-matches 6 --out "C:\Users\andre\Afritech_Video\precheck.json"` and work only from its plan. It lists the gaps (video links, timings, key frames, key moments), checks the data (timings in order, no clip running into the next goal, clip length, goal count against the score, key frame files present), matches each gap to a file in the folder, and reads the score bar to find when each goal goes in.
- Skip rule: never list or open `_desk_work`, older QA packs or older download lists. The pre-check names the newest QA pack, and reads only video files at the top of the folder.
- Matches the pre-check marks NOT IN FOLDER: get official footage (footage rule) with yt-dlp first (rule above), then run the pre-check again so they join the plan.
- Look only at short window sheets around the score changes the pre-check found (from 15 seconds before to 1 second after; the finish is usually 2 to 6 seconds before the change). Make a full scoreboard strip only for a goal the pre-check says it could not place. Tested 5 Dec 2026 on 14 clipped matches: 48 of 49 goals placed.
- One agent per match. Stop an agent that has no confirmed timing after three window sheets or 15 minutes, and keep the finished clips from the others. The stopped match goes back on the next run's plan and into the QA pack.
- Hard limit: up to 6 matches or 60 minutes per run, whichever comes first, then hand in what is finished (pull request and QA pack). The pre-check carries the rest to the next run.
- Every run that changes `src/data/qatar-u17-2026-nations.json` (morning, evening or video) runs `python3 tools/desk_precheck.py` before opening its pull request and fixes every ERROR line. Gaps are normal; errors are not.
- The QA pack opens with one run-cost line: `Run cost: <minutes> min · <sheets> sheets viewed · <done> matches done, <left> left · agents stopped: <n>`. Compare it with the line before the change to prove the saving.
- Spending caps: `--max-budget-usd` works only on a command-line `claude -p` run, not on a scheduled task, and on a Pro or Max plan it measures estimated cost and can stop a run early. Use the match and minute limits above instead.
