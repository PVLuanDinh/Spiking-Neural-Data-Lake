"""Runner for the T131 readout-encoding dev contest.

Frozen text: docs/handoff/readout-encoding/CONTEST-TEXT-DRAFT-1205.md at 91bf5b8b. The text names this
runner at docs/handoff/readout-encoding/contest_runs.py; it lives here so the P4c ratchet governs it
(a path change only). Errata E1 (path) and E2 (T7 (b) read on the drive):
docs/handoff/readout-encoding/CONTEST-ERRATA-1205.md.

  python -m snn_data_lake.instruments.readout_contest                  # bare: self-check on synthetic masks
  python -m snn_data_lake.instruments.readout_contest smoke            # exposed seed 7300, short schedule; exit status only
  python -m snn_data_lake.instruments.readout_contest run OUTDIR SEED  # one contest seed -> OUTDIR/seed_<SEED>.json, no number
  python -m snn_data_lake.instruments.readout_contest read OUTDIR      # refuses unless all ten seed files exist; one reading

T4 re-cut (docs/handoff/readout-encoding/T4-RECUT-TEXT-DRAFT-1205.md), seeds 48689-48712:

  python -m snn_data_lake.instruments.readout_contest t4smoke         # seed 7300; exit status only
  python -m snn_data_lake.instruments.readout_contest t4 OUTDIR SEED  # -> OUTDIR/t4_seed_<SEED>.json
  python -m snn_data_lake.instruments.readout_contest t4read OUTDIR   # all 24 files, one reading

Confirmatory primary (docs/handoff/readout-encoding/T131-CONFIRMATORY-PREREG-DRAFT-1205.md), seeds 48753-49072:

  python -m snn_data_lake.instruments.readout_contest confsmoke          # seed 7300; exit status only
  python -m snn_data_lake.instruments.readout_contest conf OUTDIR SEED   # -> OUTDIR/conf_seed_<SEED>.json
  python -m snn_data_lake.instruments.readout_contest confread OUTDIR    # all 320 attempted, one reading

Width ladder dev pilot (prereg section 5; EXPOSED seeds 48282-48291 and 48689-48712 only, no fresh seed):

  python -m snn_data_lake.instruments.readout_contest laddersmoke                     # seed 7300; exit status only
  python -m snn_data_lake.instruments.readout_contest ladderpilot OUTDIR SEED [RUNGS] # -> OUTDIR/ladder_pilot_<SEED>.json
  python -m snn_data_lake.instruments.readout_contest ladderpilotread OUTDIR          # planning SDs and timings

Width ladder block (amendment 1, F1 form Y, sizing line section 9; seeds from the errata's LADDER-SEEDS line):

  python -m snn_data_lake.instruments.readout_contest ladderdrive OUTDIR SECONDS PROCS  # one piece; skips finished seeds
  python -m snn_data_lake.instruments.readout_contest ladder OUTDIR SEED                # one seed (the driver calls this)
  python -m snn_data_lake.instruments.readout_contest ladderread OUTDIR                 # all 244 finished or crashed; one read

Tail row part B (T131-TAIL-ROW-PREREG-DRAFT-1206.md r1; seeds and candidate from the errata's TAIL-SEEDS and
TAIL-CANDIDATE lines):

  python -m snn_data_lake.instruments.readout_contest tailtime SEED                   # 65,536 timing, spent seeds only
  python -m snn_data_lake.instruments.readout_contest taildrive OUTDIR SECONDS PROCS  # one piece; skips finished seeds
  python -m snn_data_lake.instruments.readout_contest tailread OUTDIR                 # all 400 finished or crashed; one read

Fixture seeds only (48282-48291, 48689-48712, 48753-49072). Never opens a lake, never builds a Brain. `pools`, `texts` and
`feats` are PR 33's fixture (docs/handoff/phase-b/widening/widening_runs.py at cd4a1ec5), copied
unchanged."""

import collections
import hashlib
import json
import math
import os
import random
import statistics
import sys
import tempfile

SEEDS = tuple(range(48282, 48292))
SMOKE_SEED = 7300
WIDTHS = {256: 1, 1024: 4, 2048: 8}
VOCAB = [f"w{i}" for i in range(60)]
CANDS = {
    "E.S1": {"scale": "raw", "bias": False},
    "E.S2": {"scale": "step_over_active", "bias": False},
    "Eb.S1": {"scale": "raw", "bias": True},
    "Eb.S2": {"scale": "step_over_active", "bias": True},
}
EPOCHS, CAP, EVERY = 30, 60, 50
#: Zero-spike presentations an event-code reader refused, per "arm@lines:read|teach". Report-only.
REFUSED = collections.Counter()

GRADIENT_CLAIM = {
    "widen_r": (
        "NOT_A_RULE",
        "T2's red: appends k zero-weight lines to the incumbent reader and moves its read time; it "
        "reads no error or reward and moves no existing weight",
    ),
}


# ---- PR 33's fixture, unchanged ---------------------------------------------------------------
def texts(seed, n):
    rng, out = random.Random(seed), []
    while len(out) < n:
        t = " ".join(rng.choice(VOCAB) for _ in range(rng.randint(3, 6)))
        if t not in out:
            out.append(t)
    return out


def pools(seed, m):
    from snn_data_lake.engine.brain import reservoir_recording_seed
    from snn_data_lake.instruments.g5_readout_cells import PD_POOL_CONFIG
    from snn_data_lake.reservoir.recurrent_pool import make_pool

    rs = reservoir_recording_seed(seed)
    return [
        make_pool("lsm", PD_POOL_CONFIG, rs + 1_000_000 * j, "carried", window=0) for j in range(m)
    ]


def feats(ps, text):
    import numpy as np

    from snn_data_lake.instruments.g5_readout_cells import pool_features

    out = []
    for p in ps:
        p.reset_carriers()
        out.extend(float(v) for v in np.asarray(pool_features(p, text)))
    return out


# ---- learners ---------------------------------------------------------------------------------
def make(arm, labels, n, seed, cls=None):
    from snn_data_lake.readout.event_code import EventCodeLearner
    from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner

    if arm == "R":
        return (cls or SpikingInteractionLearner)(list(labels), n, seed=seed)
    lr = (cls or EventCodeLearner)(list(labels), n, seed=seed, **CANDS[arm])
    lr.tag = f"{arm}@{n}"
    return lr


def flipped_class():
    from snn_data_lake.readout.event_code import EventCodeLearner

    class Flipped(EventCodeLearner):  # T7 (b)'s planted red: the deposit's sign flipped
        def _deposit(self, li, code, d):
            return super()._deposit(li, code, -d)

    return Flipped


def counting_class():
    from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner

    class Counting(
        SpikingInteractionLearner
    ):  # T6's red: R's weight multiplications per neuron read
        mults = 0

        def _psp(self, dt):
            self.mults += 1
            return super()._psp(dt)

    return Counting


def drives(lr, x):
    code = lr.encode(x)
    if hasattr(lr, "drives"):
        return lr.drives(code)
    return [lr._drive(nr, code) for nr in lr.neurons]


def answer(lr, x):
    """The answer, or None when an event-code reader refuses a zero-spike percept (wrong)."""
    from snn_data_lake.readout.event_code import ZeroSpikePercept

    try:
        return lr.respond(x)
    except ZeroSpikePercept:
        REFUSED[lr.tag + ":read"] += 1
        return None


def teach_one(lr, x, y):
    """One teaching presentation (a refused zero-spike one is skipped) -> the pre-deposit answer."""
    from snn_data_lake.readout.event_code import ZeroSpikePercept

    try:
        return lr.interact(x, y, _record=False)
    except ZeroSpikePercept:
        REFUSED[lr.tag + ":teach"] += 1
        return None


def teach(lr, X, Y, epochs):
    for _ in range(epochs):
        order = list(range(len(X)))
        lr.rng.shuffle(order)
        for i in order:
            teach_one(lr, X[i], Y[i])


def acc(lr, X, Y):
    return sum(answer(lr, x) == y for x, y in zip(X, Y, strict=True)) / len(X)


def clone(lr, arm, labels, seed, perm=None):
    """A fresh learner of the same arm with lr's weights, lines relabelled by perm when given."""
    twin = make(arm, labels, lr.n_in, seed)
    order = perm if perm is not None else range(lr.n_in)
    for a, b in zip(twin.neurons, lr.neurons, strict=True):
        a.w = [b.w[j] for j in order]
    if arm != "R":
        twin.bias_w = list(lr.bias_w)
    return twin


def widen_r(lr, k):
    """T2's red: the incumbent widened by k zero lines with t_post following n."""
    for nr in lr.neurons:
        nr.w += [0.0] * k
        nr.e += [0.0] * k
        nr.t_pre += [None] * k
        nr.n += k
    lr.n_in += k
    lr.t_post = float(lr.n_in)


# ---- T0, T1, T2, T5, T6, T8 on PR 33's diagnostic task ----------------------------------------
def lines95(lr, x):
    code = lr.encode(x)
    d = drives(lr, x)
    win = lr.neurons[max(range(len(d)), key=lambda i: d[i])]
    if hasattr(lr, "kernel"):
        c = [abs(win.w[i] * lr.kernel) for i, t in enumerate(code) if t is not None]
    else:
        c = [abs(win.w[i] * lr._psp(lr.t_post - t)) for i, t in enumerate(code)]
    tot, run = sum(c), 0.0
    for n, v in enumerate(sorted(c, reverse=True), 1):
        run += v
        if run >= 0.95 * tot:
            return n
    return len(c)


