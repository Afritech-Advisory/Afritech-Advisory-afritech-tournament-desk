#!/usr/bin/env python3
"""Copy the saved questions for "Ask your match" from the pinned afritech_matchdata package
(requirements-keymoments.txt) into src/data/saved-questions.json, so the desk build never imports it.

    pip install -r requirements-keymoments.txt && python tools/sync_saved_questions.py [--check]

Each entry: id, question, spec (the filter), read (the "How we read your question" line with the team
left out; the page shows the team beside it) and us (true when "we" or "our" must be a team on the page).
--check exits 1 when the file and the package differ, so a package bump cannot leave stale questions.
"""
import json
import pathlib
import sys

from afritech_matchdata import ask

OUT = pathlib.Path(__file__).resolve().parent.parent / "src/data/saved-questions.json"


def entries():
    out = []
    for q in ask.saved_questions():
        spec = q["spec"]
        # the desk's moments carry the back five only (defenders_bypassed), so its filters cannot answer a
        # saved question about a back three or back four: stop here rather than answer it wrongly
        if spec.get("back_line") not in (None, 5):
            raise SystemExit(f"saved question {q['id']} asks about a back {spec['back_line']}: the desk carries "
                             "the back five only; add back_three/back_four to src/keymoments.py first")
        out.append({"id": q["id"], "question": q["question"], "spec": spec,
                    "read": ask.read_line({k: v for k, v in spec.items() if k != "team"}),
                    "us": spec.get("team") == "us"})
    return out


def main(argv):
    text = json.dumps({"about": "Saved questions for Ask your match, copied from the pinned afritech_matchdata "
                                "package by tools/sync_saved_questions.py. Do not edit by hand.",
                       "questions": entries()}, indent=1, ensure_ascii=False) + "\n"
    if "--check" in argv:
        same = OUT.exists() and OUT.read_text(encoding="utf-8") == text
        print("saved questions in step with the package" if same else f"{OUT} differs from the package: run without --check")
        return 0 if same else 1
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
