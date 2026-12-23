# Working rules for Claude on Afritech projects

## Output format (Andrew's standing rule, 10 Nov 2026)
- Anything meant to go out (email, WhatsApp, post, briefing, client text) is given as a **copy-ready block**: final wording, links and dates filled in, nothing to edit except clearly marked [brackets]. One block per channel.
- Notes for Andrew (what changed, decisions, checks, instructions) go in a **separate section**, after the copy-ready blocks, and never inside them.
- Deliver the complete package in one reply: anticipate what goes with it (links, attachments, cover note, checklist) instead of sending it piece by piece.
- Be proactive: build what the task obviously needs without being asked. Keep replies short; no lectures or jargon.
- Gatekeeper questions go at the very end of the reply, after the notes, so Andrew never has to search for them (Andrew, 19 Nov 2026).

## Blocked items in one section (Andrew, 23 Nov 2026, applies to every chat, project and task)
- Anything that did not open or work (a file, PDF, page, tool, login, connector, permission) and everything left undone because of it goes in **one section** of the reply, headed **"Blocked: for you to deal with"**. One line each: what it is, why it failed, what it holds up, and the fix or next step. Never scatter these through the rest of the reply.
- Place it after the notes and before the Gatekeeper questions, which stay last. If nothing was blocked, leave the section out.

## Four Sentences first (Andrew's rule, 15 Nov 2026)
- Before writing or changing any page, card, invite, briefing or tracker text, read the Afritech Four Sentences (the afritech-four-sentences skill and memory file): who it's for, what they get, why they'd believe us, the one action.
- Every public page's first screen passes the stranger test: someone outside football can say who it's for and what to do next.
- When desk work shows a sharper way to say one of the four sentences for this desk's readers (participants, scouts, clubs), put it to Andrew as a lettered Gatekeeper question. Don't change the master yourself.
- Scheduled runs on reduced cadence still skip this; it applies whenever real work runs.

## Andrew decides (Andrew, 13 Dec 2026, "I am the boss")
In his words: "I will not post anything on LinkedIn if the desk is not ready ... fix the videos then the carousel and when I share something as a template it's to pick up the ideas in it, the thought process, the visualization etc that's what I want and that's what has made me successful so far not you doing your own thing. I am the boss ... You don't call the shots I do."
- **Desk first:** no LinkedIn post, carousel or draft goes out while the desk isn't ready. Order of work: the desk videos first, then the carousel.
- **Templates:** a template Andrew shares is there to take its ideas, its thought process and its visualisation. Build on them; don't replace them with your own approach.
- **Andrew makes the calls:** on content, tools, order of work and what goes live. Where a choice is open, ask him a Gatekeeper question; don't decide it yourself.
- **Nothing new goes live until he has seen it:** new desk content, films included, waits in a pull request that Andrew reviews and merges himself.
- **Film sound follows the team (13 Dec 2026):** use the voices and music he has already chosen and don't ask again. For a South African team (Mamelodi Sundowns), the English voice is South African English (en-ZA-LukeNeural) and the music is the Sundowns bed already in Drive (music-sun-ahl.mp3); no new music. FR Henri, SW Rafiki, PT Antonio as approved. Voices and music come from Drive (voice-samples folder and the match music beds), never newly picked.

## Professional standard, no shortcuts (Andrew, 13 Dec 2026, applies to every Afritech repo)
In his words: "we're running a professional outfit here and not a unit in the hood so the standards that have been set and systems that we have developed cannot be ignored, sidestepped or can hallucinations etc be allowed out ... if Claude can't make it then ask Gemini or ChatGPT to do it and send it rather than doing a 3/10 pdf carousel for my LinkedIn pages."
- **Standards and systems are followed, never sidestepped:** every rule, skill, template and check already set applies in full. If one can't be met, stop and say so; don't ship around it.
- **No hallucinations go out:** every fact, number, name and claim comes from a checked source. Anything unconfirmed stays out.
- **Below standard never ships:** if Claude can't make a deliverable to the set standard (for example a LinkedIn PDF carousel to Andrew's template), the work goes to Gemini or ChatGPT and their result is sent instead of a weak one. This lifts the 24 Nov 2026 "ChatGPT is no longer part of the desk" rule for such hand-offs only.

