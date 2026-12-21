"""O2 power, planted units, c1dw.t64 (N = 256). DEV, NOT COUNTED (design O2-POWER-RUN-DESIGN-r0-1221.md).

P(a planted unit earns its label within the cap), driven through x.O2Gate exactly as built: one gate and one
unit per run (PC-X admits one unit at a time, so no extension round fires), gate.turn() fed each taught turn
(item, spike, target, pred), gate.review() at every epoch end. Items, targets: c1dw.t64's teach split of the
spent fixture seed 10580 (o2-fixture-1218); no learner is built. The learner STATE is planted: for label
K = GREET, a of K's 128 items are missed (pred = INTEROCEPT, e_K = +1), the rest answered K (e_K = 0); b of
GOAL's 128 items are answered K (e_K = -1), the rest GOAL. The unit fires on m items, round(f m) of them in the
a-set (f = purity), the rest uniform over the other items. Each run draws its own a-set, b-set, unit and epoch
orders from a dev stream (crc32 tag, not a board seed). The gate runs with min_items = 1; the floored outcome is
adopted AND distinct items >= floor, which is the gate's own rule for a lone unit (checked: CHECK runs per cell
re-run with the floor inside the gate and must agree). Usage: power.py N_RUNS OUT.json [CAP_EPOCHS] [FLOOR]."""

import json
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
CHECK = 40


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
    tgt = np.array([LABELS.index(p.label(ITEM_SEED, i)) for i in its])
    return its, tgt


def one(cell, rep, cap, floor_in_gate):
    a, b, m, f = cell
    its, tgt = items()
    n = len(its)
    rng = np.random.default_rng([TAG, a, b, m, round(f * 100), rep])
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
    gate = x.O2Gate(
        _Reader(), 0, "o2", rep, theta=x.O2_THETA, cap_epochs=cap,
        min_items=floor_in_gate, turns_per_epoch=n,
    )  # fmt: skip
    gate.admit(0)
    u = gate.units[0]
    for _ in range(x.O2_WARM // n + cap + 1):
        for i in rng.permutation(n):
            gate.turn(its[i], {0: bool(fires[i])}, int(tgt[i]), int(pred[i]))
        rec = gate.review()
        if u["state"] != "probation":
            break
    return {
        "state": u["state"],
        "earned": u["earned"],
        "items": rec["items"].get(0),
        "r_k": u["r"][K],
        "n": u["n"],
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
    cell, n_runs, cap, floor = args
    rows = [one(cell, rep, cap, 1) for rep in range(n_runs)]
    for rep in range(min(CHECK, n_runs)):  # the floored rule == the gate's own floor, lone unit
        got = one(cell, rep, cap, floor)
        want = rows[rep]["state"] == "adopted" and rows[rep]["items"] >= floor
        assert (got["state"] == "adopted") == want, (cell, rep, got, rows[rep])
    open_ = sum(r["state"] == "probation" for r in rows)
    earn_k = sum(K in r["earned"] for r in rows)
    earn_kf = sum(K in r["earned"] and r["items"] >= floor for r in rows)
    wrong = sum(any(j != K for j in r["earned"]) for r in rows)
    a, b, m, f = cell
    return {
        "a": a, "b": b, "m": m, "f": f, "n": n_runs,
        "earn_k_nofloor": earn_k, "earn_k_floor": earn_kf,
        "power_floor": earn_kf / n_runs,
        "cp99_lo": cp(earn_kf, n_runs, "lo"), "cp99_hi": cp(earn_kf, n_runs, "hi"),
        "wrong_label_earns": wrong, "still_on_probation": open_,
        "r_k_mean": round(float(np.mean([r["r_k"] for r in rows])), 4),
        "r_k_sd": round(float(np.std([r["r_k"] for r in rows])), 4),
        "items_median": float(np.median([r["items"] or 0 for r in rows])),
    }  # fmt: skip


def main(n_runs, out, cap=1, floor=64):
    t0 = time.time()
    with ProcessPoolExecutor(4) as ex:
        res = list(ex.map(run_cell, [(c, n_runs, cap, floor) for c in cells()]))
    meta = {
        "label": "DEV, NOT COUNTED: planted-unit O2 power on c1dw.t64 (design r0 1221)",
        "pid": PID, "item_seed": ITEM_SEED, "dev_stream_tag": TAG, "theta": x.O2_THETA,
        "T": x.O2_T, "W": x.O2_W, "warm": x.O2_WARM, "cap_epochs": cap, "floor": floor,
        "n_labels": len(LABELS), "p_max": 0.01 / (len(LABELS) * x.O2_WINDOWS),
        "o2_text_sha256": x.O2_TEXT_SHA256, "wall_s": round(time.time() - t0, 1),
    }  # fmt: skip
    with open(out, "w") as fh:
        json.dump({"meta": meta, "cells": res}, fh, indent=1)
    for r in res:
        print(json.dumps(r))
    print(json.dumps(meta))


if __name__ == "__main__":
    main(int(sys.argv[1]), sys.argv[2], *map(int, sys.argv[3:5]))
