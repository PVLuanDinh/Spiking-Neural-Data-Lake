"""O2's chance side on c1dw.t64 (N = 256) under r7's schedule: up to 3 windows, one epoch each, floor 64, warm ebar.

One decoy = a random set of m teach items it fires on, blind to the labels, held for all its windows. The learner
is planted, as in o2-power-1221/power.py: for one label K, `a` of its 128 items are missed (e = +1) and `b` of the
other label's 128 are answered K (e = -1). Each decoy has its own item set, state and epoch orders. Counts the
decoys that earn K in any window. `check` drives the same draws through O2Gate itself. Usage: null256.py DECOYS OUT"""

import json
import sys
import time

import numpy as np
from scipy.stats import beta

from snn_data_lake.instruments import g4_t2_cascade as x

N, HALF, T = 256, 128, x.O2_T
STATES = [(a, b) for a in (16, 32, 64, 96, 128) for b in (0, 32, 64, 96, 128)]
MS = (64, 80, 96, 128, 192)


def draws(rng, n, a, b, m):
    e = np.zeros((n, N), np.int8)
    rows = np.arange(n)[:, None]
    e[rows, rng.permuted(np.tile(np.arange(HALF), (n, 1)), axis=1)[:, :a]] = 1
    e[rows, HALF + rng.permuted(np.tile(np.arange(HALF), (n, 1)), axis=1)[:, :b]] = -1
    fires = np.zeros((n, N), bool)
    fires[rows, rng.permuted(np.tile(np.arange(N), (n, 1)), axis=1)[:, :m]] = True
    orders = [rng.permuted(np.tile(np.arange(N), (n, 1)), axis=1) for _ in range(1 + x.O2_WINDOWS)]
    return e, fires, orders


def earned(e, fires, orders):
    """Per decoy, whether K earns in each window (the first order is the warm-up epoch)."""
    n = len(e)
    ebar, out = np.zeros(n), []
    for w, order in enumerate(orders):
        r, c = np.zeros(n), np.zeros(n, int)
        eo, fo = np.take_along_axis(e, order, 1), np.take_along_axis(fires, order, 1)
        for t in range(N):
            hit = fo[:, t] & (c < T)
            r = np.where(hit, (1 - 1 / T) * r + (eo[:, t] - ebar) / T, r)
            c += hit
            ebar = (1 - 1 / T) * ebar + eo[:, t] / T
        if w:
            out.append((c >= T) & (r >= x.O2_THETA))
    return np.array(out)


class _Reader:
    unit = type("U", (), {"stack": None, "naca": None, "responses": ["K", "O", "M"]})()

    def teach(self, turns, label):
        return None


def through_gate(e, fires, orders):
    """One decoy through O2Gate with r7's reviews. Returns the window it earned K in (1-3), or 0."""
    g = x.O2Gate(
        _Reader(), 0, "o2", 0, theta=x.O2_THETA, turns_per_epoch=N,
        cap_epochs=x.WIDE_O2["o2_cap_epochs"], min_items=x.WIDE_O2["o2_min_items"],
    )  # fmt: skip
    g.admit(0)
    for order in orders:
        for i in order:
            k = int(i >= HALF)  # target K for the first half, O for the second
            pred = 2 if e[i] == 1 else 0 if e[i] == -1 else k
            g.turn(int(i), {0: bool(fires[i])}, k, pred)
        g.review(retry=True)
        if g.units[0]["state"] != "probation":
            break
    u = g.units[0]
    return u["window"] if 0 in u["earned"] else 0, bool(set(u["earned"]) - {0})


def check(n=60):
    """The arrays against the gate, on labels where both outcomes occur (informative sets are mixed in)."""
    rng, seen = np.random.default_rng([1228, 7]), [0, 0]
    for a, b in STATES:
        e, fires, orders = draws(rng, n, a, b, 64)
        for j in range(0, n, 2):  # every other unit fires on K's missed items first: it can earn
            fires[j] = False
            fires[j, np.argsort(-e[j], kind="stable")[:64]] = True
        won = earned(e, fires, orders)
        for j in range(n):
            w, other = through_gate(e[j], fires[j], [o[j] for o in orders])
            first = int(np.argmax(won[:, j])) + 1 if won[:, j].any() else 0
            if not other:  # the gate stops at the first window that earns ANY label
                assert w == first, (a, b, j, w, first)
                seen[bool(w)] += 1
    assert min(seen) > 200, seen
    return {"agree": sum(seen), "earned": seen[1]}


def main(n, out):
    t0, rows, got = time.time(), [], check()
    for a, b in STATES:
        for m in MS:
            rng, k, left = np.random.default_rng([1228, a, b, m]), 0, n
            while left:
                q = min(left, 20_000)
                k += int(earned(*draws(rng, q, a, b, m)).any(0).sum())
                left -= q
            rows.append({"a": a, "b": b, "m": m, "n": n, "earn": k, "hi99": float(beta.ppf(0.99, k + 1, n - k))})  # fmt: skip
    worst = max(rows, key=lambda r: r["hi99"])
    bound = 0.01 / 9  # P_MAX x O2_WINDOWS, per label
    doc = {
        "check": got,
        "bound_any_window": bound,
        "worst": worst,
        "holds": worst["hi99"] <= bound,
        "rows": rows,
    }
    doc["wall_s"] = round(time.time() - t0, 1)
    with open(out, "w") as f:
        json.dump(doc, f, indent=1)
    print(json.dumps({k: v for k, v in doc.items() if k != "rows"}))


if __name__ == "__main__":
    main(int(sys.argv[1]), sys.argv[2])