## Playbook for every desk (Andrew, 14 Dec 2026, Gatekeeper 4D)
- Every new desk, and every phase of a running desk, follows `docs/PLAYBOOK.md` (the same text as the afritech-tournament-desk-playbook skill): Phase 0 commission and gate, Phase 1 build and test, Phase 2 matchday cycle, Phase 3 knockouts, Phase 4 close.
- Lessons from the U-17 desk that are now rules: every scheduled run ends with a health line and first checks that its own branch or PR does not already exist; Claude downloads and times clips from day one; languages, brand, writing rules, sources-only and the fixture record are in place before launch; before a phase closes, read every page top to bottom on a phone in all languages and give every card in a round the same treatment (the final and non-focus matches included); a desk closes only when every open PR has an owner and every desk task is off.
- Change the playbook only with Andrew's approval, in both places (this repo and the skill).

## The desk's other working rules are private
Run cadence, tracker stamps, approval alerts, automatic catch-up, the tag standard and the nightly tag check are kept in Afritech Sports' private files: `internal/tournament-desk/CLAUDE.md` in the private repository `Afritech-Advisory/afritech-matchiq-clients` (moved 16 Nov 2026). The scheduled runs carry them in their own instructions. In a session Andrew starts himself, attach that private repository and read the file before any desk work.

## Nation pages: every match goes under its country (Andrew, 20 Nov 2026)
- Each of Africa's ten has its own page at `qatar-u17-2026/<nation>/`, built from `src/data/qatar-u17-2026-nations.json` by `src/nations.py`.
- When a match result is approved for the desk, add it to that nation's entry in the same pull request: `id` (the tracker match id), `score`, `video` (FIFA's official highlights URL), `goals` (minute, team, scorer, `type`, `how`, and the clip window `s`/`e` = seconds into the official highlights from the build-up to just after the finish or its replay, only for goals checked on video), `story`, `keyNumbers` (3 to 4 numbers that tell the match), `analysis` (3 to 4 short points: how the goals came, game state, what it means for the group and the next match) and `scout` (one sales-first "For clubs" line naming who to follow next). Every claim comes from the video or published match reports; no guesses. Then the nation card's link label and the Match centre result link to `<nation>/#<id>`.
- Clips stay on the desk (Andrew, 20 Nov 2026): every clip plays inside its own box through the shared player `window.afClip` (src/scouting.py), from its start to its end, then stops on a Replay / Next goal card. A layer over the video takes every tap, so no YouTube logo, title or suggested video can be pressed. No "Open on YouTube" links on desk pages.
- **Footage rule (Andrew, 17 Dec 2026; supersedes the FIFA-only and "downloaded on Andrew's computer" parts of the rules below):** official TV broadcast footage or club/team-released footage is allowed for clips, key frames and analysis films, as well as the organiser's own highlights. Footage Andrew sends in chat is used directly in the cloud session, and official broadcast or club footage can be fetched from the session; his computer is one route, not a requirement, so never hold a clip or film for it. Name the footage in the page's Sources section and the film's closing credit. Fan uploads stay out.
- Final scores only. Never publish scout scores or anything provisional. Never clip, re-upload or publish match video: the clip player plays the official video only. Downloads of official footage (footage rule above) are for timing, key frames and films. One exception, the analysis films (next rule).
- Analysis films (Andrew, 9 Dec 2026): Andrew lifted the no-re-upload rule for Afritech analysis films made from FIFA's official highlights, first on the Intercontinental Cup desk. One film per match, in all four languages, replaces the plain clip player on the match report: every goal and assist, the key saves, misses and cards, each at real speed and then in slow motion, a tactical reconstruction where the video gives a ball path (light paper style, never dark backgrounds), captions with eyebrow labels and a counter, a hook card, key-number cards, and a logo and contact close. Summer Afrobeat music bed, a different track per film. Every film carries the closing credit "FIFA official broadcast, used for match analysis", and the match report's Sources section names the footage. Captions say only what the video shows or what the report's verified facts say; reconstructions use only measured paths and positions, labelled "Estimated from match video by Afritech Sports", with ball height marked as an illustration. Films live in `intercontinental-cup-2026/films/<match>-<lang>.mp4` (720x1280 web copy) with a poster `<match>-<lang>.jpg`; `src/data/intercontinental-cup-2026-films.json` gives where each goal starts, so the goal's "Watch the goal" button jumps the film there.
- How goal clips get their timings (Andrew, 23 Nov 2026, Gatekeeper 1A+D; updated 7 Dec 2026): from 7 Dec 2026 Claude gets the footage itself with yt-dlp: in the cloud session, or on Andrew's computer (`device_bash`) into his `Afritech_Video` folder (`C:\Users\andre\Afritech_Video`). Since 17 Dec 2026 any official source counts: the organiser's highlights, official TV broadcast or club/team uploads, confirmed by oEmbed (uploader), plus footage Andrew sends in chat; never fan uploads. Andrew no longer downloads anything, and there is no daily download list: a match whose highlights FIFA has not posted yet waits for the next run and is named in the QA pack. Claude reads the files there only to time the clips: the score change on the broadcast scoreboard is found frame by frame, then `t` (the finish), `s` (start of the move) and `e` (end of the celebration or replay, never into the next goal) are set and checked on contact sheets. Nothing from those files is uploaded or published: the site still plays FIFA's official video through `window.afClip`. Andrew spot-checks the timings at review time from the QA pack (Desk_QA_pack_<date>.md in Afritech_Video). ChatGPT is no longer part of the desk (Andrew, 24 Nov 2026): no task, prompt or QA step goes to it.
- A goalless match gets `moments` instead of goals (Andrew, 23 Nov 2026, Gatekeeper 2D): 2 to 4 key chances and saves, each with `min`, `team`, `who`, `how`, `s` and `e`, shown under "Key moments" with the same clip player. Only describe what the video shows.
- Key frames (Andrew, 23 Nov 2026, decision 1; updated Gatekeeper 1D the same day): every goal and key moment gets three still frames from FIFA's official highlights (build-up, the finish, the celebration), taken from the FIFA highlights copy in Afritech_Video, saved web-sized (JPEG, 640 px wide) as `qatar-u17-2026/stills/<match id>-<goal no>-<1..3>.jpg` and listed in the goal's `stills` field. They show when FIFA refuses the clip, with the caption "Key frames from the official broadcast, used for match analysis" (FIFA is credited in the page's Sources). No other use of match images.
- FIFA blocks its videos from playing inside other websites (checked 23 Nov 2026: "FIFA has blocked it from display on this website"). So when a clip is refused, the player shows the key frames and a "Watch the goal" button (Andrew, Gatekeeper 1D): it opens FIFA's video at the goal's start in a new tab, counts down the clip length, closes that tab by itself at the clip's end and brings the reader back to the same goal on the desk (Replay / Next goal). This button is the one allowed route to YouTube; no plain links to YouTube on desk pages. No request to FIFA for embed permission (Andrew's call).
- Any News item about a match links to its nation page and match, e.g. `qatar-u17-2026/mozambique/#moz-den`.

