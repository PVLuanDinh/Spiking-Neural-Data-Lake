"""R3: the A-level runner and scorer for the ARC A-track (A0/A1 pre-registration r2 + sections 8-11, re-cut design
sections 16-18). The SCORER side: it holds test outputs and programs, sends the examinee (`arc_examinee`, its own
subprocess) stripped JSON only, scores pass@2 / pass@1 by exact match (`arc_bench` semantics), runs the fixed
baselines through the same scorer, recounts independently, keeps the per-level reads ledger (N-8) and writes fsynced
JSON lines with a header.

  python -m snn_data_lake.instruments.arc_alevel_run a0  OUT --arm reservoir --pool-seed S --seed S  (development)
  python -m snn_data_lake.instruments.arc_alevel_run a1  OUT --arm reservoir --pool-seed S --seed S
  python -m snn_data_lake.instruments.arc_alevel_run a1  OUT --arm reservoir --brain-home HOME --seed S  (counted)

A development read draws A1 from the "dev" stream and a counted read from "scored" (generator allow-list, N-1); no
task is taught except through its own demos inside the examinee. A counted read needs its seed in COUNTED_SEEDS
(set only by a dated pin line citing the board claim) and the full pinned interface; a development read is labelled
DEV, never counted, and refuses a counted seed. One repo-level reads ledger (N-8) gets an "open" row before the
examinee starts and a "close" row with the verdict after.
"""

import argparse
import hashlib
import json
import math
import os
import platform
import subprocess
import sys
from pathlib import Path

from snn_data_lake.instruments import arc_task_gen as G

#: Read statically by `gates/gradient_claim_gate.py`; never imported by it.
GRADIENT_CLAIM = {
    "_fit_map": (
        "NOT_A_RULE",
        "reads a fixture's colour map off its grids (scorer side) for the planted control's hand-set weights; "
        "a lookup, not a learning rule: it updates no weight",
    ),
}

