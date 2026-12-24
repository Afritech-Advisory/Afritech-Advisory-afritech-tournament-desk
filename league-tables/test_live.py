#!/usr/bin/env python3
"""Tests the live match rule without the internet: python league-tables/test_live.py"""
import contextlib
import csv
import io
import json
import sys
import tempfile
from pathlib import Path
from unittest import mock

import pull_tables as pt
from checks import check_table, live_result, live_text

NOW = "2026-12-23T13:23:32Z"


def row(pos, team, *live):
    n = 18 - pos
    return [str(pos), team, *live, "17", str(n), "0", str(17 - n), str(n), str(17 - n), f"{2 * n - 17:+d}", str(3 * n), "W", "L", "@"]


CLEAN = [row(i, f"Club {i}") for i in range(1, 19)]


def swap(i, r):
    return [r if n == i else x for n, x in enumerate(CLEAN)]


def is_live(texts):
    try:
        pt.parse_rpl(texts)
        return False
    except pt.LiveMatch:
        return True


def outcome(res, read_at):
    """The state and the table published for the Rwandan men's league, with a last good table read at read_at."""
    with tempfile.TemporaryDirectory() as d:
        prev, out = Path(d, "prev"), Path(d, "out")
        prev.mkdir()
        if read_at:
            (prev / "rpl.csv").write_text(f"pos,team,pulled_at_utc\n1,Last good,{read_at}\n")
        st = {s["site"]: s for s in pt.write_outputs(out, prev, {"rpl": res}, NOW)}["rpl"]
        table = out / "rpl.csv"
        return st["state"].split(" - ")[0], next(csv.DictReader(table.open()))["team"] if table.exists() else None


def sent_to_ai(res, force):
    """What a run hands to the AI step."""
    async def fake(_):
        return {"rpl": res}
    with tempfile.TemporaryDirectory() as d, mock.patch.object(pt, "run_fixed", fake), \
            mock.patch.object(sys, "argv", ["x", "--out", d, "--force-fallback", force]), contextlib.redirect_stdout(io.StringIO()):
        pt.main()
        return Path(d, "needs_fallback.txt").read_text()


def after_ai(fixed, ai):
    """The state after the AI step gave a table that passes every check."""
    with tempfile.TemporaryDirectory() as d:
        out, prev = Path(d, "out"), Path(d, "prev")
        out.mkdir(), prev.mkdir()
        (prev / "rpl.csv").write_text("pos,team,pulled_at_utc\n1,Last good,2026-12-23T11:35:49Z\n")
        (out / "fixed_results.json").write_text(json.dumps({"rpl": fixed}))
        Path(d, "ai.json").write_text(json.dumps({"rpl": ai}))
        with mock.patch.object(sys, "argv", ["x", "--out", str(out), "--previous", str(prev), "--fallback-results", str(Path(d, "ai.json"))]), \
                contextlib.redirect_stdout(io.StringIO()):
            pt.main()
        return next(csv.DictReader((out / "rpl.csv").open()))["team"]


rows = pt.parse_rpl(CLEAN)
good = dict(rows=rows, errors=[], warnings=[], method="test")
broken = dict(rows=[], errors=["16 clubs, expected 18"], warnings=[], method="test")
live = live_result("test", "test")
CHECKS = {
    "no match: all 18 clubs are read and pass": len(rows) == 18 and check_table(rows, pt.SITES["rpl"])[0] == [],
    "score and minute in their own lines": is_live(swap(4, row(5, "Club 5", "0-0", "25'"))),
    "score at half-time": is_live(swap(4, row(5, "Club 5", "1-0", "HT"))),
    "score in the same line as the club": is_live(swap(4, row(5, "Club 5 0-0 25'"))),
    "page text: score then minute": live_text("GICUMBI FC\n0-0\n25'\n14"),
    "page text: stoppage time": live_text("Club 2-1 90+3'"),
    "page text: half-time": live_text("Club\n1-1\nHT"),
    "page text: live ticker": live_text("A 0-0 B \u2022 LIVE \u2022 5'"),
    "page text: season, menu and finished score are not live": not live_text("2026-2027\nLive\nWatch live\nA 2-1 B\nMatchweek 14"),
    "live keeps the last good table": outcome(live, "2026-12-23T11:35:49Z") == ("LIVE MATCH", "Last good"),
    "live for more than 3 days is a fault": outcome(live, "2026-12-19T11:35:49Z") == ("STALE", "Last good"),
    "live with no earlier table is a failure": outcome(live, None) == ("FAILED", None),
    "any other fault still says STALE": outcome(broken, "2026-12-23T11:35:49Z") == ("STALE", "Last good"),
    "a good read is published": outcome(good, "2026-12-23T11:35:49Z") == ("OK", "Club 1"),
    "live is not sent to the AI, also when forced": sent_to_ai(live, "rpl") == "",
    "any other fault still goes to the AI": sent_to_ai(broken, "") == "rpl",
    "an AI table cannot replace a live one": after_ai(live, good) == "Last good",
    "an AI table still replaces a broken read": after_ai(broken, good) == "Club 1",
}
for name, ok in CHECKS.items():
    print("ok  " if ok else "FAIL", name)
sys.exit(0 if all(CHECKS.values()) else 1)