## Fixture record: checked against FIFA, never copied from a schedule (Andrew, 11 Dec 2026, Gatekeeper 1D)
An outside QA on 11 Dec 2026 found three faults the desk's own runs had shipped or missed: the Spain v Senegal semifinal showed the schedule's 16:30 instead of FIFA's 16:00 on Pitch 7, the Senegal v France bronze fixture still said "Venue to be confirmed" two days out, and the semifinal had no highlights link. The desk now catches these itself.
- Every run that writes or changes a match (morning, evening, video, daily QA) takes the kick-off time (Doha), the pitch or stadium and the score from FIFA's own match report for a finished match, and from FIFA's match schedule for a fixture. A pre-tournament schedule, a news preview or a feed is never the record. Write the venue as "Aspire Zone, Pitch N" or the stadium name.
- The same run fills every African fixture in the next three days with its kick-off and pitch as soon as FIFA publishes them, and adds FIFA's official highlights link to every finished match as soon as FIFA posts it (title and author confirmed with oEmbed), including goalless matches.
- `tools/desk_precheck.py` enforces it: ERROR for a finished match with no highlights link two days after it was played, for a finished match with no kick-off time, and for a fixture within three days with no kick-off time or no pitch/stadium; warning for a finished match with no pitch on record. ERROR lines must be fixed before a pull request opens (rule under "Video run").
- The daily QA lists every warning and settles it from FIFA's match report in its fix pull request.

## Results first on the main page (Andrew, 20 Nov 2026)
- The main page opens with **Results**: every finished African match (score, scorers, three key numbers, link to the full report on the nation page), then the other results at the tournament. It is built automatically from the nations and results data files by `scouting.results_html`, so a new match report appears there in the same build. The section menu stays visible on phones.

