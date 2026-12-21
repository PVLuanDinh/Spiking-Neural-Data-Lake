"""docs/ENGINE_STATUS.json agrees with tasks.md.

Added 2026-12-17 (Luan: "Close all the gaps"). One machine-readable row per plan row G0-G11. Its
'tasks_checked' must equal the task checkboxes in tasks.md, so the status file cannot claim a row
the plan has not closed. Each failure says how to fix it."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROWS = [f"G{i}" for i in range(12)]
BOX = re.compile(r"^\s*- \[([ xX])\] (T\d+a?) \[(G\d+)\]", re.M)


def status_problems(status, tasks_text, exists):
    boxes = {t: (mark != " ", g) for mark, t, g in BOX.findall(tasks_text)}
    rows = status["rows"]
    out = []
    if [r["row"] for r in rows] != ROWS:
        out.append(f"rows must be exactly {ROWS} in order: fix the 'row' fields")
    for r in rows:
        for t in r["tasks"]:
            if t not in boxes:
                out.append(f"{r['row']}: task {t} has no checkbox in tasks.md: fix the task id")
            elif boxes[t][1] != r["row"]:
                out.append(f"{r['row']}: tasks.md files {t} under {boxes[t][1]}: move the task id")
        checked = all(boxes.get(t, (False,))[0] for t in r["tasks"])
        if r["tasks_checked"] != checked:
            out.append(
                f"{r['row']}: tasks_checked={r['tasks_checked']} but tasks.md says {checked}: "
                f"set tasks_checked to {checked}"
            )
        if not r["tasks_checked"] and not r["blocker"]:
            out.append(f"{r['row']}: an open row needs a blocker: say what it waits on")
        if not r["evidence"]:
            out.append(f"{r['row']}: no evidence: name at least one evidence file")
        gone = [e for e in r["evidence"] if not exists(e)]
        out += [f"{r['row']}: evidence {e} does not exist: fix the path" for e in gone]
    return out


def test_status_matches_tasks():
    status = json.loads((ROOT / "docs" / "ENGINE_STATUS.json").read_text(encoding="utf-8"))
    tasks = (ROOT / status["tasks"]).read_text(encoding="utf-8")
    assert status_problems(status, tasks, lambda p: (ROOT / p).is_file()) == []


def test_status_red_wrong_done_missing_blocker_bad_path():
    tasks = "- [x] T1 [G0] a\n- [ ] T2 [G1] b\n"
    rows = [
        {"row": "G0", "tasks": ["T1"], "tasks_checked": False, "blocker": "x", "evidence": ["e"]}
    ]
    rows.append(
        {"row": "G1", "tasks": ["T2"], "tasks_checked": False, "blocker": "", "evidence": ["gone"]}
    )
    rest = {"tasks": [], "tasks_checked": True, "blocker": "", "evidence": ["e"]}
    rows += [{"row": f"G{i}", **rest} for i in range(2, 12)]
    got = status_problems({"rows": rows}, tasks, lambda p: p == "e")
    assert got == [
        "G0: tasks_checked=False but tasks.md says True: set tasks_checked to True",
        "G1: an open row needs a blocker: say what it waits on",
        "G1: evidence gone does not exist: fix the path",
    ]
