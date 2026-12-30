> **Moved on 30 December 2026.** This desk runs from the main website: https://afritechsports.github.io/tournament-desk/
> The pages here only forward old links there, because those links are in posts, emails and PDFs. Never delete this repository, and don't run the build here: it would overwrite the forwarding pages.
> Work on the desk in https://github.com/AfritechSports/tournament-desk, where `tools/old_address.py` writes these pages.

# Afritech Tournament Desk

> **Working rules for Claude (all runs):** follow `CLAUDE.md`. Anything that goes out (briefings, emails, WhatsApp, posts) is a copy-ready block, one per channel; notes for Andrew go in a separate section after it. Deliver complete packages in one reply.

Public, customer-facing tournament scouting coverage from Afritech Sports Technology and Innovation Group Limited.

Live address (GitHub Pages, `main`, root folder): https://afritech-advisory.github.io/Afritech-Advisory-afritech-tournament-desk/

| Path | What it is |
|---|---|
| `index.html` | Home: lists every live tournament desk, with the Afritech contact block |
| `qatar-u17-2026/index.html` | FIFA U-17 World Cup Qatar 2026: Africa's ten nations, players to watch, match centre |
| `qatar-u17-2026/share.png` | 1200×630 link preview card |
| `src/` | Page sources. Run `python3 build.py` to rebuild the published pages (inlines fonts and the emblem) |

Everything in this repo is public. Customer-safe material only.

Flag images: `src/flags/`, rendered from [flag-icons](https://github.com/lipis/flag-icons) v7.2.3 (MIT licence, © Panayiotis Lipiridis).