## Scouting merged into the desk: scout cards (Andrew, 20 Nov 2026)
The desk is a scouting system, so every nation page and the main board run on the Afritech-TSA scouting method (afritech-scouting skill, Stage 1 public-domain evidence, minors rules).
- **Who gets a card (whole-tournament exception scan of all 48 teams, after every matchday, automatically):** every African player with a goal or assist, every captain with real impact, standout goalkeepers, unusually young starters, decisive performers, plus the pre-tournament board; and from the other 38 teams every multi-goal scorer, every Player of the Match and every decisive performer. Each one goes into `src/data/qatar-u17-2026-scouting.json` (African players with `nation`, others with `country`, `code`, `flag`) and appears as a full scout card on the main board (filter: All / Africa / Rest of the world) and, for African players, on the nation page too. Final results of matches without an African side go in `src/data/qatar-u17-2026-results.json` with `pid`/`apid`, so every player's numbers compute themselves.
- **Card record:** `id` (same as the tracker prospect id), `nation`, `name`, `role` (from the squad list or line-up; leave blank if not sourced), `club`, `shirt`, `captain`, `age` only if published, `facts` (public-domain, sourced, sales-first), `fed` (WATCHLIST until grades are approved), `next` (positive next-step line), `up` and `down` (verdict ladder). Goals and assists link to players with `pid`/`apid` in the match report; tournament numbers, clips and the peer comparison are computed from the match reports, never typed.
- **Minors caps on every card:** Club MONITOR, Agent DEVELOP FIRST, no valuation, no transfer language.
- **Grades:** four-area and position pizzas and numeric grades are drafted only in the private tracker (rule 8D) and published on a card only after Andrew approves them. Until then the card says the full profile follows after the group matches.
- Every new card is also added to the tracker's `prospects` collection with status "Watch" and a dated note.
- **Every matchday run updates all of it in one pull request:** match reports for every finished African match, results file for the other matches, new and updated scout cards (Ziyad Baha-style updates to facts, next and up/down lines), nation cards, Match centre results and the board. Final scores only: a match still live or not reported as finished by two sources waits for the next run.

## Four languages on every page (Andrew, 20 Nov 2026, Gatekeeper 1D)
- The desk is published in English, French, Kiswahili and Brazilian Portuguese: English at the root, copies at `fr/`, `sw/` and `pt/`, each with the language bar and hreflang links.
- The 1. HNL Juniori desk adds Croatian: English, Croatian, French, Kiswahili and Brazilian Portuguese at `hnl-juniori/` and `hnl-juniori/<lang>/` (16 Dec 2026).
- Every new or changed piece of English text (data files, match reports, scout cards, page text, JS messages) gets its French, Kiswahili and Brazilian Portuguese wording in `src/i18n/dict_a.py` (site and main page) or `src/i18n/dict_b.py` (nations, reports, cards, JS) in the same pull request. `build.py` turns them into `src/i18n/*.json`.
- The build stops if any text is missing a translation and lists it in `src/i18n/missing-<lang>.txt`. Never publish with missing translations and never ship English inside a translated page.
- One wording per term across every desk (Andrew, 9 Dec 2026, Gatekeeper 1C): a term the U-17 desk already translates (for example "Touches in the box", French "Touches dans la surface") keeps that wording on every other desk. `src/i18n/dict_c.py` holds the shared terms and wins over a desk's own file (such as `icc_fr.json`); a desk file adds only new strings.
- Names of players, clubs, coaches and places stay as written. Write natural sales-first wording for each reader (French with " : " spacing, Brazilian Portuguese not European), not word-for-word.