def diag_tests(seed, X, epochs):
    """X: 200 items at one width. -> per-arm results of T1, T2, T5, T6, T8 (and T0 at 256)."""
    from snn_data_lake.readout.event_code import ZeroSpikePercept
    from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner

    n, labels = len(X[0]), ["A", "B", "C"]
    rng = random.Random(seed + 1)
    Y = [rng.choice(labels) for _ in X]
    perm = list(range(n))
    random.Random(seed + 5).shuffle(perm)
    r4 = random.Random(seed + 4)
    fills = {k: [float(r4.random() < 0.5) for _ in range(k)] for k in (1, 4, 32, 256)}
    probe = X[:20]
    out = {"F_median": statistics.median(sum(v != 0.0 for v in x) for x in X)}
    for arm in ("R", *CANDS):
        lr = make(arm, labels, n, seed)
        before = [drives(lr, x) for x in X] if arm == "R" and n == 256 else None
        teach(lr, X, Y, epochs)
        res = {"lines95": statistics.median(lines95(lr, x) for x in X)}
        base = [drives(lr, x) for x in probe]
        twin = clone(lr, arm, labels, seed, perm)
        res["t1_same"] = [drives(twin, [x[j] for j in perm]) for x in probe] == base
        t2 = []
        for k, rnd in fills.items():
            wide = clone(lr, arm, labels, seed)
            if arm == "R":
                widen_r(wide, k)
            else:
                wide.widen(k)
            for fill in ([0.0] * k, [1.0] * k, rnd):
                t2.append([drives(wide, x + fill) for x in probe] == base)
        res["t2_same"] = all(t2)
        if arm == "R":
            cnt = make("R", labels, n, seed, cls=counting_class())
            for a, b in zip(cnt.neurons, lr.neurons, strict=True):
                a.w = list(b.w)
            cnt.respond(probe[0])
            res["t6_mults_per_neuron"] = cnt.mults / len(cnt.neurons)
            res["t8_answers"] = lr.respond([0.0] * n) in labels
            if n == 256:
                a = SpikingInteractionLearner(labels, n, seed=seed, tau=n / 32)
                bad = SpikingInteractionLearner(labels, n, seed=seed, tau=8.5)
                same0 = [drives(a, x) for x in X] == before
                red0 = [drives(bad, x) for x in X] != before
                teach(a, X, Y, epochs)
                after = [drives(lr, x) for x in X]
                out["T0"] = {
                    "same": same0 and [drives(a, x) for x in X] == after,
                    "red_fires": red0,
                }
        else:
            ok = True
            for x in probe:
                lr.respond(x)
                f = sum(v != 0.0 for v in x)
                ok = ok and lr.last_read_mults == f + (1 if lr.bias else 0)
            res["t6_ok"] = ok
            zero, w = [0.0] * n, [list(nr.w) for nr in lr.neurons]
            if lr.bias:
                want = labels[max(range(len(labels)), key=lambda i: lr.bias_w[i])]
                good = lr.respond(zero) == want
                b0 = list(lr.bias_w)
                lr.interact(zero, labels[0], _record=False)
                good = good and [list(nr.w) for nr in lr.neurons] == w and lr.bias_w != b0
            else:
                good = True
                for call in (lr.respond, lambda x, lr=lr: lr.interact(x, labels[0])):
                    try:
                        call(zero)
                        good = False
                    except ZeroSpikePercept:
                        pass
                good = good and [list(nr.w) for nr in lr.neurons] == w and not lr._replay
            res["t8_ok"] = good
        out[arm] = res
    return out


# ---- planted data (T3, T7, report cell 1) -----------------------------------------------------
def planted(seed, X, hi, lo, shuffled=False):
    """X: 400 pool items at one width. The planted n/8 lines go in FRONT (lowest indices)."""
    n = len(X[0])
    k = n // 8
    rl, rj = random.Random(seed), random.Random(seed + 2)
    Y = [rl.choice("AB") for _ in X]
    J = [[float(rj.random() < (hi if "AB"[j % 2] == y else lo)) for j in range(k)] for y in Y]
    if shuffled:
        random.Random(seed + 3).shuffle(J)
    full = [j + x for j, x in zip(J, X, strict=True)]
    return (full[:200], Y[:200], full[200:], Y[200:]), k


def ridge_acc(data):
    import numpy as np

    xtr, ytr, xte, yte = data
    a = np.asarray(xtr, dtype=np.float64)
    y = np.asarray([1.0 if v == "A" else -1.0 for v in ytr])
    mu, ym = a.mean(axis=0), y.mean()
    ac = a - mu
    w = ac.T @ np.linalg.solve(ac @ ac.T + 1.0 * np.eye(len(a)), y - ym)  # ridge 1.0, dual form
    pred = (np.asarray(xte, dtype=np.float64) - mu) @ w + ym  # the intercept is not penalised
    return float(np.mean([("A" if p > 0 else "B") == t for p, t in zip(pred, yte, strict=True)]))


def vote_acc(data, k):
    _, _, xte, yte = data
    ok = 0
    for x, y in zip(xte, yte, strict=True):
        v = sum(x[j] if j % 2 == 0 else -x[j] for j in range(k))
        ok += (v > 0 and y == "A") or (v < 0 and y == "B")
    return ok / len(xte)


def trace_run(lr, data, epochs, every, last_checks=True):
    """Teach to the cap, reading the test items every `every` presentations."""
    xtr, ytr, xte, yte = data
    reads, ends, done = [], [], 0
    held = right_before = wrong_before = fixed = 0
    changes = []
    for ep in range(epochs):
        order = list(range(len(xtr)))
        lr.rng.shuffle(order)
        for i in order:
            x, y = xtr[i], ytr[i]
            last = last_checks and ep == epochs - 1
            tgt = lr.responses.index(y)
            d0 = drives(lr, x)[tgt] if last else None
            pre = teach_one(lr, x, y)
            if last and pre is not None:
                changes.append(drives(lr, x)[tgt] - d0)
                post = answer(lr, x)
                if pre == y:
                    right_before += 1
                    held += post == y
                else:
                    wrong_before += 1
                    fixed += post == y
            done += 1
            if done % every == 0:
                reads.append(acc(lr, xte, yte))
        ends.append(reads[-1] if len(xtr) % every == 0 else acc(lr, xte, yte))
    out = {"reads": reads, "epoch_ends": ends}
    if last_checks:
        out.update(
            right_before=right_before,
            held=held,
            wrong_before=wrong_before,
            fixed=fixed,
            own_change=statistics.fmean(changes) if changes else None,
            own_change_min=min(changes, default=None),
            own_change_max=max(changes, default=None),
        )
        if getattr(lr, "bias", False):
            shares = []
            for x in xte:
                d = drives(lr, x)
                win = max(range(len(d)), key=lambda i: d[i])
                shares.append(lr.bias_w[win] * lr.kernel / d[win] if d[win] else 0.0)
            out["bias_share"] = statistics.median(shares)
    return out


def planted_tests(seed, X, epochs, cap, with_t7):
    """T3 at this width; T7 and report cell 1 when with_t7 (256 and 2,048)."""
    n = len(X[0])
    gate, k = planted(seed, X, 0.8, 0.2)
    shuf, _ = planted(seed, X, 0.8, 0.2, shuffled=True)
    out = {"ridge": ridge_acc(gate), "vote": vote_acc(gate, k), "k": k}
    r = make("R", "AB", n + k, seed)
    teach(r, gate[0], gate[1], epochs)
    out["R"] = {"t3": acc(r, gate[2], gate[3])}
    flipped = flipped_class()
    weak = None
    if with_t7:
        weak, _ = planted(seed, X, 0.7, 0.3)
        out["weak_ridge"], out["weak_vote"] = ridge_acc(weak), vote_acc(weak, k)
    for arm in CANDS:
        lr = make(arm, "AB", n + k, seed)
        teach(lr, gate[0], gate[1], epochs)
        res = {"t3": acc(lr, gate[2], gate[3])}
        lr = make(arm, "AB", n + k, seed)
        teach(lr, shuf[0], shuf[1], epochs)
        res["t3_shuffled"] = acc(lr, shuf[2], shuf[3])
        if with_t7:
            res["t7"] = trace_run(make(arm, "AB", n + k, seed), gate, cap, EVERY)
            red = trace_run(make(arm, "AB", n + k, seed, cls=flipped), gate, cap, EVERY)
            keys = ("right_before", "held", "own_change", "own_change_min", "own_change_max")
            res["t7_flip"] = {q: red[q] for q in keys}
            res["weak"] = trace_run(make(arm, "AB", n + k, seed), weak, cap, EVERY, False)
        out[arm] = res
    return out


# ---- T4 regression cells ----------------------------------------------------------------------
def pd_p1_cell(seed, arm, epochs, shuffled):
    from snn_data_lake.instruments import g5_readout_cells as rc

    rng = random.Random(seed)
    pool = rc.pd_pool(seed, "reset")
    n = len(rc.PD_CLASS_TEXTS)

    def draw(c):
        return f"{rc.PD_CLASS_TEXTS[c]} {rng.choice(rc.PD_FILLERS)}"

    labels = [f"c{i}" for i in range(n)]
    train = [(draw(c), c) for c in range(n) for _ in range(rc.PD_PER_CLASS)]
    held = [(draw(c), c) for c in range(n) for _ in range(rc.PD_HELD)]
    fx = {t: rc.pool_features(pool, t).tolist() for t, _ in train + held}
    cls = [c for _, c in train]
    if shuffled:
        random.Random(seed + 6).shuffle(cls)
    train = [(t, c) for (t, _), c in zip(train, cls, strict=True)]
    lr = make(arm, labels, len(next(iter(fx.values()))), seed)
    for _ in range(epochs):
        rng.shuffle(train)
        for t, c in train:
            teach_one(lr, fx[t], labels[c])
    return sum(answer(lr, fx[t]) == labels[c] for t, c in held) / len(held) >= 0.90


def part_d_cell(seed, arm, problem_id, epochs, shuffled):
    from snn_data_lake.instruments import g5_part_d_cells as pd
    from snn_data_lake.readout import taught_problems as tp

    problem = tp.PROBLEMS[problem_id]
    teach_eps = pd._teach_stream(problem, seed, epochs)
    held = list(problem.episodes(seed, "future"))
    t_path, h_path = pd._path(seed, pd.PD_MODES["RSTDP_D"], problem, teach_eps, held)
    labels = sorted({ep[-1].label for ep in teach_eps})
    taught = [turns[-1].label for turns in t_path]
    if shuffled:
        random.Random(seed + 6).shuffle(taught)
    lr = make(arm, labels, len(t_path[0][-1].x), seed)
    for turns, label in zip(t_path, taught, strict=True):
        teach_one(lr, turns[-1].x, label)
    reads = [(answer(lr, turns[-1].x), turns[-1].label) for turns in h_path]
    return bool(tp.solved(problem, seed, "future", reads))


def t4_cells(seed, epochs, pd_epochs):
    cells = {
        "pd_p1": lambda arm, sh: pd_p1_cell(seed, arm, epochs, sh),
        "c1d": lambda arm, sh: part_d_cell(seed, arm, "c1d", pd_epochs, sh),
        "i.S0C1": lambda arm, sh: part_d_cell(seed, arm, "i.S0C1", pd_epochs, sh),
    }
    out = {}
    for name, run in cells.items():
        out[name] = {"R": run("R", False)}
        for arm in CANDS:
            out[name][arm] = {"solved": run(arm, False), "shuffled_solved": run(arm, True)}
    return out


