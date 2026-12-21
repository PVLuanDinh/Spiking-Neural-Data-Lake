"""O2 power, planted units, c1dw.t64 (N = 256). DEV, NOT COUNTED (design O2-POWER-RUN-DESIGN r2, 1221).

P(a planted unit earns its label within the cap), driven through x.O2Gate: the gate as built, with a review at
every epoch end (this row's cap semantics; run_cell reviews only every x.EPOCHS = 40 epochs, see REVIEW_CHECK).
One gate and one unit per run (PC-X admits one unit at a time, so no extension round fires); gate.turn() is fed
each taught turn (item, spike, target, pred). Items, targets: c1dw.t64's teach split of the spent fixture seed
10580 (o2-fixture-1218); no learner is built. The item key fed to the gate is the item tuple (256 distinct keys,
asserted), standing in for the reader text a real run keys on. The learner STATE is planted: for label
K = GREET, a of K's 128 items are missed (pred = INTEROCEPT, e_K = +1), the rest answered K (e_K = 0); b of
GOAL's 128 items are answered K (e_K = -1), the rest GOAL. The unit fires on a fixed set of m of the 256 teach
items (m is label-free and fixed before the window, design r2 sec 12 A1), round(f m) of them in the a-set
(f = purity), the rest uniform over the other items. Each run draws its own a-set, b-set, unit and epoch orders
from a dev stream (crc32 tag, not a board seed).

Phase (r2, lens A2): "aligned" runs start the warm-up at an epoch boundary, so (WARM = 256 = N) the window opens
at one. "random" runs first teach the last phi items of a permutation, phi ~ U{0..N-1} drawn per run, so the
window opens phi turns before an epoch boundary (a review follows each partial or full epoch).

Success (r2, lens A6) = K earned AND no wrong label earned AND distinct items >= floor. The gate runs with
min_items = 1; the floored outcome is adopted AND distinct items >= floor, the gate's own rule for a lone unit
(checked: CHECK runs per cell re-run with the floor inside the gate and must agree). Usage:
power.py N_RUNS OUT.json [CAP_EPOCHS] [FLOOR]."""

import json
import math
import sys
import time
import zlib
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.stats import beta

from snn_data_lake.instruments import g4_t2_cascade as x
from snn_data_lake.readout import _IXN_INTENTS
from snn_data_lake.readout import taught_problems as tp

PID, ITEM_SEED = "c1dw.t64", 10580  # spent fixture seed: only its c1dw.t64 partition is read
LABELS = list(_IXN_INTENTS)
K, OTHER, MISS = LABELS.index("GREET"), LABELS.index("GOAL"), LABELS.index("INTEROCEPT")
TAG = zlib.crc32(b"g4t2/o2power-1221/dev")
STATES = ((128, 0), (128, 64), (128, 128), (96, 32), (64, 0), (64, 64))  # (a, b): the b sweep
MS = (48, 64, 96)  # distinct items the unit fires on; 64 = N/4
FS = (1.0, 0.95, 0.9, 0.85, 0.8, 0.7, 0.5)
PHASES = ("aligned", "random")
CHECK = 40  # runs per cell re-run with the floor inside the gate
REVIEW_CHECK = 8  # runs per m >= 64 cell re-run with a review every x.EPOCHS epochs (lens B r2 1)
FROZEN = {"theta": 0.2875, "T": 64, "W": 64, "warm": 256}


class _Unit:
    def __init__(self, n):
        self.stack = self.naca = None
        self.responses = LABELS[:n]


class _Reader:
    def __init__(self):
        self.unit = _Unit(len(LABELS))

    def teach(self, turns, label):
        return None


def items():
    p = tp.resolve(PID)
    its = p.items(ITEM_SEED, "teach")
    assert len(set(its)) == len(its), "item keys must be distinct (the gate counts distinct keys)"
    tgt = np.array([LABELS.index(p.label(ITEM_SEED, i)) for i in its])
    return its, tgt


