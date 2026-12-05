"""D10 pilot harness (PREREG 4fc3ff89c2e9: s4 E1/E2 + floors, A1.B2 transplant, A1.B3 plant arm, A2, s5 + A3).

Lives OUTSIDE both repos. Every arm runs in its own python process with ONE tree's src on PYTHONPATH
(apical = worktree b2-d10-1106, additive = control b2-d10ctl-1106 at 2f5a9c22); each head prints and
asserts snn_data_lake.__file__; each brain gets its own throwaway home (substrate.home.throwaway_home).

Modes:
  --selfcheck            SYNTHETIC/planted inputs only (no brain, no data): transplant byte-check, plant arm,
                         literal seed/problem lists, statistics helpers. Each red is shown firing.
  --run OUT.json         the pilot (8 seeds x PILOT_PROBLEMS). NOT to be run before reviewer-4's code AGREE.
  --child-train / --child-eval   internal: one process per arm (spawned by --run).

Design (per (seed, problem)):
  train  : apical tree trains (state A); additive tree trains (state B, the A2.B2 reverse arm).
           Training = the posed actor through the brain: bind (test_g9_posed_actor._bind fixture shape, A3),
           TEACH_EPOCHS epochs of problem.teach_epochs(seed) via brain.learn_part_d_episode.
  eval   : each tree restores each state into a fresh PosedActor (PosedActor.restore), byte-checks it against
           the saved canonical digest, then reads READ-ONLY: every read runs from the same snapshot and is
           rolled back (actor.snapshot/_effect/rollback), and the digest is re-checked AFTER the eval.
           Arms: intact, neutered (return_neutered=True), and on the apical tree the gain=1 plant.
           On-target = problem.episodes(seed, 'validation'); off-target = the OTHER pilot problem's.
The pilot measures the paired SD only; its numbers are excluded from the confirmatory reading (s5).
"""

import argparse
import hashlib
import json
import math
import os
import pickle
import statistics
import subprocess
import sys
import tempfile
import time

WT = "D:/AI-project/lanes/b2-d10-1106"
CTL = "D:/AI-project/lanes/b2-d10ctl-1106"
PY = "D:/AI-project/spiking-neural-data-lake/.venv-lake/Scripts/python.exe"

#: A3: closed literal list, never iterated from tp.PROBLEMS.
PILOT_PROBLEMS = ("ii.xor", "ii.twin")
#: s5: 8 pilot seeds, literal (inside G3's SEED_BLOCK 9000-9999 and DEV_SEEDS 9000-9099). AMBIGUITY-1.
PILOT_SEEDS = (9048, 9049, 9050, 9051, 9052, 9053, 9054, 9055)
#: Teach epochs per (seed, problem). Not fixed by the PREREG. AMBIGUITY-2.
TEACH_EPOCHS = 1
SPLIT = "validation"
#: s4 / A1.Q4 claims (fixed before data).
E1_EFFECT, E2_MARGIN, HARM_BAR = 0.05, 0.02, 0.02
ALPHA_FIRST, POWER = 0.025, 0.8


# ---------------------------------------------------------------- canonical state digest (transplant check)
def canon(obj):
    """A type-exact canonical form: tuple/list/dict kept distinct, floats by repr, numpy arrays by bytes."""
    if isinstance(obj, dict):
        return ("dict", tuple(sorted((canon(k), canon(v)) for k, v in obj.items())))
    if isinstance(obj, tuple):
        return ("tuple", tuple(canon(x) for x in obj))
    if isinstance(obj, list):
        return ("list", tuple(canon(x) for x in obj))
    if isinstance(obj, float):
        return ("float", repr(obj))
    if hasattr(obj, "tobytes") and hasattr(obj, "dtype"):
        return ("ndarray", str(obj.dtype), tuple(obj.shape), obj.tobytes().hex())
    if hasattr(obj, "__dataclass_fields__"):
        return (type(obj).__name__, canon(obj.__dict__))
    text = repr(obj)
    if " at 0x" in text:  # an identity repr would make the digest process-dependent
        raise TypeError(f"state carries a non-canonical object {type(obj).__name__}")
    return (type(obj).__name__, text)