# ---- report cell 2 ----------------------------------------------------------------------------
def real_line_cell(seed, X, epochs):
    rate = [sum(x[j] for x in X) / len(X) for j in range(128)]
    j = min(range(128), key=lambda q: (abs(rate[q] - 0.5), q))
    Y = ["A" if x[j] == 1.0 else "B" for x in X]
    out = {"line": j, "rate": rate[j]}
    for arm in ("R", *CANDS):
        lr = make(arm, "AB", len(X[0]), seed)
        teach(lr, X[:200], Y[:200], epochs)
        out[arm] = acc(lr, X[200:], Y[200:])
    return out


# ---- one seed ---------------------------------------------------------------------------------
def run_seed(seed, X8=None, epochs=EPOCHS, cap=CAP, pd_epochs=None, t4=True):
    """Every test for one seed. X8: 400 items at 2,048 lines (8 pools); built if None."""
    if X8 is None:
        ps, items = pools(seed, 8), texts(seed, 400)
        X8 = [feats(ps, t) for t in items]
    REFUSED.clear()
    with open(__file__, "rb") as f:
        sha = hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()
    out = {"seed": seed, "runner_sha256": sha, "diag": {}, "planted": {}}
    for n in WIDTHS:
        X = [x[:n] for x in X8]
        out["diag"][str(n)] = diag_tests(seed, X[:200], epochs)
        out["planted"][str(n)] = planted_tests(seed, X, epochs, cap, n in (256, 2048))
    out["real_line"] = real_line_cell(seed, [x[:256] for x in X8], epochs)
    if t4:
        from snn_data_lake.instruments.g5_part_d_cells import PD_EPOCHS

        out["t4"] = t4_cells(seed, epochs, PD_EPOCHS if pd_epochs is None else pd_epochs)
    out["refused"] = dict(sorted(REFUSED.items()))  # report-only
    return out


# ---- the one reading (text sections 6 and 7) --------------------------------------------------
def first_at(reads, bar):
    for i, a in enumerate(reads):
        if a >= bar:
            return (i + 1) * EVERY
    return None


def reading(rows):
    """rows: the ten per-seed results -> void seeds and tests, per-arm passes, and the pick."""
    widths = [str(n) for n in WIDTHS]
    void = {t: set() for t in ("T1", "T2", "T3", "T4", "T5", "T7")}
    why = []  # (test, seed, arm, width, reason) for every VOID raised by T3, T4 or T7
    names = ("T1", "T2", "T3", "T4", "T5", "T6", "T7a", "T7b", "T7c", "T8")
    fails = {arm: {t: [] for t in names} for arm in CANDS}
    t0 = all(r["diag"]["256"]["T0"]["same"] and r["diag"]["256"]["T0"]["red_fires"] for r in rows)
    counted = 0
    for r in rows:
        s, d, p = r["seed"], r["diag"], r["planted"]
        if any(d[w]["R"]["t1_same"] for w in widths):
            void["T1"].add(s)
        if any(d[w]["R"]["t2_same"] for w in widths):
            void["T2"].add(s)
        if d["2048"]["R"]["lines95"] >= 0.5 * d["2048"]["F_median"]:
            void["T5"].add(s)
        for w in widths:
            if p[w]["ridge"] < 0.90:  # the ceiling at ANY width voids T3 and, with it, T7
                why += [(t, s, "RIDGE", w, "ceiling below 0.90") for t in ("T3", "T7")]
            if p[w]["R"]["t3"] > 0.65:
                why.append(("T3", s, "R", w, "the incumbent is above 0.65"))
            for arm in CANDS:
                if p[w][arm]["t3_shuffled"] > 0.65:
                    why.append(("T3", s, arm, w, "shuffled labels above 0.65"))
                # Erratum E2: the planted red is read on the drive, on EVERY last-epoch presentation
                top = p[w][arm]["t7_flip"]["own_change_max"] if w in ("256", "2048") else -1.0
                if top is None or top >= 0:
                    why.append(("T7", s, arm, w, "sign-flipped red: a drive change not below zero"))
        cells = {k: c for k, c in r["t4"].items() if c["R"]}
        counted += len(cells)
        for k, c in cells.items():
            why += [
                ("T4", s, a, k, "shuffled cell solved") for a in CANDS if c[a]["shuffled_solved"]
            ]
        cells = list(cells.values())
        for t in ("T3", "T4", "T7"):
            if any(x[0] == t and x[1] == s for x in why):
                void[t].add(s)
        for arm in CANDS:
            f = fails[arm]
            if not all(d[w][arm]["t1_same"] for w in widths):
                f["T1"].append(s)
            if not all(d[w][arm]["t2_same"] for w in widths):
                f["T2"].append(s)
            if not all(p[w][arm]["t3"] >= 0.90 for w in widths):
                f["T3"].append(s)
            if not all(c[arm]["solved"] for c in cells):
                f["T4"].append(s)
            grows = all(d[w][arm]["lines95"] >= 0.5 * d[w]["F_median"] for w in widths)
            if not (grows and d["2048"][arm]["lines95"] >= 4 * d["256"][arm]["lines95"]):
                f["T5"].append(s)
            r_counts_n = all(d[w]["R"]["t6_mults_per_neuron"] == int(w) for w in widths)
            if not (r_counts_n and all(d[w][arm]["t6_ok"] for w in widths)):
                f["T6"].append(s)
            r_answers = all(d[w]["R"]["t8_answers"] for w in widths)
            if not (r_answers and all(d[w][arm]["t8_ok"] for w in widths)):
                f["T8"].append(s)
            runs = [p[w][arm]["t7"] for w in ("256", "2048")]
            solve = [first_at(t["reads"], 0.90) for t in runs]
            ok_a = None not in solve and (max(solve) <= 400 or max(solve) <= 2 * min(solve))
            if not ok_a:
                f["T7a"].append(s)
            # Erratum E2: every last-epoch own-target drive change above zero; lost answers no bar
            if any(t["own_change_min"] is None or t["own_change_min"] <= 0 for t in runs):
                f["T7b"].append(s)
            ok_c = None not in solve and all(
                a >= 0.85
                for t, at in zip(runs, solve, strict=True)
                for e, a in enumerate(t["epoch_ends"], 1)
                if e * 200 >= at
            )
            if not ok_c:
                f["T7c"].append(s)
    whole = sorted(t for t, v in void.items() if len(v) > 2)
    if counted < 10:
        whole = sorted({*whole, "T4"})
    arms = {}
    for arm in CANDS:
        tests = {}
        for t, bad in fails[arm].items():
            key = t[:2]
            tests[t] = key not in whole and not [s for s in bad if s not in void.get(key, ())]
        arms[arm] = {"tests": tests, "adoptable": t0 and all(tests.values())}  # T0 gates every arm
    pick = {}
    for fam in ("E", "Eb"):
        s1, s2 = arms[f"{fam}.S1"]["adoptable"], arms[f"{fam}.S2"]["adoptable"]
        pick[fam] = f"{fam}.S2" if s2 else f"{fam}.S1" if s1 else None
    return {
        "T0": t0,
        "void_seeds": {t: sorted(v) for t, v in void.items()},
        "void_reasons": [list(x) for x in why],
        "t7_lost_answers": {
            arm: sum(
                t["right_before"] - t["held"]
                for r in rows
                for w in ("256", "2048")
                for t in (r["planted"][w][arm]["t7"], r["planted"][w][arm]["t7_flip"])
            )
            for arm in CANDS
        },
        "refused": {str(r["seed"]): r.get("refused", {}) for r in rows},
        "void_tests": whole,
        "t4_cells_counted": counted,
        "arms": arms,
        "adopt": pick["E"] or pick["Eb"],
        "eb_result_to_owed_row": pick["Eb"] if pick["E"] else None,
    }


# ---- T4 re-cut (docs/handoff/readout-encoding/T4-RECUT-TEXT-DRAFT-1205.md) ----------------------
# Added after the contest was read. Nothing above this line is changed by it.
T4_SEEDS = tuple(range(48689, 48713))
T4_ARMS = ("E.S1", "Eb.S1")
T4_REPORT = ("i.S1C0", "i.S0C0")
#: readout/event_code.py as it was read at aa4640af; the other tests are carried only while it holds.
READER_SHA256 = "2e123eebb985a04d9d127685a5f1053e7bfb26629837cbfe79aa2499d2975373"
T_975_DF23 = 2.0687  # two-sided 95% t quantile for 24 paired seeds
CAUTION = (
    "held-out accuracy moves in steps of one probe in eight, so the interval is rough, and the four "
    "intervals carry no correction; 'named as a loss' is a description, not a verdict"
)


def _sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()


def pd_p1_acc(seed, arm, epochs, shuffled):
    """pd_p1_cell's own steps, returning the held-out accuracy instead of solved / unsolved."""
    from snn_data_lake.instruments import g5_readout_cells as rc

    rng = random.Random(seed)
    pool = rc.pd_pool(seed, "reset")
    n = len(rc.PD_CLASS_TEXTS)

    def draw(c):
        return f"{rc.PD_CLASS_TEXTS[c]} {rng.choice(rc.PD_FILLERS)}"

    labels = [f"c{i}" for i in range(n)]
    train = [(draw(c), c) for c in range(n) for _ in range(rc.PD_PER_CLASS)]
    held = [(draw(c), c) for c in range(n) for _ in range(rc.PD_HELD)]
    fx = {t: rc.pool_features(pool, t).tolist() for t, _ in train + held}
    cls = [c for _, c in train]
    if shuffled:
        random.Random(seed + 6).shuffle(cls)
    train = [(t, c) for (t, _), c in zip(train, cls, strict=True)]
    lr = make(arm, labels, len(next(iter(fx.values()))), seed)
    for _ in range(epochs):
        rng.shuffle(train)
        for t, c in train:
            teach_one(lr, fx[t], labels[c])
    return sum(answer(lr, fx[t]) == labels[c] for t, c in held) / len(held)


def part_d_read(seed, arm, problem_id, epochs, mode="carry"):
    """part_d_cell's walk and loop under one of G5's own pool modes -> accuracy and solved."""
    from snn_data_lake.instruments import g5_part_d_cells as pd
    from snn_data_lake.readout import taught_problems as tp

    problem = tp.PROBLEMS[problem_id]
    teach_eps = pd._teach_stream(problem, seed, epochs)
    held = list(problem.episodes(seed, "future"))
    t_path, h_path = pd._path(seed, mode, problem, teach_eps, held)
    lr = make(arm, sorted({ep[-1].label for ep in teach_eps}), len(t_path[0][-1].x), seed)
    for turns in t_path:
        teach_one(lr, turns[-1].x, turns[-1].label)
    reads = [(answer(lr, turns[-1].x), turns[-1].label) for turns in h_path]
    return {
        "acc": sum(a == b for a, b in reads) / len(reads),
        "solved": bool(tp.solved(problem, seed, "future", reads)),
    }


