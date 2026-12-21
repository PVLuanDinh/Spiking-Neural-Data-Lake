"""R3: the A-level runner and scorer for the ARC A-track (A0/A1 pre-registration r2 + sections 8-11, re-cut design
sections 16-18). The SCORER side: it holds test outputs and programs, sends the examinee (`arc_examinee`, its own
subprocess) stripped JSON only, scores pass@2 / pass@1 by exact match (`arc_bench` semantics), runs the fixed
baselines through the same scorer, recounts independently, keeps the per-level reads ledger (N-8) and writes fsynced
JSON lines with a header.

  python -m snn_data_lake.instruments.arc_alevel_run a0  OUT --arm reservoir --pool-seed S      (development form)
  python -m snn_data_lake.instruments.arc_alevel_run a1  OUT --arm reservoir --pool-seed S
  python -m snn_data_lake.instruments.arc_alevel_run a0  OUT --arm reservoir --brain-home HOME  (counted form)

No stream but "scored"/"predrop" is ever drawn (generator allow-list, N-1); no task is taught except through its own
demos inside the examinee. Counted reads need seeds claimed on the board and the pinned interface; a development
read is labelled DEV and never counted.
"""

import argparse
import json
import math
import os
import platform
import subprocess
import sys
from pathlib import Path

from snn_data_lake.instruments import arc_task_gen as G

FIXTURES = "specs/022-unified-brain-arc/evidence/arc-a0-fixtures/a0-fixtures.json"
P0_RECORD = "specs/022-unified-brain-arc/evidence/arc-a0-fixtures/a1-p0-draw.json"
PINNED_BLOB = (
    "06547927"  # readout/grid_answer.py, A0/A1 prereg section 10 (prefix of git's blob sha)
)
N_A1 = 20
K_FLOOR = 10


class RunRefused(RuntimeError):
    pass


# ---- statistics (exact, no scipy) -----------------------------------------------------------------------------


def binom_tail(k, n, p):
    """P(X >= k) for X ~ Binomial(n, p)."""
    return sum(math.comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(k, n + 1))


def cp_upper(x, n, alpha=0.05):
    """One-sided Clopper-Pearson upper bound for x successes in n."""
    if x >= n:
        return 1.0
    lo, hi = x / n, 1.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if 1 - binom_tail(x + 1, n, mid) > alpha:
            lo = mid
        else:
            hi = mid
    return hi


def k_for(p0, n=N_A1, alpha=0.05, floor=K_FLOOR):
    kb = next(k for k in range(n + 2) if k > n or binom_tail(k, n, p0) <= alpha)
    return max(kb, floor)


def wilson(x, n, z=1.959964):
    if n == 0:
        return (0.0, 1.0)
    p = x / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


# ---- tasks, scoring, baselines --------------------------------------------------------------------------------


def _root():
    return Path(__file__).resolve().parents[3]


def load_fixtures():
    return json.loads((_root() / FIXTURES).read_text(encoding="ascii"))["tasks"]


def a1_tasks(seed):
    tasks, report = G.generate("A1", "scored", seed, N_A1)
    return tasks, report


def strip(task):
    """Examinee view: demos and test inputs only, opaque id."""
    return G.examinee_view(task)


def exact(a, b):
    return a is not None and G._tup(a) == G._tup(b)


def score_one(task, results):
    """pass@2 / pass@1 for one task (every test input must match, arc_bench semantics)."""
    want = [t["output"] for t in task["test"]]
    if len(results) != len(want):
        return {"pass2": False, "pass1": False, "refused": True}
    p2 = p1 = True
    for r, w in zip(results, want, strict=True):
        att = r.get("attempts") or []
        p1 = p1 and bool(att) and exact(att[0], w)
        p2 = p2 and any(exact(a, w) for a in att[:2])
    return {"pass2": p2, "pass1": p1, "refused": any("refused" in r for r in results)}


