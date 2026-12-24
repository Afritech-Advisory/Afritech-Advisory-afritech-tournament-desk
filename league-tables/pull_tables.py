#!/usr/bin/env python3
"""Afritech Sports open-source league-table puller.

Step 1, every day: a fixed Playwright scraper per federation site (free, no AI).
Step 2, only when step 1 fails its checks: an AI browser agent (Browser Use + a local
open-weight model through Ollama), whose answer must pass the same checks.
Nothing is guessed: a table that fails both steps is not overwritten, and the status
file says it is stale and why.
"""
import argparse
import asyncio
import csv
import datetime as dt
import json
import re
import sys
from pathlib import Path

from playwright.async_api import async_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
from checks import ROW_SCORE, check_table, live_result  # noqa: E402
from sites import SITES  # noqa: E402

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
NUM = re.compile(r"^[+\-−]?\d+$")
LIVE_MAX_DAYS = 3  # a "live" page that keeps the table back for longer than this is a fault, not a match


def to_int(s):
    return int(str(s).strip().replace("−", "-").replace("+", ""))


class LiveMatch(Exception):
    """The table is being updated by a match in play."""


async def dismiss(page, names):
    for name in names:
        try:
            btn = page.get_by_role("button", name=name, exact=True)
            if await btn.count() and await btn.first.is_visible():
                await btn.first.click(timeout=3000)
                await page.wait_for_timeout(500)
        except Exception:
            pass


async def goto(page, url, tries=3):
    """Federation sites can be slow from abroad: retry before giving up."""
    last = None
    for attempt in range(1, tries + 1):
        try:
            await page.goto(url, wait_until="domcontentloaded", timeout=90000)
            return
        except Exception as exc:  # noqa: BLE001
            last = exc
            print(f"[goto] {url} attempt {attempt} failed: {type(exc).__name__}")
            await page.wait_for_timeout(10000 * attempt)
    raise last


async def scrape_fkf(page, site):
    await goto(page, site["url"])
    table = page.locator("table").filter(has=page.locator("caption", has_text=re.compile("overall", re.I))).first
    await table.locator("tbody tr").first.wait_for(timeout=45000)
    await dismiss(page, ["Decline", "Not now"])
    rows = []
    trs = table.locator("tbody tr")
    for i in range(await trs.count()):
        cells = [c.strip() for c in await trs.nth(i).locator("td").all_inner_texts()]
        if len(cells) < 10:
            continue
        m = re.match(r"\s*(\d+)", cells[0])
        team = cells[1].split("\n")[0].strip()
        nums = cells[2:10]
        if not m or not all(NUM.match(x) for x in nums):
            continue
        p, w, d, l, gf, ga, gd, pts = (to_int(x) for x in nums)
        rows.append(dict(pos=int(m.group(1)), team=team, p=p, w=w, d=d, l=l, gf=gf, ga=ga, gd=gd, pts=pts))
    return rows


async def scrape_ferwafa(page, site):
    await goto(page, site["url"])
    table = page.locator("table").filter(has=page.locator("th", has_text=re.compile(r"^\s*Pts\s*$"))).first
    await table.wait_for(timeout=30000)
    heading = await table.evaluate(
        "(t) => { let el=t; while (el && el.parentElement) { el=el.parentElement; const h=el.querySelector('h2'); if (h) return h.textContent.trim(); } return ''; }"
    )
    if heading.strip().lower() != "women":
        raise RuntimeError(f"table heading is '{heading}', expected 'Women'; the page has changed")
    rows = []
    trs = table.locator("tbody tr")
    for i in range(await trs.count()):
        cells = [c.strip() for c in await trs.nth(i).locator("td").all_inner_texts()]
        if len(cells) < 7 or not all(NUM.match(x) for x in [cells[0]] + cells[2:7]):
            continue
        rows.append(dict(pos=to_int(cells[0]), team=cells[1], p=to_int(cells[2]), gf=to_int(cells[3]),
                         ga=to_int(cells[4]), gd=to_int(cells[5]), pts=to_int(cells[6])))
    return rows


