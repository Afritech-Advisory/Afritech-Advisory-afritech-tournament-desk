---
paths:
  - "build.py"
  - "src/**"
  - "app/**"
  - "tools/video-tour/**"
---

# Brand and type

## Brand colours (Andrew, 3 Dec 2026; whole desk re-skinned 14 Dec 2026, Gatekeeper 1D)
- Same rule as the home site (afritechsports.github.io, .claude/rules/design.md "Brand rules"): one main colour, Afritech logo navy #041448, and one accent, Afritech blue #006CD2. No orange, teal, gold or green accents.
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
