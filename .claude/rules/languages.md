---
paths:
  - "build.py"
  - "src/**"
  - "fr/**"
  - "sw/**"
  - "pt/**"
  - "hr/**"
---

# Languages

## Four languages on every page (Andrew, 20 Nov 2026, Gatekeeper 1D)
- The desk is published in English, French, Kiswahili and Brazilian Portuguese: English at the root, copies at `fr/`, `sw/` and `pt/`, each with the language bar and hreflang links.
- The 1. HNL Juniori desk adds Croatian: English, Croatian, French, Kiswahili and Brazilian Portuguese at `hnl-juniori/` and `hnl-juniori/<lang>/` (16 Dec 2026).
- Every new or changed piece of English text (data files, match reports, scout cards, page text, JS messages) gets its French, Kiswahili and Brazilian Portuguese wording in `src/i18n/dict_a.py` (site and main page) or `src/i18n/dict_b.py` (nations, reports, cards, JS) in the same pull request. `build.py` turns them into `src/i18n/*.json`.
- The build stops if any text is missing a translation and lists it in `src/i18n/missing-<lang>.txt`. Never publish with missing translations and never ship English inside a translated page.
- One wording per term across every desk (Andrew, 9 Dec 2026, Gatekeeper 1C): a term the U-17 desk already translates (for example "Touches in the box", French "Touches dans la surface") keeps that wording on every other desk. `src/i18n/dict_c.py` holds the shared terms and wins over a desk's own file (such as `icc_fr.json`); a desk file adds only new strings.
- Names of players, clubs, coaches and places stay as written. Write natural sales-first wording for each reader (French with " : " spacing, Brazilian Portuguese not European), not word-for-word.
