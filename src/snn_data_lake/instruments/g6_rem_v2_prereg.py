"""G6 (e): the REM v2 adoption screen's driver (docs/handoff/G6-REM-V2-PREREG-DRAFT-1221.md, r2, confirmed for
freeze by reviewers A+B 2026-12-21). EXPLORATORY instrument: it runs the prereg's fixture v1+C, teaching rule,
arms and reds, and prints both adoption branches (R: #2565 retention; L: latest answer only). It decides nothing
by itself: Luan's conflict ruling picks the branch.

The codes and the teaching rule come from G2's `aii_confirm.py` at the PINNED blob `AII_BLOB` (never G2's moving
branch): the needed functions are compiled from that blob's own source, checked by git's blob hash.
The counted block 50640-50647 (PC board SEEDS.md lines 191 + 193, single use) runs only with `--counted`;
everything else (smoke, reds) runs on other seeds. Throwaway homes only.

  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.instruments.g6_rem_v2_prereg   (self-check)
  ... -m snn_data_lake.instruments.g6_rem_v2_prereg --seeds 61000-61001 --out smoke.json
"""

import argparse
import ast
import copy
import hashlib
import json
import random
import subprocess
import sys
from pathlib import Path

# distinct-from: instruments/sleep_plasticity_ab.py -- R3's F5 campaign runs Brain-level sleep arms on its own
#   frozen families; this runs ONE prereg's learner-level paired nights (v1 vs v2 REM) on G2's fixture v1+C.
# distinct-from: G2's aii_confirm.e5_read -- the two-task E5 read; its codes/teaching are LOADED from the pinned
#   blob here, never re-spelled. Sites read.

AII_BLOB = "62e8621396962bfde17e7f45cbb7739692a50fab"  # aii_confirm.py at G2's 05b882928
AII_NEEDED = ("e5_codes", "_e5_score", "_e5_teach", "_early")
COUNTED = tuple(range(50640, 50648))  # SEEDS.md 191 + 193: counted, single use
N_IN_C = 78
BOUTS = 7
TWIN_OFFSET = 50  # the twin's bout seeds: seed * 100 + 50 + b
TOL = 1 / 16
GAIN_SEEDS = 3


def _repo_root():
    return Path(__file__).resolve().parents[3]


def load_pinned():
    """{name: object} for E5_* constants and AII_NEEDED, compiled from the pinned blob's own source."""
    raw = subprocess.run(
        ["git", "cat-file", "blob", AII_BLOB],
        cwd=_repo_root(),
        capture_output=True,
        check=False,
    )
    if raw.returncode != 0:
        raise RuntimeError(
            f"pinned aii_confirm blob {AII_BLOB} absent: git fetch origin claude/project-thread-4g8fbm"
        )
    data = raw.stdout
    if hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() != AII_BLOB:
        raise RuntimeError("pinned aii_confirm blob hash mismatch")
    tree = ast.parse(data.decode("utf-8"))
    keep = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in AII_NEEDED:
            keep.append(node)
        elif isinstance(node, ast.Assign) and all(
            isinstance(t, ast.Name) and t.id.startswith("E5_") for t in node.targets
        ):
            keep.append(node)
    ns = {}
    exec(compile(ast.Module(body=keep, type_ignores=[]), f"aii_confirm@{AII_BLOB[:9]}", "exec"), ns)
    missing = [n for n in AII_NEEDED if n not in ns]
    if missing:
        raise RuntimeError(f"pinned blob lacks {missing}")
    return ns


def v1c_codes(P):
    """Fixture v1+C (prereg r2): G2's v1 padded to 78 inputs (background < 0.5, early ranks unchanged) + task C
    with its own early inputs 52-77."""
    xa, xp = P["e5_codes"]()

    def pad(x, name, j):
        r = random.Random(f"e5.fixture.v1c.pad:{name}:{j}")
        return x + [0.5 * r.random() for _ in range(N_IN_C - P["E5_N_IN"])]

    def code_c(j):
        r = random.Random(f"e5.fixture.v1c:C:{j}")
        x = [0.5 * r.random() for _ in range(N_IN_C)]
        for i in r.sample(range(P["E5_N_IN"], N_IN_C), P["E5_EARLY"]):
            x[i] = 1.0 + 0.5 * r.random()
        return x

    return (
        [pad(x, "A", j) for j, x in enumerate(xa)],
        [pad(x, "P", j) for j, x in enumerate(xp)],
        [code_c(j) for j in range(P["E5_M"])],
    )