def line_rates(seed):
    """Report cell: each line's firing rate over the 400 fixture items, per width."""
    ps, items = pools(seed, 8), texts(seed, 400)
    X8 = [feats(ps, t) for t in items]
    out = {}
    for n in WIDTHS:
        rate = [sum(x[j] for x in X8) / len(X8) for j in range(n)]
        hist = [0] * 10
        for r in rate:
            hist[min(int(r * 10), 9)] += 1
        out[str(n)] = {
            "hist": hist,
            "ge_0.9": sum(r >= 0.9 for r in rate),
            "le_0.1": sum(r <= 0.1 for r in rate),
        }
    return out


def t4_seed(seed, epochs=EPOCHS, pd_epochs=None, rates=True):
    """Every T4 re-cut cell for one seed: the PD-P1 gate, the two report problems, both report cells."""
    from snn_data_lake.instruments.g5_part_d_cells import PD_EPOCHS
    from snn_data_lake.readout import event_code

    pd_epochs = PD_EPOCHS if pd_epochs is None else pd_epochs
    REFUSED.clear()
    out = {
        "seed": seed,
        "runner_sha256": _sha(__file__),
        "reader_sha256": _sha(event_code.__file__),
        "pd_p1": {"R": pd_p1_acc(seed, "R", epochs, False)},
        "report": {q: {"R": part_d_read(seed, "R", q, pd_epochs)} for q in T4_REPORT},
        "s0c1": {},
    }
    for arm in T4_ARMS:
        out["pd_p1"][arm] = {
            "acc": pd_p1_acc(seed, arm, epochs, False),
            "shuffled_acc": pd_p1_acc(seed, arm, epochs, True),
        }
        for q in T4_REPORT:
            out["report"][q][arm] = part_d_read(seed, arm, q, pd_epochs)
        out["s0c1"][arm] = {
            m: part_d_read(seed, arm, "i.S0C1", pd_epochs, m) for m in ("carry", "neuter_carry")
        }
    if rates:
        out["rates"] = line_rates(seed)
    out["refused"] = dict(sorted(REFUSED.items()))
    return out


def t4_pin():
    """The runner hash pinned in the errata file's T4-RUNNER-PIN line (the last one wins)."""
    path = os.path.join(
        os.path.dirname(__file__),
        *[".."] * 3,
        "docs/handoff/readout-encoding/CONTEST-ERRATA-1205.md",
    )
    with open(path, encoding="utf-8") as f:
        pins = [ln.split()[-1] for ln in f if ln.startswith("T4-RUNNER-PIN: ")]
    if not pins:
        raise SystemExit("REFUSED: no T4-RUNNER-PIN line in the errata file")
    return pins[-1]


def t4_reading(rows, crashed=(), pin=None):
    """The re-cut T4 over its per-seed rows: the PD-P1 gate, then the report cells (no bar).

    crashed: seeds with an attempt marker and no result file. Each is a VOID seed, cause "crashed"."""
    if len({r["runner_sha256"] for r in rows}) != 1:
        raise SystemExit("REFUSED: the seed files were written by different runner versions")
    if pin is not None and rows and rows[0]["runner_sha256"] != pin:
        raise SystemExit("REFUSED: the seed files' runner hash is not the pinned one")
    if any(r["reader_sha256"] != READER_SHA256 for r in rows):
        raise SystemExit("REFUSED: the reader file changed; nothing is carried, every test reruns")
    counted = [r for r in rows if r["pd_p1"]["R"] >= 0.90]
    void = {}
    for r in counted:
        bad = [a for a in T4_ARMS if r["pd_p1"][a]["shuffled_acc"] >= 0.90]
        if bad:
            void[str(r["seed"])] = f"shuffled labels solved PD-P1: {', '.join(bad)}"
    for seed in crashed:
        void[str(seed)] = "crashed"
    # Errata E3 (2026-12-05): the floor of 10 is on LIVE cells, counted and not VOID.
    live_cells = sum(str(r["seed"]) not in void for r in counted)
    whole = live_cells < 10 or len(void) > 2
    arms = {}
    for arm in T4_ARMS:
        live = [r for r in counted if str(r["seed"]) not in void]
        fails = [r["seed"] for r in live if r["pd_p1"][arm]["acc"] < 0.90]
        extra = [r["seed"] for r in rows if r not in counted and r["pd_p1"][arm]["acc"] >= 0.90]
        arms[arm] = {
            "t4_pass": not whole and not fails,
            "failed_seeds": fails,
            "solved_where_R_did_not": extra,  # fixture data, not evidence of benefit
        }
    report = {}
    for q in T4_REPORT:
        cell = {"R_acc": [r["report"][q]["R"]["acc"] for r in rows]}
        for arm in T4_ARMS:
            diffs = [r["report"][q][arm]["acc"] - r["report"][q]["R"]["acc"] for r in rows]
            mean = statistics.fmean(diffs)
            half = T_975_DF23 * statistics.stdev(diffs) / math.sqrt(len(diffs))
            cell[arm] = {
                "acc": [r["report"][q][arm]["acc"] for r in rows],
                "solved_arm_not_R": sum(
                    r["report"][q][arm]["solved"] and not r["report"][q]["R"]["solved"]
                    for r in rows
                ),
                "solved_R_not_arm": sum(
                    r["report"][q]["R"]["solved"] and not r["report"][q][arm]["solved"]
                    for r in rows
                ),
                "paired_diff_mean": mean,
                "interval_95": [mean - half, mean + half],
                "named_as_a_loss": mean + half < 0,
            }
        report[q] = cell
    s0c1 = {
        arm: {
            m: {
                "solved": sum(r["s0c1"][arm][m]["solved"] for r in rows),
                "mean_acc": statistics.fmean(r["s0c1"][arm][m]["acc"] for r in rows),
            }
            for m in ("carry", "neuter_carry")
        }
        for arm in T4_ARMS
    }
    rates = {
        w: {
            "hist_sum": [sum(r["rates"][w]["hist"][b] for r in rows) for b in range(10)],
            "ge_0.9_per_seed": [r["rates"][w]["ge_0.9"] for r in rows],
            "le_0.1_per_seed": [r["rates"][w]["le_0.1"] for r in rows],
        }
        for w in (str(n) for n in WIDTHS)
    }
    passed = [a for a in T4_ARMS if arms[a]["t4_pass"]]
    return {
        "runner_sha256": rows[0]["runner_sha256"],
        "reader_sha256": rows[0]["reader_sha256"],
        "runner_sha256_pinned": pin,
        "counted_cells": len(counted),
        "live_cells": live_cells,
        "crashed_seeds": sorted(crashed),
        "uncounted_seeds": [r["seed"] for r in rows if r not in counted],
        "void_seeds": void,
        "t4_void_as_a_whole": whole,
        "arms": arms,
        "dev_gate_pick": passed[0] if passed else None,  # E.S1 before Eb.S1; adopts nothing
        "report_fixture_data_not_evidence_of_benefit": report,
        "interval_caution": CAUTION,
        "s0c1_recurrence_zeroed": s0c1,
        "line_rates": rates,
        "refused": {str(r["seed"]): r["refused"] for r in rows},
        "freeze": "T4-RECUT-TEXT-DRAFT-1205.md frozen at commit 30861380, sha256 (LF) 8bf2493a...",
    }


def t4_main(argv):
    """`t4smoke`, `t4 OUTDIR SEED` (one attempt per seed), `t4read OUTDIR` (all 24 files, one read)."""
    if argv == ["t4smoke"]:
        t4_seed(SMOKE_SEED, epochs=1, pd_epochs=1)
        return 0
    if argv[:1] == ["t4"] and len(argv) == 3 and int(argv[2]) in T4_SEEDS:
        path = os.path.join(argv[1], f"t4_seed_{int(argv[2])}.json")
        try:  # the attempt marker is written before anything is computed; a crash leaves it behind
            with open(path + ".attempt", "x", encoding="ascii") as f:
                f.write("started\n")
        except FileExistsError:
            raise SystemExit(f"REFUSED: {path} was attempted; one attempt per seed") from None
        row = t4_seed(int(argv[2]))
        with open(path, "x", encoding="ascii") as f:
            json.dump(row, f)
        print(f"t4 seed {argv[2]} done")
        return 0
    if argv[:1] == ["t4read"] and len(argv) == 2:
        rows, crashed, missing = [], [], []
        for s in T4_SEEDS:
            p = os.path.join(argv[1], f"t4_seed_{s}.json")
            if os.path.exists(p):
                with open(p, encoding="ascii") as f:
                    rows.append(json.load(f))
            elif os.path.exists(p + ".attempt"):
                crashed.append(s)
            else:
                missing.append(s)
        if missing:
            raise SystemExit(f"REFUSED: {len(missing)} of {len(T4_SEEDS)} seeds never attempted")
        out = t4_reading(rows, crashed, t4_pin())
        with open(os.path.join(argv[1], "t4_reading.json"), "w", encoding="ascii") as f:
            json.dump(out, f, indent=1)
        print(json.dumps(out, indent=1))
        return 0
    return None


# ---- T131 confirmatory primary (T131-CONFIRMATORY-PREREG-DRAFT-1205.md) ---------------------------
# Added after the T4 re-cut was read. Nothing above this line is changed by it.
CONF_SEEDS = tuple(range(48753, 49073))
CONF_TAUGHT = ("i.S0C0", "i.S0C1", "i.S1C0", "i.S1C1", "aii")  # read split re-presents taught items
CONF_HELD = ("PD-P1", "c1d", "ac1d")  # read split is items never taught
CONF_MARGIN, CONF_CRASH_SHARE, CONF_RED_ABOVE_CHANCE = 0.05, 0.05, 0.15


def _t_quantile(p, df):
    """Student t quantile by the Cornish-Fisher expansion about the normal (error < 1e-4 for df >= 10)."""
    z = statistics.NormalDist().inv_cdf(p)
    return (
        z
        + (z**3 + z) / (4 * df)
        + (5 * z**5 + 16 * z**3 + 3 * z) / (96 * df**2)
        + (3 * z**7 + 19 * z**5 + 17 * z**3 - 15 * z) / (384 * df**3)
    )


