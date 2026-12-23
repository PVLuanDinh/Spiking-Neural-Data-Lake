"""Dev probe (report-only, no seeds): does the part 1 source draw a unit that fires on its own
support item of i.S1C0 (problem seed 0)? Witness form as frozen (one-item tau), then a per-text
tau with a |w| <= 2.0 clamp. Prints (item/text, items it fires on, loud negatives, max|w|)."""

import unit_source_step0 as s0

from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth.grown_code import GrownUnit, latency
from snn_data_lake.readout import inseparable_problem as ip
from snn_data_lake.readout.taught_problems import PROBLEMS

P = "i.S1C0"
seed = 0
(epoch,) = PROBLEMS[P].teach_epochs(seed, 1)
eps = list(epoch)
items = [(tuple(ip.ranks(ep[-1].text)), [0.0] * 9, [1 / 9] * 9) for ep in eps]
neg = [tuple(ip.ranks(t)) for t in s0.negative_texts("forced", seed, exclude=(P,))]
S = [1, 3, 6, 7]
for eta, E in [(0.05, 20), (0.05, 100), (0.05, 400), (0.2, 100), (0.5, 100)]:
    res = []
    for o in range(1, 5):
        key = gl.candidate_stream_key(seed, P, o)
        it = gl.witness_item(S, key, o)
        row = gl.trace_train(
            list(gl.selective_w0(key, 52)),
            1.0,
            12,
            8.0,
            items,
            eta,
            E,
            key,
            negatives=neg,
            target=gl.witness_target(S, 8, it),
        )
        u = GrownUnit(0, row, 1.0, 12, -1, ())
        fires = [latency(u, items[x][0], 8.0) for x in range(8)]
        loud = sum(latency(u, n, 8.0) is not None for n in neg)
        res.append(
            (
                it,
                [x for x in range(8) if fires[x] is not None],
                loud,
                round(max(abs(v) for v in row), 2),
            )
        )
    print(eta, E, res)
print("per-text target, clamp 2.0")
texts = [ep[-1].text for ep in eps]
for eta, E in [(0.05, 20), (0.05, 100), (0.2, 100)]:
    res = []
    for o in range(1, 4):
        key = gl.candidate_stream_key(seed, P, o)
        it = gl.witness_item(S, key, o)
        tt = texts[it]
        tau = tuple(1 if texts[x] == tt else -1 if x in S else 0 for x in range(8))
        w = list(gl.selective_w0(key, 52))
        for _ in range(E):
            w = list(gl.trace_train(w, 1.0, 12, 8.0, items, eta, 1, key, negatives=neg, target=tau))
            w = [min(max(v, -2.0), 2.0) for v in w]
        u = GrownUnit(0, tuple(w), 1.0, 12, -1, ())
        fires = [x for x in range(8) if latency(u, items[x][0], 8.0) is not None]
        loud = sum(latency(u, n, 8.0) is not None for n in neg)
        res.append((tt, fires, loud))
    print(eta, E, res)
