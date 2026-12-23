# report-only (r4 lens A fold 6): KEEP score of witnesses 0/1 vs planted decoys 2-201 on the taught items
import sys, numpy as np
import snn_data_lake.instruments.g4_t2_cascade as x
from snn_data_lake.instruments import growth_campaign as gc
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.growth.grown_cascade import cascade_latencies

seed = int(sys.argv[1])
cell = sys.argv[2] if len(sys.argv) > 2 else "WITNESS"
learner = tp.canonical_incumbent(seed)
learner.stack = None
arm = gc.ArmLearner(learner, tp.PROBLEMS[x.PROBLEM], seed, allowed_block=x.G4_BLOCK)
S = x.Sources(arm, cell)
ids = list(range(0, 202))
us = [S.get(i) for i in ids]
items = list(arm.trace_items())
tau = arm.learner.tau
print("items", len(items), "labels", len(items[0][1]))
A = np.zeros((len(items), len(ids)))
Y = np.array([np.argmax(it[1]) for it in items])
for n, (r, _y, _p) in enumerate(items):
    t = cascade_latencies(us, r, tau, requested=ids)
    for j, i in enumerate(ids):
        A[n, j] = 1.0 if t.get(i) is not None else 0.0
sc = []
for j in range(len(ids)):
    sc.append(max(abs(A[Y == c, j].mean() - A[Y != c, j].mean()) for c in np.unique(Y)))
sc = np.array(sc)
o = np.argsort(-sc)
print(
    "w0",
    sc[0],
    "w1",
    sc[1],
    "rank",
    list(o).index(0),
    list(o).index(1),
    "decoy top5",
    [(int(i), round(sc[i], 3)) for i in o[:6]],
    "decoy median",
    np.median(sc[2:]),
    "fire rate decoys",
    A[:, 2:].mean(),
)
