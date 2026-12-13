"""Turn FotMob match-details files (Opta data) into the Intercontinental Cup desk's player and team table.

Usage: python3 tools/icc_fotmob.py <fotmob json for ahl-auk> <fotmob json for sun-ahl> <fotmob json for pal-tol> <fotmob json for pal-sun>
Writes src/data/intercontinental-cup-2026-players.json. The raw FotMob files are kept in Afritech Sports'
private repository (internal/tournament-desk/intercontinental-cup-2026/data/), never in this public one.
Nothing is estimated: a stat the feed does not carry stays absent. FotMob does not publish xG or a shot map
for this competition, so neither is in the table."""
import json, pathlib, sys

root = pathlib.Path(__file__).resolve().parent.parent
IDS = {"ahl-auk": {"Al Ahli": "AHL", "Auckland FC": "AUK"}, "sun-ahl": {"Mamelodi Sundowns FC": "SUN", "Mamelodi Sundowns": "SUN", "Al Ahli": "AHL"},
       "pal-tol": {"Palmeiras": "PAL", "Toluca": "TOL"}, "pal-sun": {"Palmeiras": "PAL", "Mamelodi Sundowns FC": "SUN", "Mamelodi Sundowns": "SUN"}}
# Opta line-up slots: wide slots are wingers, centre-forward slots are strikers.
WIDE = {72, 78, 82, 88, 83, 87, 103, 107}
FWD = {104, 105, 106, 115}
KEEP = {  # desk key: FotMob stat title
    "rating": "FotMob rating", "minutes": "Minutes played", "goals": "Goals", "assists": "Assists", "own_goals": "Own goal",
    "shots": "Total shots", "on_target": "Shots on target", "off_target": "Shots off target", "blocked_shots": "Blocked shots",
    "chances": "Chances created", "big_chances_created": "Big chances created", "big_missed": "Big chances missed",
    "passes": "Accurate passes", "long_balls": "Accurate long balls", "crosses": "Accurate crosses", "final_third": "Passes into final third",
    "touches": "Touches", "box_touches": "Touches in opposition box", "dribbles": "Successful dribbles", "dispossessed": "Dispossessed",
    "tackles": "Tackles", "interceptions": "Interceptions", "clearances": "Clearances", "blocks": "Blocks", "recoveries": "Recoveries",
    "dribbled_past": "Dribbled past", "duels_won": "Duels won", "duels_lost": "Duels lost", "aerials_won": "Aerial duels won",
    "ground_duels": "Ground duels won", "fouls": "Fouls committed", "fouled": "Was fouled", "offsides": "Offsides",
    "saves": "Saves", "saves_box": "Saves inside box", "conceded": "Goals conceded", "diving_saves": "Diving save",
    "punches": "Punches", "high_claims": "High claim", "sweeper": "Acted as sweeper", "throws": "Throws",
}
TEAM = {"possession": "BallPossesion", "shots": "total_shots", "on_target": "ShotsOnTarget", "off_target": "ShotsOffTarget",
        "blocked": "blocked_shots", "woodwork": "shots_woodwork", "in_box": "shots_inside_box", "out_box": "shots_outside_box",
        "big_chances": "big_chance", "big_missed": "big_chance_missed_title", "passes_total": "passes", "acc_passes": "accurate_passes",
        "own_half": "own_half_passes", "opp_half": "opposition_half_passes", "long_balls": "long_balls_accurate", "crosses": "accurate_crosses",
        "box_touches": "touches_opp_box", "offsides": "Offsides", "tackles": "matchstats.headers.tackles", "interceptions": "interceptions",
        "blocks": "shot_blocks", "clearances": "clearances", "saves": "keeper_saves", "duels_won": "duel_won", "ground_duels": "ground_duels_won",
        "aerials": "aerials_won", "dribbles": "dribbles_succeeded", "yellow": "yellow_cards", "red": "red_cards", "fouls": "fouls", "corners": "corners"}


def val(s):
    """FotMob gives 'n', 'n (p%)' or {value,total}; return [value, total] or value."""
    if isinstance(s, dict):
        return [s.get("value"), s["total"]] if s.get("total") is not None else s.get("value")
    if isinstance(s, str) and "(" in s:
        return int(s.split()[0])
    return s


