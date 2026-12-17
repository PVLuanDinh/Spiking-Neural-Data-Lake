"""Dev probe (report-only, dev seed 0, no seeds; A+B 13:26Z ruling measured): per-TEXT witness
target (+1 on the assigned text, -1 on every other own text) under trace_train with |w| clamped to
C (argv[1]) after each epoch. Prints (text, own texts it fires on, loud negatives, max|w|)."""

import sys

import unit_source_step0 as s0

from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth.grown_code import GrownUnit, latency
from snn_data_lake.readout import inseparable_problem as ip
from snn_data_lake.readout.taught_problems import PROBLEMS

P = "i.S1C0"
seed = 0
(epoch,) = PROBLEMS[P].teach_epochs(seed, 1)
eps = list(epoch)
texts = [ep[-1].text for ep in eps]
items = [(tuple(ip.ranks(t)), [0.0] * 9, [1 / 9] * 9) for t in texts]
neg = [tuple(ip.ranks(t)) for t in s0.negative_texts("forced", seed, exclude=(P,))]
S = [1, 3, 6, 7]

C = float(sys.argv[1])
for eta, E in [(0.05, 20), (0.05, 50), (0.05, 100), (0.05, 400), (0.2, 100)]:
    res = []
    for o in range(1, 5):
        key = gl.candidate_stream_key(seed, P, o)
        it = gl.witness_item(S, key, o)
        tt = texts[it]
        tau = tuple(1 if texts[x] == tt else -1 for x in range(8))
        w = list(gl.selective_w0(key, 52))
        for _ in range(E):
            w = list(gl.trace_train(w, 1.0, 12, 8.0, items, eta, 1, key, negatives=neg, target=tau))
            w = [min(max(v, -C), C) for v in w]
        u = GrownUnit(0, tuple(w), 1.0, 12, -1, ())
        fires = sorted({texts[x] for x in range(8) if latency(u, items[x][0], 8.0) is not None})
        loud = sum(latency(u, n, 8.0) is not None for n in neg)
        res.append((tt, fires, loud, round(max(abs(v) for v in w), 2)))
    print(eta, E, res)