def conf_part_d(seed, arm, problem_id, epochs, shuffled):
    """part_d_read's walk and loop (mode carry), with the shuffled-label red -> accuracy, solved, chance."""
    from snn_data_lake.instruments import g5_part_d_cells as pd
    from snn_data_lake.readout import taught_problems as tp

    problem = tp.PROBLEMS[problem_id]
    teach_eps = pd._teach_stream(problem, seed, epochs)
    held = list(problem.episodes(seed, "future"))
    t_path, h_path = pd._path(seed, "carry", problem, teach_eps, held)
    labels = sorted({ep[-1].label for ep in teach_eps})
    taught = [turns[-1].label for turns in t_path]
    if shuffled:
        random.Random(seed + 6).shuffle(taught)
    lr = make(arm, labels, len(t_path[0][-1].x), seed)
    for turns, label in zip(t_path, taught, strict=True):
        teach_one(lr, turns[-1].x, label)
    reads = [(answer(lr, turns[-1].x), turns[-1].label) for turns in h_path]
    return {
        "acc": sum(a == b for a, b in reads) / len(reads),
        "solved": bool(tp.solved(problem, seed, "future", reads)),
        "chance": 1 / len(labels),
    }


def conf_seed(seed, epochs=EPOCHS, pd_epochs=None):
    """R, E.S1 and E.S1 with shuffled labels on all eight problems, for one seed."""
    from snn_data_lake.instruments import g5_readout_cells as g5
    from snn_data_lake.instruments.g5_part_d_cells import PD_EPOCHS
    from snn_data_lake.readout import event_code

    pd_epochs = PD_EPOCHS if pd_epochs is None else pd_epochs
    REFUSED.clear()
    out = {
        "seed": seed,
        "runner_sha256": _sha(__file__),
        "reader_sha256": _sha(event_code.__file__),
        "problems": {},
    }
    out["problems"]["PD-P1"] = {
        "R": {"acc": pd_p1_acc(seed, "R", epochs, False)},
        "E.S1": {"acc": pd_p1_acc(seed, "E.S1", epochs, False)},
        "E.S1_shuffled": {"acc": pd_p1_acc(seed, "E.S1", epochs, True)},
        "chance": 1 / len(g5.PD_CLASS_TEXTS),
    }
    for q in (*CONF_TAUGHT, "c1d", "ac1d"):
        r = conf_part_d(seed, "R", q, pd_epochs, False)
        out["problems"][q] = {
            "R": r,
            "E.S1": conf_part_d(seed, "E.S1", q, pd_epochs, False),
            "E.S1_shuffled": conf_part_d(seed, "E.S1", q, pd_epochs, True),
            "chance": r["chance"],
        }
    out["refused"] = dict(sorted(REFUSED.items()))
    return out


def conf_reading(rows, crashed=(), pin=None):
    """The confirmatory primary: paired no-loss of E.S1 against R per problem; the claim needs all eight."""
    if len({r["runner_sha256"] for r in rows}) != 1:
        raise SystemExit("REFUSED: the seed files were written by different runner versions")
    if pin is not None and rows and rows[0]["runner_sha256"] != pin:
        raise SystemExit("REFUSED: the seed files' runner hash is not the pinned one")
    if any(r["reader_sha256"] != READER_SHA256 for r in rows):
        raise SystemExit("REFUSED: the reader file changed; nothing is carried, every test reruns")
    attempted = len(rows) + len(crashed)
    whole = len(crashed) > CONF_CRASH_SHARE * attempted
    n = len(rows)
    lo_q, two_q = _t_quantile(0.95, n - 1), _t_quantile(0.975, n - 1)
    z_a = statistics.NormalDist().inv_cdf(0.95)
    problems = {}
    for q in (*CONF_HELD, *CONF_TAUGHT):
        cells = [r["problems"][q] for r in rows]
        d = [c["E.S1"]["acc"] - c["R"]["acc"] for c in cells]
        mean, sd = statistics.fmean(d), statistics.stdev(d)
        se = sd / math.sqrt(n)
        shuffled = statistics.fmean(c["E.S1_shuffled"]["acc"] for c in cells)
        chance = cells[0]["chance"]
        void = shuffled >= chance + CONF_RED_ABOVE_CHANCE
        lower = mean - lo_q * se
        # achieved power at true d = 0 (normal approximation, report-only)
        power = statistics.NormalDist().cdf(CONF_MARGIN / se - z_a) if se else 1.0
        problems[q] = {
            "kind": "held-out" if q in CONF_HELD else "taught-item",
            "mean_d": mean,
            "sd_d": sd,
            "lower_95_one_sided": lower,
            "interval_95": [mean - two_q * se, mean + two_q * se],
            "no_loss": (not void) and lower > -CONF_MARGIN,
            "void": void,
            "chance": chance,
            "shuffled_mean_acc": shuffled,
            "R_solved": sum(c["R"].get("solved", c["R"]["acc"] >= 0.90) for c in cells),
            "E_solved": sum(c["E.S1"].get("solved", c["E.S1"]["acc"] >= 0.90) for c in cells),
            "E_at_ceiling_all_seeds": all(c["E.S1"]["acc"] == 1.0 for c in cells),
            "achieved_power_at_d0": power,
        }
    claim = not whole and all(p["no_loss"] for p in problems.values())
    return {
        "runner_sha256": rows[0]["runner_sha256"] if rows else None,
        "runner_sha256_pinned": pin,
        "reader_sha256": rows[0]["reader_sha256"] if rows else None,
        "seeds_read": n,
        "crashed_seeds": sorted(crashed),
        "void_as_a_whole": whole,
        "margin": CONF_MARGIN,
        "problems": problems,
        "claim_no_loss_all_eight": claim,
        "claim_wording": (
            "no loss larger than 0.05 on taught-item accuracy for five problems and on held-out "
            "accuracy for three, on fixture pools"
        ),
        "refused": {str(r["seed"]): r["refused"] for r in rows if r["refused"]},
    }


def conf_pin():
    """The runner hash pinned in the errata file's CONF-RUNNER-PIN line (the last one wins)."""
    path = os.path.join(
        os.path.dirname(__file__),
        *[".."] * 3,
        "docs/handoff/readout-encoding/CONTEST-ERRATA-1205.md",
    )
    with open(path, encoding="utf-8") as f:
        pins = [ln.split()[-1] for ln in f if ln.startswith("CONF-RUNNER-PIN: ")]
    if not pins:
        raise SystemExit("REFUSED: no CONF-RUNNER-PIN line in the errata file")
    return pins[-1]


def conf_main(argv):
    """`confsmoke`, `conf OUTDIR SEED` (one attempt per seed), `confread OUTDIR` (one read)."""
    if argv == ["confsmoke"]:
        conf_seed(SMOKE_SEED, epochs=1, pd_epochs=1)
        return 0
    if argv[:1] == ["conf"] and len(argv) == 3 and int(argv[2]) in CONF_SEEDS:
        path = os.path.join(argv[1], f"conf_seed_{int(argv[2])}.json")
        try:  # the attempt marker is written before anything is computed; a crash leaves it behind
            with open(path + ".attempt", "x", encoding="ascii") as f:
                f.write("started\n")
        except FileExistsError:
            raise SystemExit(f"REFUSED: {path} was attempted; one attempt per seed") from None
        row = conf_seed(int(argv[2]))
        with open(path, "x", encoding="ascii") as f:
            json.dump(row, f)
        print(f"conf seed {argv[2]} done")
        return 0
    if argv[:1] == ["confread"] and len(argv) == 2:
        rows, crashed, missing = [], [], []
        for s in CONF_SEEDS:
            p = os.path.join(argv[1], f"conf_seed_{s}.json")
            if os.path.exists(p):
                with open(p, encoding="ascii") as f:
                    rows.append(json.load(f))
            elif os.path.exists(p + ".attempt"):
                crashed.append(s)
            else:
                missing.append(s)
        if missing:
            raise SystemExit(f"REFUSED: {len(missing)} of {len(CONF_SEEDS)} seeds never attempted")
        out = conf_reading(rows, crashed, conf_pin())
        with open(os.path.join(argv[1], "conf_reading.json"), "w", encoding="ascii") as f:
            json.dump(out, f, indent=1)
        print(json.dumps(out, indent=1))
        return 0
    return None


# ---- width ladder (prereg section 5): dev pilot on EXPOSED seeds only, nothing sized yet -----------
LADDER_EXPOSED = tuple(range(48282, 48292)) + tuple(
    range(48689, 48713)
)  # spent: contest + T4 re-cut
LADDER_RUNGS = (256, 2048, 16384)
LADDER_A_EPOCHS, LADDER_B_LENGTHS = 60, (5, 25, 60)
LADDER_ARMS = ("R", "E.S1")
#: amendment 1 pilot: E.S1 on the plain cell and on the planted-conflict teeth twin
LADDER_CELLS = (("E.S1", "E.S1", False), ("E.S1.conflict", "E.S1", True))


def ladder_data(seed, X, conflict=False):
    """Task A = items 0-199, task B = items 200-399, labels A/B on both. Two planted blocks of n/8 lines
    in front: block 1 carries the label for A items (0.8/0.2) and is noise (0.5) for B items; block 2 the
    reverse. Pool lines are shared, so teaching B moves lines A reads.
    conflict=True (amendment 1 teeth control): B items carry their label on block 1 with the mapping
    REVERSED and block 2 is noise, so a reader that learns B must lose A."""
    n = len(X[0])
    k = n // 8
    rl, rj = random.Random(seed + 10), random.Random(seed + 12)
    Y = [rl.choice("AB") for _ in X]

    def block(y, signal):
        if not signal:
            return [float(rj.random() < 0.5) for _ in range(k)]
        return [float(rj.random() < (0.8 if "AB"[j % 2] == y else 0.2)) for j in range(k)]

    full = []
    flip = {"A": "B", "B": "A"}
    for i, (x, y) in enumerate(zip(X, Y, strict=True)):
        a = i < 200
        if conflict and not a:
            full.append(block(flip[y], True) + block(y, False) + x)
        else:
            full.append(block(y, a) + block(y, not a) + x)
    return (full[:200], Y[:200]), (full[200:], Y[200:]), 2 * k