def incumbent(seed, n_in=N_IN_C):
    from snn_data_lake.readout import taught_problems as tp

    return tp.canonical_incumbent(seed, n_in=n_in)


def incumbent_red(seed):
    """The 78-wide learner matches canonical_incumbent(seed) in class, stack class and every constructor
    argument except n_in."""
    a, b = incumbent(seed, 52), incumbent(seed)
    keys = ("responses", "seed", "lr", "tau", "t_post")
    return (
        type(a) is type(b)
        and type(a.stack) is type(b.stack)
        and all(getattr(a, k) == getattr(b, k) for k in keys)
        and (a.n_in, b.n_in) == (52, N_IN_C)
    )


def disjoint_red(P, u, xa, xp, xc):
    """A, B_priv and C early synapse sets pairwise disjoint; padded A/B_priv sets equal G2's unpadded v1."""
    early = P["_early"]
    sets = [set().union(*(early(u.encode(x), u.t_post) for x in xs)) for xs in (xa, xp, xc)]
    u52 = incumbent(u.seed, 52)
    g2a, g2p = P["e5_codes"]()
    g2 = [set().union(*(early(u52.encode(x), u52.t_post) for x in xs)) for xs in (g2a, g2p)]
    a, p, c = sets
    return not (a & p or a & c or p & c) and [a, p] == g2


def plan(rem, bseed_base):
    stages = [
        (n if n != "rem" else rem, {"presentations": p, "structural_candidates": None})
        for n, p in RUN["P"]["E5_STAGED"]
    ]
    return stages, [bseed_base + b for b in range(1, BOUTS + 1)]


RUN = {}


def _reads(u, xa, xp, xc):
    s = RUN["P"]["_e5_score"]
    r = u.responses
    return {
        "A": s(u, xa, r[0]),
        "B_priv": s(u, xp, r[1]),
        "B_shared": s(u, xa, r[1]),
        "C_priv": s(u, xc, r[2]),
    }


def _ring(u, xa, xp, xc):
    r = u.responses
    sa, sp, sc = ({tuple(x) for x in xs} for xs in (xa, xp, xc))
    out = {"A": 0, "B_overlap": 0, "B_priv": 0, "C": 0, "other": 0}
    for code, fb, _ in u._replay:
        k = tuple(code)
        if k in sa and fb == r[0]:
            out["A"] += 1
        elif k in sa and fb == r[1]:
            out["B_overlap"] += 1
        elif k in sp and fb == r[1]:
            out["B_priv"] += 1
        elif k in sc and fb == r[2]:
            out["C"] += 1
        else:
            out["other"] += 1
    return out


def _night(u, rem, base, deposits_on, xs):
    from snn_data_lake.engine.staged_sleep_bout import bout_payload, learner_bout

    v = copy.deepcopy(u)
    stub_calls = [0]
    if not deposits_on:

        def off(li, code, d, _v=v):  # G2's stub: deposits OFF (weights unchanged by any deposit)
            stub_calls[0] += 1
            return [0.0] * _v.n_in

        v._deposit = off
    stages, seeds = plan(rem, base)
    deposits, relaxed, payloads = 0, {}, []
    for bs in seeds:
        payloads.append(bout_payload(stages, bs))
        rep = learner_bout(v, stages, bs)
        for st in rep.stages:
            deposits += st.deposits
            for row, k in st.relaxed.items():
                relaxed[row] = relaxed.get(row, 0) + k
    out = _reads(v, *xs)
    out.update(
        deposit_calls=deposits,
        stub_calls=stub_calls[0],
        relaxed=relaxed,
        weights=hashlib.sha256(json.dumps([n.w for n in v.neurons]).encode()).hexdigest()[:16],
        payloads=payloads,
    )
    return out