def team_stats(d, period):
    out = [{}, {}]
    for blk in d["content"]["stats"]["Periods"][period]["stats"]:
        for s in blk["stats"]:
            for k, fk in TEAM.items():
                if s["key"] == fk and s["stats"][0] is not None:
                    raw = s.get("rawStats") or [{"value": v} for v in s["stats"]]
                    for i in (0, 1):
                        r = raw[i]
                        out[i][k] = [r["value"], r["total"]] if r.get("total") is not None else r["value"]
    return out


def group(slot, usual, replaced=None):
    if usual == 0:
        return "GK"
    if usual == 1:
        return "DEF"
    if slot is None:  # substitute: midfielders stay midfielders, forwards take the forward role they replaced
        if usual == 2:
            return "MID"
        return "ST" if replaced == "ST" else "WING"
    if slot in WIDE:
        return "WING"
    if slot in FWD:
        return "ST"
    return "MID"


def match(path, mid):
    d = json.loads(pathlib.Path(path).read_text())
    codes = IDS[mid]
    stats = {p["id"]: p for p in d["content"]["playerStats"].values()}
    players, slots = [], {}
    events = d["content"]["matchFacts"]["events"]["events"]
    swaps = {}
    for e in events:
        if e["type"] == "Substitution":
            on, off = e["swap"][0], e["swap"][1]
            swaps[int(on["id"])] = (int(off["id"]), e["time"], e.get("overloadTime") or 0)
    for side in ("homeTeam", "awayTeam"):
        t = d["content"]["lineup"][side]
        code = codes[t["name"]]
        for started, lst in ((True, t["starters"]), (False, t["subs"])):
            for p in lst:
                perf = p.get("performance", {})
                if not started and not perf.get("substitutionEvents"):
                    continue
                rec = {"id": p["id"], "name": p["name"], "team": code, "shirt": p.get("shirtNumber"), "age": p.get("age"),
                       "country": p.get("countryName"), "started": started, "slot": p.get("positionId"), "usual": p.get("usualPlayingPositionId"),
                       "potm": bool(perf.get("playerOfTheMatch"))}
                if started:
                    rec["group"] = group(rec["slot"], rec["usual"])
                    slots[p["id"]] = rec["group"]
                for se in perf.get("substitutionEvents", []):
                    rec["off" if se["type"] == "subOut" else "on"] = se["time"]
                if not started and p["id"] in swaps:
                    off, tm, ov = swaps[p["id"]]
                    rec["replaced"] = off
                    rec["on_added"] = ov
                st = {}
                for blk in stats.get(p["id"], {}).get("stats", []):
                    for k, title in KEEP.items():
                        if title in blk["stats"] and k not in st:
                            st[k] = val(blk["stats"][title]["stat"])
                rec["stats"] = st
                players.append(rec)
    for r in players:
        if not r["started"]:
            r["group"] = group(None, r["usual"], slots.get(r.get("replaced")))
    t_all, t1, t2 = team_stats(d, "All"), team_stats(d, "FirstHalf"), team_stats(d, "SecondHalf")
    lu = d["content"]["lineup"]
    g = d["general"]
    return {"id": mid, "fotmob": g["matchId"], "utc": d["content"]["matchFacts"]["infoBox"]["Match Date"]["utcTime"],
            "home": codes[lu["homeTeam"]["name"]], "away": codes[lu["awayTeam"]["name"]],
            "formation": {codes[lu[s]["name"]]: lu[s].get("formation") for s in ("homeTeam", "awayTeam")},
            "team": {"all": t_all, "h1": t1, "h2": t2}, "players": players}


if __name__ == "__main__":
    out = {"source": "FotMob match centre (Opta data), read 9 and 13 Dec 2026", "matches": [match(sys.argv[1], "ahl-auk"), match(sys.argv[2], "sun-ahl"), match(sys.argv[3], "pal-tol"), match(sys.argv[4], "pal-sun")]}
    f = root / "src/data/intercontinental-cup-2026-players.json"
    f.write_text(json.dumps(out, ensure_ascii=False, indent=1))
    for m in out["matches"]:
        print(m["id"], len(m["players"]), "players", {g: sum(1 for p in m["players"] if p["group"] == g and p["stats"].get("minutes", 0) >= 45) for g in ("GK", "DEF", "MID", "WING", "ST")})