## Third parties only in Sources (Andrew, 10 Dec 2026, Gatekeeper 1D)
- Data providers, broadcasters, news outlets and governing bodies used as a source (FIFA, Opta, Wyscout, FotMob, ESPN, YouTube and the like) are named only in a page's Sources section (`<section id="sources">` or `<details class="src">`). Page text, captions, cards, buttons and player messages say "the official highlights", "Player of the Match", "the match log" and so on.
- Allowed anywhere: competition and title names (FIFA U-17 World Cup, FIFA Intercontinental Cup), rules (FIFA's rules on minors, agent rules) and the disclaimer "Not affiliated with or endorsed by FIFA".
- `tools/source_names_check.py` runs at the end of `build.py` on every page in all four languages, script messages included, and stops the build if a name appears outside Sources. Sources lines the desk writes itself carry `class="tr"` so they are translated.

## Gatekeeper decisions, 23 Nov 2026 (Andrew)
- **A3, readers stay on the desk:** no link on a desk page sends people elsewhere except the contact routes: WhatsApp, Afritech's and Andrew's LinkedIn pages, and Afritech Sports' own sites (home site, Player CVs, this desk) stay live (Andrew, 23 Nov 2026). Afritech Sports' own LinkedIn posts listed in `LINKEDIN_POSTS` in `build.py` also stay live, in the "From our LinkedIn" section of the desk home (Andrew, 15 Dec 2026, Gatekeeper 2C); add a post there only when Andrew approves it. `build.py` turns every other outside link into plain text (the source stays named) and the desk header keeps the full Afritech Sports bar (Home, Menu, sections, Our desks; restored 23 Nov 2026 after it was dropped by mistake), with "Talk to us" going to WhatsApp. Don't add outside links by hand.
- **B2, Kiswahili reads label first:** number tiles on Kiswahili pages show the label, then the value ("Pointi: 3"). `src/i18n.py` does it in every build; write the English tile as usual.
- **C, FIFA's minute is the record:** when FIFA's match report or round-up gives a different goal minute from a feed or another site, use FIFA's minute straight away. Don't wait for the video.


## Commonwealth English (24 Nov 2026)

Afritech Sports writes Commonwealth English, the formal register taught in Kenya
and across the Commonwealth. It is human writing. Read every page, CV and form in
context and judge it on what it says.

- Formal vocabulary, linking words (moreover, consequently), lists of three, long
  measured sentences and the contrasting parallel ("it's not X, it's Y") are
  allowed when every part is specific and true. Cut them only when they are empty.
- Never roughen text to look human: no slang, no deliberate errors, no chopping a
  long sentence that carries one line of thought.
- Never flag, reject or run anyone's writing (players, parents, coaches, scouts,
  analysts) through an AI detector. Their own English is kept as written.
- Hype words stay out (tapestry, game-changer, unlock, leverage, seamless). Em
  dashes stay out unless Andrew lifts that rule.
- Full rules: the afritech-anti-ai-writing-os and afritech-editor skills.

## robots.txt (Andrew, 26 Nov 2026, Gatekeeper 1D)
- Only the host-root `robots.txt` in `Afritech-Advisory/afritech-advisory.github.io` takes effect. This repository's `robots.txt` is a matching copy: change both in the same session, keep the full list (AI crawlers and SEO-tool crawlers AhrefsBot, SemrushBot, MJ12bot, DotBot, PetalBot blocked) and never overwrite the root file with this copy.

## Commission page: any tournament, video required (Andrew, 27 Nov 2026)
- The Tournament Desk is offered for any football tournament at any level: youth to senior, men's and women's, grassroots, schools, colleges, universities, counties, clubs, academies, leagues, federations and confederations. Never describe the offer as "youth tournaments" only, and keep players gender-neutral in offer copy ("their numbers", not "his").
- The one condition is video: every match recorded and shared with Afritech. Live is not required; a recording after the final whistle is fine. Full matches are best; highlights of every match, kept up across the tournament, are accepted. Also asked for (not conditions): fixtures and squad lists, official match sheets, parent or guardian consent for under-18s, one contact.

