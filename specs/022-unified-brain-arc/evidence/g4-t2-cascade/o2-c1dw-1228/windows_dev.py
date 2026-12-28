"""Dev, spent fixture seeds: what one O2 window would read, opened at each epoch of the UNGROWN learner on c1dw.t64,
for the four cell detectors, the OR unit r6 used, and the arm's own ~1,000 decoys. Usage: windows_dev.py PID SEED EPOCHS"""

import sys, numpy as np
from snn_data_lake.instruments import g4_t2_cascade as x, growth_campaign as gc
from snn_data_lake.growth import grown_code as g
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.readout.interaction_learning import text_features

pid, seed, E = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
unit = tp.canonical_incumbent(seed)
unit.stack = None
pr = tp.resolve(pid)
arm = gc.ArmLearner(unit, pr, seed, allowed_block=x.G4_BLOCK)
its = pr.items(seed, "teach")
txt = {tp.combo_text(pr.family, i): i for i in its}
ix = {t: k for k, t in enumerate(txt)}
N = len(ix)
lab = unit.responses
n = len(lab)
rank = {t: tuple(unit.encode(text_features(t, unit.n_in))) for t in ix}
src = x.Sources(arm, "WITNESS", pid)
src.get(999)
dec = src.units
ids = [u for u in sorted(dec) if u >= 2]
F = [[txt[t][:2] == c for t in ix] for c in ((0, 0), (0, 1), (1, 0), (1, 1))] + [
    [txt[t][:2] != (0, 0) for t in ix]
]
F += [[g.latency(dec[u], rank[t], unit.tau) is not None for t in ix] for u in ids]
F = np.array(F)
m = F.sum(1)
ebar = np.zeros(n)
rows = []
sched = pr.teach_epochs(seed, E)


def order():
    for ep in sched:
        out = []
        for e in ep:
            t = arm.reader.text(e)
            c = unit.encode(text_features(t, unit.n_in))
            p = unit._argmax_label(c)
            k = lab.index(e[-1].label)
            arm.reader.teach(e, e[-1].label)
            out.append((ix[t], k, p))
        yield out


hist = list(order())
T = x.O2_T
cen = np.zeros((E, N, n))
idx = np.zeros((E, N), int)
mis = []
for i, ep in enumerate(hist):
    for j, (it, k, p) in enumerate(ep):
        e = np.zeros(n)
        e[k] += 1
        e[p] -= 1
        cen[i, j] = e - ebar
        idx[i, j] = it
        ebar = (1 - 1 / T) * ebar + e / T
    g0 = lab.index("GREET")
    o = lab.index("GOAL")
    pc = {}
    for it, k, p in ep:
        c = list(txt.values())[it][:2]
        pc.setdefault(c, [0, 0])
        pc[c][0] += p != k
        pc[c][1] += 1
    mis.append({str(c): round(v[0] / v[1], 2) for c, v in sorted(pc.items())})
R = np.full((E, len(F), n), np.nan)
for i in range(1, E):
    f = F[:, idx[i]]  # unit x turn, window opens at this epoch
    r = np.zeros((len(F), n))
    c = np.zeros(len(F), int)
    for j in range(N):
        a = f[:, j] & (c < T)
        r[a] = (1 - 1 / T) * r[a] + cen[i, j] / T
        c[a] += 1
    ok = c >= T
    R[i, ok] = r[ok]
earn = R >= x.O2_THETA
names = ["00", "01", "10", "11", "OR"]
print(
    seed,
    "warm->",
    E,
    "epochs; earn share per window:",
    {a: round(float(np.nanmean(earn[1:, k].any(1))), 2) for k, a in enumerate(names)},
    "wrong label:",
    {
        a: round(
            float(
                np.mean(
                    [
                        earn[
                            i,
                            k,
                            [
                                q
                                for q in range(n)
                                if q
                                != (lab.index("GREET") if a in ("00", "11") else lab.index("GOAL"))
                            ],
                        ].any()
                        for i in range(1, E)
                    ]
                )
            ),
            3,
        )
        for k, a in enumerate(names[:4])
    },
)
d = earn[1:, 5:].any(2)
elig = m[5:] >= 64
print(
    "   decoys m>=64:",
    int(elig.sum()),
    "windows",
    int(elig.sum()) * (E - 1),
    "earn",
    int(d[:, elig].sum()),
    "rate",
    round(float(d[:, elig].mean()), 5),
    "units ever",
    int(d[:, elig].any(0).sum()),
)
top = d.mean(0)
for k in np.argsort(-top)[:4]:
    u = F[5 + k]
    cells = [
        round(float(u[[list(txt.values())[z][:2] == c for z in range(N)]].mean()), 2)
        for c in ((0, 0), (0, 1), (1, 0), (1, 1))
    ]
    print(
        "     decoy",
        ids[k],
        "m",
        int(m[5 + k]),
        "earn",
        round(float(top[k]), 2),
        "fires per cell",
        cells,
    )
print("   r(11,GREET):", [round(float(v), 2) for v in R[1:21, 3, lab.index("GREET")]])
print("   miss by cell e1,e2,e10,e20:", [mis[q] for q in (1, 2, 10, 20)])
