"""Dev probe (report-only, dev seed 0, no seeds; NOT a ruled rule): a spike-gated local rule on
the same eligibility e: potentiate the assigned text only when the unit is silent on it, depress
any other own text or held negative only when the unit fires on it; 200 epochs, eta 0.05, |w|
clamped to C (argv[1]), sign +1 latency as the source probes use. Prints (text, own texts it fires
on, loud negatives)."""

import math
import sys

import unit_source_step0 as s0

from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth.grown_code import GrownUnit, latency
from snn_data_lake.readout import inseparable_problem as ip
from snn_data_lake.readout.taught_problems import PROBLEMS

P = "i.S1C0"
seed = 0
C = float(sys.argv[1])
(epoch,) = PROBLEMS[P].teach_epochs(seed, 1)
eps = list(epoch)
texts = list(dict.fromkeys(ep[-1].text for ep in eps))
own = list(dict.fromkeys(t.text for ep in eps for t in ep))
neg = [tuple(ip.ranks(t)) for t in s0.negative_texts("forced", seed, exclude=(P,))]


def e(w, ranks):
    t = latency(GrownUnit(0, tuple(w), 1.0, 12, 1, ()), ranks, 8.0)
    tr = 12 if t is None else t
    return t, [math.exp(-(tr - r) / 8.0) if tr > r else 0.0 for r in ranks]


for tt in texts:
    w = list(gl.selective_w0("k:" + tt, 52))
    eta = 0.05
    for _ep in range(200):
        for t_ in own:
            rk = tuple(ip.ranks(t_))
            t, el = e(w, rk)
            if t_ == tt and t is None:
                w = [a + eta * b for a, b in zip(w, el, strict=True)]
            if t_ != tt and t is not None:
                w = [a - eta * b for a, b in zip(w, el, strict=True)]
        for rk in neg:
            t, el = e(w, rk)
            if t is not None:
                w = [a - eta * b for a, b in zip(w, el, strict=True)]
        w = [min(max(v, -C), C) for v in w]
    u = GrownUnit(0, tuple(w), 1.0, 12, 1, ())
    print(
        tt,
        [x for x in own if latency(u, tuple(ip.ranks(x)), 8.0) is not None],
        sum(latency(u, n, 8.0) is not None for n in neg),
    )
