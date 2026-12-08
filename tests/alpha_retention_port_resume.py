"""RESUME of the (a) re-run on 50166-50173 (A+B 07:49Z) after the 07:25Z container restart,
driver tests/alpha_retention_port.py UNCHANGED (405575eb). Two steps:

check JSONL: re-run ONE finished job (50166 i.S0C0) in memory; its row must equal the stored line
byte for byte (json.dumps(row, sort_keys=True, default=repr)), else stop and report.
resume JSONL: run only the jobs absent from JSONL (Pool(4)), append one line each, then read ONCE
over all 16 rows and write JSONL's sibling .json (refused if it exists).

Usage: PYTHONPATH=src:tests python tests/alpha_retention_port_resume.py check|resume JSONL
"""

import json
import multiprocessing
import pathlib
import sys

import alpha_retention_port as drv

CHECK_JOB = (50166, "i.S0C0")


def _line(row):
    return json.dumps(row, sort_keys=True, default=repr)


def _rows(path):
    return [json.loads(x) for x in path.read_text().splitlines() if x.strip()]


def check(path):
    stored = {
        (r["seed"], r["P"]): line
        for r, line in zip(_rows(path), path.read_text().splitlines(), strict=True)
    }
    again = _line(drv.one_run(CHECK_JOB))
    same = again == stored[CHECK_JOB]
    print("CHECK", CHECK_JOB, "byte-identical" if same else "DIFFERS", flush=True)
    if not same:
        pathlib.Path(str(path) + ".check-differs.json").write_text(again + "\n")
        sys.exit(1)


def resume(path):
    out = path.with_suffix(".json")
    if out.exists():
        sys.exit("REFUSED: read once (result .json exists)")
    done = {(r["seed"], r["P"]) for r in _rows(path)}
    jobs = [(s, p) for s in drv.SEEDS for p in drv.ARMS if (s, p) not in done]
    print("missing", jobs, flush=True)
    with multiprocessing.get_context("spawn").Pool(4) as pool:
        for r in pool.imap(drv.one_run, jobs):
            with path.open("a") as f:
                f.write(_line(r) + "\n")
            print(r["seed"], r["P"], r["verdict"], flush=True)
    runs = _rows(path)
    keys = [(r["seed"], r["P"]) for r in runs]
    assert sorted(keys) == sorted((s, p) for s in drv.SEEDS for p in drv.ARMS), keys
    per_arm = {}
    for p in drv.ARMS:
        mine = [r for r in runs if r["P"] == p]
        vs = [r["verdict"] for r in mine]
        outs = [r.get("p_outcome") for r in mine]
        void = sum(x.startswith("VOID") for x in vs)
        per_arm[p] = {
            "verdicts": {x: vs.count(x) for x in sorted(set(vs))},
            "p_outcomes": {x: outs.count(x) for x in sorted(set(outs), key=str)},
            "void": void,
            "inconclusive": void > 2,
            "part_moves": sum(len((r.get("part_moves") or {}).get("moves", [])) for r in mine),
            "digest_alarms": sum(len(r.get("src_digest_alarms") or []) for r in mine),
        }
    both = all(r["verdict"] == "RETAINED" and r.get("p_outcome") != "refused at bind" for r in runs)
    doc = {
        "unqualified_retained": both,
        "intents": "sec 6 r3 + 6.1 + 6.2; driver 405575eb; resumed after the 07:25Z restart",
        "label": drv.LABEL,
        "per_arm": per_arm,
        "runs": runs,
    }
    out.write_text(json.dumps(doc, indent=1, sort_keys=True, default=repr) + "\n")
    print(json.dumps(per_arm))


if __name__ == "__main__":
    {"check": check, "resume": resume}[sys.argv[1]](pathlib.Path(sys.argv[2]))