def digest(state):
    return hashlib.sha256(repr(canon(state)).encode()).hexdigest()


class TransplantMismatch(AssertionError):
    pass


def require_same(expected_digest, state, where):
    got = digest(state)
    if got != expected_digest:
        raise TransplantMismatch(f"{where}: state digest {got[:12]} != saved {expected_digest[:12]}")


# ---------------------------------------------------------------- statistics (pilot readouts)
def chi2_lower(p, df):
    """Lower p-quantile of chi2(df): scipy if present, else Wilson-Hilferty (recorded in the output)."""
    try:
        from scipy.stats import chi2

        return float(chi2.ppf(p, df)), "scipy"
    except ImportError:
        z = statistics.NormalDist().inv_cdf(p)
        return df * (1 - 2 / (9 * df) + z * math.sqrt(2 / (9 * df))) ** 3, "wilson-hilferty"


def sd_upper80(sd, k):
    """A1.Q4: sd_u = sd * sqrt((k-1) / chi2_{0.20; k-1})."""
    q, how = chi2_lower(0.20, k - 1)
    return sd * math.sqrt((k - 1) / q), how


def fixed_n(sd_u, effect, alpha=ALPHA_FIRST, power=POWER):
    nd = statistics.NormalDist()
    if sd_u == 0:
        return 2
    return math.ceil(((nd.inv_cdf(1 - alpha) + nd.inv_cdf(power)) * sd_u / effect) ** 2)


def paired(xs):
    k = len(xs)
    mean = statistics.fmean(xs)
    sd = statistics.stdev(xs) if k > 1 else 0.0
    t = mean / (sd / math.sqrt(k)) if sd > 0 else (math.inf if mean > 0 else 0.0)
    return {"k": k, "mean": mean, "sd": sd, "t": t}


def floor_passes(gaps, crit):
    """A2.B3 E2 floor: one-sided paired t of the gap against 0 at the look's critical value."""
    return paired(gaps)["t"] > crit


# ---------------------------------------------------------------- tree / process helpers
def tree_head(tree):
    src = os.path.join(tree, "src")
    sys.path.insert(0, src)
    import snn_data_lake

    print("snn_data_lake.__file__ =", snn_data_lake.__file__, flush=True)
    if not os.path.normcase(os.path.abspath(snn_data_lake.__file__)).startswith(
        os.path.normcase(os.path.abspath(src))
    ):
        raise SystemExit(f"wrong tree loaded: {snn_data_lake.__file__} not under {src}")


def problem(pid):
    """A3: identity check at load; a missing id is VOID, never substituted."""
    from snn_data_lake.instruments import taught_problems as tp

    if pid not in PILOT_PROBLEMS or pid not in tp.PROBLEMS:
        raise SystemExit(f"VOID: pilot problem {pid!r} missing")
    obj = tp.PROBLEMS[pid]
    if obj is not tp.PROBLEMS[pid] or obj.id != pid:
        raise SystemExit(f"VOID: problem identity {pid!r}")
    return obj


def other(pid):
    return PILOT_PROBLEMS[1 - PILOT_PROBLEMS.index(pid)]