def baseline_results(task, seed_tag):
    import random

    demos = [(G._tup(d["input"]), G._tup(d["output"])) for d in task["train"]]
    out = {}
    for t_index, t in enumerate(task["test"]):
        rng = random.Random(f"arc.run.baseline:{seed_tag}:{task['id']}:{t_index}")
        for name, att in G.baselines(demos, G._tup(t["input"]), rng).items():
            out.setdefault(name, []).append({"attempts": [a for a in att if a is not None]})
    return out


def recount(tasks, answers):
    """Independent recount from the task JSON (no shared scoring code): pass@2 count."""
    n = 0
    for task in tasks:
        res = answers.get(task["id"], [])
        ok = len(res) == len(task["test"])
        for r, t in zip(res, task["test"], strict=False):
            want = [list(row) for row in t["output"]]
            ok = ok and any([list(row) for row in a] == want for a in (r.get("attempts") or [])[:2])
        n += ok
    return n


# ---- examinee process -----------------------------------------------------------------------------------------


def run_examinee(tasks, arm, source, timeout=3600, cmd=None):
    """Send stripped tasks to the examinee subprocess; return answers keyed by the TRUE id, and its interface."""
    views = [strip(t) for t in tasks]
    back = {v["id"]: t["id"] for v, t in zip(views, tasks, strict=True)}
    job = {"arm": arm, "source": source, "tasks": views}
    cmd = cmd or [sys.executable, "-m", "snn_data_lake.instruments.arc_examinee"]
    env = dict(os.environ)
    if "brain_home" in source:
        env["NORD_HOME"] = str(Path(source["brain_home"]).resolve())
        env["SNDL_LIVE_HOME_GUARD"] = "1"
    proc = subprocess.run(
        cmd, input=json.dumps(job) + "\n", capture_output=True, text=True, timeout=timeout, env=env
    )
    if proc.returncode != 0:
        raise RunRefused(f"examinee exit {proc.returncode}: {proc.stderr.strip()[-400:]}")
    reply = json.loads(proc.stdout.strip().splitlines()[-1])
    return {back[k]: v for k, v in reply["results"].items()}, reply.get("interface", {})


def check_interface(interface, dev):
    blob = interface.get("grid_answer_blob", "")
    if not blob.startswith(PINNED_BLOB):
        if dev:
            return f"DEV: interface blob {blob[:8]} != pinned {PINNED_BLOB}"
        raise RunRefused(f"interface blob {blob[:8]} != pinned {PINNED_BLOB} (prereg section 10)")
    return None


# ---- records --------------------------------------------------------------------------------------------------