FIXTURES = "specs/022-unified-brain-arc/evidence/arc-a0-fixtures/a0-fixtures.json"
P0_RECORD = "specs/022-unified-brain-arc/evidence/arc-a0-fixtures/a1-p0-draw.json"
LEDGER = "specs/022-unified-brain-arc/evidence/arc-reads-ledger.jsonl"
# A0/A1 prereg section 10 pin, in full: git blob of readout/grid_answer.py and sha256 of
# inspect.getsource(Brain.answer_grid_task) (on main since 84ad400c0).
PINNED_BLOB = "5ca6e978198aac6d4673e61b5f16e2130129a61d"  # re-pin prereg sec 25 (main 84ad400c0)
PINNED_METHOD = (
    "8f76ab2938a463ea56926aa9e43c6077a8721d2e09445646d088c7665d40cc09"  # sec 37 (pool copy helper)
)
# Seeds a counted read may use: empty until a dated pin line cites the board claim. Seed 0 (pool and A1 scored)
# is DEV-EXPOSED (prereg section 12) and can never enter it.
COUNTED_SEEDS = frozenset()
DEV_EXPOSED = frozenset({0, 5})  # 5: the brain_home practice reads (prereg section 23)
HEADER_FILES = (
    "src/snn_data_lake/instruments/arc_task_gen.py",
    FIXTURES,
    P0_RECORD,
    "tools/determinism_baseline.json",
    "tools/kernel_partition_baseline.json",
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


def a1_tasks(seed, dev):
    """A1's 20 tasks: the "dev" stream for a development read, "scored" for a counted one (lens A fold)."""
    return G.generate("A1", "dev" if dev else "scored", seed, N_A1)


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


def baseline_counts(tasks, seed_tag):
    """Each baseline's pass@2 count by the scorer AND by the independent recount; a disagreement refuses (3.3)."""
    out = {}
    for name in G.NAMES:
        res = {t["id"]: baseline_results(t, seed_tag)[name] for t in tasks}
        scored = sum(score_one(t, res[t["id"]])["pass2"] for t in tasks)
        if recount(tasks, res) != scored:
            raise RunRefused(f"baseline {name}: recount != scorer {scored}")
        out[name] = scored
    return out


def random_chance(tasks):
    """Section 3.3: random_palette's expected pass@2 count. Each attempt draws every cell uniformly from the demo
    outputs' palette, so one attempt matches with probability P^-cells when every target colour is in the palette."""
    expect = 0.0
    for t in tasks:
        colours = {c for d in t["train"] for row in d["output"] for c in row}
        q = 1.0
        for x in t["test"]:
            cells = [c for row in x["output"] for c in row]
            same = len(x["input"]) == len(x["output"]) and len(x["input"][0]) == len(x["output"][0])
            if not same or not set(cells) <= colours:  # random_palette draws in the INPUT's shape
                q = 0.0
                break
            one = len(colours) ** -len(cells)
            q *= 1 - (1 - one) ** 2
        expect += q
    return expect


def _cells_right(att, want):
    if (
        att is None
        or len(att) != len(want)
        or any(len(a) != len(w) for a, w in zip(att, want, strict=True))
    ):
        return 0
    return sum(
        a == w for ra, rw in zip(att, want, strict=True) for a, w in zip(ra, rw, strict=True)
    )


def beside_reports(tasks, answers, base):
    """Section 4's beside-reports (never bars): cells right at attempt 1 vs echo's, output size right, random's
    count against its computed chance (3.3), and the full-DSL arc_solver ceiling (N-6: a ceiling only)."""
    cells = echo = size = total = 0
    for t in tasks:
        res = answers.get(t["id"], [])
        for r, x in zip(res, t["test"], strict=False):
            want = [list(row) for row in x["output"]]
            att = (r.get("attempts") or [None])[0]
            att = [list(row) for row in att] if att is not None else None
            cells += _cells_right(att, want)
            echo += _cells_right([list(row) for row in x["input"]], want)
            size += att is not None and len(att) == len(want) and len(att[0]) == len(want[0])
            total += sum(len(row) for row in want)
    try:
        ceiling = G.symbolic_ceiling(tasks)
    except Exception as exc:  # a ceiling that cannot run is reported, never a VOID
        ceiling = {"error": f"{type(exc).__name__}: {exc}"[:200]}
    return {
        "cells_right_attempt1": cells,
        "cells_right_echo": echo,
        "cells_total": total,
        "size_right_attempt1": size,
        "random_palette": {
            "observed": base.get("random_palette"),
            "expected": random_chance(tasks),
        },
        "arc_solver_ceiling": ceiling,
    }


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


def _home_tree(home):
    """Hash of every file under `home` (path and bytes): taken around the examinee's whole life, so a write at
    construction or at exit is seen too."""
    tree = hashlib.sha256()
    for f in sorted(p for p in Path(home).rglob("*") if p.is_file()):
        tree.update(f"{f.relative_to(home).as_posix()}\0".encode())
        tree.update(hashlib.sha256(f.read_bytes()).digest())
    return tree.hexdigest()


def run_examinee(tasks, arm, source, timeout=3600, cmd=None):
    """Send stripped tasks to the examinee subprocess; return answers keyed by the TRUE id, and its interface."""
    views = [strip(t) for t in tasks]
    back = {v["id"]: t["id"] for v, t in zip(views, tasks, strict=True)}
    job = {"arm": arm, "source": source, "tasks": views}
    cmd = cmd or [sys.executable, "-m", "snn_data_lake.instruments.arc_examinee", "--job"]
    import tempfile

    env = dict(os.environ, SNDL_LIVE_HOME_GUARD="1")
    if "brain_home" in source:
        env["NORD_HOME"] = str(Path(source["brain_home"]).resolve())
        tree = _home_tree(source["brain_home"])
    else:  # section 6: a scratch home for every read, the development form too
        env["NORD_HOME"] = tempfile.mkdtemp(prefix="arc-dev-home-")
    proc = subprocess.run(
        cmd, input=json.dumps(job) + "\n", capture_output=True, text=True, timeout=timeout, env=env
    )
    if proc.returncode != 0:
        raise RunRefused(f"examinee exit {proc.returncode}: {proc.stderr.strip()[-400:]}")
    lines = proc.stdout.strip().splitlines()
    reply = json.loads(lines[-1]) if lines else None
    ok = isinstance(reply, dict) and isinstance(reply.get("results"), dict)
    ok = ok and isinstance(reply.get("interface", {}), dict)
    ok = ok and all(
        isinstance(v, list) and all(isinstance(r, dict) for r in v)
        for v in reply["results"].values()
    )
    if not ok:
        raise RunRefused(f"examinee reply malformed: {proc.stdout.strip()[-200:]!r}")
    if "brain_home" in source:  # red (h): a read leaves the brain and its home as it found them
        state = reply.get("state") or {}
        if not state.get("before") or not state.get("after"):
            raise RunRefused("red (h): the examinee reported no brain state")
        if state["before"] != state["after"]:
            raise RunRefused("red (h): the read changed the brain's reservoir")
        if _home_tree(source["brain_home"]) != tree:
            raise RunRefused("red (h): the read changed the brain's home")
    return {back[k]: v for k, v in reply["results"].items()}, reply.get("interface", {})


def check_interface(interface, dev):
    """Full pin (blob AND method source). A development read notes a mismatch; a counted read refuses (VOID)."""
    blob = interface.get("grid_answer_blob", "")
    method = interface.get("answer_grid_task_sha256", "")
    if blob == PINNED_BLOB and method == PINNED_METHOD:
        return None
    msg = f"interface {blob[:12]}/{method[:12]} != pinned {PINNED_BLOB[:12]}/{PINNED_METHOD[:12]} (section 10)"
    if dev:
        return "DEV: " + msg
    raise RunRefused(msg)


# ---- records --------------------------------------------------------------------------------------------------


def _git_head():
    try:
        return subprocess.run(
            ["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=_root()
        ).stdout.strip()
    except OSError:
        return "unknown"


def _file_sha(rel):
    p = _root() / rel
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else "missing"


def header(level, arm, source, interface, dev):
    import numpy

    return {
        "shas": {rel: _file_sha(rel) for rel in HEADER_FILES},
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


def ledger_count(ledger, level, dev):
    """Reads already OPENED for `level` (counted and development kept apart), parsed per JSON row."""
    p = Path(ledger)
    if not p.exists():
        return 0
    rows = [json.loads(x) for x in p.read_text(encoding="ascii").splitlines() if x.strip()]
    return sum(
        1
        for r in rows
        if r.get("kind") == "open" and r.get("level") == level and r.get("dev") == dev
    )


def _answers_key(answers):
    """A0.4's comparison: attempts and repr(confidence), per task, as one canonical string."""
    keep = {
        k: [{"attempts": r.get("attempts"), "confidence": repr(r.get("confidence"))} for r in v]
        for k, v in answers.items()
    }
    return json.dumps(keep, sort_keys=True)


def _guard_seed(seed, source, dev):
    pool = source.get("pool_seed")
    if dev:
        if seed in COUNTED_SEEDS or pool in COUNTED_SEEDS:
            raise RunRefused(
                f"seed {seed}/{pool} is a counted seed: a development read may not expose it"
            )
        return
    if "brain_home" not in source:
        raise RunRefused("a counted read needs a brain_home (pool_seed is the development form)")
    held = _home_holds_grid_set(Path(source["brain_home"]))
    if (
        held
    ):  # re-cut sections 20-21: R3's counted reads are the CLEAN arm, whose brain holds no grid set
        raise RunRefused(f"CLEAN read refused: the brain home holds grid readers ({held})")
    if seed in DEV_EXPOSED or seed not in COUNTED_SEEDS:
        raise RunRefused(
            f"seed {seed} is not a claimed counted seed (COUNTED_SEEDS; board claim + dated pin)"
        )


GRID_READERS_STATE = (
    "grid_readers.json"  # engine/brain.py's named-state record of the held grid set
)


def _home_holds_grid_set(home):
    """Where the held set lives (lens B): a named-state record inside `<home>/brain_lake.bin`, read with an
    EXPLICIT path so no sidecar is renamed; plus a not-yet-imported `<home>/grid_readers.json` sidecar."""
    if (home / GRID_READERS_STATE).exists():
        return "sidecar " + GRID_READERS_STATE
    lake = home / "brain_lake.bin"
    if lake.exists():
        from snn_data_lake.substrate.home import load_named_state

        if load_named_state(GRID_READERS_STATE, path=str(lake)) is not None:
            return "lake record " + GRID_READERS_STATE
    return None


class _Void(Exception):
    """A section 5 VOID cause found while scoring (interface refusal, scorer recount disagreement)."""


class _Fail(Exception):
    """A planted-control failure found while scoring (section 3.3 baseline recount)."""


def _void_row(tag, before, cause):
    return {
        "kind": "summary",
        **tag,
        "verdict": "VOID",
        "cause": cause,
        "reads_ledger_before": before,
    }


def _check_tasks(level, tasks, dev):
    """Red (j): only the level's own source reaches the examinee: A0 = the committed fixtures, A1 = the "dev" stream
    for a development read and "scored" for a counted one; never "teach" or any other stream (re-cut N-1)."""
    if level == "A0":
        ok = [t["id"] for t in tasks] == [t["id"] for t in load_fixtures()]
    else:
        want = "dev-A1-" if dev else "scored-A1-"
        ok = all(t["id"].startswith(want) for t in tasks)
    if not ok:
        raise RunRefused(
            f"{level}: tasks not from the level's own source (N-1; ids {tasks[0]['id']!r}...)"
        )


def read_level(
    level,
    out,
    arm,
    source,
    seed,
    dev=True,
    cmd=None,
    tasks=None,
    ledger=None,
    controls=True,
    gate=None,
):
    """One A-level read for one arm and brain seed. Returns the summary row (also written to `out`).

    The ledger gets an "open" row first and ALWAYS a "close" row: any crash after the open is a VOID with its cause
    (section 5), never an escape that leaves the read half-recorded. `gate` = the rows `gate_check` wrote for
    this seed on this build; without it an otherwise-passing seed reads GATE_UNMET."""
    if level not in ("A0", "A1"):
        raise RunRefused(f"level {level!r}")
    seed = int(seed)
    _guard_seed(seed, source, dev)
    if "brain_home" in source:  # counted, or the PC development form of the counted path
        source = dict(source, brain_seed=seed)
    if tasks is None:
        tasks = load_fixtures() if level == "A0" else a1_tasks(seed, dev)[0]
    _check_tasks(level, tasks, dev)
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    ledger = Path(ledger) if ledger else _root() / LEDGER
    before = ledger_count(ledger, level, dev)
    tag = {"level": level, "arm": arm, "seed": seed, "dev": dev, "out": str(out)}
    append(ledger, {"kind": "open", **tag})
    append(
        out, header(level, arm, source, None, dev)
    )  # every record has its header, a VOID one too
    try:
        summary = _score_read(
            level, out, arm, source, seed, dev, cmd, tasks, controls, tag, before, gate
        )
    except _Fail as exc:
        summary = _void_row(tag, before, f"A0.3: {exc}") | {"verdict": "FAIL A0.3"}
    except Exception as exc:  # section 5: a crash is VOID with its cause
        summary = _void_row(tag, before, f"{type(exc).__name__}: {exc}"[:400])
    append(out, summary)
    close = {"kind": "close", **tag, "verdict": summary["verdict"], "cause": summary.get("cause")}
    if (
        "leak_guard" in summary
    ):  # ladder design section 12: the guard pass is logged on the read's own row
        close["leak_guard"] = summary["leak_guard"]
    append(ledger, close)
    return summary


def _score_read(level, out, arm, source, seed, dev, cmd, tasks, controls, tag, before, gate):
    answers, interface = run_examinee(tasks, arm, source, cmd=cmd)
    try:
        note = check_interface(interface, dev)
    except RunRefused as exc:
        raise _Void(str(exc)) from None
    determinism = None
    if (
        level == "A0"
    ):  # A0.4: a second fresh process must give byte-identical attempts and confidences
        again, _ = run_examinee(tasks, arm, source, cmd=cmd)
        determinism = _answers_key(again) == _answers_key(answers)
    exact2 = exact1 = refused = 0
    for t in tasks:
        res = answers.get(t["id"], [])
        s = score_one(t, res)
        exact2 += s["pass2"]
        exact1 += s["pass1"]
        refused += s["refused"]
        append(
            out,
            {
                "kind": "task",
                "id": t["id"],
                **s,
                "attempts": [r.get("attempts") for r in res],
                "confidence": [r.get("confidence") for r in res],
                "demo_solved": [r.get("demo_solved") for r in res],
                "passes": [r.get("passes") for r in res],
                "start": [r.get("start") for r in res],
                "stop": [r.get("stop") for r in res],
                "short": [r.get("short") for r in res],
                "size_rule": [r.get("size_rule") for r in res],
            },
        )
    if refused:  # section 5: an interface refusal is a VOID cause, never a scored miss
        raise _Void(f"interface refused {refused} task(s)")
    try:
        base = baseline_counts(tasks, str(seed))
    except RunRefused as exc:
        raise _Fail(str(exc)) from None
    check = recount(tasks, answers)
    if check != exact2:
        raise _Void(f"recount {check} != scorer {exact2}")
    leak = demo_swap_guard(tasks, arm, source, seed, cmd)
    n = len(tasks)
    summary = {
        "kind": "summary",
        **tag,
        "leak_guard": leak,
        "n": n,
        "exact_pass2": exact2,
        "exact_pass1": exact1,
        "baselines_pass2": base,
        "recount_ok": True,
        "wilson95_pass2": wilson(exact2, n),
        "reads_ledger_before": before,
        "label": "DEV (never counted)" if dev else "COUNTED",
        "interface": interface,
        "interface_note": note,
    }
    if leak[
        "leaks"
    ]:  # ladder design section 12: a swapped-pair match no baseline explains is a leak red
        summary |= {"verdict": "VOID", "cause": f"leak red: demo swap matched {leak['leak_ids']}"}
        return summary
    summary["beside"] = beside_reports(tasks, answers, base)
    control = run_control(tasks, arm, source) if controls else {"verdict": "NOT RUN"}
    summary["control"] = control
    if control["verdict"] == "VOID":
        summary |= {"verdict": "VOID", "cause": "control: " + str(control.get("cause"))}
        return summary
    failed = [
        name for name, v in control.items() if isinstance(v, dict) and v.get("verdict") == "FAIL"
    ]
    if level == "A0":
        summary["determinism"] = determinism
        failed += [] if determinism else ["A0.4"]
        if control.get("plumbing", {}).get("verdict") == "FAIL-capacity":
            failed.append("FAIL-capacity")
        score = "FAIL " + ",".join(failed) if failed else "PASS"
    else:
        rec = json.loads((_root() / P0_RECORD).read_text(encoding="ascii"))
        summary["k"] = rec["k"]
        summary["seed_pass"] = exact2 >= rec["k"]
        summary["ceilings"] = {"demo_colour_map": base.get("demo_colour_map", 0)}
        if control.get("plumbing", {}).get("verdict") == "FAIL-capacity":
            failed.append("FAIL-capacity")
        score = (
            "FAIL " + ",".join(failed) if failed else ("PASS" if summary["seed_pass"] else "FAIL")
        )
    if not controls:
        score += " (controls not run)"
    # Sections 3.5 and 4: the gate is a condition of a pass, so an otherwise-passing seed reads GATE_UNMET.
    unmet, why = gate_unmet(level, gate, seed)
    unmet = "GATE_UNMET:" + ",".join(unmet) if unmet else None
    summary |= {"score_verdict": score, "gate": f"{unmet} ({why})" if unmet else "MET"}
    summary["verdict"] = unmet if unmet and score.startswith("PASS") else score
    return summary


# ---- the L0/L1 gate (engine-test-ladder prereg sections 3 and 4; A0/A1 prereg section 23) -----------------------

L0_TESTS = (
    "tests/test_g0_correction.py",
    "tests/test_g0b_route_consumption.py",
    "tests/test_g0c_learner_persists.py",
)
# Ladder prereg section 3: a driver at any other sha is refused. Git blobs, re-pinned at main 6e7491058 (A0/A1
# prereg section 36); a change here is a dated re-pin line, never a silent edit.
GATE_DRIVERS = {
    "tests/test_g0_correction.py": "359a22db5b75549e98f850fdfc67738abe1c0dcb",
    "tests/test_g0b_route_consumption.py": "c7cd247d41e0c48d6555707bb2598dae58544ff5",
    "tests/test_g0c_learner_persists.py": "efe2c0a8d1c4ca22640c4ecba09d8295a323901a",
    "src/snn_data_lake/instruments/taught_campaign.py": "c99e0699260505bad315941f1ec8f76437c63817",
    "src/snn_data_lake/readout/taught_problems.py": "a17cca6513c15b6a2bfcbc29dc24ec9171f75fda",
}
GATE_LABEL = "ladder.exploratory.v1"


def _git(*args):
    p = subprocess.run(["git", *args], capture_output=True, text=True, cwd=_root())
    if p.returncode != 0:
        raise RunRefused(f"git {args[0]}: {p.stderr.strip()[-200:]}")
    return p.stdout.strip()


def _build_id():
    """What "the same build" means for a gate: the committed src and tests trees, with nothing edited in them, and
    the interpreter."""
    return {
        "src": _git("rev-parse", "HEAD:src"),
        "tests": _git("rev-parse", "HEAD:tests"),
        "dirty": bool(_git("status", "--porcelain", "--", "src", "tests")),
        "env": f"{platform.system()}|py{sys.version}",
    }


def gate_l0(cmd=None):
    """L0: the three G0 test files all pass, with at least one test run and none skipped, failed or in error."""
    import tempfile
    import xml.etree.ElementTree as ET

    with tempfile.TemporaryDirectory(prefix="arc-gate-l0-") as tmp:
        xml = Path(tmp) / "l0.xml"
        cmd = cmd or [
            sys.executable,
            "-m",
            "pytest",
            "-q",
            "-o",
            "addopts=",
            "-p",
            "no:nengo",
            *L0_TESTS,
        ]
        env = dict(os.environ, NORD_HOME=tmp, SNDL_LIVE_HOME_GUARD="1")
        env.pop("PYTEST_ADDOPTS", None)  # an inherited -k would pass L0 on a subset
        proc = subprocess.run(
            [*cmd, f"--junitxml={xml}"], capture_output=True, text=True, cwd=_root(), env=env
        )
        suites = list(ET.parse(xml).getroot().iter("testsuite")) if xml.exists() else []
    n = {
        k: sum(int(s.get(k, 0)) for s in suites) for k in ("tests", "failures", "errors", "skipped")
    }
    ok = proc.returncode == 0 and n["tests"] > 0
    ok = ok and not (n["failures"] or n["errors"] or n["skipped"])
    return {"pass": ok, "exit": proc.returncode, **n, "tail": proc.stdout.strip()[-300:]}


class _BrainReader:
    """The B8 path (`taught_campaign.b8_twin`): teach through `brain.correct`, read through `brain.brain.route`."""

    def __init__(self, brain):
        self.brain = brain

    def teach(self, turns, label):
        self.brain.correct(turns[-1].text, label)

    def route(self, turns):
        return self.brain.brain.route(turns[-1].text)


def gate_l1(seed, make=None):
    """L1: one committed Brain in a throwaway home learns `i.S0C0` and still solves it on `future`, by G2's own
    `attempt` (predicates `solves_stably` and `solved`, never re-implemented here)."""
    from snn_data_lake.instruments import taught_campaign as TC
    from snn_data_lake.substrate.home import throwaway_home

    if make is None:
        from snn_data_lake.engine.brain import make_brain

        def make(s):
            return make_brain(seed=s, persist=True)

    with throwaway_home(), _scratch_env(os.environ["NORD_HOME"]):
        r = TC.attempt(
            TC.tp.PROBLEMS["i.S0C0"],
            _BrainReader(make(seed)),
            seed,
            TC.EPOCHS,
            judge_future=True,
            stop_when_stable=True,
        )
    keep = ("stable", "future_solved", "future_accuracy", "first_solved_end", "epochs_run")
    return {"pass": bool(r["stable"] and r["future_solved"]), **{k: r[k] for k in keep}}


def gate_check(seed, out):
    """Run L0 and L1 for one sitting (seed) and append the gate row to `out`. A crash is a gate not met."""
    drivers = {f: _git("rev-parse", f"HEAD:{f}") for f in GATE_DRIVERS}
    if drivers != GATE_DRIVERS:
        raise RunRefused(f"gate driver not at its pinned blob: {drivers}")
    row = {"kind": "gate", "label": GATE_LABEL, "seed": int(seed), "build": _build_id()}
    row |= {"drivers": drivers, "L4a": "N/A (A0/A1 stateless, re-cut section 15)"}
    for name, run in (("L0", gate_l0), ("L1", lambda: gate_l1(int(seed)))):
        try:
            row[name] = run()
        except Exception as exc:
            row[name] = {"pass": False, "error": f"{type(exc).__name__}: {exc}"[:400]}
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    append(out, row)
    return row


def gate_unmet(level, rows, seed):
    """(gates not met, why). Gate rows count only for their own seed, on this same clean build; of those, EVERY one
    must pass, so a repeat run never replaces a FAIL."""
    need = ["L0"] + (["L1"] if level == "A1" else [])
    if not rows:
        return need, "no gate row given"
    build = _build_id()
    mine = [
        r
        for r in rows
        if r.get("label") == GATE_LABEL and r.get("seed") == seed and r.get("build") == build
    ]
    if build["dirty"] or not mine:
        return need, "no gate row for this seed on this build, or src/tests are edited"
    failed = [g for g in need if any((r.get(g) or {}).get("pass") is not True for r in mine)]
    return failed, "gate failed"


def swap_tasks(tasks, seed):
    """Ladder design sections 11-12 (research T4a): each task's TEST with ANOTHER task's demos, by a seeded cyclic
    shift (a derangement). The hybrid keeps the id of the task whose test it carries, so an answer keyed on task
    identity is caught. A0/A1 are one family but each task draws its own injective map, so the shift crosses
    programs within the family; a donor map that coincides on the test colours is excused per pair (see the guard).
    A2's sibling tasks would need a cross-program derangement, so A2 is refused here until that is built."""
    import random

    if any(not t["id"].startswith(("a0-", "dev-A1-", "scored-A1-")) for t in tasks):
        raise RunRefused("demo swap built for A0/A1 only (A2 needs a cross-program derangement)")
    n = len(tasks)
    shift = random.Random(f"arc.run.demo_swap:{seed}").randrange(1, n)
    return [
        {"id": t["id"], "train": tasks[(i + shift) % n]["train"], "test": t["test"]}
        for i, t in enumerate(tasks)
    ]


def demo_swap_guard(tasks, arm, source, seed, cmd=None):
    """Run the examinee on the swapped tasks. A refusal there is a reported non-match, never VOID (on A0/A1 every
    task is same-shape, so answer_shape does not refuse; the rule is for later levels). A leak = a swapped pair the
    examinee solves (pass@2) that neither a fixed baseline nor the donor's partial map with identity on unseen
    colours solves on that same pair. Coverage is reported; all refused = the guard is uninformative."""
    if len(tasks) < 2:
        return {"leaks": 0, "leak_ids": [], "matches": 0, "refused": 0, "uninformative": True}
    hybrid = swap_tasks(tasks, seed)
    try:
        answers, _ = run_examinee(hybrid, arm, source, cmd=cmd)
    except Exception as exc:  # VOID like the main pass, but say which pass crashed
        raise RuntimeError(f"swap: {type(exc).__name__}: {exc}") from None
    matches, refused, leak_ids = 0, 0, []
    for t in hybrid:
        res = answers.get(t["id"], [])
        if any("refused" in r for r in res):
            refused += 1
            continue
        if not score_one(t, res)["pass2"]:
            continue
        matches += 1
        explained = any(score_one(t, r)["pass2"] for r in baseline_results(t, str(seed)).values())
        explained = explained or score_one(t, [{"attempts": [_partial_map_identity(t)]}])["pass2"]
        if not explained:
            leak_ids.append(t["id"])
    return {
        "leaks": len(leak_ids),
        "leak_ids": leak_ids,
        "matches": matches,
        "refused": refused,
        "uninformative": refused == len(hybrid),
    }


def _partial_map_identity(task):
    """The guard's extra excuse (lens A): the colour map read off the task's demos, identity on colours they never
    show. An honest examinee may answer a swapped pair this way; it is not a leak."""
    m = {}
    for d in task["train"]:
        for ri, ro in zip(d["input"], d["output"], strict=True):
            for a, b in zip(ri, ro, strict=True):
                m.setdefault(a, b)
    return [[m.get(c, c) for c in row] for row in task["test"][0]["input"]]


def run_control(tasks, arm, source):
    """Sections 3.1 and 3.2, per brain seed on every read: the planted percept reader always (3.1, cheap), and on
    the reservoir arm the plumbing control on the brain's own reservoir copy (counted) or make_reservoir(pool_seed)
    (development). A crash is VOID (section 3.2). A planted-reader FAIL fails the read, A1 included."""
    try:
        r = planted_percept(tasks)
        out = {"planted": r | {"verdict": "OK" if r["pass"] else "FAIL"}}
        if (
            arm != "percept"
        ):  # every arm that reads more than the frame gets the plumbing control on its features
            pool = None if arm == "frame" else _control_pool(source)  # the frame arm reads no pool
            out["plumbing"] = reservoir_plumbing(tasks, pool, arm=arm)
            if out["plumbing"]["verdict"] == "VOID":
                return out | {"verdict": "VOID", "cause": "plumbing ridge/teach disagree"}
        return out | {"verdict": "OK"}
    except Exception as exc:  # section 3.2: a crash is VOID, with its cause
        return {"verdict": "VOID", "cause": f"{type(exc).__name__}: {exc}"[:400]}


def _scratch_env(home):
    """Set NORD_HOME + SNDL_LIVE_HOME_GUARD for the block; restore both after, also on error."""
    import contextlib

    @contextlib.contextmanager
    def cm():
        keep = {k: os.environ.get(k) for k in ("NORD_HOME", "SNDL_LIVE_HOME_GUARD")}
        os.environ.update(NORD_HOME=str(home), SNDL_LIVE_HOME_GUARD="1")
        try:
            yield
        finally:
            for k, v in keep.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v

    return cm()


def _control_pool(source):
    """The reservoir the plumbing control copies: the brain's own (`brain.reservoir`, built in this scorer process
    on a throwaway scratch home with the read's seed) for a counted read, make_reservoir(pool_seed) for DEV."""
    if "pool_seed" in source:
        from snn_data_lake.engine.brain import make_reservoir

        return make_reservoir(int(source["pool_seed"]))
    import tempfile

    from snn_data_lake.engine.brain import make_brain

    with tempfile.TemporaryDirectory(prefix="arc-control-") as home, _scratch_env(home):
        return make_brain(seed=int(source["brain_seed"]), persist=False).reservoir


def _cause_kind(row):
    return str(row.get("cause", "")).split(":")[0]


def level_verdict(rows):
    """Sections 4/5 level rule for ONE arm. `rows` = per-seed rows {"seed", "verdict", "role": "main"|"reserve"}
    (+ "cause" on a VOID, "exact"/"n" when known), exactly 4 mains. A VOID main seed may be replaced by the first
    reserve, once. A second VOID -> INCONCLUSIVE, except that a reserve VOID with the SAME cause as the main it
    replaces is a FINDING (reported, counted as not passing; section 5). A FAIL is never replaced (red g). A VOID
    with no reserve read yet -> PENDING. Level PASS = 3 of the 4 counted seeds; the pooled Wilson interval beside."""
    if any(str(r.get("cause", "")).startswith("leak red") for r in rows):
        # a leak is an instrument fault, not a seed fault: no reserve replaces it; the level halts (prereg sec 16)
        return {"level": "HALT", "why": "leak red on a seed"}
    main = [r for r in rows if r["role"] == "main"]
    spare = [r for r in rows if r["role"] == "reserve"]
    if len(main) != 4:
        raise RunRefused(f"level_verdict needs exactly 4 main seeds, got {len(main)}")
    voids = [r for r in main if r["verdict"] == "VOID"]
    if len(voids) > 1:
        return {"level": "INCONCLUSIVE", "why": f"{len(voids)} VOID main seeds"}
    counted = [r for r in main if r["verdict"] != "VOID"]
    finding = None
    if voids:
        if not spare:
            return {"level": "PENDING", "why": "VOID main seed; reserve not read yet"}
        sub = spare[0]
        if sub["verdict"] == "VOID":
            if _cause_kind(sub) != _cause_kind(voids[0]):
                return {"level": "INCONCLUSIVE", "why": "second VOID (reserve), other cause"}
            finding = f"cause repeats on reserve seed {sub['seed']}: {sub.get('cause')}"
            sub = dict(sub, verdict="FINDING")
        counted.append(sub)
    passes = sum(r["verdict"] == "PASS" for r in counted)
    out = {"level": "PASS" if passes >= 3 else "FAIL", "passes": passes, "of": len(counted)}
    out["seeds"] = sorted(r["seed"] for r in counted)
    if finding:
        out["finding"] = finding
    if all("exact" in r and "n" in r for r in counted):
        x, n = sum(r["exact"] for r in counted), sum(r["n"] for r in counted)
        out["pooled_wilson95"] = wilson(x, n)
    return out


def level_report(levels):
    """Sections 4 and 17 on per-arm level_verdict results {arm: verdict}. Percept validity (section 4): a reservoir
    FAIL beside a percept non-PASS reads "uninformative". Engine credit (section 17, the grid reviewers' ruling): the
    reservoir is credited only where the reservoir arm passes AND the frame arm (its matched control: the same bias
    and frame lines, no phi) fails; reservoir minus phi is the frame block's share, reported beside."""
    out = {arm: dict(v) for arm, v in levels.items()}
    res = out.get("reservoir")
    if res is None:
        return out
    if out.get("percept", {}).get("level") != "PASS" and res["level"] == "FAIL":
        res["level"] = "FAIL (uninformative: percept arm did not pass)"
    # Level scope, both arms judged by 3 of 4 on the SAME seeds; per-task credit is reported beside, never counted.
    # The frame arm is a control: its FAIL is not made "uninformative" by the percept arm.
    frame = out.get("frame", {})
    if res["level"] != "PASS":
        res["engine_credit"] = False
    elif frame.get("level") != "FAIL" or frame.get("seeds") != res.get("seeds"):
        res["engine_credit"] = "PENDING (frame arm not a FAIL on the same seed set)"
    else:
        res["engine_credit"] = True
    return out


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


def reservoir_plumbing(tasks, base, ridge=1e-3, max_passes=2000, arm="reservoir"):
    """A0.2 on `arm`'s own features (reservoir, phi or frame; prereg section 17): on a DISCARDED copy of `base`
    (the brain's reservoir, make_reservoir(pool_seed) for DEV, None on the frame arm), (a) a closed-form ridge
    readout and (b) grid_answer's teach capped at `max_passes`, both fitted on demos PLUS the test pair, must
    reproduce every test cell. Both fit = OK; neither = FAIL-capacity (reported, a FAIL); they disagree = VOID. Rows
    are read through the SAME cell map, so a task whose size rule is not "same" is refused (VOID)."""
    import copy

    import numpy as np

    from snn_data_lake.readout import grid_answer as GA

    a_hits = b_hits = 0
    for t in tasks:
        demos = [(GA.check_grid(d["input"]), GA.check_grid(d["output"])) for d in t["train"]]
        if GA.size_rule(demos) != GA.SAME:
            raise RunRefused(
                f"plumbing reads the SAME map; task {t['id']} has size rule {GA.size_rule(demos)}"
            )
        pool = copy.deepcopy(base)
        cache = {}
        pairs = [(GA.check_grid(d["input"]), GA.check_grid(d["output"])) for d in t["train"]]
        pairs += [(GA.check_grid(x["input"]), GA.check_grid(x["output"])) for x in t["test"]]
        rows = GA._demo_rows(pool, pairs, arm, cache)
        X = np.stack([s for s, _ in rows])
        Y = np.zeros((len(rows), GA.COLOURS))
        for k, (_, c) in enumerate(rows):
            Y[k, c] = 1.0
        W = np.linalg.solve(X.T @ X + ridge * np.eye(X.shape[1]), X.T @ Y)
        a_ok = all(int(np.argmax(s @ W)) == c for s, c in rows)
        old = GA.MAX_PASSES
        GA.MAX_PASSES = max_passes
        try:
            reader = GA.GridReader(GA._width(pool, arm))
            GA._teach_rows(reader, rows, plateau=False)  # capped at max_passes, no plateau stop
        finally:
            GA.MAX_PASSES = old
        # section 3.2: by argmax, as (a) is; the interface's own check asks a ln 9 lead (section 25)
        b_ok = all(int(np.argmax(reader.scores(s).numpy())) == c for s, c in rows)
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
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["gate"]:
        gp = argparse.ArgumentParser(prog="arc_alevel_run gate")
        gp.add_argument("out")
        gp.add_argument("--seed", type=int, required=True)
        a = gp.parse_args(argv[1:])
        row = gate_check(a.seed, a.out)
        print(json.dumps(row, sort_keys=True))
        return 0 if row["L0"]["pass"] and row["L1"]["pass"] else 1
    ap = argparse.ArgumentParser()
    ap.add_argument("level", choices=["a0", "a1"])
    ap.add_argument("out")
    ap.add_argument("--arm", choices=["reservoir", "percept", "phi", "frame"], required=True)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--pool-seed", type=int)
    g.add_argument("--brain-home")
    ap.add_argument("--seed", type=int, required=True, help="brain seed (= A1 task stream seed)")
    ap.add_argument(
        "--dev", action="store_true", help="with --brain-home: the counted path as a DEV read"
    )
    ap.add_argument("--gate", help="file the gate command wrote")
    a = ap.parse_args(argv)
    gate = None
    if a.gate:
        lines = Path(a.gate).read_text(encoding="ascii").splitlines()
        gate = [json.loads(x) for x in lines if x.strip()]
    dev = a.brain_home is None or a.dev
    source = {"pool_seed": a.pool_seed} if a.brain_home is None else {"brain_home": a.brain_home}
    s = read_level(a.level.upper(), a.out, a.arm, source, a.seed, dev=dev, gate=gate)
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
