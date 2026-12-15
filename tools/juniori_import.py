"""HNL Juniori desk: turn a fresh Semafor collection into the desk's data file.

Input: a folder with clubs.json, table.json, matches.json and fixtures.json as collected from the federation's
match centre (one record per played match: line-ups, substitutions with minutes, goals, cards, coach), plus an
optional club_sites.json (squad positions, staff and official channels from the clubs' own sites).
Output: src/data/hnl-juniori-2026-27.json, the only file the build reads.

Run: python3 tools/juniori_import.py <collection folder> [--as-of YYYY-MM-DD]
Nothing is estimated: a value the source does not publish stays null. See docs/PLAYBOOK.md, "Refresh the Juniori desk"."""
import json, pathlib, sys, datetime

root = pathlib.Path(__file__).resolve().parent.parent
src = pathlib.Path(sys.argv[1])
as_of = sys.argv[sys.argv.index("--as-of") + 1] if "--as-of" in sys.argv else datetime.date.today().isoformat()
L = lambda f: json.loads((src / f).read_text())
clubs, table, matches, fixtures = L("clubs.json"), L("table.json"), L("matches.json"), L("fixtures.json")
sites = L("club_sites.json") if (src / "club_sites.json").exists() else []
name2id = {c["name"]: c["id"] for c in clubs}


# The federation's line-up position, in English or Croatian, mapped to the desk's four groups (Andrew, 15 Dec 2026:
# "on the website that info is there"). A position the line-up does not give stays None; it is never guessed.
POS = {"goalkeeper": "GK", "vratar": "GK", "defender": "DEF", "branič": "DEF", "branic": "DEF", "obrana": "DEF",
       "midfielder": "MID", "vezni": "MID", "vezni red": "MID", "forward": "FWD", "napadač": "FWD", "napadac": "FWD", "napad": "FWD"}


def pl(p):
    return {"id": p["semafor_id"], "name": p["name"], "shirt": p.get("shirt"), "start": p["starter"],
            "gk": p.get("position") == "Goalkeeper", "pos": POS.get((p.get("position") or "").strip().lower()), "cap": bool(p.get("captain")), "played": bool(p.get("played")),
            "on": p.get("sub_on_minute"), "off": p.get("sub_off_minute"), "min": p.get("minutes_semafor_convention")}


out_m = []
for m in matches:
    rec = {"id": m["id"], "round": m["round"], "date": m["date_iso"], "time": m["kickoff"], "venue": m["venue"],
           "attendance": m.get("attendance"), "home": name2id[m["home"]["name"]], "away": name2id[m["away"]["name"]],
           "score": [m["score"]["home"], m["score"]["away"]], "src": m["source_url"],
           "goals": [{"min": g["minute"], "st": g.get("stoppage"), "side": g["side"], "who": g["scorer"], "pid": g.get("scorer_id"),
                      "pen": bool(g.get("penalty")), "og": bool(g.get("own_goal"))} for g in m["goals"]],
           "cards": [{"min": c["minute"], "side": c["side"], "who": c.get("player"), "pid": c.get("player_id"), "card": c["card"],
                      "staff": bool(c.get("staff"))} for c in m["cards"]],
           "lineups": {}, "coach": {}}
    for s in ("home", "away"):
        lu = m["lineups"][s]
        rec["lineups"][s] = [pl(p) for p in lu["starting_xi"] + lu["substitutes"]]
        rec["coach"][s] = [{"name": st["name"], "id": st.get("semafor_id")} for st in lu.get("staff", [])]
    out_m.append(rec)

data = {
    "competition": "Prva HNL Juniori", "season": "2026/27", "as_of": as_of,
    "last_result": max(m["date"] for m in out_m),
    "source": table["source_url"],
    "clubs": [{"id": c["id"], "name": c["name"], "short": c["short_name"],
               "home_venues": [v["venue"] for v in c.get("home_venues_listed", [])]} for c in clubs],
    "table": [{"club": name2id[r["club"]], "p": r["played"], "w": r["won"], "d": r["drawn"], "l": r["lost"],
               "gf": r["goals_for"], "ga": r["goals_against"], "pts": r["points"]} for r in table["table"]],
    "matches": out_m,
    "fixtures": [{"round": f["round"], "date": f["date_iso"], "time": f.get("kickoff"), "venue": f.get("venue"),
                  "home": name2id[f["home"]], "away": name2id[f["away"]]} for f in fixtures],
    "sites": sites,
}
out = root / "src/data/hnl-juniori-2026-27.json"
out.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")))
print(out, len(out_m), "matches", len(data["fixtures"]), "fixtures", out.stat().st_size, "bytes")