async def scrape_rpl(page, site):
    """rwandapremierleague.rw draws its table from divs, not a <table>.
    Each club row holds the club's logo (alt '<club> logo'); its text reads
    pos, club, P, W, D, L, GF, GA, GD, PTS, then form letters and next fixtures.
    During a match the club's score and the minute follow its name, and the match already counts in the totals."""
    await goto(page, site["url"])
    await page.locator('img[alt$=" logo"]').first.wait_for(state="attached", timeout=45000)
    texts = await page.evaluate(
        r"""() => { const out=[]; const seen=new Set();
        const isNum = s => /^[+\-\u2212]?\d+$/.test(s);
        for (const img of document.querySelectorAll('img[alt$=" logo"]')) {
          let el = img.parentElement;
          while (el && (el.innerText||'').split('\n').map(s=>s.trim()).filter(isNum).length < 9) el = el.parentElement;
          if (!el || seen.has(el)) continue; seen.add(el);
          out.push(el.innerText.split('\n').map(s=>s.trim()).filter(Boolean));
        } return out; }"""
    )
    return parse_rpl(texts)


def parse_rpl(texts):
    live = [" ".join(x for x in lines[1:4] if not NUM.match(x))
            for lines in texts if len(lines) > 3 and NUM.match(lines[0]) and any(ROW_SCORE.search(x) for x in lines[1:3])]
    if live:
        raise LiveMatch(", ".join(live))
    rows = []
    for lines in texts:
        if len(lines) < 10 or not NUM.match(lines[0]) or not all(NUM.match(x) for x in lines[2:10]):
            continue
        p, w, d, l, gf, ga, gd, pts = (to_int(x) for x in lines[2:10])
        rows.append(dict(pos=to_int(lines[0]), team=lines[1], p=p, w=w, d=d, l=l, gf=gf, ga=ga, gd=gd, pts=pts))
    return rows


SCRAPERS = {"fkf": scrape_fkf, "ferwafa": scrape_ferwafa, "rpl": scrape_rpl}


async def run_fixed(keys):
    results = {}
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(headless=True)
        for key in keys:
            site = SITES[key]
            ctx = await browser.new_context(user_agent=UA, locale="en-GB", viewport={"width": 1400, "height": 1000})
            page = await ctx.new_page()
            try:
                rows = await SCRAPERS[key](page, site)
                errors, warnings = check_table(rows, site)
                results[key] = dict(rows=rows, errors=errors, warnings=warnings, method="fixed scraper")
            except LiveMatch as exc:
                results[key] = live_result(exc, "fixed scraper")
            except Exception as exc:  # noqa: BLE001
                results[key] = dict(rows=[], errors=[f"scraper error: {type(exc).__name__}: {exc}"[:300]], warnings=[], method="fixed scraper")
            if results[key]["errors"]:
                try:
                    title = await page.title()
                    body = await page.locator("body").inner_text(timeout=5000)
                    signs = ("you have been blocked", "Performing security verification", "verifies you are not a bot")
                    if "Cloudflare" in title or "Just a moment" in title or any(x in body for x in signs):
                        # A site's bot protection is its decision: report it, never try to get round it.
                        results[key]["blocked"] = True
                        results[key]["errors"] = ["BLOCKED: the site's Cloudflare bot protection stops GitHub's servers"]
                except Exception:  # noqa: BLE001
                    pass
                try:
                    dbg = Path("logs/debug"); dbg.mkdir(parents=True, exist_ok=True)
                    await page.screenshot(path=str(dbg / f"{key}.png"), full_page=True)
                    (dbg / f"{key}.html").write_text(await page.content(), encoding="utf-8")
                except Exception:  # noqa: BLE001
                    pass
            await ctx.close()
    return results


def age_days(then, now):
    a, b = (dt.datetime.strptime(x, "%Y-%m-%dT%H:%M:%SZ") for x in (then, now))
    return (b - a) / dt.timedelta(days=1)


