#!/usr/bin/env python3
"""Tournament Desk pre-check: run this before Claude looks at any video.

It does the routine checks with plain code, so the video run spends its
effort only on what needs eyes (timing goals, checking key frames).

What it checks, with no AI involved:
  1. Gaps: every finished African match without a FIFA video link, goal
     timings (s, t, e), key frames, or key moments for a goalless match.
  2. Data errors: timings out of order, clips running into the next goal,
     clips too short or too long, goal count not matching the score,
     key frame files listed but missing, broken video links.
  3. The Afritech_Video folder (with --video-dir): which highlight files are
     there, which gap each one fills, and which matches still need a
     download. Only video files in the top of the folder are read; working
     folders such as _desk_work and older QA packs are skipped.
  4. Score changes (with --scoreboard, needs ffmpeg and tesseract): reads
     the broadcast score bar once a second and lists the times the score
     changes, so Claude only looks at a short window around each goal.

It then writes a work plan capped at --max-matches (the run's hard limit),
in order: matches whose file is already in the folder first, newest first.

Usage (from the repo root):
  python3 tools/desk_precheck.py
  python3 tools/desk_precheck.py --video-dir "C:\\Users\\andre\\Afritech_Video" \
      --scoreboard --max-matches 6 --out precheck.json

Exit code 0 when the data has no errors (gaps are normal), 1 when it does.
Standard library only; runs on Windows, macOS and Linux.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NATIONS = ROOT / "src" / "data" / "qatar-u17-2026-nations.json"
STILLS = ROOT / "qatar-u17-2026" / "stills"
VIDEO_EXT = {".mp4", ".mkv", ".webm", ".mov", ".m4v"}
YT_ID = re.compile(r"(?:v=|youtu\.be/)([A-Za-z0-9_-]{11})(?:[&?#]|$)")
CLIP_MIN, CLIP_MAX = 3, 45  # seconds a goal clip may run

# Names as FIFA's highlight titles may write them, mapped to the desk's names.
ALIASES = {
    "cote d'ivoire": ["ivory coast", "cote divoire", "cote d ivoire"],
    "korea republic": ["south korea", "korea"],
    "china pr": ["china"],
    "usa": ["united states"],
    "dominican republic": ["dominican rep"],
    "costa rica": [],
    "new caledonia": [],
}


def norm(text: str) -> str:
    """Lower case, no accents, letters and digits only, single spaces."""
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = text.lower().replace("\u2019", "'")
    return re.sub(r"[^a-z0-9']+", " ", text).replace("'", "").strip()


def name_forms(team: str) -> list[str]:
    forms = {norm(team)}
    for key, alts in ALIASES.items():
        if norm(key) == norm(team):
            forms.update(norm(a) for a in alts)
    return sorted(forms, key=len, reverse=True)


def total_goals(score: str) -> int | None:
    m = re.match(r"\s*(\d+)\s*-\s*(\d+)", score or "")
    return int(m.group(1)) + int(m.group(2)) if m else None


def check_matches(data: dict) -> tuple[list[dict], list[str], list[str]]:
    """Return (per-match status, errors, warnings)."""
    rows, errors, warns = [], [], []
    for nation in data["nations"]:
        for order, m in enumerate(nation.get("matches", [])):
            mid, score = m.get("id", "?"), m.get("score")
            if not score:
                continue  # not played yet
            goals = m.get("goals") or []
            needs = []
            video = m.get("video", "")
            if not video:
                needs.append("video link")
            elif not YT_ID.search(video):
                errors.append(f"{mid}: video link is not a YouTube watch link: {video}")
            n = total_goals(score)
            if n is not None and n != len(goals):
                warns.append(f"{mid}: score {score} has {n} goals, data lists {len(goals)} "
                             "(a shoot-out or own goal note may explain it)")
            if n == 0 and not m.get("moments"):
                needs.append("key moments (goalless)")
            untimed = [i + 1 for i, g in enumerate(goals) if g.get("s") is None]
            if untimed:
                needs.append(f"timings for goal {', '.join(map(str, untimed))}")
            no_stills = [i + 1 for i, g in enumerate(goals) if len(g.get("stills") or []) < 3]
            if no_stills:
                needs.append(f"key frames for goal {', '.join(map(str, no_stills))}")
            clips = list(goals) + list(m.get("moments") or [])
            for i, g in enumerate(clips):
                tag = f"{mid} clip {i + 1} ({(g.get('min', '?') + ' ' + g.get('who', '')).strip()})"
                s, t, e = g.get("s"), g.get("t"), g.get("e")
                if s is None and t is None and e is None:
                    continue
                if None in (s, e) or not all(isinstance(x, (int, float)) for x in (s, e)):
                    errors.append(f"{tag}: s and e must both be numbers (s={s}, e={e})")
                    continue
                if t is not None and not (s <= t <= e):
                    errors.append(f"{tag}: finish {t}s is outside the clip {s}s to {e}s")
                if not s < e:
                    errors.append(f"{tag}: clip ends ({e}s) before it starts ({s}s)")
                elif not CLIP_MIN <= e - s <= CLIP_MAX:
                    warns.append(f"{tag}: clip is {e - s}s long (expected {CLIP_MIN} to {CLIP_MAX}s)")
                if i + 1 < len(goals) and i < len(goals):
                    nxt = goals[i + 1]
                    if nxt.get("t") is not None and e > nxt["t"]:
                        errors.append(f"{tag}: clip runs past the next goal's finish ({e}s > {nxt['t']}s)")
                for f in g.get("stills") or []:
                    if not (STILLS / f).exists():
                        errors.append(f"{tag}: key frame {f} is listed but not in qatar-u17-2026/stills/")
            rows.append({
                "id": mid, "nation": nation.get("name"), "home": m.get("home"),
                "away": m.get("away"), "date": m.get("date", ""), "order": order,
                "score": score, "video": video, "needs": needs,
            })
    return rows, errors, warns


def scan_folder(folder: Path, rows: list[dict]) -> dict:
    """Match top-level video files to matches. Never opens sub-folders."""
    files = sorted(p for p in folder.iterdir() if p.is_file() and p.suffix.lower() in VIDEO_EXT)
    newest = {}
    for pattern in ("Desk_QA_pack_*.md", "DOWNLOAD_LIST_*.txt"):
        found = sorted(folder.glob(pattern))
        newest[pattern.split("_*")[0]] = found[-1].name if found else None
    skipped = sorted(p.name for p in folder.iterdir() if p.is_dir())
    matched, unused = {}, []
    for f in files:
        key = norm(f.stem)
        hit = None
        for r in rows:
            if not (r["home"] and r["away"]):
                continue
            if any(h in key for h in name_forms(r["home"])) and any(a in key for a in name_forms(r["away"])):
                hit = r["id"]
                break
        if hit:
            matched.setdefault(hit, f.name)
        else:
            unused.append(f.name)
    return {"files": [f.name for f in files], "matched": matched, "unmatched_files": unused,
            "newest": newest, "skipped_folders": skipped}


def read_scoreboard(video: Path, crop: str, every: float = 1.0) -> list[dict]:
    """OCR the score bar once a second; return the times the score changes.

    A hint for Claude, not a final answer: Claude still confirms each goal on
    a short window sheet. Returns [] if ffmpeg or tesseract is missing.
    """
    if not (shutil.which("ffmpeg") and shutil.which("tesseract")):
        return []
    w, h, x, y = (int(v) for v in re.split(r"[x+]", crop))
    changes, last = [], None
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(
            ["ffmpeg", "-loglevel", "error", "-i", str(video), "-vf",
             f"fps=1/{every},scale=1280:720,crop={w}:{h}:{x}:{y},scale={w * 3}:{h * 3},format=gray",
             str(Path(tmp) / "s%05d.png")], check=True)
        for i, png in enumerate(sorted(Path(tmp).glob("s*.png"))):
            out = subprocess.run(["tesseract", str(png), "-", "--psm", "7"],
                                 capture_output=True, text=True).stdout
            m = re.search(r"(\d{1,2})\s*[-:\u2013]\s*(\d{1,2})", out)
            if not m:
                continue
            score = (int(m.group(1)), int(m.group(2)))
            if last is not None and score != last and sum(score) == sum(last) + 1:
                changes.append({"at": round(i * every, 1), "score": f"{score[0]}-{score[1]}"})
            last = score
    return changes


def day(date: str) -> int:
    """'Wednesday 25 November' -> 1125, so later matches sort first."""
    m = re.search(r"(\d{1,2})\s+(November|December)", date or "")
    return (11 if m and m.group(2) == "November" else 12) * 100 + int(m.group(1)) if m else 0


def build_plan(rows, folder_info, limit):
    todo = [r for r in rows if r["needs"]]
    have = folder_info["matched"] if folder_info else {}
    for r in todo:
        r["file"] = have.get(r["id"])
    # Files already in the folder first (those gaps are ours to close), then newest.
    todo.sort(key=lambda r: (r["file"] is None, -day(r["date"])))
    return todo[:limit], todo[limit:]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--video-dir", type=Path, help="Afritech_Video folder")
    ap.add_argument("--scoreboard", action="store_true", help="read score changes from each planned file")
    ap.add_argument("--crop", default="150x18+40+15",
                    help="score bar box on a 1280x720 frame, WxH+X+Y (default %(default)s)")
    ap.add_argument("--max-matches", type=int, default=6, help="hard limit on matches per run")
    ap.add_argument("--out", type=Path, help="write the full report as JSON here")
    a = ap.parse_args()

    data = json.loads(NATIONS.read_text(encoding="utf-8"))
    rows, errors, warns = check_matches(data)
    folder = scan_folder(a.video_dir, rows) if a.video_dir else None
    plan, later = build_plan(rows, folder, a.max_matches)
    if a.scoreboard and a.video_dir:
        for r in plan:
            if r.get("file"):
                r["score_changes"] = read_scoreboard(a.video_dir / r["file"], a.crop)

    played = len(rows)
    done = sum(1 for r in rows if not r["needs"])
    report = {
        "checked": datetime.now().isoformat(timespec="minutes"),
        "matches_played": played, "matches_complete": done,
        "errors": errors, "warnings": warns, "folder": folder,
        "plan": plan, "left_for_next_run": [r["id"] for r in later],
        "need_download": [r["id"] for r in plan + later if r.get("file") is None],
    }
    if a.out:
        a.out.write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")

    p = print
    p(f"Pre-check {report['checked']}: {done} of {played} played African matches complete.")
    p(f"Data errors: {len(errors)} · warnings: {len(warns)}")
    for e in errors:
        p(f"  ERROR {e}")
    for w in warns:
        p(f"  warn  {w}")
    if folder:
        p(f"Folder: {len(folder['files'])} video files; skipped folders: {', '.join(folder['skipped_folders']) or 'none'}")
        p(f"  newest QA pack: {folder['newest'].get('Desk_QA_pack')} · newest download list: {folder['newest'].get('DOWNLOAD_LIST')}")
        if folder["unmatched_files"]:
            p("  files matching no gap (skip): " + "; ".join(folder["unmatched_files"]))
    p(f"Plan for this run (limit {a.max_matches}):")
    for r in plan:
        src = r.get("file") or "NOT IN FOLDER: add to download list"
        p(f"  {r['id']} {r['home']} v {r['away']} {r['score']}: {'; '.join(r['needs'])} [{src}]")
        for c in r.get("score_changes", []):
            p(f"      score change {c['score']} at {c['at']}s: check a window from {max(0, c['at'] - 9)}s to {c['at'] + 1}s")
    if later:
        p(f"Left for the next run: {', '.join(report['left_for_next_run'])}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
