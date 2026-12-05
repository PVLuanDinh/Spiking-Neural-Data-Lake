"""D9 STRUCTURAL probe (D-389): is the D-379 all-rows gain idempotent?

Reads the UNCHANGED worktree math (b2-d9-1106 @ 2f5a9c22): NGSNN._rates (the engine's LIF), NGSNN._solve_beta,
candidate_lifecycle.eq6 / select_block / Pool, and ng_snn._make_task rows. The D9 gain is written HERE (it does not
exist in src): c(u) = v_th / median{A(x;u) : A(x;u) > 0, x in rows}, A(x;u) = x @ w + b, copy = (c*w, c*b).

Cases:
  P1  idempotence: u1 = copy(u0); c1 = c(u1) must be 1 (exact in reals); u2 = copy(u1) vs u1 bytewise.
  P2  re-copying the ORIGINAL source returns u1 again (a duplicate of an admitted unit).
  KP  KNOWN POSITIVE: a planted non-idempotent gain (constant 1.5) applied to u1 must give a DISTINCT unit
      (different row AND different rate column). If KP does not fire, the probe is VOID.
  P3  mini pursuit on fixed rows (enforcer #8930 B1b): one random unit, then pools of all-rows copies of every admitted
      unit, scored by the real eq6/select_block; logs births by branch, every c, duplicates, saturation.
No writes anywhere. CPU. Seconds.
"""

import sys

import torch

import snn_data_lake
from snn_data_lake.growth import candidate_lifecycle as lc
from snn_data_lake.growth.ng_snn import NGSNN, _make_task

print("snn_data_lake:", snn_data_lake.__file__)
torch.manual_seed(0)
m = NGSNN(device="cpu", seed=0)
Xtr, ytr, _, _ = _make_task("cpu", seed=0)
X = Xtr.float()
V = m.v_th


def drive(w, b):
    return X @ w + b


def gain(w, b):
    a = drive(w, b)
    pos = a[a > 0]
    if pos.numel() == 0:
        return None
    return V / pos.median()


def copy(w, b, c):
    return w * c, b * c


def rate(w, b):
    return m._rates(X, w.unsqueeze(0), b.reshape(1))[:, 0]


def ulps(x):
    one = torch.tensor(1.0, dtype=x.dtype)
    return int(round(float((x - one) / torch.finfo(x.dtype).eps)))


# a source unit drawn exactly as draw_and_score draws one (uniform(-Lam, Lam), Lam = 1.0) on a CPU generator;
# the first seed whose unit has positive drive on some rows AND a non-constant rate column
g = torch.Generator(device="cpu").manual_seed(9000)
for _ in range(100):
    w0 = (torch.rand(X.shape[1], generator=g) * 2 - 1) * 1.0
    b0 = (torch.rand(1, generator=g)[0] * 2 - 1) * 1.0
    if gain(w0, b0) is not None and rate(*copy(w0, b0, gain(w0, b0))).unique().numel() > 1:
        break
fails = []

# ---- P1 / P2 in the engine dtype (float32) and in float64
for dt in (torch.float32, torch.float64):
    Xd = Xtr.to(dt)
    w, b = w0.to(dt), b0.to(dt)

    def gd(w, b):
        a = Xd @ w + b
        return torch.tensor(V, dtype=dt) / a[a > 0].median()

    c0 = gd(w, b)
    w1, b1 = w * c0, b * c0
    c1 = gd(w1, b1)
    w2, b2 = w1 * c1, b1 * c1
    c0b = gd(w, b)
    w1b, b1b = w * c0b, b * c0b
    print(
        f"P1[{str(dt)[6:]}] c0={float(c0):.9f}  c1={float(c1)!r}  c1==1.0:{bool(c1 == 1.0)}  "
        f"c1-1 in eps: {ulps(c1)}  copy-of-copy row byte-identical: "
        f"{torch.equal(w2, w1) and torch.equal(b2, b1)}  max|u2-u1|={float((w2 - w1).abs().max()):.3e}"
    )
    print(f"P2[{str(dt)[6:]}] re-copy of source == u1 bytewise: {torch.equal(w1b, w1) and torch.equal(b1b, b1)}")