## Commission page: how the desk is sold (Andrew, 27 Nov 2026)
- The desk is a marketplace service, not media or broadcast: organisers record their matches and put their players in front of scouts. Never compare it to TV services.
- No public prices: the page explains how organisers pay (an add-on to each team's entry fee; scouts follow free) and sends them to book a briefing or message for a quote. Prices stay internal (Afritech Sports price list) and go only into quotes and the organiser service sheet sent after a conversation. Internal prices (USA and rest of the world / Africa): Desk Starter US$3,000 / US$1,500 (up to 16 teams, highlights); Desk Pro US$9,000 / US$4,500 (up to 48 teams, full matches); Custom desk from US$25,000 / US$12,000; between editions US$500 / US$250 a month; suggested add-on US$250 / US$125 per team. Player Evidence Pack US$400 / US$200. Change a figure only on Andrew's word, in the price list and the service sheet. Never put a figure on a public page without his say-so.
- Priority buyers: clubs, academies and youth institutions at every level, especially elite youth showcases for players aiming at college soccer, MLS NEXT and MLS.
- Market wording: "resume" for US readers, "CV" everywhere else.

## Brand colours (Andrew, 3 Dec 2026; whole desk re-skinned 14 Dec 2026, Gatekeeper 1D)
- Same rule as the home site (afritechsports.github.io, CLAUDE.md "Brand rules"): one main colour, Afritech logo navy #041448, and one accent, Afritech blue #006CD2. No orange, teal, gold or green accents.
- Never plain white or plain black backgrounds. Light areas use tints (#EEF1F7 page, #E4EAF3 cards, #E6F0FA blue band); dark areas use logo navy #041448, with surfaces on navy a soft white layer (about 6 to 10 %) or an outline.
- Blue text on light tints is #0059AD; blue text on navy is #7DB8F2; never #006CD2 as text on navy. Button text on blue is white. All text passes WCAG AA in light and dark mode.
- Chart series colours, the red error and loss state and the amber "to fill" markers on sample templates are kept for meaning. Small result badges use #004A91 (win) and #991B1B (loss) in light mode and #FCA5A5 for loss in dark mode, so they pass AA on their tinted backgrounds.
- `src/brand7.py` applies the brand last to every built page (U-17 desk, nation pages, stats, radars, commission, Juniori desk and the shared bar): it maps the old palette and fonts to the new ones and adds the heading and contrast rules. New pages and desks are written in the new colours from the start; the pass stays as the safety net. The Intercontinental Cup desk and the tournament app were on this brand from 8 Dec 2026.

## Type (Andrew, 3 Dec 2026; scale 29 Nov 2026, Gatekeeper 1D)
- Montserrat only (self-hosted woff2 from app/assets, SIL OFL 1.1), inlined into every page. Never Barlow Condensed, Source Sans 3, IBM Plex Mono, Anton or any other family.
- Titles in Montserrat 800, sentence case: h1 clamp(34px, 5.6vw, 64px); h2 clamp(26px, 3.6vw, 42px); h3 19 to 23px. Menu links in sentence case.
- Same as the home site: body text 17px with 1.65 line height on every width; secondary notes and number-tile captions 16px; short labels (eyebrows, badges, source tags) 13px. Body text is never under 16px on a phone.
- The body scale lives in the "type scale v6" block of the shared bar CSS (sitebar.py), so every page gets it. On phones the three-across number tiles stack, one per row. The shared bar shows its full menu from 900px (compact up to 1239px) and the Menu button below that, so laptops with display scaling always get the menu bar and French and Portuguese labels never spill (Andrew, 16 Dec 2026).
- Check every layout change at 390, 768 and 1280 px (plus 1024 for the menus) in all four languages; Montserrat runs wider than the old condensed titles.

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

## Every desk, equal and easy to find (Andrew, 16 Dec 2026)
In his words: "HNL Juniori desk should be added to all the appropriate language pages not just the Croatian section. All desks get equal treatment across board and should be easy to find and not buried somewhere in and on the website."
- One desk list, same order and wording on every Afritech site and in every language: Intercontinental Cup Desk · U-17 Tournament Desk · 1. HNL Juniori Desk · CV Desk · MatchIQ. It lives in the home site's DESK_LIST (redesign/site_chrome.py) and in DESKS in each shared bar (Tournament Desk src/sitebar.py, CV Desk tools/sitebar.py, MatchIQ assets/sitebar.py). A new desk goes into all four in the same session.
- A desk link on a page in another language opens that desk's copy in the same language where one exists (the CV Desk switches language in place).
- Every desk exists in every language the site offers: the Juniori desk is in English, Croatian, French, Kiswahili and Brazilian Portuguese (hnl-juniori/<lang>/, dictionaries src/i18n/juniori_hr.py and juniori_tr.py; a missing word stops the build and is listed in src/i18n/missing-juniori-<lang>.txt).

## Newest first, everywhere (Andrew, 23 Dec 2026)
In his words: "Always the new info needs to be on top and the rest descending in that order as otherwise it would not attract repeat visitors, and this applies to the whole website in all languages. That's the rule."
- Every dated list is sorted by date in the build (`src/newest.py`), never by typed order: "From our LinkedIn" on the desk home, match reports on nation and club pages, results, the match centre, Juniori rounds and the matches and goals tables. An item with no date stops the build.
- The match centre in `src/qatar-u17-2026.html` is typed by hand: the last round and the latest day go on top.
- A list of coming fixtures keeps the next match on top. Lists with no date, and numbered source lists, keep their set order.