def one(cell, rep, cap, floor_in_gate, phase="aligned", review_every=1):
    a, b, m, f = cell
    its, tgt = items()
    n = len(its)
    ph = PHASES.index(phase)
    rng = np.random.default_rng([TAG, a, b, m, round(f * 100), rep] + ([ph] if ph else []))
    k_items, o_items = np.flatnonzero(tgt == K), np.flatnonzero(tgt == OTHER)
    a_set = rng.choice(k_items, a, replace=False)
    b_set = rng.choice(o_items, b, replace=False)
    pred = tgt.copy()
    pred[a_set], pred[b_set] = MISS, K
    s = round(f * m)
    rest = np.setdiff1d(np.arange(n), a_set)
    fires = np.zeros(n, bool)
    fires[rng.choice(a_set, s, replace=False)] = True
    fires[rng.choice(rest, m - s, replace=False)] = True
    assert fires.sum() == m
    phi = int(rng.integers(n)) if phase == "random" else 0
    gate = x.O2Gate(
        _Reader(), 0, "o2", rep, theta=x.O2_THETA, cap_epochs=cap,
        min_items=floor_in_gate, turns_per_epoch=n,
    )  # fmt: skip
    gate.admit(0)
    u = gate.units[0]
    rec = None
    epochs = [rng.permutation(n)[n - phi :]] if phi else []
    n_full = math.ceil(x.O2_WARM / n) + cap + 1
    n_full = math.ceil(n_full / review_every) * review_every
    epochs += [rng.permutation(n) for _ in range(n_full)]
    for e, order in enumerate(epochs):
        for i in order:
            gate.turn(its[i], {0: bool(fires[i])}, int(tgt[i]), int(pred[i]))
        if (e + (0 if phi else 1)) % review_every == 0:
            rec = gate.review()
            if u["state"] != "probation":
                break
    return {
        "state": u["state"],
        "earned": u["earned"],
        "items": rec["items"].get(0),
        "r_k": u["r"][K],
        "n": u["n"],
        "phi": phi,
    }


def cells():
    for a, b in STATES:
        for m in MS:
            for f in FS:
                s = round(f * m)
                if s <= a and m - s <= 256 - a:
                    yield (a, b, m, f)


def cp(k, n, side):
    if side == "lo":
        return 0.0 if k == 0 else float(beta.ppf(0.01, k, n - k + 1))
    return 1.0 if k == n else float(beta.ppf(0.99, k + 1, n - k))


def run_cell(args):
    cell, n_runs, cap, floor, phase = args
    rows = [one(cell, rep, cap, 1, phase) for rep in range(n_runs)]
    for rep in range(min(CHECK, n_runs)):  # the floored rule == the gate's own floor, lone unit
        got = one(cell, rep, cap, floor, phase)
        want = rows[rep]["state"] == "adopted" and rows[rep]["items"] >= floor
        assert (got["state"] == "adopted") == want, (cell, rep, got, rows[rep])
    review_checked = 0
    if (
        cell[2] >= 64
    ):  # run_cell's review schedule (every EPOCHS epochs) leaves m >= 64 outcomes unchanged
        for rep in range(min(REVIEW_CHECK, n_runs)):
            got = one(cell, rep, cap, 1, phase, review_every=x.EPOCHS)
            keys = ("state", "earned", "items", "phi")
            assert all(got[k] == rows[rep][k] for k in keys), (cell, phase, rep, got, rows[rep])
            review_checked += 1
    open_ = sum(r["state"] == "probation" for r in rows)
    earn_k = sum(K in r["earned"] for r in rows)
    earn_kf = sum(K in r["earned"] and r["items"] >= floor for r in rows)
    wrong = sum(any(j != K for j in r["earned"]) for r in rows)
    ok = sum(r["earned"] == [K] and r["items"] >= floor for r in rows)  # lens A6 estimand
    a, b, m, f = cell
    return {
        "phase": phase, "a": a, "b": b, "m": m, "f": f, "n": n_runs,
        "earn_k_nofloor": earn_k, "earn_k_floor": earn_kf, "success": ok,
        "power": ok / n_runs, "cp98_lo": cp(ok, n_runs, "lo"), "cp98_hi": cp(ok, n_runs, "hi"),
        "wrong_label_earns": wrong, "still_on_probation": open_,
        "review_every_epochs_checked": review_checked,
        "r_k_mean": round(float(np.mean([r["r_k"] for r in rows])), 4),
        "r_k_sd": round(float(np.std([r["r_k"] for r in rows])), 4),
        "items_median": float(np.median([r["items"] or 0 for r in rows])),
    }  # fmt: skip


