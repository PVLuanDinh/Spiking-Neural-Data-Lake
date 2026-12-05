# ruff: noqa: E501
"""The fixture look of g10-return-cost-look-CRITERIA-2026-12-05.md: ONE launch, R0 to R3, cell `combined`,
fixture seeds 7 and 8900, every result printed. Report-only; reads no dev seed; changes no label."""

import copy
import json
import sys

from snn_data_lake.instruments import g10_generator_dev as gd
from snn_data_lake.instruments import g10_shared_weights as sw
from snn_data_lake.instruments import problem_generator as pg
from snn_data_lake.readout.interaction_learning import text_features

SEEDS, CELL = (7, 8900), "combined"
FORMS = ["same", "same", "switched", "p2", "switched", "same"]
PIECES = ("_cons", "_ei", "_homeo", "_intr", "_meta", "_short")
TOL = 1e-9


def same(x, y, seen=None):
    """Deep equality of two pieces of state (floats to TOL; callables skipped; cycles through objects cut)."""
    seen = set() if seen is None else seen
    if isinstance(x, bool) or isinstance(y, bool) or x is None or y is None:
        return x is y
    if isinstance(x, (int, float)) and isinstance(y, (int, float)):
        return abs(x - y) <= TOL
    if isinstance(x, str):
        return x == y
    if isinstance(x, (list, tuple)) or type(x).__name__ == "deque":
        if type(x) is not type(y) or len(x) != len(y):
            return False
        return all(same(a, b, seen) for a, b in zip(x, y, strict=True))
    if isinstance(x, dict):
        return (
            isinstance(y, dict) and x.keys() == y.keys() and all(same(x[k], y[k], seen) for k in x)
        )
    if hasattr(x, "__dict__"):
        if not hasattr(y, "__dict__"):
            return False
        if (id(x), id(y)) in seen:
            return True
        seen.add((id(x), id(y)))
        return same(
            {k: v for k, v in vars(x).items() if not callable(v)},
            {k: v for k, v in vars(y).items() if not callable(v)},
            seen,
        )
    if callable(x):
        return True
    return x == y


def lines(u, pid):
    words, fill = set(), None
    for it in pg.items(pid):
        stim = text_features(pg.text(it), u.n_in)
        code = u.encode(stim)
        words |= {k for k, x in enumerate(stim) if x != 0}
        on = {k for k, t in enumerate(code) if stim[k] == 0 and u._psp(u.t_post - t) > 0}
        fill = on if fill is None else fill & on
    return sorted(words), sorted(fill)


def teach(u, seed, pid, form):
    sw._rows_for(u, pid, form)
    out = gd.sit(u, pid, seed, sw.CAP, sw._problem(pid, form))
    if out["solved"]:
        sw.hold(u, pid)
    return out


def prepare(seed):
    """The carried learner at the start of the return problem, with its costs so far and end-of-sitting reads."""
    u, pids = sw.build(seed, CELL), sw.stream_ids("A", 0)[: len(FORMS)]
    outs, then = [], []
    for pid, form in zip(pids[:-1], FORMS[:-1], strict=True):
        outs.append(teach(u, seed, pid, form))
        then.append(sw.right(u, pid, form))
    return u, pids, outs, then


def finish(u, seed, pids, then):
    out = teach(u, seed, pids[-1], FORMS[-1])
    lost = sum(
        was and not now
        for pid, form, flags in zip(pids[:-1], FORMS[:-1], then, strict=True)
        for was, now in zip(flags, sw.right(u, pid, form), strict=True)
    )
    return out["cost"], out["solved"], lost


def rows_differing(a, b):
    """For a per-row list: the output rows (by label index) where the two differ."""
    return [i for i, (x, y) in enumerate(zip(a, b, strict=True)) if not same(x, y)]


