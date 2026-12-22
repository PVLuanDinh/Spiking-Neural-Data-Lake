"""Runner for docs/handoff/phase-b/widening/PLACEMENT-TEST-AND-DIAGNOSTICS-1205.md (frozen text). Usage:
  python -m snn_data_lake.instruments.widening_runs diag OUT.json   # diagnostics 1 and 2, seeds 47400-47404
  python -m snn_data_lake.instruments.widening_runs place OUT.json  # the placement test, seeds 47410-47419
Bare invocation is the self-check. Fixture seeds only; never opens a lake. Promoted 2026-12-10 from
docs/handoff/phase-b/widening (P4c); the copy the recorded runs used is pinned at f517a617fbc7."""

import json
import random
import statistics
import sys

import numpy as np

from snn_data_lake.engine.brain import reservoir_recording_seed
from snn_data_lake.instruments.g5_readout_cells import PD_POOL_CONFIG, pool_features
from snn_data_lake.readout.block_rank import PlacementLearner
from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner
from snn_data_lake.reservoir.recurrent_pool import make_pool

VOCAB = [f"w{i}" for i in range(60)]
DIAG_SEEDS = range(47400, 47405)
PLACE_SEEDS = range(47410, 47420)


def texts(seed, n):
    rng, out = random.Random(seed), []
    while len(out) < n:
        t = " ".join(rng.choice(VOCAB) for _ in range(rng.randint(3, 6)))
        if t not in out:
            out.append(t)
    return out


def pools(seed, m):
    rs = reservoir_recording_seed(seed)
    return [
        make_pool("lsm", PD_POOL_CONFIG, rs + 1_000_000 * j, "carried", window=0) for j in range(m)
    ]


def feats(ps, text):
    out = []
    for p in ps:
        p.reset_carriers()
        out.extend(float(v) for v in np.asarray(pool_features(p, text)))
    return out


def contribs(lr, x):
    code = lr.encode(x)
    drives = [lr._drive(nr, code) for nr in lr.neurons]
    win = lr.neurons[max(range(len(drives)), key=lambda i: drives[i])]
    return [abs(win.w[i] * lr._psp(lr.t_post - t)) for i, t in enumerate(code)], code


def lines95(c):
    tot, acc = sum(c), 0.0
    for n, v in enumerate(sorted(c, reverse=True), 1):
        acc += v
        if acc >= 0.95 * tot:
            return n
    return len(c)


def eff(c):
    s2 = sum(v * v for v in c)
    return sum(c) ** 2 / s2 if s2 else 0.0


def drive_stats(lr, X):
    l95, ef = [], []
    for x in X:
        c, _ = contribs(lr, x)
        l95.append(lines95(c))
        ef.append(eff(c))
    return {
        "lines95_median": statistics.median(l95),
        "lines95_max": max(l95),
        "eff_median": statistics.median(ef),
        "eff_max": max(ef),
    }


def diag_one(seed, m):
    ps, items = pools(seed, m), texts(seed, 200)
    X = [feats(ps, t) for t in items]
    n = len(X[0])
    rng = random.Random(seed + 1)
    labels = ["A", "B", "C"]
    Y = [rng.choice(labels) for _ in X]
    lr = SpikingInteractionLearner(labels, n, seed=seed)
    before = drive_stats(lr, X)
    for _ in range(30):
        order = list(range(len(X)))
        lr.rng.shuffle(order)
        for i in order:
            lr.interact(X[i], Y[i], _record=False)
    after = drive_stats(lr, X)
    vals = [v for x in X for v in x]
    binary = sum(v in (0.0, 1.0) for v in vals) / len(vals)
    F = statistics.median(sum(v != 0.0 for v in x) for x in X)
    silent_read = 0
    for x in X:
        code = lr.encode(x)
        late = sorted(range(n), key=lambda i: code[i])[-50:]
        zeros = [i for i in range(n) if x[i] == 0.0]
        silent_read += set(late) == set(zeros[-50:]) and all(x[i] == 0.0 for i in late)
    # diagnostic 2: zero weights outside each item's last 32 ranks
    changed = 0
    for x in X:
        code = lr.encode(x)
        full = [lr._drive(nr, code) for nr in lr.neurons]
        keep = [t >= n - 32 for t in code]
        trunc = [
            sum(nr.w[i] * lr._psp(lr.t_post - t) for i, t in enumerate(code) if keep[i])
            for nr in lr.neurons
        ]
        a = max(range(len(full)), key=lambda i: full[i])
        b = max(range(len(trunc)), key=lambda i: trunc[i])
        changed += a != b
    return {
        "seed": seed,
        "n_in": n,
        "before": before,
        "after": after,
        "binary_share": binary,
        "F_median": F,
        "silent_read_share": silent_read / len(X),
        "trunc32_changed": changed,
        "items": len(X),
    }