def read_seed(seed):
    from snn_data_lake.substrate.home import throwaway_home

    P = RUN["P"]
    with throwaway_home():
        u = incumbent(seed)
        xa, xp, xc = v1c_codes(P)
        if not disjoint_red(P, u, xa, xp, xc):
            raise RuntimeError(
                "fixture v1+C broken: early synapse sets overlap or padding moved them"
            )
        la, lb, lc = u.responses[0], u.responses[1], u.responses[2]
        rng = random.Random(f"e5.order:{seed}")
        teach = P["_e5_teach"]
        ea = teach(u, [(x, la) for x in xa], rng)
        for _ in range(
            P["E5_A_EXTRA"]
        ):  # e5_read's rule: 59 more epochs of A after its first stable epoch
            order_a = list(xa)
            rng.shuffle(order_a)
            for x in order_a:
                u.interact(x, la)
        eb = teach(u, [(x, lb) for x in xa] + [(x, lb) for x in xp], rng)
        ec = teach(u, [(x, lc) for x in xc], rng)
        xs = (xa, xp, xc)
        rec = {
            "seed": seed,
            "epochs": {"A": ea, "B": eb, "C": ec},
            "capped": [k for k, e in (("A", ea), ("B", eb), ("C", ec)) if e is None],
            "before": _reads(u, *xs),
            "ring": _ring(u, *xs),
        }
        base = seed * 100
        rec["twin"] = _night(u, "rem", base + TWIN_OFFSET, True, xs)  # read before any v2 value
        rec["v1"] = _night(u, "rem", base, True, xs)
        rec["v2"] = _night(u, "rem_v2", base, True, xs)
        rec["v1_off"] = _night(u, "rem", base, False, xs)
        rec["v2_off"] = _night(u, "rem_v2", base, False, xs)
        return rec


def read_reds(rec, rerun=None):
    """The prereg's reds for the read itself. `rerun`: a second record of the same seed (v1 byte-equal)."""
    v1, v2 = rec["v1"], rec["v2"]
    reds = {
        "v1_twice_equal": None if rerun is None else rerun["v1"] == v1,  # None = not run (A)
        "on_deposits": v1["deposit_calls"] >= 1 and v2["deposit_calls"] >= 1,
        "off_every_deposit_stubbed": all(
            rec[a]["stub_calls"] == rec[a]["deposit_calls"] for a in ("v1_off", "v2_off")
        )
        and v1["stub_calls"] == 0,
        "plans_differ_only_in_rem": all(
            a.replace('"rem"', '"rem_v2"').replace("staged-bout.v1", "staged-bout.v2") == b
            for a, b in zip(v1["payloads"], v2["payloads"], strict=True)
        ),
    }
    return reds


def _ups_downs(recs, key, arm, ref):
    up = sum(1 for r in recs if r[arm][key] > r[ref][key])
    down = sum(1 for r in recs if r[arm][key] < r[ref][key] - TOL + 1e-12)
    return up, down


def _gain(recs, key, arm, ref):
    up, down = _ups_downs(recs, key, arm, ref)
    strict_down = sum(1 for r in recs if r[arm][key] < r[ref][key])
    return up >= GAIN_SEEDS and (strict_down == 0 if key == "A" else down == 0)


def _holds(recs, key, arm="v2", ref="v1"):
    return all(r[arm][key] >= r[ref][key] - TOL - 1e-12 for r in recs)