def compare(u, f, pid):
    words, fill = lines(u, pid)
    names = u.responses
    s, t = u.stack, f.stack
    out = {
        "(a) weights on the return problem's word lines": [
            names[i]
            for i in range(len(names))
            if not same([u.neurons[i].w[k] for k in words], [f.neurons[i].w[k] for k in words])
        ],
        "(b) weights on the always-on lines": [
            names[i]
            for i in range(len(names))
            if not same([u.neurons[i].w[k] for k in fill], [f.neurons[i].w[k] for k in fill])
        ],
        "_cons._cas": [names[i] for i in rows_differing(s._cons._cas, t._cons._cas)],
        "_cons._prev": [names[i] for i in rows_differing(s._cons._prev, t._cons._prev)],
        "_cons._prev on the return problem's word lines": [
            names[i]
            for i in range(len(names))
            if not same(
                None if s._cons._prev[i] is None else [s._cons._prev[i][k] for k in words],
                None if t._cons._prev[i] is None else [t._cons._prev[i][k] for k in words],
            )
        ],
        "_cons.calls": []
        if s._cons.calls == t._cons.calls
        else [f"{s._cons.calls} vs {t._cons.calls}"],
        "_ei._t": [] if s._ei._t == t._ei._t else [f"{s._ei._t} vs {t._ei._t}"],
        "_ei._ctrl[row].w": [
            names[i] for i in range(len(names)) if not same(s._ei._ctrl[i].w, t._ei._ctrl[i].w)
        ],
        "_ei._ctrl[row].x_pre": [
            names[i]
            for i in range(len(names))
            if not same(s._ei._ctrl[i].x_pre, t._ei._ctrl[i].x_pre)
        ],
        "_ei._ctrl[row].x_post": [
            names[i]
            for i in range(len(names))
            if not same(s._ei._ctrl[i].x_post, t._ei._ctrl[i].x_post)
        ],
        "_ei._ctrl[row].neuron": [
            names[i]
            for i in range(len(names))
            if not same(s._ei._ctrl[i].neuron, t._ei._ctrl[i].neuron)
        ],
        "_homeo._cell[row].w": [
            names[i]
            for i in range(len(names))
            if not same(s._homeo._cell[i].w, t._homeo._cell[i].w)
        ],
        "_homeo._target[row]": [
            names[i] for i in rows_differing(s._homeo._target, t._homeo._target)
        ],
        "_intr._ip[row].a": [
            names[i] for i in range(len(names)) if not same(s._intr._ip[i].a, t._intr._ip[i].a)
        ],
        "_intr._ip[row].b": [
            names[i] for i in range(len(names)) if not same(s._intr._ip[i].b, t._intr._ip[i].b)
        ],
        "_meta._bcm[row]": [names[i] for i in rows_differing(s._meta._bcm, t._meta._bcm)],
        "_short._last[row]": [names[i] for i in rows_differing(s._short._last, t._short._last)],
        "_short._syn[row].R": [
            names[i] for i in range(len(names)) if not same(s._short._syn[i].R, t._short._syn[i].R)
        ],
        "_short._syn[row].u": [
            names[i] for i in range(len(names)) if not same(s._short._syn[i].u, t._short._syn[i].u)
        ],
        "_global_t": [] if s._global_t == t._global_t else [f"{s._global_t} vs {t._global_t}"],
        "_order_log": [] if same(s._order_log, t._order_log) else ["differs"],
        "learner.rng": [] if u.rng.getstate() == f.rng.getstate() else ["differs"],
        "learner.naca": [] if same(u.naca, f.naca) else ["differs"],
        "neuron.lr": [names[i] for i in range(len(names)) if u.neurons[i].lr != f.neurons[i].lr],
        "aliases": {
            "_post holds _homeo": any(x is s._homeo for x in s._post),
            "_pre holds _short": any(x is s._short for x in s._pre),
        },
    }
    return out


def set_piece(u, f, piece):
    """The piece set whole, IN PLACE, to the fresh learner's value (weights untouched)."""
    if piece == "_global_t":
        u.stack._global_t = f.stack._global_t
    elif piece == "rng":
        u.rng.setstate(f.rng.getstate())
    else:
        vars(getattr(u.stack, piece)).update(copy.deepcopy(vars(getattr(f.stack, piece))))


def main(path):
    printed = []

    def say(row):
        printed.append(row)
        print(json.dumps(row, sort_keys=True), flush=True)

    for seed in SEEDS:
        inst, _ = sw.carried_rows(seed, 0, "A", CELL, forms=FORMS)
        u, pids, outs, then = prepare(seed)
        fresh = sw.build(seed, CELL)
        diff = compare(u, fresh, pids[-1])
        cost, solved, lost = finish(u, seed, pids, then)
        mine = [o["cost"] for o in outs] + [cost]
        fresh_cost = teach(sw.build(seed, CELL), seed, pids[-1], FORMS[-1])["cost"]
        say({"read": "R0", "seed": seed, "costs": mine, "instrument_costs": [r["cost"] for r in inst],
             "matches_instrument": mine == [r["cost"] for r in inst], "return_carried": cost,
             "return_fresh": fresh_cost, "return_solved": solved, "earlier_items_lost": lost})  # fmt: skip
        say({"read": "R1", "seed": seed, "differs": diff})
        tops = [
            p
            for p in PIECES
            if any(v for k, v in diff.items() if k.startswith(p) and k != "aliases")
        ]
        tops += [p for p, k in (("_global_t", "_global_t"), ("rng", "learner.rng")) if diff[k]]
        for piece in (*PIECES, "_global_t", "rng"):
            if piece not in tops:
                say(
                    {
                        "read": "R2",
                        "seed": seed,
                        "piece": piece,
                        "variant": "not run: R1 found it equal",
                    }
                )
                continue
            v, vp, _, vthen = prepare(seed)
            set_piece(v, sw.build(seed, CELL), piece)
            vcost, vsolved, vlost = finish(v, seed, vp, vthen)
            say({"read": "R2+R3", "seed": seed, "piece": piece, "variant_cost": vcost, "variant_solved": vsolved,
                 "carried_cost": cost, "fresh_cost": fresh_cost, "earlier_items_lost": vlost,
                 "implicated_on_this_seed": cost > fresh_cost and vcost == fresh_cost})  # fmt: skip
    with open(path, "w", encoding="utf-8") as sink:
        json.dump(printed, sink, indent=1, sort_keys=True)


if __name__ == "__main__":
    main(sys.argv[1])