def write_outputs(out, previous, results, pulled_at):
    out.mkdir(parents=True, exist_ok=True)
    status = []
    long_rows = []
    for key, site in SITES.items():
        res = results.get(key)
        path = out / f"{key}.csv"
        prev_path = previous / f"{key}.csv" if previous else None
        if res and not res["errors"]:
            with path.open("w", newline="", encoding="utf-8") as fh:
                wr = csv.writer(fh)
                wr.writerow(site["columns"] + ["source_url", "pulled_at_utc", "method"])
                for r in res["rows"]:
                    wr.writerow([r.get(c, "") for c in site["columns"]] + [site["url"], pulled_at, res["method"]])
            state, table_time = "OK", pulled_at
        else:
            state, table_time = "FAILED - table not updated", ""
            if res and res.get("blocked"):
                state = "BLOCKED by the site for cloud servers - table not updated"
            if prev_path and prev_path.exists() and not (res and res.get("blocked")):
                path.write_bytes(prev_path.read_bytes())
                with prev_path.open(encoding="utf-8") as fh:
                    first = next(csv.DictReader(fh), None)
                table_time = first["pulled_at_utc"] if first else ""
                state = "STALE - showing last good pull"
                if res and res.get("live") and table_time and age_days(table_time, pulled_at) <= LIVE_MAX_DAYS:
                    state = "LIVE MATCH - showing last good pull"
        if path.exists():
            with path.open(encoding="utf-8") as fh:
                for r in csv.DictReader(fh):
                    long_rows.append({"federation": site["federation"], "competition": site["competition"], **r})
        status.append({
            "site": key, "federation": site["federation"], "competition": site["competition"],
            "state": state, "method": res["method"] if res else "", "clubs": len(res["rows"]) if res else 0,
            "table_pulled_at_utc": table_time, "run_at_utc": pulled_at, "source_url": site["url"],
            "errors": "; ".join(res["errors"]) if res else "not run",
            "warnings": "; ".join(res["warnings"]) if res else "",
        })
    cols = ["federation", "competition", "pos", "team", "p", "w", "d", "l", "gf", "ga", "gd", "pts", "source_url", "pulled_at_utc", "method"]
    with (out / "all_tables.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        wr.writeheader()
        wr.writerows(long_rows)
    with (out / "status.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(status[0].keys()))
        wr.writeheader()
        wr.writerows(status)
    (out / "status.json").write_text(json.dumps(status, indent=2, ensure_ascii=False), encoding="utf-8")
    return status


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="out")
    ap.add_argument("--previous", default="", help="folder with the last published CSVs")
    ap.add_argument("--sites", default=",".join(SITES))
    ap.add_argument("--force-fallback", default="", help="comma list of sites to send to the AI agent (test)")
    ap.add_argument("--fallback-results", default="", help="JSON written by ai_fallback.py")
    args = ap.parse_args()
    keys = [k for k in args.sites.split(",") if k]
    out = Path(args.out)
    pulled_at = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    if args.fallback_results:
        fixed = json.loads((out / "fixed_results.json").read_text())
        ai = json.loads(Path(args.fallback_results).read_text())
        tests = {}
        for key, res in ai.items():
            if fixed.get(key, {}).get("live"):
                continue  # read during a match: the AI's copy would hold the same unfinished totals
            if not fixed.get(key, {}).get("errors"):
                # Forced test: the fixed scraper passed, so keep its table and record how the agent did.
                fr = {(r["pos"], r["team"]): r for r in fixed[key]["rows"]}
                same = sum(1 for r in res["rows"] if fr.get((r["pos"], r["team"])) and all(
                    fr[(r["pos"], r["team"])].get(c) == r.get(c) for c in SITES[key]["columns"]))
                tests[key] = dict(method=res["method"], agent_rows=len(res["rows"]), rows_identical_to_fixed=same,
                                  fixed_rows=len(fixed[key]["rows"]), agent_check_errors=res["errors"])
            else:
                fixed[key] = res
        (out / "ai_fallback_test.json").write_text(json.dumps(tests, indent=2, ensure_ascii=False))
        print(f"[ai test] {json.dumps(tests)}")
        results = fixed
    else:
        results = asyncio.run(run_fixed(keys))
        (out).mkdir(parents=True, exist_ok=True)
        (out / "fixed_results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False))
        forced = [k for k in args.force_fallback.split(",") if k]
        need = sorted(({k for k, r in results.items() if r["errors"] and not r.get("blocked")} | set(forced))
                      - {k for k, r in results.items() if r.get("live")})
        (out / "needs_fallback.txt").write_text("\n".join(need))
        for key, res in results.items():
            print(f"[fixed] {key}: {len(res['rows'])} rows, errors={res['errors']}, warnings={len(res['warnings'])}")
        print(f"[fixed] sent to AI agent: {need or 'none'}")
    status = write_outputs(out, Path(args.previous) if args.previous else None, results, pulled_at)
    for s in status:
        print(f"[status] {s['site']}: {s['state']} via {s['method']} ({s['clubs']} clubs) {s['errors']}")


if __name__ == "__main__":
    main()