def bind(brain, prob, seed):
    """test_g9_posed_actor._bind's factory shape (A3), parameterized by problem and seed. AMBIGUITY-3/4."""
    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.growth.growth_loop import BudgetValues, Ledger, make_admission
    from snn_data_lake.readout.posed_problem import unit_rows
    from snn_data_lake.substrate import home

    labels = tuple(brain.brain._ixn.responses)
    n = 2
    units = tuple(
        GrownUnit(i, (0.1,) * 52, 0.5, 12, -1 if i == n - 1 else 1, (0.0,) * len(labels)) for i in range(n)
    )
    ledger = Ledger(home.knowledge_path(), BudgetValues(52, None))
    ledger.open_problem(prob.id, prob.n_teach_codes(0))
    admission = make_admission(
        site=(0.5 / 14, 1.5 / 4), centre_um=(0.0, 0.0), density_per_mm2=2.7e4, seed=9000
    )
    rows, ticket = admission(
        units, prob.id, 0, resolve_problem=lambda p: p == prob.id, known_unit=ledger.known_unit
    )
    ledger.record_units(units, rows, prob.id, 0)
    ledger.record_spend(prob.id, n, 3)
    ticket.consume(rows)
    factory = {
        "problem_id": prob.id,
        "labels": list(labels),
        "seed": seed,
        "arm": "RSTDP_BRAIN",
        "population_origin": "born",
        "units": unit_rows(units),
        "birth_rows": list(ledger.birth_records().values()),
        "w_feed": [[0.0] * n for _ in range(256)],
        "t_post_g": float(max(u.window for u in units) + 3),
        "source_signs": {label: 1 for label in labels},
        "attachments": [
            {"source": lb, "target": u.unit_id, "sign": 1, "weight": 0.2, "delay": 0, "receipt": "1" * 64}
            for lb in labels
            for u in units
        ],
        "out_eligible": [[True] * len(labels) for _ in units],
    }
    brain.bind_part_d_reader(factory)
    if brain._r2_fault is not None:
        raise SystemExit(f"bind refused: {brain._r2_fault}")
    return brain._g9_actors[prob.id]


def child_train(tree, seed, pid, out):
    tree_head(tree)
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home

    prob = problem(pid)
    t0 = time.perf_counter()
    with home.throwaway_home():
        home.require_isolated_home()
        brain = make_brain(seed=seed, persist=True)
        actor = bind(brain, prob, seed)
        n = len(actor.reader.learner.neurons)
        for epoch in prob.teach_epochs(seed, TEACH_EPOCHS):
            for ep in epoch:
                brain.learn_part_d_episode(
                    pid,
                    ep,
                    neuron_mask=[True] * n,
                    return_mask=[True] * len(actor.port.rows),
                    return_neutered=False,
                )
                actor = brain._g9_actors[pid]
        state = actor.state_dict()
        births = {r["unit_id"]: r for r in state["factory"]["birth_rows"]}
        brain.close()
    # pickle is the transport between this harness's own processes, in its own fresh mkdtemp dir; never
    # loaded from anywhere else (the state carries tuples/dataclasses that JSON would not round-trip).
    with open(out, "wb") as fh:
        pickle.dump({"state": state, "births": births, "digest": digest(state), "tree": tree}, fh)
    print(json.dumps({"train": pid, "seed": seed, "wall_s": time.perf_counter() - t0}), flush=True)


def _read(actor, pid, episode, neutered, k):
    value = {
        "op": "read",
        "problem_id": pid,
        "turns": [[t.text, t.role, None] for t in episode],
        "shifted_label": None,
        "neuron_mask": [False] * len(actor.reader.learner.neurons),
        "return_mask": [False] * len(actor.port.rows),
        "return_neutered": neutered,
    }
    snap = actor.snapshot()
    try:
        return actor._effect(value, event_id=f"d10-pilot-eval-{k}")
    finally:
        actor.rollback(snap)


def child_eval(tree, seed, pid, state_paths, out, plant):
    tree_head(tree)
    from snn_data_lake.substrate import home

    with home.throwaway_home():  # one throwaway home per process, even without a brain
        home.require_isolated_home()
        _eval(tree, seed, pid, state_paths, out, plant)


