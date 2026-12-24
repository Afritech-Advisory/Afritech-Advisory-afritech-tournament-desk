#!/usr/bin/env python3
"""AI fallback: only for sites whose fixed scraper failed its checks.

Browser Use (MIT) drives a headless Chromium. The model is an open-weight model
served locally by Ollama on the same runner, so there is no paid key and no sign-up.
The agent's table must pass the same arithmetic checks as the fixed scraper;
otherwise it is rejected and the last good table stays in place.
"""
import argparse
import asyncio
import json
import os
import sys
import time
from pathlib import Path

from pydantic import BaseModel

os.environ.setdefault("ANONYMIZED_TELEMETRY", "false")
os.environ.setdefault("BROWSER_USE_CLOUD_SYNC", "false")

from browser_use import Agent, Browser, ChatOpenAI  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from checks import check_table, live_result, live_text  # noqa: E402
from sites import SITES  # noqa: E402


class Row(BaseModel):
    pos: int
    team: str
    p: int
    w: int | None = None
    d: int | None = None
    l: int | None = None
    gf: int
    ga: int
    gd: int
    pts: int


class Table(BaseModel):
    found: bool
    rows: list[Row]


async def extract_from_text(key, model, base_url):
    """First try: load the page with Playwright, hand its visible text to the local model, ask for the table as JSON."""
    import httpx
    from playwright.async_api import async_playwright
    from pull_tables import UA, goto

    site = SITES[key]
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(headless=True)
        page = await (await browser.new_context(user_agent=UA, locale="en-GB")).new_page()
        await goto(page, site["url"])
        await page.wait_for_timeout(8000)
        for name in ("Decline", "Not now", "Odbijam"):
            try:
                b = page.get_by_role("button", name=name, exact=True)
                if await b.count() and await b.first.is_visible():
                    await b.first.click(timeout=3000)
            except Exception:  # noqa: BLE001
                pass
        area = page.locator("main") if await page.locator("main").count() else page.locator("body")
        text = (await area.first.inner_text())[:20000]
        await browser.close()
    if live_text(text):
        return live_result("the page shows a match in play", "AI fallback: page text (not sent to the model)")
    schema = Table.model_json_schema()
    prompt = (
        f"Below is the visible text of a football federation web page. {site['agent_hint']}\n"
        "Return the league table as JSON with every club from first to last place, copying numbers exactly. "
        "Do not guess or fill any value. If there is no league table in the text, set found to false.\n\n" + text
    )
    start = time.time()
    async with httpx.AsyncClient(timeout=1500) as client:
        r = await client.post(base_url.replace("/v1", "") + "/api/chat", json={
            "model": model, "stream": False, "format": schema,
            "options": {"temperature": 0, "num_ctx": 16384},
            "messages": [{"role": "user", "content": prompt}],
        })
        r.raise_for_status()
        data = Table.model_validate_json(r.json()["message"]["content"])
    rows = [row.model_dump() for row in data.rows] if data.found else []
    errors, warnings = check_table(rows, site)
    return dict(rows=rows, errors=errors, warnings=warnings,
                method=f"AI fallback: page text read by local model ({model}, {round(time.time() - start)}s)")


async def run_one(key, model, base_url):
    site = SITES[key]
    domain = site["url"].split("/")[2]
    task = (
        f"Open {site['url']} . {site['agent_hint']} "
        "Copy every row of the league table exactly as the page shows it, from first to last place. "
        "Do not guess, round or fill any value. If you cannot find the table, set found to false and return no rows. "
        "Do not sign in, accept terms, or leave the site."
    )
    browser = Browser("chromium", headless=True, allowed_domains=[domain, "*." + ".".join(domain.split(".")[-2:])])
    llm = ChatOpenAI(model, base_url=base_url, api_key="ollama", temperature=0)
    agent = Agent(task, llm=llm, browser=browser, output_model_schema=Table, judge=False)
    start = time.time()
    history = await agent.run(max_steps=12, timeout=1500)
    secs = round(time.time() - start)
    data = history.structured_output
    rows = [r.model_dump() for r in data.rows] if data and data.found else []
    errors, warnings = check_table(rows, site)
    return dict(rows=rows, errors=errors, warnings=warnings, method=f"AI agent fallback ({model}, {secs}s)")


async def main_async(keys, model, base_url):
    out = {}
    for key in keys:
        try:
            out[key] = await extract_from_text(key, model, base_url)
        except Exception as exc:  # noqa: BLE001
            out[key] = dict(rows=[], errors=[f"text read error: {type(exc).__name__}: {exc}"[:300]], warnings=[], method=f"AI fallback: page text ({model})")
        print(f"[ai text] {key}: {len(out[key]['rows'])} rows, errors={out[key]['errors']}")
        if out[key]["errors"] and not out[key].get("live"):
            # Second try: let the browser agent find and read the table (e.g. if the page moved).
            try:
                out[key] = await run_one(key, model, base_url)
            except Exception as exc:  # noqa: BLE001
                out[key] = dict(rows=[], errors=[f"agent error: {type(exc).__name__}: {exc}"[:300]], warnings=[], method=f"AI agent fallback ({model})")
            print(f"[ai agent] {key}: {len(out[key]['rows'])} rows, errors={out[key]['errors']}")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sites-file", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default=os.getenv("FALLBACK_MODEL", "qwen2.5:7b"))
    ap.add_argument("--base-url", default=os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434/v1"))
    args = ap.parse_args()
    keys = [k.strip() for k in Path(args.sites_file).read_text().splitlines() if k.strip() in SITES]
    res = asyncio.run(main_async(keys, args.model, args.base_url)) if keys else {}
    Path(args.out).write_text(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