def _git_head():
    try:
        return subprocess.run(
            ["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=_root()
        ).stdout.strip()
    except OSError:
        return "unknown"


def header(level, arm, source, interface, dev):
    import numpy

    return {
        "kind": "header",
        "level": level,
        "arm": arm,
        "source": source,
        "dev": dev,
        "label": "DEV (never counted)" if dev else "COUNTED",
        "stateless": "(stateless, G-a/G-e N/A)",
        "git_head": _git_head(),
        "interface": interface,
        "env": f"{platform.system()}|numpy{numpy.__version__}|py{platform.python_version()}",
    }


def append(out, row):
    with open(out, "a", encoding="ascii") as f:
        f.write(json.dumps(row, sort_keys=True) + "\n")
        f.flush()
        os.fsync(f.fileno())


def ledger_count(out_dir, level):
    p = Path(out_dir) / "reads-ledger.jsonl"
    if not p.exists():
        return 0
    return sum(1 for line in p.read_text(encoding="ascii").splitlines() if f'"{level}"' in line)


def read_level(level, out, arm, source, seed_tag, dev=True, cmd=None, tasks=None):
    """One A-level read for one arm and brain seed. Returns the summary row (also written to `out`)."""
    if level not in ("A0", "A1"):
        raise RunRefused(f"level {level!r}")
    if not dev and "brain_home" not in source:
        raise RunRefused("a counted read needs a brain_home (pool_seed is the development form)")
    if tasks is None:
        tasks = load_fixtures() if level == "A0" else a1_tasks(int(seed_tag))[0]
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    answers, interface = run_examinee(tasks, arm, source, cmd=cmd)
    note = check_interface(interface, dev)
    append(out, header(level, arm, source, interface, dev) | {"interface_note": note})
    exact2 = exact1 = refused = 0
    for t in tasks:
        s = score_one(t, answers.get(t["id"], []))
        exact2 += s["pass2"]
        exact1 += s["pass1"]
        refused += s["refused"]
        res = answers.get(t["id"], [])
        append(
            out,
            {
                "kind": "task",
                "id": t["id"],
                **s,
                "demo_solved": [r.get("demo_solved") for r in res],
                "passes": [r.get("passes") for r in res],
                "start": [r.get("start") for r in res],
            },
        )
    base = {name: 0 for name in G.NAMES}
    for t in tasks:
        for name, res in baseline_results(t, seed_tag).items():
            base[name] += score_one(t, res)["pass2"]
    check = recount(tasks, answers)
    if check != exact2:
        raise RunRefused(f"recount {check} != scorer {exact2}")
    n = len(tasks)
    summary = {
        "kind": "summary",
        "level": level,
        "arm": arm,
        "seed": seed_tag,
        "n": n,
        "exact_pass2": exact2,
        "exact_pass1": exact1,
        "refused": refused,
        "baselines_pass2": base,
        "recount_ok": True,
        "wilson95_pass2": wilson(exact2, n),
        "reads_ledger_before": ledger_count(out.parent, level),
        "label": "DEV (never counted)" if dev else "COUNTED",
    }
    if level == "A1":
        rec = json.loads((_root() / P0_RECORD).read_text(encoding="ascii"))
        summary["k"] = rec["k"]
        summary["seed_pass"] = exact2 >= rec["k"]
        summary["ceilings"] = {"demo_colour_map": base.get("demo_colour_map", 0)}
    append(out, summary)
    append(
        out.parent / "reads-ledger.jsonl",
        {"level": level, "arm": arm, "seed": seed_tag, "dev": dev},
    )
    return summary


# ---- planted controls (A0/A1 prereg section 3; scorer process, discarded copies, exempt from N-1 by name) ------


def planted_percept(tasks):
    """A0.1: a hand-set percept reader (map on the cell's own lines 0-9, identity elsewhere) must answer every
    fixture exactly at attempt 1. Covers frame, answer, shape and scorer; not teach()."""
    import torch

    from snn_data_lake.readout import grid_answer as GA

    hits = 0
    for t in tasks:
        m = dict(t["map"]) if "map" in t else dict(_fit_map(t))
        reader = GA.GridReader(GA.WIDTH)
        beta = torch.zeros_like(reader.beta)
        for c in range(GA.COLOURS):
            beta[c, m.get(c, c)] = 1.0
        reader.beta = beta
        demos = [(GA.check_grid(d["input"]), GA.check_grid(d["output"])) for d in t["train"]]
        ok = True
        for x in t["test"]:
            ti = GA.check_grid(x["input"])
            got = GA.answer(reader, None, ti, GA.answer_shape(demos, ti), "percept", {})
            ok = ok and exact(got["attempts"][0], x["output"])
        hits += ok
    return {
        "control": "planted_percept",
        "exact": hits,
        "of": len(tasks),
        "pass": hits == len(tasks),
    }


def _fit_map(task):
    m = {}
    for d in task["train"] + task["test"]:
        for ri, ro in zip(d["input"], d["output"], strict=True):
            for a, b in zip(ri, ro, strict=True):
                m[a] = b
    return m.items()


def reservoir_plumbing(tasks, pool_seed, ridge=1e-3, max_passes=2000):
    """A0.2: on a DISCARDED reservoir copy, (a) a closed-form ridge readout and (b) grid_answer.teach capped at
    `max_passes`, both fitted on demos PLUS the test pair, must reproduce every test cell. Both fit = plumbing
    OK; neither = FAIL-capacity (reported, a FAIL); they disagree = VOID."""
    import copy

    import numpy as np

    from snn_data_lake.engine.brain import make_reservoir
    from snn_data_lake.readout import grid_answer as GA

    base = make_reservoir(pool_seed)
    a_hits = b_hits = 0
    for t in tasks:
        pool = copy.deepcopy(base)
        cache = {}
        pairs = [(GA.check_grid(d["input"]), GA.check_grid(d["output"])) for d in t["train"]]
        pairs += [(GA.check_grid(x["input"]), GA.check_grid(x["output"])) for x in t["test"]]
        rows = GA._demo_rows(pool, pairs, "reservoir", cache)
        X = np.stack([s for s, _ in rows])
        Y = np.zeros((len(rows), GA.COLOURS))
        for k, (_, c) in enumerate(rows):
            Y[k, c] = 1.0
        W = np.linalg.solve(X.T @ X + ridge * np.eye(X.shape[1]), X.T @ Y)
        a_ok = all(int(np.argmax(s @ W)) == c for s, c in rows)
        old = GA.MAX_PASSES
        GA.MAX_PASSES = max_passes
        try:
            reader = GA.GridReader(pool.n)
            GA._teach_rows(reader, rows)
        finally:
            GA.MAX_PASSES = old
        b_ok = GA._reproduced(reader, rows) == len(rows)
        a_hits += a_ok
        b_hits += b_ok
    n = len(tasks)
    verdict = (
        "OK" if a_hits == b_hits == n else "FAIL-capacity" if a_hits == b_hits == 0 else "VOID"
    )
    return {
        "control": "reservoir_plumbing",
        "ridge_fit": a_hits,
        "teach_fit": b_hits,
        "of": n,
        "verdict": verdict,
    }


def main(argv=None):
    if argv is None and len(sys.argv) == 1:
        return selfcheck()
    ap = argparse.ArgumentParser()
    ap.add_argument("level", choices=["a0", "a1"])
    ap.add_argument("out")
    ap.add_argument("--arm", choices=["reservoir", "percept"], required=True)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--pool-seed", type=int)
    g.add_argument("--brain-home")
    ap.add_argument("--seed", type=int, default=0, help="task stream seed for A1 (= brain seed)")
    a = ap.parse_args(argv)
    dev = a.brain_home is None
    source = {"pool_seed": a.pool_seed} if dev else {"brain_home": a.brain_home}
    tag = str(a.seed if a.level == "a1" else (a.pool_seed if dev else a.seed))
    s = read_level(a.level.upper(), a.out, a.arm, source, tag, dev=dev)
    print(json.dumps(s, sort_keys=True))
    return 0


def selfcheck():
    """Stats and scorer reds on fixtures, with no examinee: k on the committed p0, recount, a planted echo."""
    rec = json.loads((_root() / P0_RECORD).read_text(encoding="ascii"))
    assert abs(cp_upper(rec["hits"], rec["draws"]) - rec["p0_cp95_upper"]) < 1e-4
    assert k_for(rec["p0_cp95_upper"]) == rec["k"]
    tasks = load_fixtures()
    truth = {t["id"]: [{"attempts": [t["test"][0]["output"]]}] for t in tasks}
    echo = {t["id"]: [{"attempts": [t["test"][0]["input"]] * 2}] for t in tasks}
    assert (
        recount(tasks, truth)
        == len(tasks)
        == sum(score_one(t, truth[t["id"]])["pass2"] for t in tasks)
    )
    assert recount(tasks, echo) == 0 == sum(score_one(t, echo[t["id"]])["pass2"] for t in tasks)
    print(
        f"arc_alevel_run OK: k = {rec['k']} on p0 {rec['p0_cp95_upper']}, A0 fixtures 8, recount reds"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
