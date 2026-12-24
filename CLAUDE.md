# Working rules for Claude on Afritech projects

## Afritech Sports, every repository (short form, Andrew's yes 24 Dec 2026)
- Andrew decides on content, tools, order of work and what goes live. Where a choice is open, ask him a lettered Gatekeeper question; don't decide it yourself.
- A template he shares is there for its ideas, its thought process and its visualisation. Build on it; don't replace it with your own approach.
- New published content waits in a pull request until he has seen it and merged it. Nothing goes on LinkedIn while the work behind it isn't ready.
- Every rule, skill, template and check already set applies in full. If one can't be met, stop and say so; don't ship around it.
- Every fact, number, name and claim comes from a checked source. Anything unconfirmed stays out.
- If Claude can't make a deliverable to the set standard (for example a LinkedIn PDF carousel to his template), the work goes to Gemini or ChatGPT and their result is sent. Nothing weak ships.
- Before writing or changing any page, card, dashboard or text, read the Four Sentences (the afritech-four-sentences skill and memory file): who it's for, what they get, why they'd believe us, the one action. Every page's first screen passes the stranger test: someone outside football can say who it's for and what to do next. If not, rewrite before publishing. A sharper sentence goes to Andrew as a lettered Gatekeeper question; never change the master yourself.
- Anything that did not open or work, and everything left undone because of it, goes in one section headed "Blocked: for you to deal with". One line each: what it is, why it failed, what it holds up, the fix or next step. It sits after the notes and before the Gatekeeper questions, which stay last. Nothing blocked, no section.

## This desk only
- **Desk first:** no LinkedIn post, carousel or draft goes out while the desk isn't ready. Order of work: the desk videos first, then the carousel. New desk content, films included, waits in a pull request that Andrew reviews and merges himself.
- **Film sound follows the team (13 Dec 2026):** use the voices and music he has already chosen and don't ask again. For a South African team (Mamelodi Sundowns), the English voice is South African English (en-ZA-LukeNeural) and the music is the Sundowns bed already in Drive (music-sun-ahl.mp3); no new music. FR Henri, SW Rafiki, PT Antonio as approved. Voices and music come from Drive (voice-samples folder and the match music beds), never newly picked.
- Handing work to Gemini or ChatGPT when Claude can't meet the standard lifts the 24 Nov 2026 "ChatGPT is no longer part of the desk" rule for such hand-offs only.
- Scheduled runs on reduced cadence skip the Four Sentences step; it applies whenever real work runs.

## Read these before the work they cover
Each file holds Andrew's rules in full, moved word for word on 24 Dec 2026. Claude Code loads one by itself when a matching file is opened. Work that starts elsewhere, such as fetching footage or running a script, starts by reading its file.
- Nation pages, match reports, clips, footage, films, key frames, fixtures, results: `.claude/rules/nations-and-fixtures.md`
- Scout cards, grades, minors: `.claude/rules/scout-cards.md`
- Any new or changed text on a page: `.claude/rules/languages.md`
- Commission page, prices, how the desk is sold: `.claude/rules/commission.md`
- Any page's look, colours, fonts, sizes: `.claude/rules/brand-and-type.md`
- Before looking at any video: `.claude/rules/video-run.md` and `.claude/rules/nations-and-fixtures.md`

## Output format (Andrew's standing rule, 10 Nov 2026)
- Anything meant to go out (email, WhatsApp, post, briefing, client text) is given as a **copy-ready block**: final wording, links and dates filled in, nothing to edit except clearly marked [brackets]. One block per channel.
- Notes for Andrew (what changed, decisions, checks, instructions) go in a **separate section**, after the copy-ready blocks, and never inside them.
- Deliver the complete package in one reply: anticipate what goes with it (links, attachments, cover note, checklist) instead of sending it piece by piece.
- Be proactive: build what the task obviously needs without being asked. Keep replies short; no lectures or jargon.
- Gatekeeper questions go at the very end of the reply, after the notes, so Andrew never has to search for them (Andrew, 19 Nov 2026).

