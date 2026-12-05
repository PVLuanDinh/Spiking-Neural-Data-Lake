"""D3 class-(a) INDEPENDENT oracle: re-derives the hand values of test_recurrent_pool.py's 3-unit LSM
fixtures under the D3 rule WITHOUT importing the pool code under test (no snn_data_lake import).

A separate integer model of the hosted pool (PREREG D3 A5): weights quantized rint(w * 2**12), delay 1,
integer accumulation, v float32 with the decay applied as (v * lam + inj / 4096).astype(float32),
threshold thr_q = max(1, (S * 99454) // (n << 16)), S = sum |acc + ext_q|, set before every tick;
reset 0, no refraction. Forms per recurrent_pool._Pool.percept_drive: after the window, reset/settled
zero the carriers at each percept (settled then takes s_settle uncounted ticks); front_end zeroes the
weights at the window boundary (window 0: at construction); phi = mean activity over T_in ticks.
Prints, per scenario, the OLD (threshold-1.0) hand values beside the NEW ones.
"""

import numpy as np

FB, C_Q = 12, 99454
SCALE = 2**FB
LSM_PRE = [[1, 2], [0, 0], [1, 0]]
LSM_W = [[0.5, 0.25], [1.0, -0.5], [0.5, 0.5]]
LSM_CFG = {"lambda": 0.5, "g": 2, "T_in": 2}
U1, U2, U3 = [0.25, 0.5, 0.375], [0.0, 0.25, 0.0], [0.0, 0.3125, 0.0]


class Model:
    def __init__(self, pre, w, cfg, form="carried", window=4, s_settle=1, thr=None):
        self.pre, self.wq = [list(r) for r in pre], np.rint(np.array(w, float) * SCALE).astype(np.int64)
        self.n, self.lam, self.g, self.t_in = len(pre), float(cfg["lambda"]), cfg["g"], cfg["T_in"]
        self.form, self.window, self.s_settle, self.count = form, window, s_settle, 0
        self.fixed_thr = thr  # None = the D3 rule; a number = the old constant (for the OLD column)
        self.reset()
        if window == 0 and form == "front_end":
            self.wq[:] = 0
            self.acc[:] = 0

    def reset(self):
        self.v = np.zeros(self.n, np.float32)
        self.acc = np.zeros(self.n, np.int64)
        self.s = np.zeros(self.n, bool)

    def step(self, u):
        ext = np.rint(self.g * np.asarray(u, float) * SCALE).astype(np.int64)
        inj = self.acc + ext
        if self.fixed_thr is None:
            s_sum = int(np.abs(inj).sum())
            thr = np.float32(max(1, (s_sum * C_Q) // (self.n << 16)) / SCALE)
        else:
            thr = np.float32(self.fixed_thr)
        v = (self.v * self.lam + inj / SCALE).astype(np.float32)
        fired = v >= thr
        self.v = np.where(fired, np.float32(0.0), v)
        self.acc = np.zeros(self.n, np.int64)
        for post, row in enumerate(self.pre):
            for j, p in enumerate(row):
                if fired[p]:
                    self.acc[post] += self.wq[post, j]
        self.s = fired
        return fired.astype(float)

    def percept(self, u):
        self.count += 1
        adapting = self.count <= self.window
        if not adapting and self.form in ("reset", "settled"):
            self.reset()
            for _ in range(self.s_settle if self.form == "settled" else 0):
                self.step(u)
        total = np.zeros(self.n)
        for _ in range(self.t_in):
            total += self.step(u)
        if self.count == self.window and self.form == "front_end":
            self.wq[:] = 0  # the lesion zeroes the synapses AND the charge in flight
            self.acc[:] = 0
        return total / self.t_in


def lsm(form="carried", window=4, thr=None):
    return Model(LSM_PRE, LSM_W, LSM_CFG, form, window, 1, thr)


def show(name, fn):
    old, new = fn(1.0), fn(None)
    print(f"{name}\n  OLD(thr 1.0): {old}\n  NEW(D3 rule): {new}")


def s1(thr):
    m = lsm(thr=thr)
    a = m.percept(U1).tolist(), m.v.tolist(), m.s.tolist()
    b = m.percept(U2).tolist(), m.v.tolist(), m.s.tolist()
    return {"U1 phi,v,s": a, "U2 phi,v,s": b}


def s2(thr):
    out = {}
    for form in ("carried", "reset", "settled", "front_end"):
        m = lsm(form, 1, thr)
        p1 = m.percept(U1).tolist()
        p2 = m.percept(U2).tolist()
        out[form] = (p1, p2, m.v.tolist(), m.s.tolist())
    return out


def s3(thr):
    m = lsm("reset", 2, thr)
    return [m.percept(U1).tolist(), m.percept(U2).tolist(), m.percept(U2).tolist()]


def s4(thr):
    f, r = lsm("front_end", 1, thr), lsm("reset", 1, thr)
    for m in (f, r):
        m.percept(U1)
        m.percept(U2)
    return {"front U3": f.percept(U3).tolist(), "reset U3": r.percept(U3).tolist()}


def s5(thr):
    m = lsm("settled", 0, thr)
    a = m.percept(U1).tolist()
    b = m.percept(U2).tolist(), m.v.tolist(), m.s.tolist()
    c = lsm("settled", 1, thr).percept(U1).tolist()
    return {"w0 U1": a, "w0 U2 phi,v,s": b, "w1 U1": c}


def s6(thr):
    f = lsm("front_end", 0, thr)
    r = lsm("reset", 0, thr)
    c = lsm("carried", 0, thr)
    f2, c2 = lsm("front_end", 0, thr), lsm("carried", 0, thr)
    f2.percept(U1)
    c2.percept(U1)
    return {
        "front U1 v (A12 #13)": f2.v.tolist(),
        "carried U1 v (A12 #13)": c2.v.tolist(),
        "front U1": f.percept(U1).tolist(),
        "reset U1,U2,v": (r.percept(U1).tolist(), r.percept(U2).tolist(), r.v.tolist()),
        "carried U1,U2,v": (c.percept(U1).tolist(), c.percept(U2).tolist(), c.v.tolist()),
    }


def s7(thr):
    m = lsm("carried", 4, thr)  # _host(): window 4, s_settle 1
    return [m.step(U1).tolist(), m.s.tolist(), m.step(U1).tolist()]


def s8(thr):
    m = lsm("carried", 4, thr)
    m.percept(U1)
    return {"acc": m.acc.tolist(), "v": m.v.tolist()}


if __name__ == "__main__":
    for name, fn in (
        ("S1 :122 vector drive, T_in average, carry", s1),
        ("S2 :144 each form after a one-percept window", s2),
        ("S3 :152 window boundary (reset, window 2)", s3),
        ("S4 :162 front_end zero-synapse but stateful", s4),
        ("S5 :397 window-0 settled by hand", s5),
        ("S6 :414 window-0 front_end/reset/carried by hand", s6),
        ("S7 :824 activity = fired mask, s = last tick", s7),
        ("S8 :832 carriers after percept_drive(U1)", s8),
    ):
        show(name, fn)