# rate columns in the engine's own LIF (float32)
c0 = gain(w0, b0)
w1, b1 = copy(w0, b0, c0)
c1 = gain(w1, b1)
w2, b2 = copy(w1, b1, c1)
r0, r1, r2 = rate(w0, b0), rate(w1, b1), rate(w2, b2)
p1_rate_same = torch.equal(r2, r1)
print(f"P1 rates: copy1 vs source distinct: {not torch.equal(r1, r0)}; copy-of-copy rate column == copy1: {p1_rate_same}")

# ---- KP: planted non-idempotent gain 1.5 on u1
wk, bk = copy(w1, b1, 1.5)
rk = rate(wk, bk)
kp = (not torch.equal(wk, w1)) and (not torch.equal(rk, r1))
print(f"KP planted gain 1.5: row distinct {not torch.equal(wk, w1)}, rate column distinct {not torch.equal(rk, r1)} -> fired: {kp}")
if not kp:
    print("PROBE VOID: the known positive did not fire")
    sys.exit(3)

# ---- P3 mini pursuit on fixed rows, copy-only after the first (random) unit
Y = torch.zeros(X.shape[0], int(ytr.max()) + 1)
Y[torch.arange(X.shape[0]), ytr] = 1.0
W, B = w0.unsqueeze(0), b0.reshape(1)
born = ["random"]
for step in range(1, 6):
    S = m._rates(X, W, B)
    beta = m._solve_beta(S, Y)
    E = Y - S @ beta
    enorm = (E * E).sum(dim=0)
    cand_w, cand_b, cs = [], [], []
    for p in range(W.shape[0]):
        c = gain(W[p], B[p])
        if c is None:
            continue
        cw, cb = copy(W[p], B[p], c)
        cand_w.append(cw)
        cand_b.append(cb)
        cs.append(float(c))
    if not cand_w:
        print(f"P3 step {step}: no valid copy -> empty pool -> SATURATE (ng_snn.py:548)")
        break
    Wp, Bp = torch.stack(cand_w), torch.stack(cand_b).reshape(-1)
    Sp = m._rates(X, Wp, Bp)
    C, score, spn = lc.eq6(Sp, E, enorm, m.reg_eps)
    thresh = 1.0 - m.r - m._eta(W.shape[0])
    dead = spn == 0.0
    zero_var = (Sp == Sp[0]).all(dim=0) & ~dead
    passes = (C >= thresh).all(dim=1) & ~dead & ~zero_var
    score = score.masked_fill(dead | zero_var, 0.0)
    dup = [any(torch.equal(Sp[:, j], S[:, q]) for q in range(S.shape[1])) for j in range(Sp.shape[1])]
    keep = lc.select_block(lc.Pool(Wp, Bp, score, passes, zero_var), 1, 10**6, int(W.shape[0]))
    print(
        f"P3 step {step}: L={W.shape[0]} pool={len(cs)} c={['%.6f' % c for c in cs]} "
        f"duplicate-of-admitted rate columns={sum(dup)}/{len(dup)} scores={['%.3e' % float(s) for s in score]} "
        f"keep={keep}"
    )
    if not keep:
        print(f"P3 step {step}: keep empty -> SATURATE (ng_snn.py:548)")
        break
    W = torch.cat([W, Wp[keep]], 0)
    B = torch.cat([B, Bp[keep]], 0)
    born += ["copy-dup" if dup[j] else "copy" for j in keep]
print(f"P3 births by branch: {born}")
S = m._rates(X, W, B)
ncols = S.shape[1]
distinct = len({tuple(S[:, j].tolist()) for j in range(ncols)})
print(f"P3 final: units={ncols}, distinct rate columns={distinct}")
print("PROBE DONE")
