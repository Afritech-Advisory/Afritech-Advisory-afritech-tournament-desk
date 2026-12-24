"""Arithmetic checks every table must pass before it is published. Nothing is filled in or guessed."""
import re

SCORE = r"\d{1,2}\s*[-\u2013]\s*\d{1,2}"
# A score with the minute or HT after it ("0-0 25'", "1-0 HT"), or a ticker that says a match is live.
LIVE_TEXT = re.compile(rf"(?<![\d-]){SCORE}\s+(?:\d{{1,3}}(?:\s*\+\s*\d+)?\s*['\u2019\u2032]|HT\b)|\u2022\s*LIVE\s*\u2022")
ROW_SCORE = re.compile(rf"(?:^|\s){SCORE}(?:\s|$)")


def live_text(text):
    """True when page text shows a match being played. Federation sites count it in the table before it ends."""
    return bool(LIVE_TEXT.search(text))


def live_result(what, method):
    """The result for a table read during a match: nothing is taken from it."""
    return dict(rows=[], errors=[f"live match, totals not final: {what}"], warnings=[], live=True, method=method)


def check_table(rows, site):
    errors, warnings = [], []
    n = len(rows)
    if n == 0:
        return ["no rows"], warnings
    if n != site["expected_teams"]:
        errors.append(f"{n} clubs, expected {site['expected_teams']}")
    if [r["pos"] for r in rows] != list(range(1, n + 1)):
        errors.append("positions are not 1..n in order")
    teams = [r["team"] for r in rows]
    if any(not t for t in teams) or len(set(teams)) != n:
        errors.append("empty or repeated club name")
    has_wdl = "w" in site["columns"]
    needed = [col for col in site["columns"] if col != "team"]
    missing = [f"pos {r.get('pos')} {r.get('team')}" for r in rows if any(r.get(col) is None for col in needed)]
    if missing:
        return errors + [f"missing numbers for {', '.join(missing[:3])}"], warnings
    for r in rows:
        tag = f"pos {r['pos']} {r['team']}"
        if r["gf"] - r["ga"] != r["gd"]:
            errors.append(f"{tag}: GF-GA != GD")
        if has_wdl:
            if r["w"] + r["d"] + r["l"] != r["p"]:
                errors.append(f"{tag}: W+D+L != P")
            if 3 * r["w"] + r["d"] != r["pts"]:
                warnings.append(f"{tag}: points differ from 3W+D (possible deduction)")
    if sum(r["gf"] for r in rows) != sum(r["ga"] for r in rows):
        errors.append("league goals for != goals against")
    if has_wdl:
        if sum(r["w"] for r in rows) != sum(r["l"] for r in rows):
            errors.append("league wins != losses")
        if sum(r["d"] for r in rows) % 2:
            errors.append("league draws total is odd")
    # Points must be in non-increasing order down the table.
    pts = [r["pts"] for r in rows]
    if any(a < b for a, b in zip(pts, pts[1:])):
        errors.append("points not in descending order")
    return errors, warnings