def ladder_cell(seed, arm, X, a_epochs=LADDER_A_EPOCHS, b_lengths=LADDER_B_LENGTHS, conflict=False):
    """Teach A, read A (taught items); teach B in nested steps (bit-identical to copies taught 5, 25, 60
    epochs from the same state, red in tests), read A after each. Also C's ratio inputs on A."""
    (xa, ya), (xb, yb), extra = ladder_data(seed, X, conflict)
    lr = make(arm, "AB", len(X[0]) + extra, seed)
    teach(lr, xa, ya, a_epochs - 1)
    changes = []
    order = list(range(len(xa)))
    lr.rng.shuffle(order)
    for i in order:  # last A epoch: own-target drive change per lesson (C's trend rule 2 numerator)
        tgt = lr.responses.index(ya[i])
        d0 = drives(lr, xa[i])[tgt]
        if teach_one(lr, xa[i], ya[i]) is not None:
            changes.append(drives(lr, xa[i])[tgt] - d0)
    margins = []
    for x in xa:
        d = sorted(drives(lr, x), reverse=True)
        margins.append(d[0] - d[1])
    right = [answer(lr, x) == y for x, y in zip(xa, ya, strict=True)]
    before = sum(right) / len(xa)
    after, lost, b_acc, done = {}, {}, {}, 0
    for length in b_lengths:
        teach(lr, xb, yb, length - done)
        done = length
        now = [answer(lr, x) == y for x, y in zip(xa, ya, strict=True)]
        after[str(length)] = sum(now) / len(xa)
        lost[str(length)] = sum(r and not w for r, w in zip(right, now, strict=True))
        b_acc[str(length)] = acc(lr, xb, yb)
    return {
        "a_before": before,
        "a_after": after,
        "lost": lost,
        "b_acc_at": b_acc,
        "drop": {q: before - v for q, v in after.items()},
        "b_acc": b_acc[str(b_lengths[-1])],
        "step": statistics.fmean(changes) if changes else None,
        "margin": statistics.median(margins),
    }


