"""Reader for RECURRENCE-REACH-PREDATA-1205.md r2: python read.py <out_dir>. Labels per problem over
brain seeds 100-107, exactly as the text defines them."""

import json
import sys
from pathlib import Path

SEEDS = range(100, 108)


def seed_valid(row):
    c0, c2 = row["C0"], row["C2_tin"]["2"]
    if c0["ENC0"]["lines_moved"] == 0:
        return False, "ENC0 moved 0"
    for arm in ("NEG", "ZERO"):
        if not c0[arm]["params_differ"] or c2[arm] == 0:
            return False, f"{arm} not shown to act"
    return True, ""


def label(rows):
    if any("error" in r for r in rows):
        return "NOT READ (bind error)"
    valid = [r for r in rows if seed_valid(r)[0]]
    if not valid:
        return "VOID"
    moved = [max(r["C0"][a]["lines_moved"] for a in ("NEG", "ZERO")) for r in valid]
    vmoved = [max(r["C0"][a]["v_moved"] for a in ("NEG", "ZERO")) for r in valid]
    answers = [max(r["C0"][a]["answers_changed"] for a in ("NEG", "ZERO")) for r in valid]
    if all(m == 0 for m in moved) and all(v == 0 for v in vmoved):
        return "BLIND"
    if all(m > 0 for m in moved):
        return "REACHES ANSWERS" if all(a > 0 for a in answers) else "REACHES LINES"
    return "MIXED"


def main(out):
    data = {s: json.loads((Path(out) / f"seed-{s}.json").read_text()) for s in SEEDS}
    commits = {d["commit"] for d in data.values()}
    print("commits", commits, "dirty", any(d["dirty"] for d in data.values()))
    problems = [r["problem"] for r in data[SEEDS[0]]["rows"]]
    latch = [(s, r["problem"]) for s, d in data.items() for r in d["rows"] if r["r2_fault_after"]]
    print("R2 latch closed after:", latch or "never")
    for pid in problems:
        rows = [next(r for r in data[s]["rows"] if r["problem"] == pid) for s in SEEDS]
        lab = label(rows)
        line = f"{pid:8s} {lab:22s}"
        if "error" not in rows[0]:
            void = [s for s, r in zip(SEEDS, rows) if not seed_valid(r)[0]]
            c0 = lambda a, k: [r["C0"][a][k] for r in rows]  # noqa: E731
            line += (
                f" NEG lines {c0('NEG', 'lines_moved')} ans {c0('NEG', 'answers_changed')}"
                f" | ZERO lines {c0('ZERO', 'lines_moved')} ans {c0('ZERO', 'answers_changed')}"
                f" | of {rows[0]['C0']['line_values']} lines, {rows[0]['C0']['probes']} probes"
                f" | intact correct {[r['C0']['intact_correct'] for r in rows]}"
                f" | JOIN8 lines {[r['C0']['JOIN8']['lines_moved'] for r in rows]}"
                f" ans {[r['C0']['JOIN8']['answers_changed'] for r in rows]}"
                f" | JOIN1 lines max {[max(j['lines_moved'] for j in r['C0']['JOIN1'].values()) for r in rows]}"
                f" | C1 NEG lines {[r['C1']['NEG']['lines_moved'] for r in rows]}"
                f" | C2 T2 NEG {[r['C2_tin']['2']['NEG'] for r in rows]}"
                f" | C3 x16 {[r['C3_scale']['16'] for r in rows]}"
            )
            if void:
                line += f" | VOID seeds {void}"
        else:
            line += " " + rows[0]["error"]
        print(line)


if __name__ == "__main__":
    main(sys.argv[1])