def place_one(seed, k, shuffled=False):
    ps = pools(seed, 1)
    items = texts(seed, 400)
    rng_l, rng_j, rng_s = random.Random(seed), random.Random(seed + 2), random.Random(seed + 3)
    Y = [rng_l.choice("AB") for _ in items]
    B = [feats(ps, t) for t in items]
    J = [
        [1.0 if y == "A" else 0.0] + [float(rng_j.random() < 0.5) for _ in range(k - 1)] for y in Y
    ]
    if shuffled:
        rng_s.shuffle(J)
    X = [b + j for b, j in zip(B, J, strict=True)]
    lr = PlacementLearner(["A", "B"], 256, seed=seed)
    ref = PlacementLearner(["A", "B"], 256, seed=seed)
    lr.widen(k)
    probes = B[:20]
    neutral = True
    r2 = random.Random(seed + 4)
    for ext in ([0.0] * k, [1.0] * k, [float(r2.random() < 0.5) for _ in range(k)]):
        for b in probes:
            cw, cr = lr.encode(b + ext), ref.encode(b)
            if [lr._drive(nr, cw) for nr in lr.neurons] != [
                ref._drive(nr, cr) for nr in ref.neurons
            ]:
                neutral = False
    train, test = list(range(200)), list(range(200, 400))
    for _ in range(30):
        order = list(train)
        lr.rng.shuffle(order)
        for i in order:
            lr.interact(X[i], Y[i], _record=False)
    acc = sum(lr.respond(X[i]) == Y[i] for i in test) / len(test)
    shares = []
    for i in test:
        c, _ = contribs(lr, X[i])
        tot = sum(c)
        shares.append(sum(c[256:]) / tot if tot else 0.0)
    return {
        "seed": seed,
        "k": k,
        "shuffled": shuffled,
        "neutral": neutral,
        "acc": acc,
        "joined_share_median": statistics.median(shares),
    }


def main():
    mode, out = sys.argv[1], sys.argv[2]
    rows = []
    if mode == "diag":
        for s in DIAG_SEEDS:
            for m in (1, 4, 8):
                rows.append(diag_one(s, m))
                print(json.dumps(rows[-1]), flush=True)
    elif mode == "place":
        for s in PLACE_SEEDS:
            for k in (1, 4, 32):
                rows.append(place_one(s, k))
                print(json.dumps(rows[-1]), flush=True)
                if k > 1:
                    rows.append(place_one(s, k, shuffled=True))
                    print(json.dumps(rows[-1]), flush=True)
    with open(out, "w") as f:
        json.dump(rows, f, indent=1)


def _selfcheck():
    """One diagnostic cell on the first diagnostic seed: the widening's line counts are measured
    before and after, and the after-side never reads more lines than the before-side."""
    row = diag_one(DIAG_SEEDS[0], 1)
    assert row["seed"] == DIAG_SEEDS[0] and {"before", "after"} <= set(row), row
    assert row["after"]["lines95_max"] <= row["before"]["lines95_max"], row
    print(
        "widening_runs self-check OK:",
        row["before"]["lines95_max"],
        "->",
        row["after"]["lines95_max"],
    )


if __name__ == "__main__":
    main() if sys.argv[1:] else _selfcheck()
