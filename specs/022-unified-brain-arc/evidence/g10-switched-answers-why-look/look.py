# ruff: noqa: E501  (added after the launch; no code line changed)
"""The fixture "why" look of g10-switched-answers-why-look-CRITERIA-2026-12-05.md.

ONE launch, R0 to R4, both cells, both fixture seeds, every result printed. Report-only; reads no dev
seed; changes no label. Every variant is a switch on this script's own learner, applied from the start
of the switched problem. The script builds its own put-back (it must be able to skip rows), so R0 first
checks that with every switch off it gives the instrument's own costs.
"""

import copy
import json
import sys

from snn_data_lake.instruments import g10_generator_dev as gd
from snn_data_lake.instruments import g10_shared_weights as sw
from snn_data_lake.instruments import problem_generator as pg
from snn_data_lake.instruments import taught_problems as tp
from snn_data_lake.readout.interaction_learning import text_features

SEEDS, CELLS, N = (7, 8900), ("protect.full", "fillfreeze"), 3
OLD, NEW = ("GREET", "GOAL"), ("INTEROCEPT", "MEMORY")
VARIANTS = ("as-built", "RELEASE", "NEW-ROWS-FREE", "OLD-ROWS-FREE", "NEVER")


def build(seed, cell, variant):
    """The cell's learner with a put-back that knows the row; `variant` acts once `u._look_on` is
    set (NEVER acts from the start: fillers never trained)."""
    u = tp.canonical_incumbent(seed, lr=sw.RATE)
    sw.track_active(u)
    u._look_on, u._fixture_held, u._fixture_full, u._fixture_frozen = False, set(), True, False
    rows = {name: u.responses.index(name) for name in OLD + NEW}

    def lines(li):
        if cell == "protect.full":
            held = set(u._fixture_held)
            if variant == "NEVER":  # = the instrument's `combined`
                held |= sw._idle(u)
        else:
            held = sw._idle(u) if u._fixture_frozen else set()
            if variant == "NEVER":  # the frozenfill rule from the start
                held |= u._fixture_filler
        if u._look_on:
            if variant == "RELEASE":
                held -= u._fixture_filler
            if variant == "NEW-ROWS-FREE" and li in (rows[n] for n in NEW):
                return set()
            if variant == "OLD-ROWS-FREE" and li in (rows[n] for n in OLD):
                return set()
        return held

    deposit, cons = u._deposit, u.stack._cons

    def kept(li, code, d):  # the instrument's put_back, with the row passed to `lines`
        neuron, hold_ = u.neurons[li], sorted(lines(li))
        w = list(neuron.w)
        cas = None if cons is None or cons._cas[li] is None else copy.deepcopy(cons._cas[li])
        out = deposit(li, code, d)
        for k in hold_:
            neuron.w[k] = w[k]
            if cas is not None:
                cons._prev[li][k] = w[k]
                cons._cas[li][k] = cas[k]
        return out

    u._deposit = kept
    return u, rows


def measure(u, rows, pid):
    """Per neuron: summed weight on the always-on filler lines and on the problem's word lines; and
    the smallest gap, over the items, between the correct new answer's drive and the best old one's."""
    fill, words, gaps = set(), set(), []
    for it in pg.items(pid):
        stim = text_features(pg.text(it), u.n_in)
        code = u.encode(stim)
        words |= {k for k, x in enumerate(stim) if x != 0}
        fill |= set(u._fixture_filler)
        drive = {n: u._drive(u.neurons[li], code) for n, li in rows.items()}
        gaps.append(drive[sw.OTHER[pg.label(it)]] - max(drive[n] for n in OLD))
    weights = {
        n: {
            "filler": round(sum(u.neurons[li].w[k] for k in fill), 4),
            "words": round(sum(u.neurons[li].w[k] for k in words), 4),
        }
        for n, li in rows.items()
    }
    return {"weights": weights, "min_gap_new_minus_best_old": round(min(gaps), 4)}


def run(seed, cell, variant, cap):
    u, rows = build(seed, cell, variant)
    pids, out, then = sw.stream_ids("A", 0)[:N], [], []
    for i, pid in enumerate(pids):
        form = "switched" if i == N - 1 else "same"
        if form == "switched":
            u._look_on = True
            before = measure(u, rows, pid)
        sat = gd.sit(u, pid, seed, cap, sw._problem(pid, form))
        then.append(sw.right(u, pid, form))
        if sat["solved"]:
            sw.hold(u, pid)
            u._fixture_frozen = True
        out.append({"cost": sat["cost"], "solved": sat["solved"]})
    last = pids[-1]
    answers = [u.route_text(pg.text(it)) for it in pg.items(last)]
    lost = sum(
        was and not now
        for pid, flags in zip(pids[:-1], then, strict=False)
        for was, now in zip(flags, sw.right(u, pid), strict=True)
    )
    return {
        "seed": seed, "cell": cell, "variant": variant, "cap": cap,
        "costs": [r["cost"] for r in out], "solved": [r["solved"] for r in out],
        "switched_solved": out[-1]["solved"], "switched_cost": out[-1]["cost"],
        "end_answers": answers, "earlier_items_lost": lost,
        "before": before, "at_end": measure(u, rows, last),
    }  # fmt: skip


def main(path):
    rows = []
    for seed in SEEDS:
        for cell in CELLS:
            inst, _ = sw.carried_rows(seed, 0, "A", cell, n=N, switch_last=True)
            for variant in VARIANTS:
                r = run(seed, cell, variant, sw.CAP)
                if variant == "as-built":
                    r["instrument_costs"] = [x["cost"] for x in inst]
                    r["matches_instrument"] = r["costs"] == r["instrument_costs"]
                rows.append(r)
                print(json.dumps(r, sort_keys=True), flush=True)
            r = run(seed, cell, "as-built", 10 * sw.CAP)  # R3: one run at ten times the cap
            rows.append(r)
            print(json.dumps(r, sort_keys=True), flush=True)
    with open(path, "w", encoding="utf-8") as sink:
        json.dump(rows, sink, indent=1, sort_keys=True)


if __name__ == "__main__":
    main(sys.argv[1])