def ladder_pilot_seed(
    seed, rungs=LADDER_RUNGS, a_epochs=LADDER_A_EPOCHS, b_lengths=LADDER_B_LENGTHS
):
    import time

    REFUSED.clear()
    t0 = time.perf_counter()
    ps, items = pools(seed, max(rungs) // 256), texts(seed, 400)
    Xmax = [feats(ps, t) for t in items]
    row = {
        "seed": seed,
        "runner_sha256": _sha(__file__),
        "reader_sha256": READER_SHA256,
        "feat_s": time.perf_counter() - t0,
        "rungs": {},
    }
    for n in rungs:
        X = [x[:n] for x in Xmax]
        row["rungs"][str(n)] = {}
        for name, arm, conflict in LADDER_CELLS:
            t = time.perf_counter()
            cell = ladder_cell(seed, arm, X, a_epochs, b_lengths, conflict)
            cell["seconds"] = time.perf_counter() - t
            row["rungs"][str(n)][name] = cell
    row["refused"] = dict(REFUSED)
    return row


def ladder_pilot_read(rows):
    """Dev read under amendment 1 (planning numbers only, no bar judged): per rung x length, E.S1's mean
    drop, its SD, seeds with any drop, per-item losses and B accuracy; the conflict twin's B60 drop with
    its one-sided 95% lower bound (teeth: mean >= 0.30 and lower bound > 0.05); seconds per cell."""
    out = {"n": len(rows), "bars": {}, "teeth": {}}
    rungs = sorted(rows[0]["rungs"], key=int)
    lengths = list(rows[0]["rungs"][rungs[0]]["E.S1"]["drop"])
    tq = _t_quantile(0.95, len(rows) - 1) if len(rows) > 1 else float("nan")
    for n in rungs:
        for q in lengths:
            d = [r["rungs"][n]["E.S1"]["drop"][q] for r in rows]
            out["bars"][f"{n}/{q}"] = {
                "mean": statistics.fmean(d),
                "sd": statistics.stdev(d) if len(d) > 1 else None,
                "seeds_any_drop": sum(v > 0 for v in d),
                "items_lost": sum(r["rungs"][n]["E.S1"]["lost"][q] for r in rows),
                "min_b_acc": min(r["rungs"][n]["E.S1"]["b_acc_at"][q] for r in rows),
            }
        last = lengths[-1]
        c = [r["rungs"][n]["E.S1.conflict"]["drop"][last] for r in rows]
        sd = statistics.stdev(c) if len(c) > 1 else float("nan")
        lb = statistics.fmean(c) - tq * sd / math.sqrt(len(c))
        out["teeth"][n] = {
            "mean": statistics.fmean(c),
            "lower": lb,
            "holds": statistics.fmean(c) >= 0.30 and lb > 0.05,
            "conflict_min_b_acc": min(
                r["rungs"][n]["E.S1.conflict"]["b_acc_at"][last] for r in rows
            ),
        }
    out["seconds"] = {
        f"{n}/{c[0]}": statistics.fmean(r["rungs"][n][c[0]]["seconds"] for r in rows)
        for n in rungs
        for c in LADDER_CELLS
    }
    return out


def ladder_main(argv):
    """`laddersmoke`, `ladderpilot OUTDIR SEED [RUNGS]` (exposed seeds only), `ladderpilotread OUTDIR`."""
    if argv == ["laddersmoke"]:
        ladder_pilot_seed(SMOKE_SEED, rungs=(256,), a_epochs=2, b_lengths=(1, 2))
        return 0
    if argv[:1] == ["ladderpilot"] and len(argv) in (3, 4):
        seed = int(argv[2])
        if seed not in LADDER_EXPOSED:
            raise SystemExit(
                f"REFUSED: {seed} is not an exposed seed; the pilot reads exposed seeds only"
            )
        rungs = tuple(int(v) for v in argv[3].split(",")) if len(argv) == 4 else LADDER_RUNGS
        row = ladder_pilot_seed(seed, rungs)
        with open(os.path.join(argv[1], f"ladder_pilot_{seed}.json"), "x", encoding="ascii") as f:
            json.dump(row, f)
        print(f"ladder pilot seed {seed} done")
        return 0
    if argv[:1] == ["ladderpilotread"] and len(argv) == 2:
        rows = []
        for s in LADDER_EXPOSED:
            p = os.path.join(argv[1], f"ladder_pilot_{s}.json")
            if os.path.exists(p):
                with open(p, encoding="ascii") as f:
                    rows.append(json.load(f))
        out = ladder_pilot_read(rows)
        print(json.dumps(out, indent=1))
        return 0
    return None


# ---- width ladder, block run (amendment 1 + F1 form Y, sizing line section 9 of the ladder draft) -----
LADDER_N = 244
LADDER_R_SUBSAMPLE = 24  # R report-only on the block's first 24 seeds
LADDER_CRASH_SHARE = 0.05
LADDER_MARGIN, LADDER_B_LEARNED, LADDER_TEETH_MEAN, LADDER_TEETH_LOWER = 0.05, 0.90, 0.30, 0.05
LADDER_MUST_CARRY = (
    "A pass means no loss beyond 0.05, never 'never forgets': in the pilot at 256, 23 of 34 seeds lost at "
    "least one item (167 items, largest single drop 0.12); per-item losses stand beside the bar (C).",
    "At these SDs the bar almost surely passes if the mean stays near zero, so the result's weight rests on "
    "the teeth rule and the B-learned rule (D).",
)


def _errata_lines(prefix):
    path = os.path.join(
        os.path.dirname(__file__),
        *[".."] * 3,
        "docs/handoff/readout-encoding/CONTEST-ERRATA-1205.md",
    )
    with open(path, encoding="utf-8") as f:
        return [ln.split()[-1] for ln in f if ln.startswith(prefix)]


def ladder_seeds():
    """The block from the errata file's LADDER-SEEDS line ("first-last", the last line wins)."""
    lines = _errata_lines("LADDER-SEEDS: ")
    if not lines:
        raise SystemExit(
            "REFUSED: no LADDER-SEEDS line in the errata file; the block is not claimed"
        )
    a, b = (int(v) for v in lines[-1].split("-"))
    seeds = tuple(range(a, b + 1))
    if len(seeds) != LADDER_N:
        raise SystemExit(
            f"REFUSED: LADDER-SEEDS has {len(seeds)} seeds, the sizing line says {LADDER_N}"
        )
    return seeds


def ladder_pin():
    pins = _errata_lines("LADDER-RUNNER-PIN: ")
    if not pins:
        raise SystemExit("REFUSED: no LADDER-RUNNER-PIN line in the errata file")
    return pins[-1]


def ladder_seed(
    seed, with_r, rungs=LADDER_RUNGS, a_epochs=LADDER_A_EPOCHS, b_lengths=LADDER_B_LENGTHS
):
    """One block seed: E.S1 plain + conflict twin at every rung; R plain (report-only) when with_r."""
    REFUSED.clear()
    ps, items = pools(seed, max(rungs) // 256), texts(seed, 400)
    Xmax = [feats(ps, t) for t in items]
    row = {
        "seed": seed,
        "runner_sha256": _sha(__file__),
        "reader_sha256": READER_SHA256,
        "with_r": with_r,
        "rungs": {},
    }
    cells = LADDER_CELLS + ((("R", "R", False),) if with_r else ())
    for n in rungs:
        X = [x[:n] for x in Xmax]
        row["rungs"][str(n)] = {
            name: ladder_cell(seed, arm, X, a_epochs, b_lengths, conflict)
            for name, arm, conflict in cells
        }
    row["refused"] = dict(REFUSED)
    return row


def _mean_sd(v):
    return statistics.fmean(v), (statistics.stdev(v) if len(v) > 1 else float("nan"))


def ladder_reading(rows, crashed=(), pin=None):
    """Three bars (B60, one per rung). A rung is READ only if E.S1's mean plain B accuracy at B60 is at
    least 0.90 and the twin's teeth hold at B60 (mean drop >= 0.30, one-sided 95% lower bound > 0.05);
    then it passes if the one-sided 95% upper bound of E.S1's mean plain drop at B60 is at most 0.05.
    The claim binds to the largest rung with every rung up to it passed."""
    if len({r["runner_sha256"] for r in rows}) != 1:
        raise SystemExit("REFUSED: the seed files were written by different runner versions")
    if pin is not None and rows and rows[0]["runner_sha256"] != pin:
        raise SystemExit("REFUSED: the seed files' runner hash is not the pinned one")
    if any(r["reader_sha256"] != READER_SHA256 for r in rows):
        raise SystemExit("REFUSED: the reader file changed; nothing is carried")
    attempted = len(rows) + len(crashed)
    out = {
        "seeds_read": len(rows),
        "crashed": sorted(crashed),
        "void_as_a_whole": len(crashed) > LADDER_CRASH_SHARE * attempted,
        "rungs": {},
        "must_carry": list(LADDER_MUST_CARRY),
    }
    tq = _t_quantile(0.95, len(rows) - 1)
    last, mid = str(LADDER_B_LENGTHS[-1]), str(LADDER_B_LENGTHS[1])
    for n in (str(v) for v in LADDER_RUNGS):
        plain = [r["rungs"][n]["E.S1"] for r in rows]
        twin = [r["rungs"][n]["E.S1.conflict"] for r in rows]

        def teeth(q, twin=twin):
            m, sd = _mean_sd([c["drop"][q] for c in twin])
            lo = m - tq * sd / math.sqrt(len(twin))
            return {
                "mean": m,
                "lower": lo,
                "hold": m >= LADDER_TEETH_MEAN and lo > LADDER_TEETH_LOWER,
            }

        rung = {"lengths": {}, "twin": {}}
        for q in (str(v) for v in LADDER_B_LENGTHS):
            m, sd = _mean_sd([c["drop"][q] for c in plain])
            rung["lengths"][q] = {
                "mean_drop": m,
                "sd": sd,
                "upper_95_one_sided": m + tq * sd / math.sqrt(len(plain)),
                "b_acc_mean": statistics.fmean(c["b_acc_at"][q] for c in plain),
                "b_acc_min": min(c["b_acc_at"][q] for c in plain),
                "seeds_any_drop": sum(c["drop"][q] > 0 for c in plain),
                "items_lost": sum(c["lost"][q] for c in plain),
                "largest_drop": max(c["drop"][q] for c in plain),
            }
            rung["twin"][q] = dict(
                teeth(q), b_acc_mean=statistics.fmean(c["b_acc_at"][q] for c in twin)
            )
        bar = rung["lengths"][last]
        kept = [c["drop"][last] for c in plain if c["b_acc_at"][last] >= LADDER_B_LEARNED]
        bar["seeds_b_below_090"] = len(plain) - len(kept)
        if len(kept) > 1:  # report only (D): the B60 bar without the seeds that did not learn B
            m, sd = _mean_sd(kept)
            bar["upper_95_without_those_seeds"] = m + _t_quantile(
                0.95, len(kept) - 1
            ) * sd / math.sqrt(len(kept))
        b_ok = bar["b_acc_mean"] >= LADDER_B_LEARNED
        t_ok = rung["twin"][last]["hold"]
        if not b_ok:
            rung["status"] = "NOT READ (B not learned)"
        elif not t_ok:
            rung["status"] = "NOT READ (no teeth: the instrument cannot see forgetting)"
        else:
            rung["status"] = "PASS" if bar["upper_95_one_sided"] <= LADDER_MARGIN else "FAIL"
        b25 = rung["lengths"][mid]
        rung["b25_named_cell"] = {
            "would_qualify": b25["b_acc_mean"] >= LADDER_B_LEARNED and rung["twin"][mid]["hold"],
            "upper_95_one_sided": b25["upper_95_one_sided"],
        }
        r_rows = [r["rungs"][n]["R"] for r in rows if r["with_r"]]
        if r_rows:
            rung["R_report"] = {
                "label": "near chance on this data; not a comparator",
                "seeds": len(r_rows),
                "a_before_mean": statistics.fmean(c["a_before"] for c in r_rows),
                "drop_mean": {
                    q: statistics.fmean(c["drop"][q] for c in r_rows) for q in rung["lengths"]
                },
            }
        out["rungs"][n] = rung
    passed = []
    for n in (str(v) for v in LADDER_RUNGS):
        if out["rungs"][n]["status"] != "PASS":
            break
        passed.append(n)
    out["claim_binds_to"] = None if out["void_as_a_whole"] or not passed else int(passed[-1])
    return out


def ladder_one(outdir, seed, seeds, kind="ladder"):
    """One attempt of one block seed. A Python fault leaves a .crash file (counted by the 5% rule); a
    cut-off (killed) leaves only the .attempt marker, and the seed is then re-run from the start.
    kind "ladder" (the width ladder) or "tail" (the tail row's part B)."""
    path = os.path.join(outdir, f"{kind}_seed_{seed}.json")
    if os.path.exists(path) or os.path.exists(path + ".crash"):
        raise SystemExit(f"REFUSED: {path} already finished or crashed; one attempt per seed")
    if os.path.exists(path + ".attempt"):
        if os.path.exists(path + ".cutoffs"):  # a second cut-off of the same seed is a crash (C)
            with open(path + ".crash", "x", encoding="ascii") as f:
                f.write("second cut-off of the same seed\n")
            raise SystemExit(f"REFUSED: {path} was cut off twice; written as a crash")
        with open(path + ".cutoffs", "a", encoding="ascii") as f:
            f.write("cut off; re-run from the start\n")
    with open(path + ".attempt", "w", encoding="ascii") as f:
        f.write("started\n")
    try:
        if kind == "tail":
            row = tail_seed(seed, big=seed in seeds[:TAIL_BIG_N])
        else:
            row = ladder_seed(seed, with_r=seed in seeds[:LADDER_R_SUBSAMPLE])
    except Exception as exc:
        with open(path + ".crash", "x", encoding="ascii") as f:
            f.write(f"{type(exc).__name__}: {exc}\n")
        raise
    with open(path, "x", encoding="ascii") as f:
        json.dump(row, f)
    return path


def ladder_drive(outdir, seconds, procs, kind="ladder"):
    """Run unfinished, uncrashed block seeds, `procs` at a time; start none after `seconds` minus 20
    minutes and kill any still running at `seconds` (a cut-off, re-run by the next piece)."""
    import shutil
    import subprocess
    import time

    seeds = tail_seeds() if kind == "tail" else ladder_seeds()
    todo = [
        s
        for s in seeds
        if not os.path.exists(os.path.join(outdir, f"{kind}_seed_{s}.json"))
        and not os.path.exists(os.path.join(outdir, f"{kind}_seed_{s}.json.crash"))
    ]
    start, running = time.monotonic(), []

    def reap(procs_now, kill=False):
        alive = []
        for p, home_dir in procs_now:
            if kill and p.poll() is None:
                p.kill()
                p.wait()
            if p.poll() is None:
                alive.append((p, home_dir))
            else:  # the child's home is removed when it exits (C)
                shutil.rmtree(home_dir, ignore_errors=True)
        return alive

    while todo or running:
        running = reap(running)
        left = seconds - (time.monotonic() - start)
        if left <= 0:
            running = reap(running, kill=True)
            break
        while todo and len(running) < procs and left > 20 * 60:
            s = todo.pop(0)
            log = open(os.path.join(outdir, f"log_{s}.txt"), "w", encoding="ascii")
            home_dir = tempfile.mkdtemp(prefix="t131-ladder-")
            running.append(
                (
                    subprocess.Popen(
                        [
                            sys.executable,
                            "-m",
                            "snn_data_lake.instruments.readout_contest",
                            kind,
                            outdir,
                            str(s),
                        ],
                        stdout=log,
                        stderr=subprocess.STDOUT,
                        env={**os.environ, "NORD_HOME": home_dir},
                    ),
                    home_dir,
                )
            )
        if not todo and not running:
            break
        if todo and left <= 20 * 60 and not running:
            break
        time.sleep(5)
    done = sum(os.path.exists(os.path.join(outdir, f"{kind}_seed_{s}.json")) for s in seeds)
    print(f"{kind} drive: {done} of {len(seeds)} seeds finished")
    return 0


def ladder_run_main(argv):
    """`ladder OUTDIR SEED`, `ladderdrive OUTDIR SECONDS PROCS`, `ladderread OUTDIR`."""
    if argv[:1] == ["ladder"] and len(argv) == 3:
        seeds = ladder_seeds()
        if int(argv[2]) not in seeds:
            raise SystemExit(f"REFUSED: {argv[2]} is not in the claimed ladder block")
        print("ladder seed done:", ladder_one(argv[1], int(argv[2]), seeds))
        return 0
    if argv[:1] == ["ladderdrive"] and len(argv) == 4:
        return ladder_drive(argv[1], int(argv[2]), int(argv[3]))
    if argv[:1] == ["ladderread"] and len(argv) == 2:
        rows, crashed, missing = [], [], []
        for s in ladder_seeds():
            p = os.path.join(argv[1], f"ladder_seed_{s}.json")
            if os.path.exists(p):
                with open(p, encoding="ascii") as f:
                    rows.append(json.load(f))
            elif os.path.exists(p + ".crash"):
                crashed.append(s)
            else:
                missing.append(s)
        if missing:
            raise SystemExit(f"REFUSED: {len(missing)} of {LADDER_N} seeds not finished; one read")
        out = ladder_reading(rows, crashed, ladder_pin())
        with open(os.path.join(argv[1], "ladder_reading.json"), "x", encoding="ascii") as f:
            json.dump(out, f, indent=1)
        print(json.dumps(out, indent=1))
        return 0
    return None


# ---- tail row part B (T131-TAIL-ROW-PREREG-DRAFT-1206.md r1, frozen at 74c9d9ad) -------------------------
TAIL_N = 400
TAIL_BIG_N = 120  # the first 120 block seeds also run the 65,536 report rung
TAIL_RUNGS, TAIL_BIG = (256, 2048, 16384), 65536
TAIL_THRESHOLD, TAIL_MARGIN = 0.10, 0.05
TAIL_MUST_CARRY = (
    "Claim wording if a rung passes: at most about 1 in 20 seeds loses more than a tenth of its taught items; "
    "never 'never forgets'. P4b's goal stays zero loss; this bar is a test line (C).",
    "E.S1 as built is expected to fail this bar; that is consistent with the signed mean pass, and live "
    "adoption needs both bars (D).",
)


def tail_seeds():
    lines = _errata_lines("TAIL-SEEDS: ")
    if not lines:
        raise SystemExit("REFUSED: no TAIL-SEEDS line in the errata file")
    a, b = (int(v) for v in lines[-1].split("-"))
    seeds = tuple(range(a, b + 1))
    if len(seeds) != TAIL_N:
        raise SystemExit(f"REFUSED: TAIL-SEEDS has {len(seeds)} seeds, the text says {TAIL_N}")
    return seeds


def tail_candidate():
    """The candidate from the errata's TAIL-CANDIDATE line; only E.S1 as built is buildable here."""
    lines = _errata_lines("TAIL-CANDIDATE: ")
    if not lines:
        raise SystemExit("REFUSED: no TAIL-CANDIDATE line; the candidate is named after part A")
    if lines[-1] != "E.S1":
        raise SystemExit(f"REFUSED: candidate {lines[-1]!r} needs its own reader build and pin")
    return lines[-1]


def tail_pin():
    pins = _errata_lines("TAIL-RUNNER-PIN: ")
    if not pins:
        raise SystemExit("REFUSED: no TAIL-RUNNER-PIN line in the errata file")
    return pins[-1]


def tail_seed(seed, big, rungs=TAIL_RUNGS, a_epochs=LADDER_A_EPOCHS, b_lengths=LADDER_B_LENGTHS):
    """One part B seed: the candidate's plain cell and conflict twin at every judged rung, and at 65,536
    when big (report-only)."""
    REFUSED.clear()
    cand = tail_candidate()
    widths = tuple(rungs) + ((TAIL_BIG,) if big else ())
    ps, items = pools(seed, max(widths) // 256), texts(seed, 400)
    Xmax = [feats(ps, t) for t in items]
    row = {
        "seed": seed,
        "runner_sha256": _sha(__file__),
        "reader_sha256": READER_SHA256,
        "candidate": cand,
        "big": big,
        "rungs": {},
    }
    for n in widths:
        X = [x[:n] for x in Xmax]
        row["rungs"][str(n)] = {
            "E.S1": ladder_cell(seed, cand, X, a_epochs, b_lengths, False),
            "E.S1.conflict": ladder_cell(seed, cand, X, a_epochs, b_lengths, True),
        }
    row["refused"] = dict(REFUSED)
    return row


def _binom_cdf(k, n, p):
    return sum(math.comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(k + 1))


def clopper_pearson_upper(k, n, alpha=0.05):
    """One-sided (1 - alpha) exact upper bound of a binomial share: p with P(X <= k; n, p) = alpha."""
    if k >= n:
        return 1.0
    lo, hi = k / n, 1.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if _binom_cdf(k, n, mid) > alpha:
            lo = mid
        else:
            hi = mid
    return hi


def _tail_rung(rows, n, tq):
    last = str(LADDER_B_LENGTHS[-1])
    plain = [r["rungs"][n]["E.S1"] for r in rows]
    twin = [r["rungs"][n]["E.S1.conflict"] for r in rows]
    drops = [c["drop"][last] for c in plain]
    k = sum(d > TAIL_THRESHOLD for d in drops)
    tm, tsd = _mean_sd([c["drop"][last] for c in twin])
    tlo = tm - tq * tsd / math.sqrt(len(twin))
    rung = {
        "seeds": len(rows),
        "tail_seeds": k,
        "share": k / len(rows),
        "upper_95_one_sided": clopper_pearson_upper(k, len(rows)),
        "largest_drop": max(drops),
        "above_020": sum(d > 0.20 for d in drops),
        "above_025": sum(d > 0.25 for d in drops),
        "items_lost": sum(c["lost"][last] for c in plain),
        "seeds_lost_any": sum(c["lost"][last] > 0 for c in plain),
        "mean_drop": statistics.fmean(drops),
        "b_acc_mean": statistics.fmean(c["b_acc_at"][last] for c in plain),
        "b_acc_min": min(c["b_acc_at"][last] for c in plain),
        "twin": {
            "mean": tm,
            "lower": tlo,
            "hold": tm >= LADDER_TEETH_MEAN and tlo > LADDER_TEETH_LOWER,
        },
    }
    if rung["b_acc_mean"] < LADDER_B_LEARNED:
        rung["status"] = "NOT READ (B not learned)"
    elif not rung["twin"]["hold"]:
        rung["status"] = "NOT READ (no teeth: the instrument cannot see forgetting)"
    else:
        rung["status"] = "PASS" if rung["upper_95_one_sided"] <= TAIL_MARGIN else "FAIL"
    return rung


def tail_reading(rows, crashed=(), pin=None):
    """Judged rungs 256, 2,048, 16,384: PASS if the exact one-sided 95% upper bound of the share of seeds
    with plain B60 drop above 0.10 is at most 0.05 (B-learned and teeth as the ladder). 65,536 is
    report-only on the big seeds. The claim binds to the largest rung with every rung below it passed."""
    if len({r["runner_sha256"] for r in rows}) != 1:
        raise SystemExit("REFUSED: the seed files were written by different runner versions")
    if pin is not None and rows and rows[0]["runner_sha256"] != pin:
        raise SystemExit("REFUSED: the seed files' runner hash is not the pinned one")
    if any(r["reader_sha256"] != READER_SHA256 for r in rows):
        raise SystemExit("REFUSED: the reader file changed; nothing is carried")
    attempted = len(rows) + len(crashed)
    out = {
        "seeds_read": len(rows),
        "crashed": sorted(crashed),
        "void_as_a_whole": len(crashed) > LADDER_CRASH_SHARE * attempted,
        "candidate": rows[0]["candidate"] if rows else None,
        "rungs": {},
        "must_carry": list(TAIL_MUST_CARRY),
    }
    tq = _t_quantile(0.95, len(rows) - 1)
    for n in (str(v) for v in TAIL_RUNGS):
        out["rungs"][n] = _tail_rung(rows, n, tq)
    big = [r for r in rows if r["big"]]
    if len(big) > 1:
        rep = _tail_rung(big, str(TAIL_BIG), _t_quantile(0.95, len(big) - 1))
        rep["status"] = "REPORT ONLY (" + rep["status"] + ")"
        out["report_65536"] = rep
    passed = []
    for n in (str(v) for v in TAIL_RUNGS):
        if out["rungs"][n]["status"] != "PASS":
            break
        passed.append(n)
    out["claim_binds_to"] = None if out["void_as_a_whole"] or not passed else int(passed[-1])
    return out


def tail_run_main(argv):
    """`tail OUTDIR SEED`, `taildrive OUTDIR SECONDS PROCS`, `tailread OUTDIR`."""
    if argv[:1] == ["tail"] and len(argv) == 3:
        seeds = tail_seeds()
        if int(argv[2]) not in seeds:
            raise SystemExit(f"REFUSED: {argv[2]} is not in the claimed tail block")
        print("tail seed done:", ladder_one(argv[1], int(argv[2]), seeds, kind="tail"))
        return 0
    if argv[:1] == ["taildrive"] and len(argv) == 4:
        return ladder_drive(argv[1], int(argv[2]), int(argv[3]), kind="tail")
    if argv[:1] == ["tailread"] and len(argv) == 2:
        rows, crashed, missing = [], [], []
        for s in tail_seeds():
            p = os.path.join(argv[1], f"tail_seed_{s}.json")
            if os.path.exists(p):
                with open(p, encoding="ascii") as f:
                    rows.append(json.load(f))
            elif os.path.exists(p + ".crash"):
                crashed.append(s)
            else:
                missing.append(s)
        if missing:
            raise SystemExit(f"REFUSED: {len(missing)} of {TAIL_N} seeds not finished; one read")
        out = tail_reading(rows, crashed, tail_pin())
        with open(os.path.join(argv[1], "tail_reading.json"), "x", encoding="ascii") as f:
            json.dump(out, f, indent=1)
        print(json.dumps(out, indent=1))
        return 0
    if argv[:1] == ["tailtime"] and len(argv) == 2:  # timing check at 65,536 on a spent ladder seed
        import time

        seed = int(argv[1])
        if seed not in range(49143, 49387):
            raise SystemExit("REFUSED: the timing check runs on spent ladder seeds only")
        t0 = time.perf_counter()
        ps, items = pools(seed, TAIL_BIG // 256), texts(seed, 400)
        X = [feats(ps, t) for t in items]
        t1 = time.perf_counter()
        for conflict in (False, True):
            ladder_cell(seed, "E.S1", X, conflict=conflict)
        print(json.dumps({"seed": seed, "feat_s": t1 - t0, "cells_s": time.perf_counter() - t1}))
        return 0
    return None


def main(argv):
    os.environ.setdefault("NORD_HOME", tempfile.mkdtemp(prefix="t131-contest-"))
    from snn_data_lake.substrate import home

    home.require_isolated_home()
    if argv[:1] in (["tail"], ["taildrive"], ["tailread"], ["tailtime"]):
        done = tail_run_main(argv)
        if done is not None:
            return done
        raise SystemExit(__doc__)
    if argv[:1] in (["ladder"], ["ladderdrive"], ["ladderread"]):
        done = ladder_run_main(argv)
        if done is not None:
            return done
        raise SystemExit(__doc__)
    if argv[:1] in (["laddersmoke"], ["ladderpilot"], ["ladderpilotread"]):
        done = ladder_main(argv)
        if done is not None:
            return done
        raise SystemExit(__doc__)
    if argv[:1] in (["confsmoke"], ["conf"], ["confread"]):
        done = conf_main(argv)
        if done is not None:
            return done
        raise SystemExit(__doc__)
    if argv[:1] in (["t4smoke"], ["t4"], ["t4read"]):
        done = t4_main(argv)
        if done is not None:
            return done
        raise SystemExit(__doc__)
    if argv[:1] == ["smoke"]:
        run_seed(SMOKE_SEED, epochs=1, cap=1, pd_epochs=1)
        return 0
    if argv[:1] == ["run"] and len(argv) == 3 and int(argv[2]) in SEEDS:
        path = os.path.join(argv[1], f"seed_{int(argv[2])}.json")
        if os.path.exists(path):
            raise SystemExit(f"REFUSED: {path} exists; one attempt per seed")
        row = run_seed(int(argv[2]))
        with open(path, "w", encoding="ascii") as f:
            json.dump(row, f)
        print(f"seed {argv[2]} done")
        return 0
    if argv[:1] == ["read"] and len(argv) == 2:
        paths = [os.path.join(argv[1], f"seed_{s}.json") for s in SEEDS]
        missing = [p for p in paths if not os.path.exists(p)]
        if missing:
            raise SystemExit(
                f"REFUSED: {len(missing)} of {len(SEEDS)} seed files missing; results are read once"
            )
        rows = []
        for p in paths:
            with open(p, encoding="ascii") as f:
                rows.append(json.load(f))
        if len({r["runner_sha256"] for r in rows}) != 1:
            raise SystemExit("REFUSED: the seed files were written by different runner versions")
        out = reading(rows)
        with open(os.path.join(argv[1], "reading.json"), "w", encoding="ascii") as f:
            json.dump(out, f, indent=1)
        print(json.dumps(out, indent=1))
        return 0
    if not argv:  # bare == self-check on synthetic masks: no pool, no contest seed
        rng = random.Random(8900)
        masks = [[1.0 if rng.random() < 0.115 else 0.0 for _ in range(256)] for _ in range(80)]
        d = diag_tests(8900, masks, 1)
        assert d["T0"] == {"same": True, "red_fires": True}, d["T0"]
        assert not d["R"]["t1_same"] and all(d[a]["t1_same"] for a in CANDS)
        print(
            "self-check OK: readout_contest (synthetic masks; T0 red fires, T1 separates R from E)"
        )
        return 0
    raise SystemExit(__doc__)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