def _eval(tree, seed, pid, state_paths, out, plant):
    from snn_data_lake.growth import grown_code as gc
    from snn_data_lake.instruments import inseparable_mapping as im
    from snn_data_lake.readout.posed_problem import PosedActor

    on, off = problem(pid), problem(other(pid))
    sets = {"on": on.episodes(seed, SPLIT), "off": off.episodes(seed, SPLIT)}
    result = {"tree": tree, "seed": seed, "problem": pid, "states": {}}
    k = 0
    for name, path in state_paths.items():
        with open(path, "rb") as fh:
            saved = pickle.load(fh)
        actor = PosedActor.restore(saved["state"], saved["births"])
        require_same(saved["digest"], actor.state_dict(), f"{name} transplant BEFORE eval")
        arms = {"intact": (False, False), "neutered": (True, False)}
        if plant:
            arms["plant_gain1"] = (False, True)
        res = {}
        for arm, (neutered, gain1) in arms.items():
            original = gc._apical_gain
            if gain1:
                gc._apical_gain = lambda apical, theta: 1.0
            try:
                for split, episodes in sets.items():
                    reads = []
                    for ep in episodes:
                        k += 1
                        reads.append([_read(actor, pid, ep, neutered, k), ep[-1].label])
                    res[f"{arm}/{split}"] = reads
            finally:
                gc._apical_gain = original
        require_same(saved["digest"], actor.state_dict(), f"{name} AFTER eval (read-only)")
        tau = actor.reader.learner.tau
        thetas = sorted(u.threshold for u in actor.units)
        share = []
        for ep in sets["on"] + sets["off"]:
            ranks = im.ranks(ep[-1].text)
            share.append(
                any(
                    0.5
                    <= max(gc._drive(u, ranks, tau, t) for t in range(1, u.window + 1)) / u.threshold
                    < 1.0
                    for u in actor.units
                )
            )
        aff = actor.port.context(actor.units, actor.clock)
        a_theta = [
            max(
                (sum(w * gc._psp(t - a, tau) for a, w in aff[u.unit_id]) for t in range(1, u.window + 1)),
                default=0.0,
            )
            / u.threshold
            for u in actor.units
        ]
        res["theta"] = {
            "min": thetas[0],
            "median": statistics.median(thetas),
            "max": thetas[-1],
            "n": len(thetas),
        }
        res["live_share_basal_in_half_to_theta"] = sum(share) / len(share)
        res["a_over_theta_max"] = a_theta
        result["states"][name] = res
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(result, fh)


# ---------------------------------------------------------------- orchestration
def _spawn(tree, argv):
    env = dict(os.environ, PYTHONPATH=os.path.join(tree, "src"), PYTHONUTF8="1")
    t0 = time.perf_counter()
    rc = subprocess.run(
        [PY, os.path.abspath(__file__), *argv], env=env, cwd=os.path.dirname(__file__)
    ).returncode
    if rc != 0:
        raise SystemExit(f"child {argv[:1]} on {tree} rc={rc}")
    return time.perf_counter() - t0


def acc(reads):
    return sum(a == b for a, b in reads) / len(reads)


def flips(r1, r2):
    return sum(a[0] != b[0] for a, b in zip(r1, r2, strict=True)) / len(r1)