## Playbook for every desk (Andrew, 14 Dec 2026, Gatekeeper 4D)
- Every new desk, and every phase of a running desk, follows `docs/PLAYBOOK.md` (the same text as the afritech-tournament-desk-playbook skill): Phase 0 commission and gate, Phase 1 build and test, Phase 2 matchday cycle, Phase 3 knockouts, Phase 4 close.
- Lessons from the U-17 desk that are now rules: every scheduled run ends with a health line and first checks that its own branch or PR does not already exist; Claude downloads and times clips from day one; languages, brand, writing rules, sources-only and the fixture record are in place before launch; before a phase closes, read every page top to bottom on a phone in all languages and give every card in a round the same treatment (the final and non-focus matches included); a desk closes only when every open PR has an owner and every desk task is off.
- Change the playbook only with Andrew's approval, in both places (this repo and the skill).

## The desk's other working rules are private
Run cadence, tracker stamps, approval alerts, automatic catch-up, the tag standard and the nightly tag check are kept in Afritech Sports' private files: `internal/tournament-desk/CLAUDE.md` in the private repository `Afritech-Advisory/afritech-matchiq-clients` (moved 16 Nov 2026). The scheduled runs carry them in their own instructions. In a session Andrew starts himself, attach that private repository and read the file before any desk work.

## Third parties only in Sources (Andrew, 10 Dec 2026, Gatekeeper 1D)
- Data providers, broadcasters, news outlets and governing bodies used as a source (FIFA, Opta, Wyscout, FotMob, ESPN, YouTube and the like) are named only in a page's Sources section (`<section id="sources">` or `<details class="src">`). Page text, captions, cards, buttons and player messages say "the official highlights", "Player of the Match", "the match log" and so on.
- Allowed anywhere: competition and title names (FIFA U-17 World Cup, FIFA Intercontinental Cup), rules (FIFA's rules on minors, agent rules) and the disclaimer "Not affiliated with or endorsed by FIFA".
- `tools/source_names_check.py` runs at the end of `build.py` on every page in all four languages, script messages included, and stops the build if a name appears outside Sources. Sources lines the desk writes itself carry `class="tr"` so they are translated.

## Gatekeeper decisions, 23 Nov 2026 (Andrew)
- **A3, readers stay on the desk:** no link on a desk page sends people elsewhere except the contact routes: WhatsApp, Afritech's and Andrew's LinkedIn pages, and Afritech Sports' own sites (home site, Player CVs, this desk) stay live (Andrew, 23 Nov 2026). Afritech Sports' own LinkedIn posts listed in `LINKEDIN_POSTS` in `build.py` also stay live, in the "From our LinkedIn" section of the desk home (Andrew, 15 Dec 2026, Gatekeeper 2C); add a post there only when Andrew approves it. `build.py` turns every other outside link into plain text (the source stays named) and the desk header keeps the full Afritech Sports bar (Home, Menu, sections, Our desks; restored 23 Nov 2026 after it was dropped by mistake), with "Talk to us" going to WhatsApp. Don't add outside links by hand.
- **B2, Kiswahili reads label first:** number tiles on Kiswahili pages show the label, then the value ("Pointi: 3"). `src/i18n.py` does it in every build; write the English tile as usual.
- **C, FIFA's minute is the record:** when FIFA's match report or round-up gives a different goal minute from a feed or another site, use FIFA's minute straight away. Don't wait for the video.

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

## Commonwealth English (24 Nov 2026)

Afritech Sports writes Commonwealth English, the formal register taught in Kenya
and across the Commonwealth. It is human writing. Read every page, CV and form in
context and judge it on what it says.

- Formal vocabulary, linking words (moreover, consequently), lists of three and long
  measured sentences are allowed when every part is specific and true. Cut them only
  when they are empty.
- The contrasting parallel ("it's not X, it's Y") is banned everywhere (Andrew,
  24 Dec 2026).
- Never roughen text to look human: no slang, no deliberate errors, no chopping a
  long sentence that carries one line of thought.
- Never flag, reject or run anyone's writing (players, parents, coaches, scouts,
  analysts) through an AI detector. Their own English is kept as written.
- Hype words stay out (tapestry, game-changer, unlock, leverage, seamless). Em
  dashes stay out unless Andrew lifts that rule.
- Full rules: the afritech-anti-ai-writing-os and afritech-editor skills.

## robots.txt (Andrew, 26 Nov 2026, Gatekeeper 1D)
- Only the host-root `robots.txt` in `Afritech-Advisory/afritech-advisory.github.io` takes effect. This repository's `robots.txt` is a matching copy: change both in the same session, keep the full list (AI crawlers and SEO-tool crawlers AhrefsBot, SemrushBot, MJ12bot, DotBot, PetalBot blocked) and never overwrite the root file with this copy.