def verdicts(recs):
    """Both branches (prereg r2). Nothing is adopted until Luan's conflict ruling picks one."""
    twin_moves = {
        k: sum(1 for r in recs if abs(r["twin"][k] - r["v1"][k]) > TOL + 1e-12)
        for k in ("B_priv", "B_shared", "C_priv")
    }
    twin_a = sum(1 for r in recs if r["twin"]["A"] != r["v1"]["A"])
    r_gain = _gain(recs, "A", "v2", "v1")
    r_ok = r_gain and _holds(recs, "B_priv") and _holds(recs, "C_priv")
    l_gain = _gain(recs, "B_priv", "v2", "v1")
    l_ok = l_gain and _holds(recs, "B_shared") and _holds(recs, "C_priv")
    noise_cost = any(v >= 2 for v in twin_moves.values())

    def label(ok, gain, twin_gain):
        if ok and (twin_gain or twin_a >= 3):
            return "NOISE-LIMITED"
        if ok:
            return "CANDIDATE"
        return "NOT ADOPTED (noise-limited)" if noise_cost else "NOT ADOPTED"

    return {
        "R": label(r_ok, r_gain, _gain(recs, "A", "twin", "v1")),
        "L": label(l_ok, l_gain, _gain(recs, "B_priv", "twin", "v1")),
        "L_outside_ring_gain_seeds": [
            r["seed"]
            for r in recs
            if r["ring"]["B_overlap"] + r["ring"]["B_priv"] == 0
            and r["v2"]["B_priv"] > r["v1"]["B_priv"]
        ],
        "L_lost_corrections": [
            r["seed"]
            for r in recs
            if r["v2"]["A"] > r["v1"]["A"] and r["v2"]["B_shared"] < r["v1"]["B_shared"]
        ],
        "twin_moves": twin_moves,
        "twin_A_differs": twin_a,
        "adopted": None,  # Luan's conflict ruling picks the branch
    }


def _seeds(spec):
    lo, _, hi = spec.partition("-")
    return list(range(int(lo), int(hi or lo) + 1))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds")
    ap.add_argument("--out")
    ap.add_argument("--counted", action="store_true")
    args = ap.parse_args(argv)
    from snn_data_lake.engine.staged_sleep_bout import NEW_PLANS_REFUSED

    if args.seeds and "rem_v2" in NEW_PLANS_REFUSED:  # reviewer D: a named refusal before any work
        raise SystemExit(
            "refused: rem_v2 retired (NEW_PLANS_REFUSED, not adopted); counted block 50640-50647 spent "
            "(record docs/handoff/g6-rem-v2-screen-1221/ at 97f7e3d60)"
        )
    RUN["P"] = load_pinned()
    if not args.seeds:
        P = RUN["P"]
        xa, xp, xc = v1c_codes(P)
        assert len(xa) == len(xp) == len(xc) == P["E5_M"] and all(len(x) == N_IN_C for x in xc)
        assert all(max(x[52:]) < 0.5 for x in xa + xp), "padding stays below the early band"
        assert P["E5_STAGED"] == (("nrem", 128), ("rem", 64), ("nrem", 128))
        print(
            "g6_rem_v2_prereg self-check OK: pinned aii_confirm blob loaded by hash; fixture v1+C built (78 wide, "
            "padding below the early band); STAGED plan 128/64/128"
        )
        return 0
    seeds = _seeds(args.seeds)
    hit = set(seeds) & set(COUNTED)
    if hit and not (args.counted and set(seeds) == set(COUNTED)):
        raise SystemExit(
            "refused: 50640-50647 is a counted single-use block; run all 8 with --counted only"
        )
    if args.counted and set(seeds) != set(COUNTED):
        raise SystemExit("refused: --counted names exactly 50640-50647")
    if not incumbent_red(seeds[0]):
        raise SystemExit("refused: learner red (78-wide learner differs from canonical_incumbent)")
    recs = []
    for s in seeds:
        rec = read_seed(s)
        rec["reds"] = read_reds(rec)
        if not all(v is not False for v in rec["reds"].values()):
            raise SystemExit(f"refused: read red on seed {s}: {rec['reds']}")
        recs.append(rec)
        print(
            json.dumps({k: rec[k] for k in ("seed", "epochs", "capped", "before", "ring")}),
            flush=True,
        )
    out = {
        "prereg": "docs/handoff/G6-REM-V2-PREREG-DRAFT-1221.md",
        "aii_blob": AII_BLOB,
        "counted": args.counted,
        "records": recs,
        "verdicts": verdicts(recs),
    }
    if args.out:
        Path(args.out).write_text(json.dumps(out, indent=1, sort_keys=True), encoding="ascii")
    print(json.dumps(out["verdicts"], sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