def summarize(evals):
    """Per seed (the replication unit), each statistic is the mean over the two pilot problems. AMBIGUITY-5."""
    per_seed = {}
    for (seed, pid), ev in evals.items():
        ap, ad = ev["apical"]["states"]["A"], ev["additive"]["states"]["A"]
        row = {
            "gap_apical": acc(ap["intact/on"]) - acc(ap["neutered/on"]),
            "gap_additive": acc(ad["intact/on"]) - acc(ad["neutered/on"]),
            "gap_plant": acc(ap["plant_gain1/on"]) - acc(ap["neutered/on"]),
            "flip_apical": flips(ap["intact/off"], ap["neutered/off"]),
            "flip_additive": flips(ad["intact/off"], ad["neutered/off"]),
            "offacc_apical": acc(ap["intact/off"]) - acc(ap["neutered/off"]),
            "offacc_additive": acc(ad["intact/off"]) - acc(ad["neutered/off"]),
            "rev_gap_apical": acc(ev["apical"]["states"]["B"]["intact/on"])
            - acc(ev["apical"]["states"]["B"]["neutered/on"]),
            "rev_gap_additive": acc(ev["additive"]["states"]["B"]["intact/on"])
            - acc(ev["additive"]["states"]["B"]["neutered/on"]),
            "live_share": ap["live_share_basal_in_half_to_theta"],
            "theta": ap["theta"],
            "a_over_theta_max": ap["a_over_theta_max"],
        }
        per_seed.setdefault(seed, []).append(row)
    keys = [k for k in per_seed[next(iter(per_seed))][0] if k not in ("theta", "a_over_theta_max")]
    seeds = sorted(per_seed)
    m = {key: [statistics.fmean(r[key] for r in per_seed[s]) for s in seeds] for key in keys}
    e1 = [a - b for a, b in zip(m["flip_additive"], m["flip_apical"], strict=True)]
    e2 = [a - b for a, b in zip(m["gap_apical"], m["gap_additive"], strict=True)]
    harm = [a - b for a, b in zip(m["offacc_additive"], m["offacc_apical"], strict=True)]
    out = {"seeds": seeds, "per_seed": per_seed, "means": {k: statistics.fmean(v) for k, v in m.items()}}
    for name, xs, effect in (("E1", e1, E1_EFFECT), ("E2_NI", e2, E2_MARGIN), ("harm", harm, HARM_BAR)):
        p = paired(xs)
        sd_u, how = sd_upper80(p["sd"], p["k"])
        out[name] = {**p, "sd_upper80": sd_u, "chi2": how, "fixed_n": fixed_n(sd_u, effect), "effect": effect}
    out["E2_floor"] = paired(m["gap_apical"])
    out["E2_floor_plant"] = paired(m["gap_plant"])
    out["note"] = "PILOT: paired SD only; excluded from the confirmatory reading (PREREG s5)."
    return out


