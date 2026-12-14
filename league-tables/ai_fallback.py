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
from checks import check_table  # noqa: E402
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


async def run_one(key, model, base_url):
    site = SITES[key]
    domain = site["url"].split("/")[2]
    task = (
        f"Open {site['url']} . {site['agent_hint']} "
        "Copy every row of the league table exactly as the page shows it, from first to last place. "
        "Do not guess, round or fill any value. If you cannot find the table, set found to false and return no rows. "
        "Do not sign in, accept terms, or leave the site."
    )
    browser = Browser("chromium", headless=True, captcha_solver=False, allowed_domains=[domain, "*." + ".".join(domain.split(".")[-2:])])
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
            out[key] = await run_one(key, model, base_url)
        except Exception as exc:  # noqa: BLE001
            out[key] = dict(rows=[], errors=[f"agent error: {type(exc).__name__}: {exc}"[:300]], warnings=[], method=f"AI agent fallback ({model})")
        print(f"[ai] {key}: {len(out[key]['rows'])} rows, errors={out[key]['errors']}")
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