def not_read(res, floor):
    """Lens B r2 3 / lens A r1 5, A r2 6: the planted run's own reds. Returns the failed reds (empty = read)."""
    bad = []
    got = {"theta": x.O2_THETA, "T": x.O2_T, "W": x.O2_W, "warm": x.O2_WARM}
    if got != FROZEN:
        bad.append(f"gate constants {got} != frozen {FROZEN}")
    if x.O2_WARM % 256 != 0:
        bad.append("WARM is not a whole number of c1dw.t64 epochs (aligned phase undefined)")
    if any(r["still_on_probation"] for r in res):
        bad.append("a unit is still on probation at the run's end")
    if any(r["wrong_label_earns"] for r in res):
        bad.append("a wrong-label earn (lens A r2 6)")
    if floor == 64:
        for r in res:
            if (
                r["phase"] == "aligned"
                and r["m"] == 64
                and r["f"] == 1.0
                and r["success"] != r["n"]
            ):
                bad.append(
                    f"sanity red: aligned f = 1, m = 64 at ({r['a']}, {r['b']}) earned {r['success']}"
                )
            if (r["a"], r["b"], r["m"], r["f"]) == (128, 0, 64, 0.5) and r["success"] != 0:
                bad.append(f"sanity red: f = 0.5 at (128, 0) earned {r['success']} ({r['phase']})")
    return bad


def main(n_runs, out, cap=1, floor=64):
    t0 = time.time()
    jobs = [(c, n_runs, cap, floor, ph) for ph in PHASES for c in cells()]
    with ProcessPoolExecutor(4) as ex:
        res = list(ex.map(run_cell, jobs))
    reds = not_read(res, floor)
    assert not reds, reds  # lens B r2 3: never write a JSON that its own reds refuse
    meta = {
        "label": "DEV, NOT COUNTED: planted-unit O2 power on c1dw.t64 (design r2 1221)",
        "pid": PID, "item_seed": ITEM_SEED, "dev_stream_tag": TAG, "theta": x.O2_THETA,
        "T": x.O2_T, "W": x.O2_W, "warm": x.O2_WARM, "cap_epochs": cap, "floor": floor,
        "phases": list(PHASES), "review": "every epoch (gate as built, this row's cap semantics)",
        "check_floor_in_gate": CHECK, "check_review_every_epochs": [REVIEW_CHECK, x.EPOCHS],
        "estimand": "K earned AND no wrong label AND distinct items >= floor",
        "n_labels": len(LABELS), "p_max": 0.01 / (len(LABELS) * x.O2_WINDOWS),
        "o2_text_sha256": x.O2_TEXT_SHA256, "not_read": reds, "wall_s": round(time.time() - t0, 1),
    }  # fmt: skip
    with open(out, "w") as fh:
        json.dump({"meta": meta, "cells": res}, fh, indent=1)
    for r in res:
        print(json.dumps(r))
    print(json.dumps(meta))


if __name__ == "__main__":
    main(int(sys.argv[1]), sys.argv[2], *map(int, sys.argv[3:5]))