def run(out_json):
    work = tempfile.mkdtemp(prefix="d10_pilot_")
    evals, cost = {}, []
    for seed in PILOT_SEEDS:
        t_seed = time.perf_counter()
        for pid in PILOT_PROBLEMS:
            sa, sb = os.path.join(work, f"A_{seed}_{pid}.pkl"), os.path.join(work, f"B_{seed}_{pid}.pkl")
            _spawn(WT, ["--child-train", WT, str(seed), pid, sa])
            _spawn(CTL, ["--child-train", CTL, str(seed), pid, sb])
            ea, eb = (
                os.path.join(work, f"evA_{seed}_{pid}.json"),
                os.path.join(work, f"evB_{seed}_{pid}.json"),
            )
            states = json.dumps({"A": sa, "B": sb})
            _spawn(WT, ["--child-eval", WT, str(seed), pid, states, ea, "1"])
            _spawn(CTL, ["--child-eval", CTL, str(seed), pid, states, eb, "0"])
            with open(ea, encoding="utf-8") as fa, open(eb, encoding="utf-8") as fb:
                evals[(seed, pid)] = {"apical": json.load(fa), "additive": json.load(fb)}
        cost.append({"seed": seed, "wall_s": time.perf_counter() - t_seed})
    result = summarize(evals)
    result["cost"] = cost
    result["work_dir"] = work
    with open(out_json, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(result, fh, indent=1, sort_keys=True, default=str)
        fh.write("\n")


# ---------------------------------------------------------------- selfcheck (synthetic only)
def selfcheck():
    tree_head(WT)
    from dataclasses import replace

    from snn_data_lake.growth import grown_code as gc
    from snn_data_lake.growth.grown_code import GrownUnit

    fails = []

    def check(ok, what):
        print(("OK   " if ok else "FAIL ") + what, flush=True)
        if not ok:
            fails.append(what)

    # 1. transplant byte-check: identical passes; each planted mismatch fires.
    state = {
        "w": [0.2, 0.25],
        "pending": [(0, 1.5)],
        "clock": 3.0,
        "u": (GrownUnit(0, (0.1,), 0.5, 12, 1, (0.0,)),),
    }
    d = digest(state)
    require_same(d, dict(state), "identical")
    check(True, "transplant: identical state passes")
    plants = {
        "last-bit float": {**state, "w": [0.2, math.nextafter(0.25, 1.0)]},
        "tuple->list": {**state, "pending": [[0, 1.5]]},
        "clock": {**state, "clock": 3.0000000000000004},
        "unit theta": {**state, "u": (replace(state["u"][0], threshold=0.5000001),)},
    }
    for name, planted in plants.items():
        try:
            require_same(d, planted, name)
            check(False, f"transplant RED did not fire on {name}")
        except TransplantMismatch as exc:
            check(True, f"transplant RED fired on {name}: {exc}")
    try:
        import numpy as np

        a = {"x": np.zeros(3)}
        b = {"x": np.zeros(3, dtype=np.float32)}
        require_same(digest(a), b, "ndarray dtype")
        check(False, "transplant RED did not fire on ndarray dtype")
    except TransplantMismatch as exc:
        check(True, f"transplant RED fired on ndarray dtype: {exc}")

    # 2. gain=1 plant arm distinguishable (constructed unit; grown_code code path, no brain data).
    peak = math.exp(-1.0 / 8.0)
    unit = GrownUnit(0, (1.0,), peak / 0.8, 12, 1, (0.0,))
    aff = {0: [(0.0, 0.5)]}

    def charges():
        return gc.latency(unit, [0], 8.0, afferents=aff) != gc.latency(unit, [0], 8.0, afferents={0: []})

    check(charges(), "apical arm charges (intact != neutered) on the constructed unit")
    original = gc._apical_gain
    gc._apical_gain = lambda apical, theta: 1.0
    try:
        check(not charges(), "plant arm (gain=1) RED: no charge, distinguishable from apical")
    finally:
        gc._apical_gain = original
    check(floor_passes([0.25, 0.5, 0.25, 0.5, 0.25, 0.5, 0.25, 0.5], 2.0), "E2 floor passes a planted effect")
    check(not floor_passes([0.0] * 8, 2.0), "E2 floor RED: plant gaps (all 0) fail the floor")

    # 3. literal seeds/problems; PROBLEMS identities exist; a missing id is VOID.
    check(type(PILOT_PROBLEMS) is tuple and PILOT_PROBLEMS == ("ii.xor", "ii.twin"), "PILOT_PROBLEMS literal")
    check(
        type(PILOT_SEEDS) is tuple and len(PILOT_SEEDS) == 8 and all(type(s) is int for s in PILOT_SEEDS),
        "PILOT_SEEDS literal: 8 ints",
    )
    check(
        all(9000 <= s < 10000 for s in PILOT_SEEDS) and len(set(PILOT_SEEDS)) == 8, "seeds unique, in block"
    )
    from snn_data_lake.instruments import taught_problems as tp

    for pid in PILOT_PROBLEMS:
        check(problem(pid) is tp.PROBLEMS[pid], f"identity {pid}")
    try:
        problem("ii.missing")
        check(False, "missing problem id RED did not fire")
    except SystemExit as exc:
        check(str(exc).startswith("VOID"), f"missing problem id RED fired: {exc}")

    # 4. statistics helpers.
    factor = sd_upper80(1.0, 8)
    check(abs(factor[0] - 1.57) < 0.02, f"sd upper-80 factor at k=8 = {factor[0]:.3f} ({factor[1]}), ~1.57")
    check(fixed_n(0.1, 0.05) > fixed_n(0.05, 0.05), "fixed n grows with SD")
    print(json.dumps({"selfcheck": "OK" if not fails else "FAIL", "fails": fails}), flush=True)
    return 0 if not fails else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selfcheck", action="store_true")
    ap.add_argument("--run")
    ap.add_argument("--child-train", nargs=4)
    ap.add_argument("--child-eval", nargs=6)
    a = ap.parse_args()
    if a.selfcheck:
        return selfcheck()
    if a.child_train:
        tree, seed, pid, out = a.child_train
        child_train(tree, int(seed), pid, out)
        return 0
    if a.child_eval:
        tree, seed, pid, states, out, plant = a.child_eval
        child_eval(tree, int(seed), pid, json.loads(states), out, plant == "1")
        return 0
    if a.run:
        run(a.run)
        return 0
    ap.error("one mode required")


if __name__ == "__main__":
    sys.exit(main())
