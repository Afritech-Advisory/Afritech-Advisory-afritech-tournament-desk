# Quarto 2 on a MatchIQ report: comparison (18 Dec 2026)

Gatekeeper 3C (Andrew, 18 Dec 2026): watch for the January 2027 release, and render one MatchIQ report in Quarto 2 to compare with how we build reports today.

**Report used:** the public edition of the MatchIQ coach report Home 2-1 Away (Croatian U19 league, November 2026). It is `matches/2026-11-28-trnje-lokomotiva-u19/report.pdf` in the MatchIQ repository. We rebuilt its cover and verdict (pages 1 and 2) word for word in `docs/q2-trial/report.qmd`, styled with the desk brand (`brand.css`: Montserrat, navy #041448, blue tints). Screenshots are in `docs/screenshots/q2/`.

**Tool:** q2 2.0.54 (`pip install quarto2`), on Linux.

## Results

| Test | Result |
|---|---|
| HTML page | Works. It renders in 0.14 s, takes our brand CSS and Montserrat, and the two-column and number-tile layouts come out right at 390 px and 1280 px with no sideways scrolling. |
| PDF (our coach reports are 7-page PDFs) | **Refused.** PDF and Typst need Pandoc 3.13 or newer. This container has 3.1.3, and the newest Pandoc on PyPI is 3.9, so we could not produce a PDF. |
| One self-contained file (MatchIQ rule: a report must work offline) | **Not met.** `embed-resources: true` is ignored. The page still loads 8 separate files (Bootstrap and scripts, 484 KB in a side folder). |
| Football minute marks | **Must be escaped.** The new parser stops the render on `54'` ("Closed Quote Without Matching Open Quote"), so every minute must be written `54\'`. It then prints a curly mark (54’), not the straight mark our reports use. |
| Four languages | Not tested further. Quarto 2 has no translation step like the desk's; each language would need its own `.qmd`. |

## What this means
Quarto 2 can make a branded HTML report quickly, but it cannot yet make the two things MatchIQ reports need: a PDF and a single file that works offline. The current build stays.

**Next check:** when the January 2027 release is out, re-run this same file (`docs/q2-trial/report.qmd`) and test three things: PDF output, `embed-resources`, and minute marks. If all three pass, render the full 7-page report and compare it page by page with the current PDF.
